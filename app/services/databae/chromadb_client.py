import chromadb
from chromadb.config import Settings
from threading import Lock


class ChromaClientSingleton:
    _client = None
    _lock = Lock()

    @classmethod
    def get_client(cls):
        if cls._client is None:
            with cls._lock:
                if cls._client is None:
                    cls._client = chromadb.PersistentClient(
                        path="./data/db/rag_mcp_server_chromadb",
                        settings=Settings(anonymized_telemetry=False)
                    )
        return cls._client