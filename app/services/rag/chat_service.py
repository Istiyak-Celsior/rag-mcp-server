from app.repositories.insurance import InsuranceRepository
from app.services.rag.rag_service import RagService


class ChatService:
    def __init__(self, rag_service: RagService):
        self.rag_service = rag_service
        self.insurance_repository = InsuranceRepository()

    def initialize_database(self):
        if self.initialized:
            return

        articles = self.insurance_repository.load_articles()
        print(f"Indexing {len(articles)} articles...")
        self.initialized = True