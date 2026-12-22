import builtins
import importlib.util
from pathlib import Path

from services.memory_service import MemoryService


def _load_sara_module():
    # A `sara/` package directory coexists with `sara.py`, so load `sara.py` by path.
    sara_path = Path(__file__).resolve().parent.parent / "sara.py"
    spec = importlib.util.spec_from_file_location("sara_entry", sara_path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


sara = _load_sara_module()


class StubAI:
    def __init__(self, reply="AI reply", should_fail=False):
        self.reply = reply
        self.should_fail = should_fail
        self.calls = []

    def ask(self, message):
        self.calls.append(message)
        if self.should_fail:
            raise RuntimeError("AI offline")
        return self.reply


class StubCommands:
    def __init__(self, responses=None, should_fail=False):
        self.responses = responses or {}
        self.should_fail = should_fail
        self.calls = []

    def execute(self, command):
        self.calls.append(command)
        if self.should_fail:
            raise RuntimeError("command error")
        return self.responses.get(command.lower())


def make_temp_memory(tmp_path):
    memory = MemoryService()
    memory.memory_file = str(tmp_path / "memory.json")
    memory._ensure_memory_file()
    return memory


def test_exit_and_blank_input(tmp_path, capsys):
    ai = StubAI()
    commands = StubCommands()
    memory = make_temp_memory(tmp_path)

    assert sara.handle_user_input("   ", ai, commands, memory) is False
    assert sara.handle_user_input("exit", ai, commands, memory) is True
    assert "SARA: Goodbye." in capsys.readouterr().out


def test_explicit_remember_and_incomplete_remember(tmp_path, capsys):
    ai = StubAI()
    commands = StubCommands()
    memory = make_temp_memory(tmp_path)

    assert sara.handle_user_input(
        "  remember my favorite game is Marvel Rivals",
        ai,
        commands,
        memory,
    ) is False
    assert memory.recall("favorite game") == "Marvel Rivals"

    assert sara.handle_user_input("remember something", ai, commands, memory) is False
    out = capsys.readouterr().out
    assert "Tell me what you want me to remember" in out


def test_automatic_memory_and_recall_with_ai_fallback(tmp_path, capsys):
    ai = StubAI(reply="You mentioned Python earlier.")
    commands = StubCommands()
    memory = make_temp_memory(tmp_path)

    sara.handle_user_input("My name is Sayooj.", ai, commands, memory)
    assert memory.recall("name") == "Sayooj"

    sara.handle_user_input("My favorite game is Marvel Rivals!", ai, commands, memory)
    assert memory.recall("favorite game") == "Marvel Rivals"

    sara.handle_user_input("  what is my name?", ai, commands, memory)
    out = capsys.readouterr().out
    assert "SARA: Your name is Sayooj." in out
    assert ai.calls == []

    # Unknown permanent memory falls back to AI conversation context
    sara.handle_user_input("what's my favorite language?", ai, commands, memory)
    out = capsys.readouterr().out
    assert "SARA: You mentioned Python earlier." in out
    assert ai.calls == ["what's my favorite language?"]


def test_show_forget_and_clear_memory(tmp_path, capsys):
    ai = StubAI()
    commands = StubCommands()
    memory = make_temp_memory(tmp_path)

    sara.handle_user_input("show memory", ai, commands, memory)
    assert "I don't have anything saved yet." in capsys.readouterr().out

    memory.remember("favorite color", "black")
    sara.handle_user_input("what do you remember about me", ai, commands, memory)
    out = capsys.readouterr().out
    assert "favorite color: black" in out

    sara.handle_user_input("  forget my favorite color", ai, commands, memory)
    assert memory.recall("favorite color") is None

    memory.remember("city", "Kochi")
    sara.handle_user_input("forget everything", ai, commands, memory)
    assert memory.get_all() == {}


def test_command_routing_and_error_handling(tmp_path, capsys):
    ai = StubAI(reply="General AI response")
    commands = StubCommands(responses={"time": "The current time is 04:00 PM."})
    memory = make_temp_memory(tmp_path)

    sara.handle_user_input("time", ai, commands, memory)
    assert "The current time is 04:00 PM." in capsys.readouterr().out
    assert ai.calls == []

    sara.handle_user_input("hello there", ai, commands, memory)
    assert "SARA: General AI response" in capsys.readouterr().out
    assert ai.calls == ["hello there"]

    failing_commands = StubCommands(should_fail=True)
    sara.handle_user_input("cpu", ai, failing_commands, memory)
    assert "Sorry, I couldn't complete that command." in capsys.readouterr().out

    failing_ai = StubAI(should_fail=True)
    sara.handle_user_input("explain quantum physics", failing_ai, commands, memory)
    assert "Sorry, I couldn't process that request." in capsys.readouterr().out


def test_main_startup_and_eof_exit(tmp_path, monkeypatch, capsys):
    monkeypatch.setattr(sara.ConfigManager, "load", lambda self: True)
    monkeypatch.setattr(sara, "AIService", lambda: StubAI())
    monkeypatch.setattr(sara, "CommandService", lambda: StubCommands())
    monkeypatch.setattr(sara, "MemoryService", lambda: make_temp_memory(tmp_path))

    inputs = iter(["hello", "exit"])
    monkeypatch.setattr(builtins, "input", lambda prompt="": next(inputs))

    sara.main()
    out = capsys.readouterr().out
    assert "SARA v0.2.0" in out
    assert "SARA is ready." in out
    assert "SARA: AI reply" in out
    assert "SARA: Goodbye." in out

    # Also verify EOFError exits gracefully
    def raise_eof(prompt=""):
        raise EOFError()

    monkeypatch.setattr(builtins, "input", raise_eof)
    sara.main()
    assert "SARA: Goodbye." in capsys.readouterr().out
