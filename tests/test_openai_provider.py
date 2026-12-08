
from unittest.mock import MagicMock, patch

import pytest
from openai import APIConnectionError, AuthenticationError

from ai.exceptions import (
    AIProviderConfigurationError,
    AIProviderRequestError,
)
from ai.openai_provider import OpenAIProvider


@pytest.fixture
def mock_openai_client():
    with patch("ai.openai_provider.OpenAI") as mock_client_class:
        mock_client = MagicMock()
        mock_client_class.return_value = mock_client

        provider = OpenAIProvider(
            api_key="test_api_key",
            model="test-model",
        )

        yield provider, mock_client, mock_client_class


def test_openai_provider_initialization(mock_openai_client):
    provider, mock_client, mock_client_class = mock_openai_client

    assert provider.model == "test-model"
    assert provider.is_closed is False

    mock_client_class.assert_called_once_with(
        api_key="test_api_key",
        timeout=30.0,
        max_retries=2,
    )


def test_openai_provider_rejects_missing_api_key():
    with pytest.raises(AIProviderConfigurationError):
        OpenAIProvider(api_key="", model="test-model")


def test_openai_provider_rejects_missing_model():
    with pytest.raises(AIProviderConfigurationError):
        OpenAIProvider(api_key="test-key", model="")


@pytest.mark.parametrize(
    "timeout",
    [0, -1, True, False, "30", None],
)
def test_openai_provider_rejects_invalid_timeout(timeout):
    with pytest.raises(AIProviderConfigurationError):
        OpenAIProvider(
            api_key="test-key",
            model="test-model",
            timeout=timeout,
        )


@pytest.mark.parametrize("timeout", [1, 30, 0.5])
def test_openai_provider_accepts_valid_timeout(timeout):
    with patch("ai.openai_provider.OpenAI") as mock_client_class:
        OpenAIProvider(
            api_key="test-key",
            model="test-model",
            timeout=timeout,
        )

        mock_client_class.assert_called_once_with(
            api_key="test-key",
            timeout=float(timeout),
            max_retries=2,
        )


def test_openai_provider_rejects_negative_retries():
    with pytest.raises(AIProviderConfigurationError):
        OpenAIProvider(
            api_key="test-key",
            model="test-model",
            max_retries=-1,
        )


@pytest.mark.parametrize(
    "max_retries",
    [True, False, 1.5, "2", None],
)
def test_openai_provider_rejects_invalid_retry_types(max_retries):
    with pytest.raises(AIProviderConfigurationError):
        OpenAIProvider(
            api_key="test-key",
            model="test-model",
            max_retries=max_retries,
        )


def test_openai_provider_accepts_zero_retries():
    with patch("ai.openai_provider.OpenAI") as mock_client_class:
        OpenAIProvider(
            api_key="test-key",
            model="test-model",
            max_retries=0,
        )

        mock_client_class.assert_called_once_with(
            api_key="test-key",
            timeout=30.0,
            max_retries=0,
        )


def test_openai_provider_generates_response(mock_openai_client):
    provider, mock_client, _ = mock_openai_client

    mock_response = MagicMock()
    mock_response.output_text = "Hello from OpenAI"

    mock_client.responses.create.return_value = mock_response

    messages = [
        {"role": "user", "content": "Hello NOVA"}
    ]

    response = provider.generate_response(messages)

    assert response == "Hello from OpenAI"

    mock_client.responses.create.assert_called_once_with(
        model="test-model",
        input=messages,
    )


def test_openai_provider_rejects_empty_messages(mock_openai_client):
    provider, _, _ = mock_openai_client

    with pytest.raises(ValueError, match="non-empty list"):
        provider.generate_response([])


def test_openai_provider_rejects_invalid_message(mock_openai_client):
    provider, _, _ = mock_openai_client

    with pytest.raises(TypeError, match="must be a dictionary"):
        provider.generate_response(["invalid"])


def test_openai_provider_rejects_missing_message_fields(mock_openai_client):
    provider, _, _ = mock_openai_client

    with pytest.raises(ValueError, match="must contain role and content"):
        provider.generate_response([{"role": "user"}])


def test_openai_provider_rejects_invalid_role(mock_openai_client):
    provider, _, _ = mock_openai_client

    with pytest.raises(ValueError, match="Unsupported conversation role"):
        provider.generate_response([
            {"role": "invalid", "content": "Hello"}
        ])


def test_openai_provider_rejects_non_string_content(mock_openai_client):
    provider, _, _ = mock_openai_client

    with pytest.raises(TypeError, match="must be a string"):
        provider.generate_response([
            {"role": "user", "content": 123}
        ])


def test_openai_provider_rejects_empty_content(mock_openai_client):
    provider, _, _ = mock_openai_client

    with pytest.raises(ValueError, match="cannot be empty"):
        provider.generate_response([
            {"role": "user", "content": "   "}
        ])


def test_openai_provider_handles_api_connection_error(mock_openai_client):
    provider, mock_client, _ = mock_openai_client

    mock_client.responses.create.side_effect = APIConnectionError(
        request=MagicMock()
    )

    messages = [
        {"role": "user", "content": "Hello"}
    ]

    with pytest.raises(AIProviderRequestError, match="OpenAI request failed"):
        provider.generate_response(messages)


def test_openai_provider_handles_authentication_error(mock_openai_client):
    provider, mock_client, _ = mock_openai_client

    mock_client.responses.create.side_effect = AuthenticationError(
        message="Authentication failed",
        response=MagicMock(),
        body=None,
    )

    messages = [
        {"role": "user", "content": "Hello"}
    ]

    with pytest.raises(AIProviderRequestError, match="OpenAI request failed"):
        provider.generate_response(messages)


def test_openai_provider_rejects_empty_response(mock_openai_client):
    provider, mock_client, _ = mock_openai_client

    mock_response = MagicMock()
    mock_response.output_text = "   "

    mock_client.responses.create.return_value = mock_response

    messages = [
        {"role": "user", "content": "Hello"}
    ]

    with pytest.raises(AIProviderRequestError, match="empty text response"):
        provider.generate_response(messages)


def test_openai_provider_closes_client(mock_openai_client):
    provider, mock_client, _ = mock_openai_client

    provider.close()

    assert provider.is_closed is True
    mock_client.close.assert_called_once()


def test_openai_provider_rejects_requests_after_close(mock_openai_client):
    provider, _, _ = mock_openai_client

    provider.close()

    with pytest.raises(RuntimeError, match="provider is closed"):
        provider.generate_response([
            {"role": "user", "content": "Hello"}
        ])
