
from unittest.mock import MagicMock, patch

import pytest

from ai.ai_client import AIClient
from ai.exceptions import (
    AIProviderConfigurationError,
    AIProviderError,
)


@pytest.fixture
def valid_settings():
    return {
        "ai_provider": "mock",
        "ai_model": "gpt-4.1-mini",
    }


@pytest.fixture
def initialized_client(valid_settings):
    client = AIClient(valid_settings)
    client.initialize()

    yield client

    if not client.is_closed:
        client.close()


def test_ai_client_initialization(valid_settings):

    client = AIClient(valid_settings)

    assert client.default_provider == "mock"
    assert client.model == "gpt-4.1-mini"
    assert client.is_initialized is False

    client.initialize()

    assert client.is_initialized is True
    assert client.active_provider_name == "mock"

    client.close()


def test_ai_client_rejects_invalid_settings():

    with pytest.raises(AIProviderConfigurationError):
        AIClient(None)


def test_ai_client_rejects_missing_provider():

    with pytest.raises(AIProviderConfigurationError):
        AIClient({
            "ai_model": "gpt-4.1-mini"
        })


def test_ai_client_rejects_missing_model():

    with pytest.raises(AIProviderConfigurationError):
        AIClient({
            "ai_provider": "mock"
        })


def test_ai_client_rejects_unsupported_provider():

    with pytest.raises(AIProviderConfigurationError):
        AIClient({
            "ai_provider": "ollama",
            "ai_model": "test-model",
        })


def test_ai_client_initializes_mock_provider(valid_settings):

    client = AIClient(valid_settings)

    client.initialize()

    assert client.active_provider_name == "mock"
    assert client.provider is not None

    client.close()


def test_ai_client_generates_response(initialized_client):

    messages = [
        {"role": "user", "content": "Hello NOVA"}
    ]

    response = initialized_client.generate_response(messages)

    assert "Hello NOVA" in response
    assert initialized_client.active_provider_name == "mock"


def test_ai_client_rejects_response_before_initialization(valid_settings):

    client = AIClient(valid_settings)

    with pytest.raises(RuntimeError, match="not been initialized"):
        client.generate_response([
            {"role": "user", "content": "Hello"}
        ])


def test_ai_client_switches_provider(initialized_client):

    old_provider = initialized_client.provider

    with patch.object(
        initialized_client,
        "_create_provider",
        return_value=MagicMock()
    ) as mock_create:

        assert initialized_client.switch_provider("openai") is True

        mock_create.assert_called_once_with("openai")

    assert initialized_client.active_provider_name == "openai"
    assert initialized_client.provider is not old_provider
    old_provider.close()


def test_ai_client_does_not_recreate_same_provider(initialized_client):

    current_provider = initialized_client.provider

    with patch.object(
        initialized_client,
        "_create_provider"
    ) as mock_create:

        assert initialized_client.switch_provider("mock") is True

        mock_create.assert_not_called()

    assert initialized_client.provider is current_provider


def test_ai_client_preserves_provider_when_switch_fails(initialized_client):

    old_provider = initialized_client.provider

    with patch.object(
        initialized_client,
        "_create_provider",
        side_effect=AIProviderConfigurationError(
            "Provider initialization failed."
        )
    ):

        with pytest.raises(AIProviderConfigurationError):
            initialized_client.switch_provider("openai")

    assert initialized_client.provider is old_provider
    assert initialized_client.active_provider_name == "mock"
    assert initialized_client.is_initialized is True


def test_ai_client_rejects_unsupported_runtime_provider(initialized_client):

    with pytest.raises(AIProviderConfigurationError):
        initialized_client.switch_provider("unsupported")

    assert initialized_client.active_provider_name == "mock"


def test_ai_client_rejects_switch_before_initialization(valid_settings):

    client = AIClient(valid_settings)

    with pytest.raises(RuntimeError, match="must be initialized"):
        client.switch_provider("openai")


def test_ai_client_closes_provider(initialized_client):

    provider = initialized_client.provider

    initialized_client.close()

    assert provider.is_closed is True
    assert initialized_client.is_closed is True
    assert initialized_client.is_initialized is False
    assert initialized_client.provider is None


def test_ai_client_close_is_idempotent(initialized_client):

    initialized_client.close()

    # A second close should not raise an exception.
    initialized_client.close()

    assert initialized_client.is_closed is True


def test_ai_client_rejects_operations_after_close(initialized_client):

    initialized_client.close()

    with pytest.raises(RuntimeError, match="closed"):
        initialized_client.generate_response([
            {"role": "user", "content": "Hello"}
        ])

    with pytest.raises(RuntimeError, match="closed"):
        initialized_client.switch_provider("openai")


def test_ai_client_rejects_initialization_after_close(valid_settings):

    client = AIClient(valid_settings)

    client.close()

    with pytest.raises(RuntimeError, match="closed"):
        client.initialize()
