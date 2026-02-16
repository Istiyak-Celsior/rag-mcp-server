import json
from contextlib import asynccontextmanager

from fastapi import FastAPI, HTTPException
from langchain_core.messages import SystemMessage, HumanMessage, ToolMessage

from app.controller import chat_controller, config_controller
from app.core.di import get_cache_service, get_rag_service
from app.services.rag.rag_service import RagService
from app.models.chat.chat_request import ChatRequest
from app.models.chat.chat_response import ChatResponse

from fastapi.middleware.cors import CORSMiddleware


@asynccontextmanager
async def lifespan(app: FastAPI):
    rag_service: RagService = get_rag_service()

    # start mcp server
    await rag_service.start_mcp()

    yield

    # Shutdown
    await rag_service.shutdown_mcp()


app = FastAPI(
    title="Chat server for RAG MCP",
    version="1.0.0",
    lifespan=lifespan
)

app.include_router(chat_controller.router)
app.include_router(config_controller.config_router)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],          # Allow all origins
    allow_credentials=True,
    allow_methods=["*"],          # Allow all HTTP methods
    allow_headers=["*"],          # Allow all headers
)
