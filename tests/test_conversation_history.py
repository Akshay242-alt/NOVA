
from unittest.mock import MagicMock

import pytest

import memory.database as database

from ai.ai_client import AIClient
from ai.conversation_engine import ConversationEngine
from ai.conversation_models import ConversationMessage


@pytest.fixture
def history_environment(tmp_path, monkeypatch):
    """Create an engine with an isolated SQLite database."""

    test_db = tmp_path / "test_history.db"

    monkeypatch.setattr(database, "DB_PATH", test_db)
    monkeypatch.setattr(database, "DATA_DIR", tmp_path)

    database.initialize_database()

    ai_client = MagicMock(spec=AIClient)
    ai_client.generate_response.return_value = "NOVA response"

    engine = ConversationEngine(ai_client)

    return engine


@pytest.fixture
def populated_session(history_environment):
    """Create an active session containing two messages."""

    engine = history_environment
    session = engine.create_session(title="Python Learning")

    session.add_message(
        ConversationMessage(
            role="user",
            content="What is Python?"
        )
    )

    session.add_message(
        ConversationMessage(
            role="assistant",
            content="Python is a programming language."
        )
    )

    return engine, session


# ---------------------------------------------------------
# Clear history tests
# ---------------------------------------------------------

def test_clear_session_removes_messages_but_keeps_session(
    populated_session
):
    engine, session = populated_session

    result = engine.clear_session(session.session_id)

    assert result is session
    assert session.messages == []
    assert engine.get_session(session.session_id) is session
    assert engine.get_active_session() is session


def test_clear_active_session_without_id(populated_session):
    engine, session = populated_session

    engine.clear_session()

    assert session.messages == []
    assert engine.get_active_session() is session


def test_clear_session_updates_timestamp(populated_session):
    engine, session = populated_session

    previous_timestamp = session.updated_at

    engine.clear_session(session.session_id)

    assert session.updated_at >= previous_timestamp


def test_clear_session_rejects_unknown_id(history_environment):
    engine = history_environment

    with pytest.raises(KeyError):
        engine.clear_session("unknown-session")


def test_clear_session_requires_active_session(history_environment):
    with pytest.raises(RuntimeError):
        history_environment.clear_session()


# ---------------------------------------------------------
# Rename tests
# ---------------------------------------------------------

def test_rename_session(populated_session):
    engine, session = populated_session

    result = engine.rename_session(
        session.session_id,
        "Python Fundamentals"
    )

    assert result is session
    assert session.title == "Python Fundamentals"


def test_rename_session_strips_title(populated_session):
    engine, session = populated_session

    engine.rename_session(
        session.session_id,
        "   Python Basics   "
    )

    assert session.title == "Python Basics"


@pytest.mark.parametrize("invalid_title", [None, 123, []])
def test_rename_session_rejects_non_string_title(
    populated_session,
    invalid_title
):
    engine, session = populated_session

    with pytest.raises(TypeError):
        engine.rename_session(
            session.session_id,
            invalid_title
        )


@pytest.mark.parametrize("invalid_title", ["", "   ", "\n\t"])
def test_rename_session_rejects_empty_title(
    populated_session,
    invalid_title
):
    engine, session = populated_session

    with pytest.raises(ValueError):
        engine.rename_session(
            session.session_id,
            invalid_title
        )


def test_rename_session_rejects_unknown_id(history_environment):
    with pytest.raises(KeyError):
        history_environment.rename_session(
            "unknown-session",
            "New title"
        )


# ---------------------------------------------------------
# Explicit save tests
# ---------------------------------------------------------

def test_save_session_persists_active_session(populated_session):
    engine, session = populated_session

    result = engine.save_session(session.session_id)

    assert result is session

    saved = engine.list_saved_conversations()

    assert len(saved) == 1
    assert saved[0]["id"] == session.session_id
    assert saved[0]["title"] == session.title
    assert saved[0]["message_count"] == 2


def test_save_session_uses_active_session(populated_session):
    engine, session = populated_session

    engine.save_session()

    saved = engine.list_saved_conversations()

    assert len(saved) == 1
    assert saved[0]["id"] == session.session_id


def test_session_is_not_saved_automatically(populated_session):
    engine, session = populated_session

    assert engine.list_saved_conversations() == []


def test_save_session_rejects_unknown_id(history_environment):
    with pytest.raises(KeyError):
        history_environment.save_session("unknown-session")


def test_save_session_requires_active_session(history_environment):
    with pytest.raises(RuntimeError):
        history_environment.save_session()


# ---------------------------------------------------------
# Restore tests
# ---------------------------------------------------------

def test_restore_saved_conversation(populated_session):
    engine, session = populated_session

    engine.save_session(session.session_id)
    engine.close_session(session.session_id)

    restored = engine.restore_saved_conversation(
        session.session_id
    )

    assert restored.session_id == session.session_id
    assert restored.title == session.title
    assert len(restored.messages) == 2
    assert engine.get_active_session() is restored


def test_restore_does_not_modify_saved_copy(populated_session):
    engine, session = populated_session

    engine.save_session(session.session_id)
    engine.close_session(session.session_id)

    restored = engine.restore_saved_conversation(
        session.session_id
    )

    restored.add_message(
        ConversationMessage(
            role="user",
            content="Explain SQL."
        )
    )

    saved = engine.list_saved_conversations()

    assert saved[0]["message_count"] == 2


def test_restore_requires_explicit_save_for_changes(
    populated_session
):
    engine, session = populated_session

    engine.save_session(session.session_id)
    engine.close_session(session.session_id)

    restored = engine.restore_saved_conversation(
        session.session_id
    )

    restored.add_message(
        ConversationMessage(
            role="user",
            content="Explain SQL."
        )
    )

    engine.save_session(restored.session_id)

    saved = engine.list_saved_conversations()

    assert saved[0]["message_count"] == 3


def test_restore_rejects_already_active_conversation(
    populated_session
):
    engine, session = populated_session

    engine.save_session(session.session_id)

    with pytest.raises(ValueError):
        engine.restore_saved_conversation(
            session.session_id
        )


def test_restore_rejects_unknown_saved_conversation(
    history_environment
):
    with pytest.raises(KeyError):
        history_environment.restore_saved_conversation(
            "unknown-session"
        )


# ---------------------------------------------------------
# Saved conversation listing and deletion
# ---------------------------------------------------------

def test_list_saved_conversations(populated_session):
    engine, session = populated_session

    engine.save_session(session.session_id)

    saved = engine.list_saved_conversations()

    assert len(saved) == 1
    assert saved[0]["id"] == session.session_id
    assert saved[0]["message_count"] == 2
    assert "content" not in saved[0]


def test_delete_saved_conversation(populated_session):
    engine, session = populated_session

    engine.save_session(session.session_id)

    result = engine.delete_saved_conversation(
        session.session_id
    )

    assert result is True
    assert engine.list_saved_conversations() == []


def test_delete_saved_conversation_does_not_close_active_session(
    populated_session
):
    engine, session = populated_session

    engine.save_session(session.session_id)

    engine.delete_saved_conversation(session.session_id)

    assert engine.get_session(session.session_id) is session
    assert engine.get_active_session() is session


def test_delete_unknown_saved_conversation(history_environment):
    assert (
        history_environment.delete_saved_conversation(
            "unknown-session"
        )
        is False
    )


# ---------------------------------------------------------
# Engine lifecycle tests
# ---------------------------------------------------------

def test_history_operations_reject_closed_engine(
    populated_session
):
    engine, session = populated_session

    engine.close()

    with pytest.raises(RuntimeError):
        engine.clear_session(session.session_id)

    with pytest.raises(RuntimeError):
        engine.rename_session(session.session_id, "New title")

    with pytest.raises(RuntimeError):
        engine.save_session(session.session_id)

    with pytest.raises(RuntimeError):
        engine.restore_saved_conversation(session.session_id)

    with pytest.raises(RuntimeError):
        engine.list_saved_conversations()

    with pytest.raises(RuntimeError):
        engine.delete_saved_conversation(session.session_id)
