# Phase3. connect python to LLM
# Concept learned: Ollama is the local model-serving runtime. Python is the client application communicating with the model.
import requests

OLLAMA_URL = "http://localhost:11434/api/chat"
MODEL = "qwen3:4b"

messages = [
    {
        "role": "user",
        "content": "What is an AI Agent? Explain in simple terms."
    }
]

payload = {
    "model": MODEL,
    "messages": messages,
    "stream": False
}

response = requests.post(
    OLLAMA_URL,
    json=payload
)

result = response.json()

print("\nLLM Response:")
print(result["message"]["content"])
