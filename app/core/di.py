from functools import lru_cache
from app.repositories.insurance import InsuranceRepository
from app.services.chat.chat_service import ChatService
from app.services.databae.chromadb_service import ChromadbService
from app.services.common.app_configuration import AppConfiguration
from app.services.common.file_reader_service import FileReaderService
from app.services.rag.llm_service import LLMService
from app.services.rag.rag_service import RagService
from app.services.prompt.prompt_manager import PromptManager
from app.store.local_memory import LocalMemoryCache


@lru_cache()
def get_app_configuration() -> AppConfiguration:
    return AppConfiguration()

def get_chromadb_service() -> ChromadbService:
    return ChromadbService(app_configuration=get_app_configuration())

@lru_cache()
def get_llm_service() -> LLMService:
    return LLMService(app_configuration=get_app_configuration())

@lru_cache()
def get_rag_service() -> RagService:
    return RagService(
        chromadb_service=get_chromadb_service(), 
        llm_service=get_llm_service(), 
        app_configuration=get_app_configuration())

def get_prompt_manager() -> PromptManager:
    return PromptManager(app_configuration=get_app_configuration())

def get_chat_service() -> ChatService:
    return ChatService(
        rag_service=get_rag_service(),
        prompt_manager=get_prompt_manager(),
        chromadb_service=get_chromadb_service(),
    )

def get_file_reader_service() -> FileReaderService:
    return FileReaderService(
        app_configuration=get_app_configuration(),
        llm_service=get_llm_service(),
        chromadb_service=get_chromadb_service(),
        )

@lru_cache()
def get_cache_service() -> LocalMemoryCache:
    return LocalMemoryCache(
        mongo_uri="mongodb://localhost:27017",
        db_name="celsior",
        collection_name="questionnaire_cache",
    )

# --------------------
# Repository - Dependency Injection
# --------------------
def get_insurance_repository() -> InsuranceRepository:
    return InsuranceRepository()