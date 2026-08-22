import json
import os


class MemoryService:

    def __init__(self):
        self.memory_file = os.path.join(
            os.path.dirname(os.path.dirname(__file__)),
            "data",
            "memory.json"
        )

        self._ensure_memory_file()

    # ---------------------------------------------------------
    # CREATE MEMORY FILE IF IT DOESN'T EXIST
    # ---------------------------------------------------------

    def _ensure_memory_file(self):

        folder = os.path.dirname(self.memory_file)

        if not os.path.exists(folder):
            os.makedirs(folder)

        if not os.path.exists(self.memory_file):

            with open(
                self.memory_file,
                "w",
                encoding="utf-8"
            ) as file:

                json.dump(
                    {},
                    file,
                    indent=4
                )

    # ---------------------------------------------------------
    # LOAD MEMORY
    # ---------------------------------------------------------

    def _load_memory(self):

        try:

            with open(
                self.memory_file,
                "r",
                encoding="utf-8"
            ) as file:

                return json.load(file)

        except (json.JSONDecodeError, FileNotFoundError):

            return {}

    # ---------------------------------------------------------
    # SAVE MEMORY
    # ---------------------------------------------------------

    def _save_memory(self, memory):

        with open(
            self.memory_file,
            "w",
            encoding="utf-8"
        ) as file:

            json.dump(
                memory,
                file,
                indent=4,
                ensure_ascii=False
            )

    # ---------------------------------------------------------
    # REMEMBER SOMETHING
    # ---------------------------------------------------------

    def remember(self, key, value):

        memory = self._load_memory()

        memory[key.lower().strip()] = value.strip()

        self._save_memory(memory)

        return f"I'll remember that your {key} is {value}."

    # ---------------------------------------------------------
    # GET MEMORY
    # ---------------------------------------------------------

    def recall(self, key):

        memory = self._load_memory()

        return memory.get(key.lower().strip())

    # ---------------------------------------------------------
    # GET EVERYTHING
    # ---------------------------------------------------------

    def get_all(self):

        return self._load_memory()

    # ---------------------------------------------------------
    # FORGET SOMETHING
    # ---------------------------------------------------------

    def forget(self, key):

        memory = self._load_memory()

        key = key.lower().strip()

        if key in memory:

            del memory[key]

            self._save_memory(memory)

            return f"I've forgotten your {key}."

        return f"I don't have anything saved for {key}."

    # ---------------------------------------------------------
    # CLEAR ALL MEMORY
    # ---------------------------------------------------------

    def clear(self):

        self._save_memory({})

        return "All saved memory has been cleared."