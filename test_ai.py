import io
import json
from urllib.error import URLError

from services.ai_service import AIService


class DummyResponse:
    def __init__(self, payload):
        self._payload = json.dumps(payload).encode("utf-8")

    def read(self):
        return self._payload

    def __enter__(self):
        return self

    def __exit__(self, exc_type, exc_val, exc_tb):
        return False


def test_ai_service_initialization():
    ai = AIService()

    assert ai.model == "qwen3:8b"
    assert ai.url == "http://localhost:11434/api/chat"
    assert ai.conversation == []
    assert ai.max_history == 10


def test_ai_service_custom_model():
    ai = AIService(model="qwen3:4b")

    assert ai.model == "qwen3:4b"
    assert ai.url == "http://localhost:11434/api/chat"


def test_clear_and_get_memory():
    ai = AIService()
    ai.conversation = [
        {"role": "user", "content": "Hello"},
        {"role": "assistant", "content": "Hi there!"},
    ]

    assert len(ai.get_memory()) == 2

    ai.clear_memory()

    assert ai.get_memory() == []


def test_ask_success_updates_conversation(monkeypatch):
    ai = AIService()
    captured = {}

    def fake_urlopen(request):
        captured["url"] = request.full_url
        captured["body"] = json.loads(request.data.decode("utf-8"))
        return DummyResponse({"message": {"content": "Hello! I am SARA."}})

    monkeypatch.setattr("services.ai_service.urlopen", fake_urlopen)

    reply = ai.ask("Hi SARA")

    assert reply == "Hello! I am SARA."
    assert captured["url"] == "http://localhost:11434/api/chat"
    assert captured["body"]["model"] == "qwen3:8b"
    assert captured["body"]["stream"] is False
    assert captured["body"]["messages"][0]["role"] == "system"
    assert captured["body"]["messages"][1] == {"role": "user", "content": "Hi SARA"}
    assert ai.get_memory() == [
        {"role": "user", "content": "Hi SARA"},
        {"role": "assistant", "content": "Hello! I am SARA."},
    ]


def test_conversation_history_limit(monkeypatch):
    ai = AIService()

    def fake_urlopen(request):
        return DummyResponse({"message": {"content": "Ack"}})

    monkeypatch.setattr("services.ai_service.urlopen", fake_urlopen)

    for i in range(7):
        ai.ask(f"Message {i}")

    history = ai.get_memory()
    assert len(history) == ai.max_history
    assert len(history) == 10
    assert history[0] == {"role": "user", "content": "Message 2"}
    assert history[-1] == {"role": "assistant", "content": "Ack"}


def test_ask_url_error_handled_gracefully(monkeypatch):
    ai = AIService()

    def fake_urlopen(request):
        raise URLError("connection refused")

    monkeypatch.setattr("services.ai_service.urlopen", fake_urlopen)

    reply = ai.ask("Are you there?")

    assert "Unable to connect to SARA's AI system" in reply
    assert ai.get_memory() == []


def test_ask_unexpected_response_handled_gracefully(monkeypatch):
    ai = AIService()

    def fake_urlopen(request):
        return DummyResponse({"unexpected": "format"})

    monkeypatch.setattr("services.ai_service.urlopen", fake_urlopen)

    reply = ai.ask("Hello")

    assert reply.startswith("AI error:")


def test_system_prompt_guides_concise_unknown_memory_responses(monkeypatch):
    ai = AIService()
    captured = {}

    def fake_urlopen(request):
        captured["system"] = json.loads(request.data.decode("utf-8"))["messages"][0]["content"]
        return DummyResponse({"message": {"content": "You haven't told me that yet."}})

    monkeypatch.setattr("services.ai_service.urlopen", fake_urlopen)

    reply = ai.ask("What is my college?")

    assert reply == "You haven't told me that yet."
    assert "one short" in captured["system"].lower()
    assert "never invent personal details" in captured["system"].lower()
    assert "generic ai disclaimers" in captured["system"].lower()


def test_forget_context_removes_deleted_memory_and_keeps_unrelated():
    ai = AIService()
    ai.conversation = [
        {"role": "user", "content": "What is 2 + 2?"},
        {"role": "assistant", "content": "4"},
        {"role": "user", "content": "I love playing Marvel Rivals."},
        {"role": "assistant", "content": "Marvel Rivals is a fun game!"},
        {"role": "user", "content": "Tell me about Python."},
        {"role": "assistant", "content": "Python is a programming language."},
    ]

    ai.forget_context("favorite game", "Marvel Rivals")

    contents = [entry["content"] for entry in ai.get_memory()]
    assert "I love playing Marvel Rivals." not in contents
    assert "Marvel Rivals is a fun game!" not in contents
    assert "What is 2 + 2?" in contents
    assert "Tell me about Python." in contents
