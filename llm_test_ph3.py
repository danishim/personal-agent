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
# request to LLM
# print(payload)
# {
# 	'model': 'qwen3:4b', 
# 	'messages': [{'role': 'user', 'content': 'What is an AI Agent? Explain in simple terms.'}], 
# 	'stream': False
# }

response = requests.post(
    OLLAMA_URL,
    json=payload
)

result = response.json()


print("\nLLM Response:")
print(result["message"]["content"])

# reply from LLM
# print(result)
# {
# 	'model': 'qwen3:4b', 
# 	'created_at': '2026-11-29T18:08:01.2300481Z', 
# 	'message': {'role': 'assistant', 'content': 'Here\'s a simple explanation of what an **AI Agent** is — no jargon, just plain language:\n\n---\n\n### 🌟 Think of an AI Agent as a **"smart helper"** that uses AI to **do things for you** (or solve problems) on its own.  \n\nIt’s like a **supercharged assistant** that:  \n1. **Understands** what you need (e.g., "I want to find a restaurant near me that’s cheap").  \n2. **Figures out what to do** (e.g., checks maps, prices, reviews).  \n3. **Acts** to solve the problem (e.g., sends you the best restaurant).  \n\n### 🔍 Why it’s *not* just a chatbot or app:\n- **Regular apps** (like a calculator) just follow rules. They don’t *think* or *decide*.\n- **AI Agents** **use AI** to *learn*, *plan*, and *act* like a real helper (e.g., a chatbot that *understands* your mood and suggests a movie, not just repeats facts).\n\n### 🌍 Real-world example:\n> You ask: *"Find me a pizza place that’s open and under $10."*  \n> → An **AI Agent** (like a smart app) **understands** your request → **checks** local data → **sends** you the best option.  \n> *It didn’t just "copy-paste" — it *decided* what to do.*\n\n---\n\n### 💡 In one sentence:\n> **An AI Agent is an AI-powered helper that *does work for you* by understanding your needs, planning steps, and taking action — all without being told exactly what to do.**\n\n---\n\n### Why this matters to *you*:\n- AI Agents make tech **smarter and more helpful** (e.g., your phone’s voice assistant, a robot that sorts your mail).\n- They’re the *next step* beyond basic apps — **not just tools**, but *intelligent helpers* that adapt to you.\n\nNo tech terms, no confusion — just clear, real-life understanding. 😊  \nLet me know if you\'d like a simpler example!', 'thinking': 'Okay, the user is asking "What is an AI Agent? Explain in simple terms." Hmm, they probably want a super basic explanation without jargon. Maybe they\'re a total beginner in AI? Or someone who just heard the term in pop culture and got curious. \n\nFirst, I should avoid technical terms like "state space" or "utility functions." Gotta keep it concrete. Real-life analogies would work best here. Like... comparing it to a human assistant? But wait, that might be too vague. \n\n*Pauses* \nOh! The "AI helper that does stuff" angle is good. But I should clarify it\'s not just any helper—it\'s one that *uses AI* to make decisions. Like... a smart robot that understands what it needs to do? \n\n*Checks mental notes* \nUser said "simple terms," so no examples of specific AI agents (like chatbots or game players). Just the core idea. Should I mention they can be simple or complex? Yeah, because people might think "AI agent = super advanced robot." \n\n*Thinks of pitfalls* \nMust emphasize: it\'s *not* the AI itself—it\'s the *system* that uses AI. Like a car\'s engine isn\'t the car, but the car *uses* the engine. Wait, that might confuse. Better skip car analogy. \n\n*Brainstorms* \n...How about: "Imagine an AI agent is like a smart helper that can: (1) figure out what it needs to do, (2) use AI tools to get answers, and (3) do the action." But that\'s still a bit technical. \n\n*Simplifies further* \nFinal plan: \n1. Start with "What is it?" in one sentence. \n2. Compare to a person (but with AI magic). \n3. List 3 super simple things it does (understand, plan, act). \n4. Give one real-world example they\'d know—like a chatbot that *decides* to answer instead of just repeating. \n5. Avoid words like "algorithm," "decision-making," "intelligence." \n\n*Double-checks* \nUser might confuse "agent" with "AI." Gotta clarify it\'s the *user* of AI, not the AI itself. Like: "It\'s the AI *that does the work* for you." \n\n*Self-critique* \n...Wait, is "does the work" too vague? Maybe "helps you with tasks" is better. Yeah. \n\nAlright, drafting response now: Short, friendly, no jargon. If they\'re a kid, this works. If they\'re a tech newbie, it still works. Win-win.\n'}, 
# 	'done': True, 
# 	'done_reason': 'stop', 
# 	'total_duration': 84995347700, 
# 	'load_duration': 12682100, 
# 	'prompt_eval_count': 21, 
# 	'prompt_eval_cached_count': 20, 
# 	'prompt_eval_duration': 71840000, 
# 	'eval_count': 1019, 
# 	'eval_duration': 84858754000
# }