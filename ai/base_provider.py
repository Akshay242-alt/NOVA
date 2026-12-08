
from abc import ABC, abstractmethod
from typing import Any


class BaseAIProvider(ABC):
    """Abstract contract for all NOVA AI providers."""

    @abstractmethod
    def generate_response(
        self,
        messages: list[dict[str, str]],
        **kwargs: Any
    ) -> str:
        """
        Generate an AI response from conversation messages.

        Args:
            messages: Conversation history containing role and content.
            **kwargs: Provider-specific generation parameters.

        Returns:
            Generated response as a string.
        """
        raise NotImplementedError

    @abstractmethod
    def close(self) -> None:
        """Release provider resources."""
        raise NotImplementedError
