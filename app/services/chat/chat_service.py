from fastapi import Depends
import re

from app.models.chat.llm_response import LLMResponse
from app.services.databae.chromadb_service import ChromadbService
from app.services.rag.llm_service import LLMService
from app.services.rag.rag_service import RagService
from app.services.prompt.prompt_manager import PromptManager
from app.models.chat.chat_request import ChatRequest
from app.store.local_memory import LocalMemoryCache

class ChatService:
    def __init__(self, 
                 rag_service: RagService,
                 prompt_manager: PromptManager,
                 chromadb_service: ChromadbService,
                 ):
        
        self.rag_service = rag_service
        self.llm_service: LLMService = self.rag_service.llm_service
        self.prompt_manager = prompt_manager
        self.chromadb_service = chromadb_service
        self.chromadb_service.create_or_get_collection()

    def build_prompt(self, user_query, chunks):
        prompt = self.prompt_manager.get_prompt("insurance", "insurance_instruction")
        context = "\n---\n".join(chunks)

        return prompt.format(user_query=user_query, context=context)

    async def create_response(self, user_input: str):       
        # Embed the question
        embedded_question = self.llm_service.text_embedding(user_input.lower())

        # Query agains RAG service
        chunks = self.chromadb_service.query_document(embedded_question, n_results=5)

        # Build context and prompt for LLM
        prompt = self.build_prompt(user_query=user_input, chunks=chunks)

        return await self.llm_service.call_llm(prompt)

    async def chat(self, req: ChatRequest):
        return await self.rag_service.generate_query_result(req.prompt)

