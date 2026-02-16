import os
from pathlib import Path
from app.services.common.file_reader_service import FileReaderService

class NewsService:
    def __init__(self, config, chromadb_service, llm_service, file_reader_service: FileReaderService):
        self.config = config
        self.chromadb_service = chromadb_service
        self.llm_service = llm_service
        self.file_reader_service = file_reader_service
        
        # get application root folder path
        self.root = Path(__file__).resolve().parent.parent.parent.parent
    
    async def init_database(self):
        self.rag_service.setup_news_database()
        return "Database initialized with news articles."

    def generate_news_embeddings(self):
        documents = (
            self.load_documents()
        )  # Ensure documents are loaded before splitting

        for doc in documents:
            print(f"Starting chunking and embedding for document: {doc['id']}")
            chunks = self.file_reader_service.create_chunks(doc["text"])

            for chunk in chunks:
                embedding = self.llm_service.text_embedding(chunk)

                self.chromadb_service.update_collection(
                    doc_id=doc["id"], chunk=chunk, embedding=embedding
                )

    def load_documents(self) -> list[dict]:
        folder_path = os.path.join(self.root, self.config.server.data)
        files = os.listdir(folder_path)
        documents = []
        for file in files:  # Limit to first 3 files for testing
            if file.endswith(".txt"):
                with open(os.path.join(folder_path, file), "r") as f:
                    documents.append({"id": file, "text": f.read()})

        return documents  # Return list of document contents