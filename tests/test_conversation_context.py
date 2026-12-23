
from unittest.mock import MagicMock

import pytest

from ai.ai_client import AIClient
from ai.conversation_engine import ConversationEngine


@pytest.fixture
def mock_ai_client():
    client = MagicMock(spec=AIClient)
    client.generate_response.return_value = "NOVA response"
    return client


@pytest.fixture
def engine(mock_ai_client):
    return ConversationEngine(mock_ai_client)


def test_session_message_requires_active_session(engine):
    with pytest.raises(
        RuntimeError,
        match="No active conversation session"
    ):
        engine.process_session_message("Hello")


def test_session_message_uses_active_session(
    engine,
    mock_ai_client
):
    session = engine.create_session()

    response = engine.process_session_message("Hello")

    assert response == "NOVA response"

    mock_ai_client.generate_response.assert_called_once_with(
        [{"role": "user", "content": "Hello"}]
    )

    assert len(session.messages) == 2
    assert session.messages[0].role == "user"
    assert session.messages[0].content == "Hello"
    assert session.messages[1].role == "assistant"
    assert session.messages[1].content == "NOVA response"


def test_session_message_includes_system_prompt(
    engine,
    mock_ai_client
):
    session = engine.create_session(
        system_prompt="You are NOVA."
    )

    engine.process_session_message("Hello")

    messages = mock_ai_client.generate_response.call_args.args[0]

    assert messages == [
        {"role": "system", "content": "You are NOVA."},
        {"role": "user", "content": "Hello"},
    ]


def test_session_message_includes_previous_context(
    engine,
    mock_ai_client
):
    engine.create_session()

    engine.process_session_message("My name is Alex")

    mock_ai_client.generate_response.reset_mock()
    mock_ai_client.generate_response.return_value = "Hello Alex"

    engine.process_session_message("What is my name?")

    messages = mock_ai_client.generate_response.call_args.args[0]

    assert messages == [
        {"role": "user", "content": "My name is Alex"},
        {"role": "assistant", "content": "NOVA response"},
        {"role": "user", "content": "What is my name?"},
    ]


def test_session_message_uses_explicit_session_id(
    engine,
    mock_ai_client
):
    first = engine.create_session(title="First")
    second = engine.create_session(title="Second")

    engine.switch_session(first.session_id)

    engine.process_session_message(
        "Hello second",
        session_id=second.session_id
    )

    assert len(first.messages) == 0
    assert len(second.messages) == 2
    assert engine.get_active_session() is first


def test_sessions_do_not_share_context(
    engine,
    mock_ai_client
):
    first = engine.create_session(title="First")
    engine.process_session_message("Secret first message")

    second = engine.create_session(title="Second")
    mock_ai_client.generate_response.reset_mock()

    engine.process_session_message("Hello")

    messages = mock_ai_client.generate_response.call_args.args[0]

    assert messages == [
        {"role": "user", "content": "Hello"}
    ]

    assert len(first.messages) == 2
    assert len(second.messages) == 2


def test_failed_request_does_not_modify_history(
    engine,
    mock_ai_client
):
    session = engine.create_session()

    mock_ai_client.generate_response.side_effect = RuntimeError(
        "Provider failed"
    )

    with pytest.raises(RuntimeError, match="Provider failed"):
        engine.process_session_message("Hello")

    assert session.messages == []


@pytest.mark.parametrize(
    "invalid_response",
    [None, 123, "", "   ", [], {}],
)
def test_invalid_response_does_not_modify_history(
    engine,
    mock_ai_client,
    invalid_response
):
    session = engine.create_session()

    mock_ai_client.generate_response.return_value = invalid_response

    with pytest.raises((TypeError, ValueError)):
        engine.process_session_message("Hello")

    assert session.messages == []


def test_session_message_rejects_invalid_user_message(engine):
    engine.create_session()

    with pytest.raises(TypeError):
        engine.process_session_message(123)


@pytest.mark.parametrize(
    "message",
    ["", "   ", "\n\t"],
)
def test_session_message_rejects_empty_user_message(
    engine,
    message
):
    engine.create_session()

    with pytest.raises(ValueError):
        engine.process_session_message(message)


def test_session_message_rejects_unknown_session(engine):
    with pytest.raises(KeyError, match="not found"):
        engine.process_session_message(
            "Hello",
            session_id="unknown-session"
        )


def test_session_message_rejects_invalid_session_id(engine):
    with pytest.raises(TypeError):
        engine.process_session_message(
            "Hello",
            session_id=123
        )


def test_session_message_passes_provider_arguments(
    engine,
    mock_ai_client
):
    engine.create_session()

    engine.process_session_message(
        "Hello",
        temperature=0.4
    )

    mock_ai_client.generate_response.assert_called_once_with(
        [{"role": "user", "content": "Hello"}],
        temperature=0.4
    )


def test_stateless_message_does_not_modify_session_history(
    engine,
    mock_ai_client
):
    session = engine.create_session()

    engine.process_message("Stateless message")

    assert session.messages == []


def test_history_limit_keeps_recent_complete_exchanges(
    mock_ai_client
):
    engine = ConversationEngine(
        mock_ai_client,
        max_history_messages=4
    )

    session = engine.create_session()

    session_messages = [
        ("user", "U1"),
        ("assistant", "A1"),
        ("user", "U2"),
        ("assistant", "A2"),
        ("user", "U3"),
        ("assistant", "A3"),
    ]

    for role, content in session_messages:
        from ai.conversation_models import ConversationMessage

        session.add_message(
            ConversationMessage(
                role=role,
                content=content
            )
        )

    engine.process_session_message("U4")

    messages = mock_ai_client.generate_response.call_args.args[0]

    assert messages == [
        {"role": "user", "content": "U2"},
        {"role": "assistant", "content": "A2"},
        {"role": "user", "content": "U3"},
        {"role": "assistant", "content": "A3"},
        {"role": "user", "content": "U4"},
    ]


def test_history_limit_does_not_delete_stored_messages(
    mock_ai_client
):
    engine = ConversationEngine(
        mock_ai_client,
        max_history_messages=2
    )

    session = engine.create_session()

    from ai.conversation_models import ConversationMessage

    for role, content in [
        ("user", "U1"),
        ("assistant", "A1"),
        ("user", "U2"),
        ("assistant", "A2"),
    ]:
        session.add_message(
            ConversationMessage(
                role=role,
                content=content
            )
        )

    engine.process_session_message("U3")

    assert len(session.messages) == 6


@pytest.mark.parametrize(
    "limit",
    [0, -1, 1, 3, True, 2.5, "20", None],
)
def test_engine_rejects_invalid_history_limit(
    mock_ai_client,
    limit
):
    with pytest.raises((TypeError, ValueError)):
        ConversationEngine(
            mock_ai_client,
            max_history_messages=limit
        )
