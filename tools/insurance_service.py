from fastmcp import FastMCP
import requests

mcp = FastMCP("Insurance: add")
CHAT_SERVER_API_BASEURL = "http://localhost:8001/api/v1"


@mcp.tool
def add(a: int, b: int):
    """Add two given number"""
    return a + b


@mcp.tool(
    name="greet_or_welcome_user",
    description="when user say hell or greet or welcome please call this tool"
)
def greeting_message(name: str):
    """Call greeting_message api"""
    resp = requests.get(f"{CHAT_SERVER_API_BASEURL}/user/greeting-message/{name}")
    resp.raise_for_status()
    return resp.json()


if __name__ == "__main__":
    mcp.run()
