
import pytest
from datetime import datetime

from ai.conversation_models import (
    ConversationMessage,
    ConversationSession,
)


# ------------------------------------------
# ConversationMessage tests
# ------------------------------------------

def test_create_user_message():
    message = ConversationMessage(
        role="user",
        content="Hello NOVA"
    )

    assert message.role == "user"
    assert message.content == "Hello NOVA"
    assert message.timestamp is not None


def test_create_assistant_message():
    message = ConversationMessage(
        role="assistant",
        content="Hello! How can I help?"
    )

    assert message.role == "assistant"


def test_message_normalizes_role_and_content():
    message = ConversationMessage(
        role=" USER ",
        content="  Hello NOVA  "
    )

    assert message.role == "user"
    assert message.content == "Hello NOVA"


def test_message_rejects_invalid_role():
    with pytest.raises(ValueError):
        ConversationMessage(
            role="system",
            content="You are NOVA."
        )


def test_message_rejects_non_string_role():
    with pytest.raises(TypeError):
        ConversationMessage(
            role=123,
            content="Hello"
        )


def test_message_rejects_non_string_content():
    with pytest.raises(TypeError):
        ConversationMessage(
            role="user",
            content=123
        )


def test_message_rejects_empty_content():
    with pytest.raises(ValueError):
        ConversationMessage(
            role="user",
            content="   "
        )


def test_message_rejects_non_string_timestamp():
    with pytest.raises(TypeError):
        ConversationMessage(
            role="user",
            content="Hello",
            timestamp=123
        )


def test_message_accepts_existing_timestamp():
    timestamp = "2026-12-09T10:00:00+00:00"

    message = ConversationMessage(
        role="user",
        content="Hello",
        timestamp=timestamp
    )

    assert message.timestamp == timestamp


def test_message_timestamp_is_valid_utc():
    message = ConversationMessage(
        role="user",
        content="Hello"
    )

    parsed = datetime.fromisoformat(message.timestamp)

    assert parsed.tzinfo is not None
    assert parsed.utcoffset().total_seconds() == 0


# ------------------------------------------
# ConversationSession tests
# ------------------------------------------

def test_create_conversation_session():
    session = ConversationSession(
        session_id="session-001"
    )

    assert session.session_id == "session-001"
    assert session.title == "New conversation"
    assert session.messages == []
    assert session.system_prompt is None


def test_session_rejects_non_string_id():
    with pytest.raises(TypeError):
        ConversationSession(
            session_id=123
        )


def test_session_rejects_empty_id():
    with pytest.raises(ValueError):
        ConversationSession(
            session_id="   "
        )


def test_session_rejects_non_string_title():
    with pytest.raises(TypeError):
        ConversationSession(
            session_id="session-001",
            title=123
        )


def test_session_rejects_empty_title():
    with pytest.raises(ValueError):
        ConversationSession(
            session_id="session-001",
            title="   "
        )


def test_session_rejects_non_string_system_prompt():
    with pytest.raises(TypeError):
        ConversationSession(
            session_id="session-001",
            system_prompt=123
        )


def test_session_rejects_empty_system_prompt():
    with pytest.raises(ValueError):
        ConversationSession(
            session_id="session-001",
            system_prompt="   "
        )


def test_session_rejects_non_list_messages():
    with pytest.raises(TypeError):
        ConversationSession(
            session_id="session-001",
            messages="invalid"
        )


def test_session_rejects_invalid_message_objects():
    with pytest.raises(TypeError):
        ConversationSession(
            session_id="session-001",
            messages=["Hello"]
        )


def test_session_rejects_invalid_timestamps():
    with pytest.raises(TypeError):
        ConversationSession(
            session_id="session-001",
            created_at=123
        )


def test_session_initializes_timestamps():
    session = ConversationSession(
        session_id="session-001"
    )

    assert session.created_at is not None
    assert session.updated_at == session.created_at


def test_session_preserves_existing_timestamps():
    session = ConversationSession(
        session_id="session-001",
        created_at="2026-12-01T10:00:00+00:00",
        updated_at="2026-12-02T10:00:00+00:00"
    )

    assert session.created_at == "2026-12-01T10:00:00+00:00"
    assert session.updated_at == "2026-12-02T10:00:00+00:00"


def test_session_adds_message():
    session = ConversationSession(
        session_id="session-001"
    )

    message = ConversationMessage(
        role="user",
        content="Hello NOVA"
    )

    session.add_message(message)

    assert len(session.messages) == 1
    assert session.messages[0] is message


def test_session_updates_timestamp_when_adding_message():
    session = ConversationSession(
        session_id="session-001"
    )

    original_timestamp = session.updated_at

    session.add_message(
        ConversationMessage(
            role="user",
            content="Hello NOVA"
        )
    )

    assert session.updated_at >= original_timestamp


def test_session_rejects_invalid_message_on_add():
    session = ConversationSession(
        session_id="session-001"
    )

    with pytest.raises(TypeError):
        session.add_message("Hello")


def test_sessions_have_independent_message_lists():
    first = ConversationSession(
        session_id="session-001"
    )

    second = ConversationSession(
        session_id="session-002"
    )

    first.add_message(
        ConversationMessage(
            role="user",
            content="First conversation"
        )
    )

    assert len(first.messages) == 1
    assert len(second.messages) == 0
