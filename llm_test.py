# Phase3. connect python to LLM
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
