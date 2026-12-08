
from typing import Any

from ai.base_provider import BaseAIProvider


class MockAIProvider(BaseAIProvider):
    """Simulated AI provider for development and testing."""

    VALID_ROLES = {
        "system",
        "developer",
        "user",
        "assistant",
    }

    def __init__(self):
        self.is_closed = False

    def generate_response(
        self,
        messages: list[dict[str, str]],
        **kwargs: Any
    ) -> str:
        """Generate a simulated response without an API request."""

        if self.is_closed:
            raise RuntimeError(
                "Mock AI provider is closed."
            )

        if not isinstance(messages, list):
            raise TypeError(
                "Conversation messages must be a list."
            )

        if not messages:
            raise ValueError(
                "Conversation messages cannot be empty."
            )

        for message in messages:

            if not isinstance(message, dict):
                raise TypeError(
                    "Each conversation message must be a dictionary."
                )

            if "role" not in message or "content" not in message:
                raise ValueError(
                    "Each message must contain role and content."
                )

            if message["role"] not in self.VALID_ROLES:
                raise ValueError(
                    f"Unsupported conversation role: {message['role']}"
                )

            if not isinstance(message["content"], str):
                raise TypeError(
                    "Message content must be a string."
                )

            if not message["content"].strip():
                raise ValueError(
                    "Message content cannot be empty."
                )

        user_message = messages[-1]["content"]

        return (
            "[NOVA Mock AI] I received your message: "
            f"{user_message}"
        )

    def close(self) -> None:
        """Mark the mock provider as closed."""

        self.is_closed = True
