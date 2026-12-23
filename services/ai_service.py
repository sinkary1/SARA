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
                    "You are SARA, a friendly, concise personal desktop AI assistant. "
                    "Be helpful, clear, and natural. "
                    "You can help the user with questions, applications, "
                    "games, files, and general computer tasks. "
                    "When the user asks about personal information or preferences "
                    "that you do not know from this conversation, reply with strictly "
                    "one short declarative sentence ending in a period (for example: "
                    "\"I don't know your favorite game yet.\" or \"You haven't told me that yet.\"). "
                    "Never invent personal details, never give generic AI disclaimers "
                    "about lacking access to personal history, never use emojis, "
                    "and never ask a follow-up question when you don't know something."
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

    def forget_context(self, key, value=None):
        """Remove conversation turns referencing a deleted personal memory."""
        if not self.conversation:
            return

        terms = []

        clean_key = (key or "").strip().lower()
        if clean_key:
            if len(clean_key) >= 5:
                terms.append(clean_key)
            terms.append(f"my {clean_key}")
            terms.append(f"your {clean_key}")

        clean_value = (value or "").strip().lower()
        if clean_value:
            terms.append(clean_value)

        if not terms:
            return

        def mentions_deleted(text):
            lowered = text.lower()
            return any(term in lowered for term in terms)

        indices_to_remove = set()
        for idx, entry in enumerate(self.conversation):
            if mentions_deleted(entry.get("content", "")):
                indices_to_remove.add(idx)
                if entry.get("role") == "user" and idx + 1 < len(self.conversation):
                    if self.conversation[idx + 1].get("role") == "assistant":
                        indices_to_remove.add(idx + 1)
                elif entry.get("role") == "assistant" and idx - 1 >= 0:
                    if self.conversation[idx - 1].get("role") == "user":
                        indices_to_remove.add(idx - 1)

        if indices_to_remove:
            self.conversation = [
                entry
                for idx, entry in enumerate(self.conversation)
                if idx not in indices_to_remove
            ]

    def get_memory(self):
        """Return the current conversation memory."""
        return self.conversation