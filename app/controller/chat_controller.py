from fastapi import APIRouter, Depends, Path

from uuid import uuid4
from app.services.chat.chat_service import ChatService
from app.core.di import get_chat_service, get_rag_service, get_prompt_manager
from app.models.chat.chat_response import ChatResponse
from app.models.chat.chat_request import ChatRequest
from app.models.chat.start_response import RaiseRequest, StartResponse

router = APIRouter(prefix="/mcpais/api/chat", tags=["Chat"])


@router.get("/init-database", response_model=ChatResponse)
async def init_database(service: ChatService = Depends(get_chat_service)):
    service.setup_news_database()
    return ChatResponse(response="Database initialized with news articles.")


@router.post("/query", response_model=StartResponse)
async def chat(
    req: RaiseRequest,
    service: ChatService = Depends(get_chat_service),
):
    # Ask first question
    response = await service.create_response(
        user_input=req.query
    )

    return StartResponse(user_id=req.user_id, message=response)
