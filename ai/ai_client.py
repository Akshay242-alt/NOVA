
import logging
from typing import Any

from ai.mock_provider import MockAIProvider
from ai.openai_provider import OpenAIProvider
from ai.exceptions import (
    AIProviderConfigurationError,
    AIProviderError,
)
from config.env_loader import (
    load_environment,
    get_openai_api_key,
)


logger = logging.getLogger(__name__)


class AIClient:
    """Central controller for NOVA's AI providers."""

    SUPPORTED_PROVIDERS = {
        "mock",
        "openai",
    }

    def __init__(self, settings: dict):
        """Initialize the AI Client using application settings."""

        if not isinstance(settings, dict):
            raise AIProviderConfigurationError(
                "AI Client settings must be a dictionary."
            )

        provider_name = settings.get("ai_provider")
        model_name = settings.get("ai_model")

        if not isinstance(provider_name, str) or not provider_name.strip():
            raise AIProviderConfigurationError(
                "A valid AI provider must be configured."
            )

        if not isinstance(model_name, str) or not model_name.strip():
            raise AIProviderConfigurationError(
                "A valid AI model must be configured."
            )

        self.default_provider = provider_name.strip().lower()
        self.model = model_name.strip()

        self.provider = None
        self.active_provider_name = None

        self.is_initialized = False
        self.is_closed = False

        self._validate_provider_name(self.default_provider)

    @classmethod
    def _validate_provider_name(cls, provider_name: str) -> str:
        """Validate and normalize a provider name."""

        if not isinstance(provider_name, str):
            raise AIProviderConfigurationError(
                "Provider name must be a string."
            )

        provider_name = provider_name.strip().lower()

        if provider_name not in cls.SUPPORTED_PROVIDERS:
            raise AIProviderConfigurationError(
                f"Unsupported AI provider: {provider_name}. "
                f"Supported providers: "
                f"{', '.join(sorted(cls.SUPPORTED_PROVIDERS))}."
            )

        return provider_name

    def _create_provider(self, provider_name: str):
        """Create a provider without changing the active provider."""

        provider_name = self._validate_provider_name(provider_name)

        if provider_name == "mock":
            return MockAIProvider()

        if provider_name == "openai":

            load_environment()

            api_key = get_openai_api_key()

            return OpenAIProvider(
                api_key=api_key,
                model=self.model,
            )

        raise AIProviderConfigurationError(
            f"Provider is not implemented: {provider_name}"
        )

    def initialize(self) -> bool:
        """Initialize the configured default provider."""

        if self.is_closed:
            raise RuntimeError(
                "Cannot initialize a closed AI Client."
            )

        if self.is_initialized:
            raise RuntimeError(
                "AI Client is already initialized."
            )

        provider = self._create_provider(
            self.default_provider
        )

        self.provider = provider
        self.active_provider_name = self.default_provider
        self.is_initialized = True

        logger.info(
            "AI Client initialized with provider: %s",
            self.active_provider_name,
        )

        return True

    def generate_response(
        self,
        messages: list[dict[str, str]],
        **kwargs: Any
    ) -> str:
        """Generate a response using the active provider."""

        if self.is_closed:
            raise RuntimeError(
                "Cannot generate responses using a closed AI Client."
            )

        if not self.is_initialized or self.provider is None:
            raise RuntimeError(
                "AI Client has not been initialized."
            )

        return self.provider.generate_response(
            messages,
            **kwargs
        )

    def switch_provider(self, provider_name: str) -> bool:
        """Switch providers without losing the current provider on failure."""

        if self.is_closed:
            raise RuntimeError(
                "Cannot switch providers using a closed AI Client."
            )

        if not self.is_initialized or self.provider is None:
            raise RuntimeError(
                "AI Client must be initialized before switching providers."
            )

        provider_name = self._validate_provider_name(
            provider_name
        )

        if provider_name == self.active_provider_name:
            return True

        # Create the replacement before touching the current provider.
        new_provider = self._create_provider(
            provider_name
        )

        old_provider = self.provider
        old_provider_name = self.active_provider_name

        # Activate the replacement only after successful creation.
        self.provider = new_provider
        self.active_provider_name = provider_name

        # Release the previous provider.
        try:
            old_provider.close()

        except Exception:
            logger.exception(
                "Provider %s switched successfully, "
                "but the previous provider could not be closed.",
                old_provider_name,
            )

        logger.info(
            "AI provider switched from %s to %s.",
            old_provider_name,
            provider_name,
        )

        return True

    def close(self) -> None:
        """Close the active provider and release resources."""

        if self.is_closed:
            return

        provider = self.provider

        # Mark the client as closed before releasing resources.
        self.provider = None
        self.active_provider_name = None
        self.is_initialized = False
        self.is_closed = True

        if provider is not None:
            try:
                provider.close()

            except Exception as error:
                logger.exception(
                    "Failed to close the active AI provider."
                )

                raise AIProviderError(
                    "AI Client closed, but provider cleanup failed."
                ) from error

        logger.info("AI Client closed successfully.")
