import re

from config import ConfigManager
from services.ai_service import AIService
from services.command_service import CommandService
from services.memory_service import MemoryService


def handle_user_input(user_input, ai, commands, memory):
    """Process one user input turn. Return True if SARA should exit."""

    stripped_input = user_input.strip()
    command = stripped_input.lower()
    clean_command = command.rstrip(".!?").strip()

    # --------------------------------------------------
    # EXIT
    # --------------------------------------------------

    if clean_command == "exit":

        print("SARA: Goodbye.")
        return True

    if not stripped_input:
        return False

    # --------------------------------------------------
    # EXPLICIT REMEMBER COMMAND
    # --------------------------------------------------

    if command.startswith("remember "):

        content = stripped_input[9:].strip()

        if " is " in content.lower():

            parts = re.split(
                r"\s+is\s+",
                content,
                maxsplit=1,
                flags=re.IGNORECASE
            )

            if len(parts) == 2:

                key, value = parts
                key = key.strip().rstrip(".!?").strip()
                value = value.strip().rstrip(".!?").strip()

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

                    return False

        print(
            "SARA: Tell me what you want me to remember, "
            "\nfor example: remember my favorite game is Marvel Rivals."
        )

        print()

        return False

    # --------------------------------------------------
    # AUTOMATIC MEMORY
    # --------------------------------------------------

    automatic_memory_phrases = [
        "my ",
        "i am ",
        "i'm ",
        "i like ",
        "i love ",
        "i prefer "
    ]

    should_check_memory = any(
        command.startswith(phrase)
        for phrase in automatic_memory_phrases
    )

    if should_check_memory and " is " in command:

        parts = re.split(
            r"\s+is\s+",
            stripped_input,
            maxsplit=1,
            flags=re.IGNORECASE
        )

        if len(parts) == 2:

            key, value = parts
            key = key.strip().rstrip(".!?").strip()
            value = value.strip()

            # Remove punctuation from the value
            value = value.rstrip(".!?").strip()

            # Convert common sentence formats into memory keys

            if key.lower().startswith("my "):

                key = key[3:].strip()

            elif key.lower().startswith("i am "):

                key = "status"

            elif key.lower().startswith("i'm "):

                key = "status"

            # Don't save empty or extremely long statements
            if key and value and len(key) < 100 and len(value) < 200:

                response = memory.remember(
                    key,
                    value
                )

                print()
                print("SARA:", response)
                print()

                return False

    # --------------------------------------------------
    # RECALL
    # --------------------------------------------------

    if (
        command.startswith("what is my ")
        or command.startswith("what's my ")
        or command.startswith("what is my favorite")
    ):

        if command.startswith("what's my "):
            key = stripped_input[10:].strip()
        else:
            key = stripped_input[11:].strip()

        key = key.rstrip(".!?").strip()

        value = memory.recall(key)

        # --------------------------------------------------
        # PERMANENT MEMORY FOUND
        # --------------------------------------------------

        if value:

            print()
            print(
                f"SARA: Your {key} is {value}."
            )
            print()

            return False

        # --------------------------------------------------
        # NOT IN PERMANENT MEMORY
        # IF NO CONVERSATION HISTORY EXISTS, ANSWER BRIEFLY
        # OTHERWISE LET AI CHECK CONVERSATION CONTEXT
        # --------------------------------------------------

        if not ai.get_memory():

            print()
            print(
                f"SARA: I don't know your {key} yet."
            )
            print()

            return False

        try:

            response = ai.ask(stripped_input)

            print()
            print("SARA:", response)
            print()

        except Exception:

            print()
            print(
                "SARA: Sorry, I couldn't process that request."
            )
            print()

        return False

    # --------------------------------------------------
    # CLEAR MEMORY
    # --------------------------------------------------

    if clean_command in [
        "clear memory",
        "clear all memory",
        "forget everything"
    ]:

        response = memory.clear()
        ai.clear_memory()

        print()
        print("SARA:", response)
        print()

        return False

    # --------------------------------------------------
    # FORGET
    # --------------------------------------------------

    if command.startswith("forget "):

        key = stripped_input[7:].strip().rstrip(".!?").strip()

        if key.lower().startswith("about "):
            key = key[6:].strip()

        if key.lower().startswith("my "):
            key = key[3:].strip()

        forgotten_value = memory.recall(key)
        response = memory.forget(key)
        ai.forget_context(key, forgotten_value)

        print()
        print("SARA:", response)
        print()

        return False

    # --------------------------------------------------
    # SHOW MEMORY
    # --------------------------------------------------

    if clean_command in [
        "show memory",
        "what do you remember",
        "what do you remember about me"
    ]:

        saved = memory.get_all()

        print()

        if saved:

            print("SARA: Here's what I remember:")

            for key, value in saved.items():

                print(
                    f"  • {key}: {value}"
                )

        else:

            print(
                "SARA: I don't have anything saved yet."
            )

        print()

        return False

    # --------------------------------------------------
    # TRY DIRECT COMMAND FIRST
    # --------------------------------------------------

    try:

        command_response = commands.execute(stripped_input)

        if command_response:

            print()
            print("SARA:", command_response)
            print()

            return False

    except Exception:

        print()
        print(
            "SARA: Sorry, I couldn't complete that command."
        )
        print()

        return False

    # --------------------------------------------------
    # IF IT ISN'T A COMMAND, USE AI
    # --------------------------------------------------

    try:

        response = ai.ask(stripped_input)

        print()
        print("SARA:", response)
        print()

    except Exception:

        print()
        print(
            "SARA: Sorry, I couldn't process that request."
        )
        print()

    return False


def main():

    print("=" * 40)
    print("          SARA v0.2.0")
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

        try:
            user_input = input("You: ")
        except (KeyboardInterrupt, EOFError):
            print()
            print("SARA: Goodbye.")
            break

        if handle_user_input(user_input, ai, commands, memory):
            break


if __name__ == "__main__":
    main()
