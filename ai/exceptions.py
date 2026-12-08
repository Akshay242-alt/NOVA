
class AIProviderError(Exception):
    """Base exception for NOVA AI provider errors."""


class AIProviderConfigurationError(AIProviderError):
    """Raised when an AI provider is incorrectly configured."""


class AIProviderRequestError(AIProviderError):
    """Raised when an AI provider request fails."""
