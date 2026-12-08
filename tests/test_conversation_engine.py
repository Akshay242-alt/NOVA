
from unittest.mock import MagicMock

import pytest

from ai.ai_client import AIClient
from ai.conversation_engine import ConversationEngine


@pytest.fixture
def mock_ai_client():
    client = MagicMock(spec=AIClient)
    client.generate_response.return_value = "Hello from NOVA"

    return client


@pytest.fixture
def conversation_engine(mock_ai_client):
    return ConversationEngine(mock_ai_client)


def test_conversation_engine_initialization(mock_ai_client):
    engine = ConversationEngine(mock_ai_client)

    assert engine.ai_client is mock_ai_client
    assert engine.is_closed is False


def test_conversation_engine_rejects_missing_ai_client():
    with pytest.raises(ValueError, match="AI Client is required"):
        ConversationEngine(None)


def test_conversation_engine_rejects_invalid_ai_client():
    with pytest.raises(TypeError, match="must be an AIClient instance"):
        ConversationEngine("invalid-client")


def test_conversation_engine_processes_user_message(
    conversation_engine,
    mock_ai_client,
):
    response = conversation_engine.process_message(
        "Hello NOVA"
    )

    assert response == "Hello from NOVA"

    mock_ai_client.generate_response.assert_called_once_with(
        [
            {
                "role": "user",
                "content": "Hello NOVA",
            }
        ]
    )


def test_conversation_engine_processes_message_with_system_prompt(
    conversation_engine,
    mock_ai_client,
):
    response = conversation_engine.process_message(
        "Hello NOVA",
        system_prompt="You are a helpful assistant.",
    )

    assert response == "Hello from NOVA"

    mock_ai_client.generate_response.assert_called_once_with(
        [
            {
                "role": "system",
                "content": "You are a helpful assistant.",
            },
            {
                "role": "user",
                "content": "Hello NOVA",
            },
        ]
    )


def test_conversation_engine_strips_user_message(
    conversation_engine,
    mock_ai_client,
):
    conversation_engine.process_message(
        "   Hello NOVA   "
    )

    messages = mock_ai_client.generate_response.call_args.args[0]

    assert messages[0]["content"] == "Hello NOVA"


def test_conversation_engine_strips_system_prompt(
    conversation_engine,
    mock_ai_client,
):
    conversation_engine.process_message(
        "Hello",
        system_prompt="   You are NOVA.   ",
    )

    messages = mock_ai_client.generate_response.call_args.args[0]

    assert messages[0]["content"] == "You are NOVA."


def test_conversation_engine_rejects_non_string_user_message(
    conversation_engine,
):
    with pytest.raises(TypeError, match="must be a string"):
        conversation_engine.process_message(123)


@pytest.mark.parametrize(
    "user_message",
    ["", "   ", "\n\t"],
)
def test_conversation_engine_rejects_empty_user_message(
    conversation_engine,
    user_message,
):
    with pytest.raises(ValueError, match="cannot be empty"):
        conversation_engine.process_message(user_message)


def test_conversation_engine_rejects_non_string_system_prompt(
    conversation_engine,
):
    with pytest.raises(TypeError, match="System prompt must be a string"):
        conversation_engine.process_message(
            "Hello",
            system_prompt=123,
        )


@pytest.mark.parametrize(
    "system_prompt",
    ["", "   ", "\n\t"],
)
def test_conversation_engine_rejects_empty_system_prompt(
    conversation_engine,
    system_prompt,
):
    with pytest.raises(ValueError, match="System prompt cannot be empty"):
        conversation_engine.process_message(
            "Hello",
            system_prompt=system_prompt,
        )


def test_conversation_engine_passes_provider_arguments(
    conversation_engine,
    mock_ai_client,
):
    conversation_engine.process_message(
        "Hello",
        temperature=0.5,
    )

    mock_ai_client.generate_response.assert_called_once_with(
        [
            {
                "role": "user",
                "content": "Hello",
            }
        ],
        temperature=0.5,
    )


def test_conversation_engine_propagates_ai_client_error(
    conversation_engine,
    mock_ai_client,
):
    mock_ai_client.generate_response.side_effect = RuntimeError(
        "AI provider failed"
    )

    with pytest.raises(RuntimeError, match="AI provider failed"):
        conversation_engine.process_message("Hello")


@pytest.mark.parametrize(
    "invalid_response",
    [None, 123, [], {}],
)
def test_conversation_engine_rejects_non_string_response(
    conversation_engine,
    mock_ai_client,
    invalid_response,
):
    mock_ai_client.generate_response.return_value = invalid_response

    with pytest.raises(TypeError, match="AI response must be a string"):
        conversation_engine.process_message("Hello")


@pytest.mark.parametrize(
    "invalid_response",
    ["", "   ", "\n\t"],
)
def test_conversation_engine_rejects_empty_response(
    conversation_engine,
    mock_ai_client,
    invalid_response,
):
    mock_ai_client.generate_response.return_value = invalid_response

    with pytest.raises(ValueError, match="AI returned an empty response"):
        conversation_engine.process_message("Hello")


def test_conversation_engine_closes_successfully(
    conversation_engine,
):
    conversation_engine.close()

    assert conversation_engine.is_closed is True


def test_conversation_engine_close_is_idempotent(
    conversation_engine,
):
    conversation_engine.close()
    conversation_engine.close()

    assert conversation_engine.is_closed is True


def test_conversation_engine_rejects_messages_after_close(
    conversation_engine,
    mock_ai_client,
):
    conversation_engine.close()

    with pytest.raises(RuntimeError, match="Conversation Engine is closed"):
        conversation_engine.process_message("Hello")

    mock_ai_client.generate_response.assert_not_called()


def test_conversation_engine_close_does_not_close_ai_client(
    conversation_engine,
    mock_ai_client,
):
    conversation_engine.close()

    mock_ai_client.close.assert_not_called()
