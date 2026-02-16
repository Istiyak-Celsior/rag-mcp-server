from langchain_mcp_adapters.client import MultiServerMCPClient
from dotenv import load_dotenv
from langchain_groq import ChatGroq

import os

load_dotenv()

SERVERS = {
    "chat-server-api-executor": {
        "transport": "stdio",
        "command": "C:\\Users\\istiy\\.local\\bin\\uv.exe",
        "args": [
            "run",
            "fastmcp",
            "run",
            "C:\\ws\\celsior\\insurance\\rag-mcp-server\\tools\\insurance_service.py"
        ]
    }
}

# Global (app lifetime)
mcp_client: MultiServerMCPClient | None = None
llm_with_tools = None
named_tools = {}


async def shutdown_mcp():
    # stdio MCP shuts down automatically when client exits
    print("🛑 FastMCP shutting down")


async def startup_mcp():
    global mcp_client, llm_with_tools, named_tools

    mcp_client = MultiServerMCPClient(SERVERS)
    tools = await mcp_client.get_tools()
    named_tools = {tool.name: tool for tool in tools}

    for name in named_tools:
        print(f"Available tools: {name}")

    llm = ChatGroq(
        api_key=os.environ["GROQ_API_KEY"],
        model="llama-3.3-70b-versatile",
        temperature=0.2
    )

    llm_with_tools = llm.bind_tools(tools)

    if llm_with_tools is None:
        print("MCP not ready")
        return

    print("✅ FastMCP started and tools loaded")
