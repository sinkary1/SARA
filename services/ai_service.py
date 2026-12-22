import json
from urllib.request import Request, urlopen
from urllib.error import URLError


class AIService:

    def __init__(self, model="qwen3:8b"):
        self.model = model
        self.url = "http://localhost:11434/api/chat"

        # Short-term conversation memory
        self.conversation = []

        # Maximum number of previous messages to remember
        self.max_history = 10

    def ask(self, message):

        # Add the user's message to conversation history
        self.conversation.append({
            "role": "user",
            "content": message
        })

        # Keep only the latest messages
        if len(self.conversation) > self.max_history:
            self.conversation = self.conversation[-self.max_history:]

        messages = [
            {
                "role": "system",
                "content": (
                    "You are SARA, a friendly desktop AI assistant. "
                    "Be helpful, clear, concise, and natural. "
                    "You can help the user with questions, applications, "
                    "games, files, and general computer tasks."
                )
            }
        ]

        # Add conversation history
        messages.extend(self.conversation)

        data = {
            "model": self.model,
            "messages": messages,
            "stream": False
        }

        request = Request(
            self.url,
            data=json.dumps(data).encode("utf-8"),
            headers={
                "Content-Type": "application/json"
            },
            method="POST"
        )

        try:
            with urlopen(request) as response:

                result = json.loads(
                    response.read().decode("utf-8")
                )

                reply = result["message"]["content"]

                # Add SARA's response to memory
                self.conversation.append({
                    "role": "assistant",
                    "content": reply
                })

                # Keep memory limited
                if len(self.conversation) > self.max_history:
                    self.conversation = self.conversation[-self.max_history:]

                return reply

        except URLError as error:
            if self.conversation and self.conversation[-1]["role"] == "user":
                self.conversation.pop()
            return f"Unable to connect to SARA's AI system: {error}"

        except Exception as error:
            if self.conversation and self.conversation[-1]["role"] == "user":
                self.conversation.pop()
            return f"AI error: {error}"

    def clear_memory(self):
        """Clear the current conversation memory."""
        self.conversation = []

    def get_memory(self):
        """Return the current conversation memory."""
        return self.conversation