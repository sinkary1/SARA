from config import ConfigManager
from services.ai_service import AIService
from services.command_service import CommandService
from services.memory_service import MemoryService


def main():
    print("=" * 40)
    print("          SARA v0.1.0")
    print("=" * 40)
    print()

    print("Loading configuration...")

    config = ConfigManager()

    if not config.load():
        print("SARA could not start.")
        return

    print("✓ Configuration loaded")

    print("Starting AI system...")
    ai = AIService()
    print("✓ AI system loaded")

    print("Starting command system...")
    commands = CommandService()
    print("✓ Command system loaded")

    print("Starting memory system...")
    memory = MemoryService()
    print("✓ Memory system loaded")

    print()
    print("SARA is ready.")
    print("Type 'exit' to close SARA.")
    print()

    while True:
        user_input = input("You: ")

        # --------------------------------------------------
        # EXIT
        # --------------------------------------------------

        if user_input.lower().strip() == "exit":
            print("SARA: Goodbye.")
            break

        if not user_input.strip():
            continue

        command = user_input.lower().strip()

        # --------------------------------------------------
        # REMEMBER
        # --------------------------------------------------

        if command.startswith("remember "):

            content = user_input[9:].strip()

            # Example:
            # remember my favorite game is Marvel Rivals

            if " is " in content:

                key, value = content.split(" is ", 1)

                key = key.strip()

                # Remove "my" from the beginning
                if key.lower().startswith("my "):
                    key = key[3:].strip()

                if key and value:

                    response = memory.remember(
                        key,
                        value
                    )

                    print()
                    print("SARA:", response)
                    print()

                    continue

            print(
                "SARA: Tell me what you want me to remember, "
                "\nfor example: remember my favorite game is Marvel Rivals."
            )
            print()

            continue

        # --------------------------------------------------
        # RECALL
        # --------------------------------------------------

        if (
            command.startswith("what is my ")
            or command.startswith("what's my ")
            or command.startswith("what is my favorite")
        ):

            if command.startswith("what's my "):
                key = user_input[10:].strip()
            else:
                key = user_input[11:].strip()

            if key.endswith("?"):
                key = key[:-1].strip()

            value = memory.recall(key)

            if value:
                print()
                print(
                    f"SARA: Your {key} is {value}."
                )
                print()

            else:
                print()
                print(
                    f"SARA: I don't have your {key} saved."
                )
                print()

            continue

        # --------------------------------------------------
        # FORGET
        # --------------------------------------------------

        if command.startswith("forget "):

            key = user_input[7:].strip()

            if key.lower().startswith("my "):
                key = key[3:].strip()

            response = memory.forget(key)

            print()
            print("SARA:", response)
            print()

            continue

        # --------------------------------------------------
        # CLEAR MEMORY
        # --------------------------------------------------

        if command in [
            "clear memory",
            "clear all memory",
            "forget everything"
        ]:

            response = memory.clear()

            print()
            print("SARA:", response)
            print()

            continue

        # --------------------------------------------------
        # SHOW MEMORY
        # --------------------------------------------------

        if command in [
            "show memory",
            "what do you remember",
            "what do you remember about me"
        ]:

            saved = memory.get_all()

            print()

            if saved:

                print("SARA: Here's what I remember:")

                for key, value in saved.items():
                    print(f"  • {key}: {value}")

            else:

                print(
                    "SARA: I don't have anything saved yet."
                )

            print()

            continue

        # --------------------------------------------------
        # TRY DIRECT COMMAND FIRST
        # --------------------------------------------------

        try:

            command_response = commands.execute(user_input)

            if command_response:

                print()
                print("SARA:", command_response)
                print()

                continue

        except Exception:

            print()
            print(
                "SARA: Sorry, I couldn't complete that command."
            )
            print()

            continue

        # --------------------------------------------------
        # IF IT ISN'T A COMMAND, USE AI
        # --------------------------------------------------

        try:

            response = ai.ask(user_input)

            print()
            print("SARA:", response)
            print()

        except Exception:

            print()
            print(
                "SARA: Sorry, I couldn't process that request."
            )
            print()


if __name__ == "__main__":
    main()