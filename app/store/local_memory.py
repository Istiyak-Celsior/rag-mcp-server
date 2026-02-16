import threading
import time
from datetime import datetime, timedelta, timezone
from pymongo import MongoClient
from pathlib import Path
from typing import Any, Dict, List, Optional
import os
import json


class LocalMemoryCache:
    def __init__(
        self,
        mongo_uri: str,
        db_name: str,
        collection_name: str,
        expiry_minutes: int = 10,
        cleanup_interval_seconds: int = 60
    ):
        self.cache: Dict[str, Dict] = {}
        self.lock = threading.Lock()

        self.expiry_time = timedelta(minutes=expiry_minutes)
        self.cleanup_interval = cleanup_interval_seconds

        self.collection = None
        # self.mongo = MongoClient(mongo_uri)
        # self.collection = self.mongo[db_name][collection_name]

        self._start_cleanup_thread()

    # ---------------- Initialization ----------------

    def load_questionnaire(self, user_id: str):
        """
        Load questionnaire into memory for a user
        """
        root = Path(__file__).resolve().parent.parent.parent
        file_path = os.path.join(root, "assets", "prompts", "questionaries", "health_questionnaire.json")
        print(f"Loading health questionnaire from path: {file_path}")

        questions = []
        with open(file_path) as f:
            questions = json.load(f)
        
        with self.lock:
            question_index = {}
            for idx, q in enumerate(questions):
                q.setdefault("is_answered", False)
                question_index[q["id"]] = idx

            self.cache[user_id] = {
                "questions": questions,
                "question_index": question_index,
                "current_index": 0,
                "last_accessed": datetime.now(timezone.utc)
            }

    # ---------------- Core Operations ----------------

    def get_next_question(self, user_id: str) -> Optional[Dict]:
        with self.lock:
            session = self.cache.get(user_id)
            if not session:
                return None

            session["last_accessed"] = datetime.timestamp()

            questions = session["questions"]
            idx = session["current_index"]

            while idx < len(questions):
                if not questions[idx]["is_answered"]:
                    session["current_index"] = idx
                    return questions[idx]
                idx += 1

            return None

    def mark_answered(self, user_id: str, question_id: str, answer):
        with self.lock:
            session = self.cache.get(user_id)
            if not session:
                raise ValueError("Session not found")

            q_idx = session["question_index"].get(question_id)
            if q_idx is None:
                raise ValueError("Invalid question ID")

            question = session["questions"][q_idx]
            question["answer"] = answer
            question["is_answered"] = True

            if q_idx == session["current_index"]:
                session["current_index"] += 1

            session["last_accessed"] = datetime.timestamp()

    def get_question_by_id(self, user_id: str, question_id: str) -> Optional[Dict]:
        with self.lock:
            session = self.cache.get(user_id)
            if not session:
                return None

            idx = session["question_index"].get(question_id)
            if idx is None:
                return None

            session["last_accessed"] = datetime.utcnow()
            return session["questions"][idx]

    # ---------------- Utility ----------------

    def _start_cleanup_thread(self):
        thread = threading.Thread(
            target=self._cleanup_loop, 
            daemon=True
        )
        thread.start()

    def _cleanup_loop(self):
        while True:
            time.sleep(self.cleanup_interval)
            self._cleanup_expired_sessions()

    def _cleanup_expired_sessions(self):
        now = datetime.now(timezone.utc)
        expired_users = []

        with self.lock:
            for user_id, session in self.cache.items():
                if now - session["last_accessed"] > self.expiry_time:
                    expired_users.append(user_id)

            for user_id in expired_users:
                self._store_to_mongo(user_id, self.cache[user_id])
                del self.cache[user_id]

    # ---------------- MongoDB Persistence ----------------

    def _store_to_mongo(self, user_id: str, session: Dict):
        data = {
            "_id": user_id,
            "questions": session["questions"],
            "current_index": session["current_index"],
            "last_updated": datetime.now(timezone.utc)
        }

        if self.collection is not None:
            self.collection.update_one(
                {"_id": user_id},
                {"$set": data},
                upsert=True
            )

    def restore_from_mongo(self, user_id: str):
        doc = self.collection.find_one({"_id": user_id})
        if not doc:
            return False

        questions = doc["questions"]

        question_index = {
            q["id"]: idx for idx, q in enumerate(questions)
        }

        with self.lock:
            self.cache[user_id] = {
                "questions": questions,
                "question_index": question_index,
                "current_index": doc.get("current_index", 0),
                "last_accessed": datetime.now(timezone.utc)
            }

        return True        