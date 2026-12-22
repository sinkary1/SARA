import json

from services.memory_service import MemoryService


def test_remember_and_recall(tmp_path):

    memory = MemoryService()

    # Use a temporary memory file for testing
    memory.memory_file = str(tmp_path / "memory.json")
    memory._ensure_memory_file()

    memory.remember(
        "favorite game",
        "Marvel Rivals"
    )

    result = memory.recall("favorite game")

    assert result == "Marvel Rivals"


def test_forget(tmp_path):

    memory = MemoryService()

    memory.memory_file = str(tmp_path / "memory.json")
    memory._ensure_memory_file()

    memory.remember(
        "favorite game",
        "Marvel Rivals"
    )

    memory.forget("favorite game")

    assert memory.recall("favorite game") is None


def test_get_all(tmp_path):

    memory = MemoryService()

    memory.memory_file = str(tmp_path / "memory.json")
    memory._ensure_memory_file()

    memory.remember(
        "favorite game",
        "Marvel Rivals"
    )

    memory.remember(
        "favorite color",
        "black"
    )

    saved = memory.get_all()

    assert saved["favorite game"] == "Marvel Rivals"
    assert saved["favorite color"] == "black"


def test_clear(tmp_path):

    memory = MemoryService()

    memory.memory_file = str(tmp_path / "memory.json")
    memory._ensure_memory_file()

    memory.remember(
        "favorite game",
        "Marvel Rivals"
    )

    memory.clear()

    assert memory.get_all() == {}


def test_memory_file_contains_valid_json(tmp_path):

    memory = MemoryService()

    memory.memory_file = str(tmp_path / "memory.json")
    memory._ensure_memory_file()

    memory.remember(
        "name",
        "Sayooj"
    )

    with open(
        memory.memory_file,
        "r",
        encoding="utf-8"
    ) as file:

        data = json.load(file)

    assert data["name"] == "Sayooj"


def test_recall_and_forget_missing_and_corrupted_json(tmp_path):

    memory = MemoryService()
    memory.memory_file = str(tmp_path / "memory.json")
    memory._ensure_memory_file()

    assert memory.recall("unknown") is None
    assert memory.forget("unknown") == "I don't have anything saved for unknown."

    with open(memory.memory_file, "w", encoding="utf-8") as file:
        file.write("{not valid json")

    assert memory.get_all() == {}
    memory.remember("Language", "Python")
    assert memory.recall("language") == "Python"