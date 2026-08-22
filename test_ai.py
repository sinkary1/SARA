from services.ai_service import AIService


ai = AIService()

print("Connecting to SARA's AI...")
print()

while True:

    message = input("You: ")

    if message.lower() == "exit":
        print("SARA: Goodbye.")
        break

    if message.lower() == "clear":
        ai.clear_memory()
        print("SARA: Conversation memory cleared.")
        continue

    response = ai.ask(message)

    print()
    print("SARA:", response)
    print()