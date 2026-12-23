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
    # NORMALIZE KEY
    # ---------------------------------------------------------

    def _normalize_key(self, key):

        return key.lower().strip().rstrip(".!?").strip()

    def _find_matching_key(self, memory, normalized_key):

        if normalized_key in memory:
            return normalized_key

        for existing_key in memory:
            if self._normalize_key(existing_key) == normalized_key:
                return existing_key

        return None

    # ---------------------------------------------------------
    # REMEMBER SOMETHING
    # ---------------------------------------------------------

    def remember(self, key, value):

        clean_key = self._normalize_key(key)
        clean_value = value.strip().rstrip(".!?").strip()

        if not clean_key or not clean_value:
            return "Please tell me what you want me to remember."

        memory = self._load_memory()

        memory[clean_key] = clean_value

        self._save_memory(memory)

        return f"I'll remember that your {clean_key} is {clean_value}."

    # ---------------------------------------------------------
    # GET MEMORY
    # ---------------------------------------------------------

    def recall(self, key):

        clean_key = self._normalize_key(key)

        if not clean_key:
            return None

        memory = self._load_memory()

        matched_key = self._find_matching_key(memory, clean_key)

        if matched_key is None:
            return None

        return memory.get(matched_key)

    # ---------------------------------------------------------
    # GET EVERYTHING
    # ---------------------------------------------------------

    def get_all(self):

        return self._load_memory()

    # ---------------------------------------------------------
    # FORGET SOMETHING
    # ---------------------------------------------------------

    def forget(self, key):

        clean_key = self._normalize_key(key)

        if not clean_key:
            return "Please tell me what you want me to forget."

        memory = self._load_memory()

        matched_key = self._find_matching_key(memory, clean_key)

        if matched_key is not None:

            del memory[matched_key]

            self._save_memory(memory)

            return f"I've forgotten your {clean_key}."

        return f"I don't have anything saved for {clean_key}."

    # ---------------------------------------------------------
    # CLEAR ALL MEMORY
    # ---------------------------------------------------------

    def clear(self):

        self._save_memory({})

        return "All saved memory has been cleared."