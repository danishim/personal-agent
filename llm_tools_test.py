# Phase4. The LLM should recognize that it can use our Python tools.
# Concept learned: The LLM decides which tool to request and produces a structured tool call. It does not execute the Python function itself.
import requests
from tools import TOOL_DEFINITIONS

OLLAMA_URL = "http://localhost:11434/api/chat"
MODEL = "qwen3:4b"


# Convert our tool definitions to Ollama format
ollama_tools = []

for tool in TOOL_DEFINITIONS:
    ollama_tools.append({
        "type": "function",
        "function": tool
    })


messages = [
    {
        "role": "user",
        "content": "What note files do I have?"
    }
]


payload = {
    "model": MODEL,
    "messages": messages,
    "tools": ollama_tools,
    "stream": False
}

# print(payload)

response = requests.post(
    OLLAMA_URL,
    json=payload
)

response.raise_for_status()

result = response.json()

print("\nLLM Response:")
print(result["message"])

# Request to ollama:
# {
  # 'model': 'qwen3:4b', 
  # 'messages': [{'role': 'user', 'content': 'What note files do I have?'}], 
  # 'tools': [
  #   {'type': 'function', 'function': {'name': 'list_notes', 'description': 'List all available note files.', 'parameters': {'type': 'object', 'properties': {}, 'required': []}}}, 
  #   {'type': 'function', 'function': {'name': 'search_notes', 'description': 'Search all notes for a keyword and return matching lines.', 'parameters': {'type': 'object', 'properties': {'keyword': {'type': 'string', 'description': 'The keyword to search for.'}}, 'required': ['keyword']}}}, 
  #   {'type': 'function', 'function': {'name': 'read_note', 'description': 'Read the complete contents of a specific note file.', 'parameters': {'type': 'object', 'properties': {'filename': {'type': 'string', 'description': 'The name of the note file to read.'}}, 'required': ['filename']}}}
  #   ],
  # 'stream': False
# }

# Response from ollama:
# {
# 	'role': 'assistant', 
# 	'content': '', 
# 	'thinking': 'Okay, the user is asking, "What note files do I have?" So I need to figure out which tool to use here. Let me check the provided functions.\n\nLooking at the tools section, there\'s a function called list_notes that lists all available note files. The description says it takes no arguments and returns the list. The other functions are search_notes and read_note, which don\'t seem relevant here since the user wants to know what files they have, not search or read.\n\nSo the correct function to call is list_notes. The arguments are empty because the function doesn\'t require any parameters. The user isn\'t specifying a keyword or a filename, just wants the list of note files.\n\nI should generate a tool call for list_notes with no arguments. The JSON should be {"name": "list_notes", "arguments": {}}.\n\nLet me double-check. The function list_notes has a signature that says it takes object <nil> <nil> [] {}, which means no arguments. Yep, that\'s right. So the tool call is straightforward.\n', 
# 	'tool_calls': [{'id': 'call_gcuydkld', 'function': {'index': 0, 'name': 'list_notes', 'arguments': {}}}]
# }