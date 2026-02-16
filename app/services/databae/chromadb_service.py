from os import path
from chromadb.config import Settings

from app.services.common.app_configuration import AppConfiguration
from app.services.databae.chromadb_client import ChromaClientSingleton


class ChromadbService:
    def __init__(self, app_configuration: AppConfiguration):
        self.app_configuration = app_configuration
        self.collection = None

        # Initialize ChromaDB client
        self.create_chromadb_client()

    def create_chromadb_client(self):
        try:
            self.chromadb_client = ChromaClientSingleton.get_client()
        except Exception as e:
            raise RuntimeError(f"ChromaDB initialization error: {e}") from e

    def create_or_get_collection(self, collection_name: str = "inc_collection"):
        try:
            if not hasattr(self, "chromadb_client"):
                self.chromadb_client = ChromaClientSingleton.get_client()

            self.collection = self.chromadb_client.get_or_create_collection(
                name=collection_name
               )

            return self.collection
        except Exception as e:
            raise RuntimeError(f"ChromaDB fail to create collection: {e}") from e

    def update_collection(self, doc_id: str, chunk: str, embedding: list[float]):
        self.collection.upsert(
            ids=[doc_id],
            documents=[chunk],
            embeddings=[embedding]
        )

    def query_document(self, embedded_question: list[float], n_results: int):
        if self.collection is None:
            raise RuntimeError(
                "Collection not initialized. Call create_news_database() first."
            )

        distance_threshold = 2.0
        
        result = self.collection.query(
            query_embeddings=embedded_question,
            n_results=n_results,
        )

        scored_docs = list(zip(result["documents"][0], result["distances"][0]))
        scored_docs.sort(key=lambda x: x[1])

        # filter by threshold
        filtered_docs = [doc for doc, dist in scored_docs if dist <= distance_threshold]
        filtered_docs = filtered_docs[:n_results]

        # print(f"\n\n---\n\n".join(filtered_docs))
        return filtered_docs