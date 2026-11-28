# Phase 8 is about turning our working experiment into a reusable Python agent module.
import requests
from tools import TOOL_DEFINITIONS, execute_tool

OLLAMA_URL = "http://localhost:11434/api/chat"
MODEL = "qwen3:4b"
MAX_ITERATIONS = 5


# Convert tool definitions to Ollama format
OLLAMA_TOOLS = []

for tool in TOOL_DEFINITIONS:
    OLLAMA_TOOLS.append({
        "type": "function",
        "function": tool
    })


def run_agent(user_query):

    messages = [
        {
            "role": "user",
            "content": user_query
        }
    ]

    for iteration in range(MAX_ITERATIONS):

        print(f"\n--- Agent iteration {iteration + 1} ---")

        payload = {
            "model": MODEL,
            "messages": messages,
            "tools": OLLAMA_TOOLS,
            "stream": False
        }

        try:
            response = requests.post(
                OLLAMA_URL,
                json=payload,
                timeout=120
            )
            response.raise_for_status()

        except requests.exceptions.Timeout:
            return "Error: Ollama request timed out."

        except requests.exceptions.ConnectionError:
            return "Error: Cannot connect to Ollama. Is Ollama running?"

        except requests.exceptions.RequestException as e:
            return f"Error communicating with Ollama: {e}"

        result = response.json()

        assistant_message = result["message"]

        tool_calls = assistant_message.get("tool_calls", [])

        # No tool calls: return the final answer
        if not tool_calls:
            return assistant_message["content"]

        # Save the assistant tool-call message
        messages.append(assistant_message)

        # Execute requested tools
        for tool_call in tool_calls:

            # Validate tool call structure
            if not isinstance(tool_call, dict):
                return "Agent error: Invalid tool call structure."

            function = tool_call.get("function")

            if not isinstance(function, dict):
                return "Agent error: Invalid function structure."

            tool_name = function.get("name")
            arguments = function.get("arguments")

            if not isinstance(tool_name, str) or not tool_name:
                return "Agent error: Invalid tool name."

            if not isinstance(arguments, dict):
                return "Agent error: Tool arguments must be a dictionary."

            print(f"\nExecuting tool: {tool_name}")
            print(f"Arguments: {arguments}")

            tool_result = execute_tool(tool_name, arguments)
            print(f"Tool result: {tool_result}")

            messages.append({
                "role": "tool",
                "tool_name": tool_name,
                "content": str(tool_result)
            })

    return "Agent stopped: maximum iterations reached."