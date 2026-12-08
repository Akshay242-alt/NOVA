
from typing import Any

from openai import OpenAI, OpenAIError

from ai.base_provider import BaseAIProvider
from ai.exceptions import (
    AIProviderConfigurationError,
    AIProviderRequestError,
)


class OpenAIProvider(BaseAIProvider):
    """OpenAI implementation of NOVA's AI provider interface."""

    def __init__(
        self,
        api_key: str,
        model: str,
        timeout: float = 30.0,
        max_retries: int = 2,
    ):
        if not isinstance(api_key, str) or not api_key.strip():
            raise AIProviderConfigurationError(
                "A valid OpenAI API key is required."
            )

        if not isinstance(model, str) or not model.strip():
            raise AIProviderConfigurationError(
                "An OpenAI model name is required."
            )

        if (
            isinstance(timeout, bool)
            or not isinstance(timeout, (int, float))
            or timeout <= 0
        ):
            raise AIProviderConfigurationError(
                "Timeout must be a positive number."
            )

        if (
            isinstance(max_retries, bool)
            or not isinstance(max_retries, int)
            or max_retries < 0
        ):
            raise AIProviderConfigurationError(
                "Maximum retries must be a non-negative integer."
            )

        self.model = model.strip()
        self.is_closed = False

        try:
            self.client = OpenAI(
                api_key=api_key.strip(),
                timeout=float(timeout),
                max_retries=max_retries,
            )

        except OpenAIError:
            raise AIProviderConfigurationError(
                "Could not initialize the OpenAI client."
            ) from None

    def generate_response(
        self,
        messages: list[dict[str, str]],
        **kwargs: Any
    ) -> str:
        """Generate a response using the OpenAI Responses API."""

        if self.is_closed:
            raise RuntimeError(
                "OpenAI provider is closed."
            )

        if not isinstance(messages, list):
            raise TypeError(
                "Conversation messages must be a list."
            )

        if not messages:
            raise ValueError(
                "Conversation messages must be a non-empty list."
            )

        valid_roles = {
            "system",
            "developer",
            "user",
            "assistant",
        }

        for message in messages:

            if not isinstance(message, dict):
                raise TypeError(
                    "Each conversation message must be a dictionary."
                )

            if "role" not in message or "content" not in message:
                raise ValueError(
                    "Each message must contain role and content."
                )

            if message["role"] not in valid_roles:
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

        try:
            response = self.client.responses.create(
                model=self.model,
                input=messages,
                **kwargs,
            )

            response_text = response.output_text

            if not isinstance(response_text, str) or not response_text.strip():
                raise AIProviderRequestError(
                    "OpenAI returned an empty text response."
                )

            return response_text

        except OpenAIError:
            raise AIProviderRequestError(
                "OpenAI request failed. Check API access, "
                "billing, network connectivity, and model availability."
            ) from None

    def close(self) -> None:
        """Close the OpenAI client and release resources."""

        if not self.is_closed:
            self.client.close()
            self.is_closed = True
