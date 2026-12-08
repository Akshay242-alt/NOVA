
import logging
from typing import Any

from ai.ai_client import AIClient


logger = logging.getLogger(__name__)


class ConversationEngine:
    """Process user messages and generate AI responses."""

    def __init__(self, ai_client: AIClient):
        """Initialize the Conversation Engine."""

        if ai_client is None:
            raise ValueError(
                "An AI Client is required."
            )

        if not isinstance(ai_client, AIClient):
            raise TypeError(
                "ai_client must be an AIClient instance."
            )

        self.ai_client = ai_client
        self.is_closed = False

    def process_message(
        self,
        user_message: str,
        system_prompt: str | None = None,
        **kwargs: Any
    ) -> str:
        """
        Process a user message and return the AI response.

        Args:
            user_message: Message submitted by the user.
            system_prompt: Optional system-level instructions.
            **kwargs: Additional AI provider parameters.

        Returns:
            Generated AI response.
        """

        if self.is_closed:
            raise RuntimeError(
                "Conversation Engine is closed."
            )

        if not isinstance(user_message, str):
            raise TypeError(
                "User message must be a string."
            )

        user_message = user_message.strip()

        if not user_message:
            raise ValueError(
                "User message cannot be empty."
            )

        messages = []

        if system_prompt is not None:

            if not isinstance(system_prompt, str):
                raise TypeError(
                    "System prompt must be a string."
                )

            system_prompt = system_prompt.strip()

            if not system_prompt:
                raise ValueError(
                    "System prompt cannot be empty."
                )

            messages.append({
                "role": "system",
                "content": system_prompt,
            })

        messages.append({
            "role": "user",
            "content": user_message,
        })

        logger.info(
            "Processing user message through Conversation Engine."
        )

        try:
            response = self.ai_client.generate_response(
                messages,
                **kwargs
            )

        except Exception:
            logger.exception(
                "Conversation Engine failed to generate a response."
            )
            raise

        if not isinstance(response, str):
            raise TypeError(
                "AI response must be a string."
            )

        response = response.strip()

        if not response:
            raise ValueError(
                "AI returned an empty response."
            )

        logger.info(
            "Conversation response generated successfully."
        )

        return response

    def close(self) -> None:
        """Close the Conversation Engine."""

        if self.is_closed:
            return

        self.is_closed = True

        logger.info(
            "Conversation Engine closed."
        )
