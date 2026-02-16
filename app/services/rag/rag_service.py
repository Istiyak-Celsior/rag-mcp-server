from fastapi.params import Depends
from langchain_mcp_adapters.client import MultiServerMCPClient

import os
from chromadb.utils import embedding_functions
from dotenv import load_dotenv
from langchain_groq import ChatGroq
from app.models.app_config import AppConfig
import threading
from pathlib import Path
from app.services.databae.chromadb_service import ChromadbService

import json

from app.services.common.app_configuration import AppConfiguration
from app.services.rag.llm_service import LLMService


load_dotenv()


class RagService:
    def __init__(self, 
                 chromadb_service: ChromadbService, 
                 llm_service: LLMService,
                 app_configuration: AppConfiguration
                 ):
        # Dependency injection of services
        self.chromadb_service = chromadb_service
        self.llm_service = llm_service
        self.app_configuration = app_configuration

        self.collection = None
        self.mcp_config: str | None = None
        self.mcp_client: MultiServerMCPClient | None = None
        # self.llm_with_tools = None
        self.named_tools = {}
        self.documents = []

        self.llm_service.confirm_readiness()

        print("Initializing Rag service ---------------------")
        self.openai_ef: any = None
        # self.llm: ChatGroq | None = None

        # get application root folder path
        self.root = Path(__file__).resolve().parent.parent.parent.parent

        self.configure_server()

    def configure_server(self):
        # Initialize other service require for the operation
        self.chromadb_service = ChromadbService(self.app_configuration)

        # set server configuration from llm service
        self.config = self.llm_service.get_server_configuration()

        # read and cache mcp server configuration
        self.load_mcp_server_config()

        # get or create chromadb database and collection
        self.chromadb_service.create_or_get_collection()

    def setup_news_database(self):
        # load documents, create chunks, embed each chunk and populate database
        self.generate_news_embeddings()

    async def shutdown_mcp(self):
        # stdio MCP shuts down automatically when client exits
        print("🛑 FastMCP shutting down")

        self.mcp_client: MultiServerMCPClient | None = None
        self.named_tools = {}

    def load_mcp_server_config(self):
        config = os.path.join(self.root, "assets", "mcp_server_config.json")
        print(f"Loading mcp server config file from path: {config}")

        with open(config) as f:
            self.mcp_config = json.load(f)

        print(self.mcp_config)

    async def start_mcp(self):
        self.mcp_client = MultiServerMCPClient(self.mcp_config)
        tools = await self.mcp_client.get_tools()
        self.named_tools = {tool.name: tool for tool in tools}

        for name in self.named_tools:
            print(f"Available tools: {name}")

        self.llm_service.bind_tools(tools)

        if self.llm_service.llm_with_tools is None:
            print("MCP not ready")
            return

        print("✅ FastMCP started and tools loaded")

    def generate_news_embeddings(self):
        documents = (
            self.load_documents()
        )  # Ensure documents are loaded before splitting

        for doc in documents:
            print(f"Starting chunking and embedding for document: {doc['id']}")
            chunks = self.split_into_chunks(doc["text"])

            for chunk in chunks:
                embedding = self.llm_service.text_embedding(chunk)

                self.chromadb_service.update_collection(
                    doc_id=doc["id"], chunk=chunk, embedding=embedding
                )

    # def read_file(self, file: str) -> list[dict]:
    #     file_path = os.path.join(self.root, self.config.server.data, file)
    #     with open(file_path, "r") as f:
    #         self.documents.append({"id": file, "text": f.read()})

    #     return self.documents  # Return list of document contents

    def load_documents(self) -> list[dict]:
        folder_path = os.path.join(self.root, self.config.server.data)
        files = os.listdir(folder_path)
        documents = []
        for file in files:  # Limit to first 3 files for testing
            if file.endswith(".txt"):
                with open(os.path.join(folder_path, file), "r") as f:
                    documents.append({"id": file, "text": f.read()})

        return documents  # Return list of document contents

    def split_into_chunks(self, text: str) -> list[str]:
        chunks = []
        start = 0
        print("==========Start splitting documents into chunks==========")
        end = self.config.server.chunk_size
        while start < len(text):
            end = start + self.config.server.chunk_size
            chunks.append(text[start:end])
            start += self.config.server.chunk_size - self.config.server.overlap

        return chunks
