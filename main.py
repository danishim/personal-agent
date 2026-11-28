# Phase8. Reusable agent architecture
# Concept learned: Separating the application interface, agent orchestration and tools makes the system reusable and easier to maintain.
from agent import run_agent

print("Local AI Agent")
print("Type 'exit' to quit.\n")

while True:
    user_query = input("You: ")
    if user_query.lower() == "exit":
        print("Goodbye!")
        break

    answer = run_agent(user_query)

    print("\nAgent:", answer)
    print("\n" + "-" * 50)