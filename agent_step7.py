# Phase7. Dynamic agent loop. We will make the agent repeat the LLM → tool → LLM cycle automatically.
# Concept learned: An agent is not just an LLM plus a tool. The orchestration loop enables the LLM to iteratively act, observe, and decide what to do next.
import requests
from tools import TOOL_DEFINITIONS, execute_tool

OLLAMA_URL = "http://localhost:11434/api/chat"
MODEL = "qwen3:4b"
MAX_ITERATIONS = 5


# Convert tool definitions to Ollama format
ollama_tools = []

for tool in TOOL_DEFINITIONS:
    ollama_tools.append({
        "type": "function",
        "function": tool
    })


# Conversation history
messages = [
    {
        "role": "user",
        "content": "Find my note files, then read mcp_notes.txt and summarize its contents."
    }
]


# Agent loop
for iteration in range(MAX_ITERATIONS):

    print(f"\n--- Agent iteration {iteration + 1} ---")

    # Ask the LLM what to do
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

    # No tool call means the LLM is ready to answer
    if not tool_calls:
        print("\nFinal Agent Answer:")
        print(assistant_message["content"])
        break

    # Store the LLM's tool-call message
    messages.append(assistant_message)

    # Execute each requested tool
    for tool_call in tool_calls:

        tool_name = tool_call["function"]["name"]
        arguments = tool_call["function"]["arguments"]

        print(f"\nTool requested: {tool_name}")
        print(f"Arguments: {arguments}")

        tool_result = execute_tool(tool_name, arguments)

        print(f"Tool result: {tool_result}")

        # Return tool result to the LLM
        # The next iteration sends the entire conversation history back to the LLM, 
        # allowing it to decide what to do next.
        messages.append({
            "role": "tool",
            "tool_name": tool_name,
            "content": str(tool_result)
        })

else:
    print("\nAgent stopped: maximum iterations reached.")