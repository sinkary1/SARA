import json
from pathlib import Path


class ConfigManager:
    def __init__(self):
        self.config = {}

    def load(self):
        config_path = Path("config") / "assistant.json"

        if not config_path.exists():
            print("❌ Error: assistant.json not found.")
            return False

        try:
            with open(config_path, "r", encoding="utf-8") as file:
                self.config = json.load(file)
        except (json.JSONDecodeError, OSError) as error:
            print(f"❌ Error loading assistant.json: {error}")
            return False

        return True

    def get(self, key):
        return self.config.get(key)