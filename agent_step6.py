# Phase6. We will teach the LLM to use the result of its tool execution to answer the user.
# Concept learned: A tool result is part of the conversation context. The LLM can use it to formulate its final answer.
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


# First request: Ask LLM to decide whether to use a tool
payload = {
    "model": MODEL,
    "messages": messages,
    "tools": ollama_tools,
    "stream": False
}

response = requests.post(OLLAMA_URL, json=payload)
response.raise_for_status()

result = response.json()

assistant_message = result["message"]

tool_calls = assistant_message.get("tool_calls", [])


# Execute requested tools
if tool_calls:

    # Add the LLM's tool-call response to conversation history
    messages.append(assistant_message)

    for tool_call in tool_calls:

        tool_name = tool_call["function"]["name"]
        arguments = tool_call["function"]["arguments"]

        print(f"Executing tool: {tool_name}")

        tool_result = execute_tool(tool_name, arguments)

        # Send tool execution result back to the LLM
        messages.append({
            "role": "tool",
            "content": str(tool_result)
        })


# Second request: Ask LLM to generate a final answer
payload = {
    "model": MODEL,
    "messages": messages,
    "stream": False
}

response = requests.post(OLLAMA_URL, json=payload)
response.raise_for_status()

final_result = response.json()


print("\nFinal Agent Answer:")
print(final_result["message"]["content"])