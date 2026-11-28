# Phase5. Python will now act on the LLM's tool request.
# Concept learned: The dispatcher is the bridge between the LLM's decision and real application functionality.
import requests
from tools import TOOL_DEFINITIONS, execute_tool

OLLAMA_URL = "http://localhost:11434/api/chat"
MODEL = "qwen3:4b"


# Convert tool definitions to Ollama format
ollama_tools = []

for tool in TOOL_DEFINITIONS:
    ollama_tools.append({
        "type": "function",
        "function": tool
    })


# User question
messages = [
    {
        "role": "user",
        "content": "What note files do I have?"
    }
]


# Request the LLM
payload = {
    "model": MODEL,
    "messages": messages,
    "tools": ollama_tools,
    "stream": False
}

response = requests.post(OLLAMA_URL, json=payload)
response.raise_for_status()

result = response.json()


# Extract tool calls
tool_calls = result["message"].get("tool_calls", [])

if not tool_calls:
    print("LLM did not request a tool.")
else:
    for tool_call in tool_calls:

        tool_name = tool_call["function"]["name"]
        arguments = tool_call["function"]["arguments"]

        print(f"\nTool requested: {tool_name}")
        print(f"Arguments: {arguments}")

        # Execute the requested Python tool through Dispatcher(it connects both)
        # We are using our dispatcher, 
        # which looks up the tool name in our registry and invokes the correct function.
        tool_result = execute_tool(tool_name, arguments)

        print("\nTool execution result:")
        print(tool_result)