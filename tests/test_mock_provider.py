
import pytest

from ai.mock_provider import MockAIProvider


def test_mock_provider_generates_response():
    provider = MockAIProvider()

    messages = [
        {"role": "user", "content": "Hello NOVA"}
    ]

    response = provider.generate_response(messages)

    assert response == (
        "[NOVA Mock AI] I received your message: Hello NOVA"
    )


def test_mock_provider_rejects_empty_messages():
    provider = MockAIProvider()

    with pytest.raises(ValueError, match="cannot be empty"):
        provider.generate_response([])


def test_mock_provider_rejects_invalid_message_structure():
    provider = MockAIProvider()

    messages = ["Invalid message"]

    with pytest.raises(TypeError, match="must be a dictionary"):
        provider.generate_response(messages)


def test_mock_provider_rejects_missing_message_fields():
    provider = MockAIProvider()

    messages = [{"role": "user"}]

    with pytest.raises(ValueError, match="must contain role and content"):
        provider.generate_response(messages)


def test_mock_provider_rejects_non_string_content():
    provider = MockAIProvider()

    messages = [
        {"role": "user", "content": 123}
    ]

    with pytest.raises(TypeError, match="must be a string"):
        provider.generate_response(messages)


def test_mock_provider_rejects_empty_content():
    provider = MockAIProvider()

    messages = [
        {"role": "user", "content": "   "}
    ]

    with pytest.raises(ValueError, match="cannot be empty"):
        provider.generate_response(messages)


def test_mock_provider_close():
    provider = MockAIProvider()

    provider.close()

    assert provider.is_closed is True


def test_mock_provider_rejects_requests_after_close():
    provider = MockAIProvider()

    provider.close()

    messages = [
        {"role": "user", "content": "Hello"}
    ]

    with pytest.raises(RuntimeError, match="provider is closed"):
        provider.generate_response(messages)
