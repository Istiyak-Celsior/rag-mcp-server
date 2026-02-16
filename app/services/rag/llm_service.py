from langchain_groq import ChatGroq
import os

from langchain_core.messages import SystemMessage, HumanMessage, ToolMessage
from pathlib import Path
from app.models.app_config import AppConfig
from app.models.chat.llm_response import LLMResponse
from app.services.common.app_configuration import AppConfiguration
from app.services.prompt.prompt_manager import PromptManager

from chromadb.utils import embedding_functions
import json

import tools


class LLMService:
    def __init__(self, app_configuration: AppConfiguration):
        self.llm_with_tools = None
        self.openai_ef: any = None
        self.llm: ChatGroq | None = None
        self.config: AppConfig | None = None
        self.app_configuration = app_configuration

        # prompts template
        self.questionaries_instruction = ""
        self.system_context = ""
        self.user_context = ""

        self.prompt_manager = PromptManager(app_configuration=self.app_configuration)

        self.load_prompts_template()
        self.root = Path(__file__).resolve().parent.parent.parent.parent

    def load_prompts_template(self) -> str:
        self.questionaries_instruction = self.prompt_manager.get_prompt("questionaries", "instruction")
        self.system_context = self.prompt_manager.get_prompt("rag", "system_prompt_rag")
        self.user_context = self.prompt_manager.get_prompt("rag", "user_pre_context")

    def initialize_llm_embedding(self):
        # configure server
        self.configure_server()

        # configura embedding
        self.configuration_embedding_function()

        # configure llm
        self.configure_llm()

        print("Initializing LLM Service...")

    def confirm_readiness(self):
        if self.llm_with_tools is None:
            self.initialize_llm_embedding()

    def get_server_configuration(self):
        return self.config

    def configure_server(self):
        file_path = os.path.join(self.root, "assets", "application.yml")
        print(f"Loading application file from path: {file_path}")

        # Load application.yml configuration
        self.config = AppConfig.from_yaml(file_path)        

    def configure_llm(self, tools=None):
        print("Configuring LLM...")
        
        self.llm = self.llm = ChatGroq(
            api_key=os.getenv("GROQ_API_KEY"),
            model=self.config.llm.model,
            temperature=self.config.llm.temperature,
        )

    def bind_tools(self, tools):
        if tools:
            self.llm_with_tools = self.llm.bind_tools(tools)

    def configuration_embedding_function(self):
        self.openai_ef = embedding_functions.SentenceTransformerEmbeddingFunction(
            model_name=self.config.server.embedding_folder,
            device="cpu",
        )

    def text_embedding(self, text: str) -> list[float]:
        """
        Returns pure embedding vector as List[float]
        """
        return self.openai_ef([text])[0].tolist()
    
    async def generate_query_result(self, question: str, n_results: int = 3):
        if self.llm is None:
            raise RuntimeError("LLM not created.")

        embedded_query = self.text_embedding(question)

        relevant_chunks = self.chromadb_service.query_document(embedded_query, n_results)
        context = "\n---\n".join(relevant_chunks)

        user_context = user_context.format(question, context)
        message = [
            SystemMessage(content=self.system_context),
            HumanMessage(content=user_context),
        ]

        response = await self.llm_with_tools.ainvoke(message)

        if not getattr(response, "tool_calls", None):
            print(f"\nLLM called: {response.content}")
            return response.content

        return await self.handle_tool_response(question, response)

    async def handle_tool_response(self, question, response):
        tool_messages = []
        for tool in response.tool_calls:
            tool_name = tool["name"]
            tool_args = tool.get("args") or {}
            tool_call_id = tool["id"]

            if tool_name not in self.named_tools:
                raise Exception(f"Unknown tool: {tool_name}")

            result = await self.named_tools[tool_name].ainvoke(tool_args)
            tool_messages.append(
                ToolMessage(content=json.dumps(result), tool_call_id=tool_call_id)
            )

        final_response = await self.llm_with_tools.ainvoke(
            [question, response, *tool_messages]
        )

        return final_response.content    

    async def llm_check_response(self, prompt: str, check_instruction: str) -> LLMResponse:
        full_prompt = self.prompt_manager.validation_check_input(
            self.questionaries_instruction, 
            prompt,
            check_instruction
        )

        if self.llm is not None:
            response = await self.llm.ainvoke(full_prompt)
            return self.parse_validation_response(response.content)
        else:
            raise ValueError("LLM is not configured.")

    async def call_llm(self, prompt: str) -> LLMResponse:
        if self.llm is not None:
            response = await self.llm.ainvoke(prompt)
            return response.content
        else:
            raise ValueError("LLM is not configured.")     