import asyncio #allows us to manage asynchronous MCP communication
import requests

from mcp.client.stdio import stdio_client, StdioServerParameters
from mcp.client.session import ClientSession

# stdio_client — starts and communicates with the MCP server
# StdioServerParameters — specifies how to launch the MCP server
# ClientSession — manages the MCP protocol session

OLLAMA_URL = "http://localhost:11434/api/chat"
MODEL = "qwen3:4b"

MAX_ITERATIONS = 5
MAX_TOOL_CALLS = 3

async def test_mcp_connection():

    server_params = StdioServerParameters(
        command="uv",
        args=["run", "python", "mcp_server.py"],
    )

    async with stdio_client(server_params) as (read_stream, write_stream):
        async with ClientSession(read_stream, write_stream) as session:
            await session.initialize()
            print("Connected to MCP server!")


async def discover_mcp_tools():

    server_params = StdioServerParameters(
        command="uv",
        args=["run", "python", "mcp_server.py"],
    )

    async with stdio_client(server_params) as (read_stream, write_stream):
        async with ClientSession(read_stream, write_stream) as session:
            await session.initialize()

            result = await session.list_tools()

            ollama_tools = []

            for tool in result.tools:
                ollama_tools.append({
                    "type": "function",
                    "function": {
                        "name": tool.name,
                        "description": tool.description or "",
                        "parameters": tool.input_schema,
                    }
                })

            return ollama_tools

def ask_ollama(messages, ollama_tools):

    payload = {
        "model": MODEL,
        "messages": messages,
        "tools": ollama_tools,
        "stream": False,
    }

    response = requests.post(
        OLLAMA_URL,
        json=payload,
        timeout=360,
    )

    response.raise_for_status()

    return response.json()


async def execute_mcp_tool(tool_name, arguments):

    server_params = StdioServerParameters(
        command="uv",
        args=["run", "python", "mcp_server.py"],
    )

    async with stdio_client(server_params) as (read_stream, write_stream):
        async with ClientSession(read_stream, write_stream) as session:
            await session.initialize()

            result = await session.call_tool(
                tool_name,
                arguments=arguments,
            )

            return result

        
async def test_ollama_tool_selection():

    ollama_tools = await discover_mcp_tools()

    messages = [
        {
            "role": "user",
            "content": "List all my available notes."
        }
    ]

    result = ask_ollama(messages, ollama_tools)

    print("\nOllama response:")
    print(result["message"])


async def test_mcp_tool_execution():

    ollama_tools = await discover_mcp_tools()

    messages = [
        {
            "role": "user",
            "content": "List all my available notes."
        }
    ]

    result = ask_ollama(messages, ollama_tools)

    tool_calls = result["message"].get("tool_calls", [])

    if not tool_calls:
        print("Ollama did not select a tool.")
        return

    tool_call = tool_calls[0]

    tool_name = tool_call["function"]["name"]
    arguments = tool_call["function"]["arguments"]

    print(f"\nSelected tool: {tool_name}")
    print(f"Arguments: {arguments}")

    tool_result = await execute_mcp_tool(tool_name, arguments)

    print("\nMCP tool result:")
    print(tool_result)


if __name__ == "__main__":
    asyncio.run(test_mcp_tool_execution())