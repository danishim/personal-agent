# The Agent decides what needs to be done; the Client handles how to communicate with the MCP Server to get it done.
# Agent: Your personal assistant. You tell them what you need. They understand your request, decide what needs to be done, and coordinate the work.
# Client: The communication mechanism your assistant uses to contact another department.
# Server: The other department that provides a service.
# Tool: The actual service or operation performed by that department.

import json
import asyncio #allows us to manage asynchronous MCP communication
import requests

from mcp.client.stdio import stdio_client, StdioServerParameters
from mcp.client.session import ClientSession

# StdioServerParameters — Defines how to start the MCP Server
# stdio_client — Establishes communication with the server over standard input/output
# # ClientSession — Manages the MCP protocol session and requests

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
            await session.initialize() # Performs the MCP initialization handshake and establishes the session.
            print("Connected to MCP server!")


async def discover_mcp_tools():

    server_params = StdioServerParameters(
        command="uv",
        args=["run", "python", "mcp_server.py"],
    )

    async with stdio_client(server_params) as (read_stream, write_stream):
        async with ClientSession(read_stream, write_stream) as session:
            await session.initialize()

            result = await session.list_tools() # This is an MCP Client request to the MCP Server, to discover tools.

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


async def execute_mcp_tool(session, tool_name, arguments):

    try:
        result = await session.call_tool(
            tool_name,
            arguments=arguments,
        )

        if result.is_error:
            print(f"MCP tool error: {result.content}")
            return None

        return result

    except Exception as e:
        print(f"Error executing MCP tool '{tool_name}': {e}")
        return None


def convert_mcp_tools(result):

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


def validate_tool_arguments(tool_name, arguments, available_tools):

    schema = available_tools[tool_name]

    required_arguments = schema.get("required", [])
    allowed_arguments = schema.get("properties", {})

    if not isinstance(arguments, dict):
        return False, "Arguments must be a dictionary."

    # Check missing required arguments
    missing_arguments = [
        arg for arg in required_arguments
        if arg not in arguments
    ]

    if missing_arguments:
        return False, f"Missing required arguments: {missing_arguments}"

    # Check unexpected arguments
    unexpected_arguments = [
        arg for arg in arguments
        if arg not in allowed_arguments
    ]

    if unexpected_arguments:
        return False, f"Unexpected arguments: {unexpected_arguments}"

    # Check argument data types
    for arg, value in arguments.items():

        expected_type = allowed_arguments[arg].get("type")

        if expected_type == "string" and not isinstance(value, str):
            return False, f"Argument '{arg}' must be a string."

        if expected_type == "integer" and not isinstance(value, int):
            return False, f"Argument '{arg}' must be an integer."

        if expected_type == "number" and not isinstance(value, (int, float)):
            return False, f"Argument '{arg}' must be a number."

        if expected_type == "boolean" and not isinstance(value, bool):
            return False, f"Argument '{arg}' must be a boolean."

    return True, "Arguments are valid."

async def test_two_mcp_calls():

    server_params = StdioServerParameters(
        command="uv",
        args=["run", "python", "mcp_server.py"]
    )

    async with stdio_client(server_params) as (read_stream, write_stream):
        async with ClientSession(read_stream, write_stream) as session:
            await session.initialize()

            # First MCP tool call
            print("\n--- First call: search_notes ---")

            search_result = await session.call_tool(
                "search_notes",
                {"keyword": "MuleSoft"}
            )

            print(search_result.structured_content)

            # Second MCP tool call
            print("\n--- Second call: read_note ---")

            read_result = await session.call_tool(
                "read_note",
                {"filename": "mulesoft_notes.txt"}
            )

            print(read_result.structured_content)


async def run_mcp_agent(user_query):

    server_params = StdioServerParameters(
        command="uv",
        args=["run", "python", "mcp_server.py"],
    )

    async with stdio_client(server_params) as (read_stream, write_stream):
        async with ClientSession(read_stream, write_stream) as session:
            await session.initialize()

            mcp_tools = await session.list_tools()
            ollama_tools = convert_mcp_tools(mcp_tools)

            messages = [
                {"role": "user", "content": user_query}
            ]

            tool_call_count = 0

            available_tool_names = {
                tool["function"]["name"]
                for tool in ollama_tools
            }

            available_tools = {
                tool["function"]["name"]: tool["function"]["parameters"]
                for tool in ollama_tools
            }

            # print("Available MCP tools:", available_tools)

            # print("\nTool parameter schemas:")

            # for name, schema in available_tools.items():
            #     print(f"\n{name}:")
            #     print(json.dumps(schema, indent=4))

            # print("Available MCP tools:", available_tool_names)

            for iteration in range(MAX_ITERATIONS):

                result = ask_ollama(messages, ollama_tools)

                assistant_message = result["message"]

                print("\nOllama response:")
                print(assistant_message)

                tool_calls = assistant_message.get("tool_calls", [])

                # No tool calls means Ollama has produced its final answer.
                if not tool_calls:
                    print("\nFinal answer:")
                    print(assistant_message.get("content", ""))
                    return

                messages.append(assistant_message)

                for tool_call in tool_calls:

                    if tool_call_count >= MAX_TOOL_CALLS:
                        print("\nMaximum tool calls reached.")
                        return

                    tool_name = tool_call["function"]["name"]
                    arguments = tool_call["function"]["arguments"]

                    # print("\nFull tool call:")
                    # print(json.dumps(tool_call, indent=4))

                    if tool_name not in available_tool_names:
                        error_message = f"Unknown tool requested: {tool_name}"

                        print(error_message)

                        messages.append({
                            "role": "tool",
                            "content": json.dumps({
                                "error": error_message
                            })
                        })

                        continue

                    is_valid, validation_message = validate_tool_arguments(
                        tool_name,
                        arguments,
                        available_tools,
                    )

                    if not is_valid:
                        print(f"Invalid tool arguments: {validation_message}")

                        messages.append({
                            "role": "tool",
                            "content": json.dumps({
                                "error": validation_message
                            })
                        })

                        continue
                    print(f"\nExecuting MCP tool: {tool_name}")
                    print(f"Arguments: {arguments}")

                    tool_result = await execute_mcp_tool(
                        session,
                        tool_name,
                        arguments,
                    )

                    tool_call_count += 1

                    if tool_result is None:
                        tool_result_text = json.dumps({
                            "error": f"Tool '{tool_name}' failed to execute."
                        })
                    else:
                        tool_result_text = json.dumps(
                            tool_result.structured_content
                        )

                    messages.append({
                        "role": "tool",
                        "tool_call_id": tool_call["id"],
                        "content": tool_result_text,
                    })

                print("\nSending tool results back to Ollama...")
            
            print("\nMaximum agent iterations reached.")


# if __name__ == "__main__":
#     asyncio.run(
#         run_mcp_agent("Search my notes for MuleSoft.")
#     )

if __name__ == "__main__":
    asyncio.run(
        run_mcp_agent(
            "Find the note about MuleSoft, then read that note and summarize it."
        )
    )