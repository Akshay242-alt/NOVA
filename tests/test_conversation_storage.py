
import pytest

import memory.database as database

from ai.conversation_models import (
    ConversationMessage,
    ConversationSession,
)
from ai.conversation_storage import (
    save_conversation,
    load_conversation,
    list_saved_conversations,
    delete_conversation,
)


@pytest.fixture
def storage_db(tmp_path, monkeypatch):
    """Create an isolated database for each test."""

    test_db = tmp_path / "test_memory.db"

    monkeypatch.setattr(database, "DB_PATH", test_db)
    monkeypatch.setattr(database, "DATA_DIR", tmp_path)

    database.initialize_database()

    return test_db


@pytest.fixture
def sample_session():
    """Create a conversation containing two messages."""

    session = ConversationSession(
        session_id="test-session-001",
        title="Python Learning",
        system_prompt="You are a Python tutor.",
    )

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

    return session


def test_save_conversation(storage_db, sample_session):
    result = save_conversation(sample_session)

    assert result is sample_session

    restored = load_conversation(sample_session.session_id)

    assert restored is not None
    assert restored.session_id == sample_session.session_id
    assert restored.title == sample_session.title
    assert len(restored.messages) == 2


def test_save_rejects_invalid_object(storage_db):
    with pytest.raises(TypeError):
        save_conversation("not a conversation")


def test_load_nonexistent_conversation(storage_db):
    assert load_conversation("unknown-session") is None


def test_load_preserves_conversation_data(
    storage_db,
    sample_session
):
    save_conversation(sample_session)

    restored = load_conversation(sample_session.session_id)

    assert restored.title == sample_session.title
    assert restored.system_prompt == sample_session.system_prompt
    assert restored.created_at == sample_session.created_at
    assert restored.updated_at == sample_session.updated_at

    assert len(restored.messages) == 2

    assert restored.messages[0].role == "user"
    assert restored.messages[0].content == "What is Python?"

    assert restored.messages[1].role == "assistant"
    assert (
        restored.messages[1].content
        == "Python is a programming language."
    )


def test_restored_conversation_is_detached_from_database(
    storage_db,
    sample_session
):
    save_conversation(sample_session)

    restored = load_conversation(sample_session.session_id)

    restored.add_message(
        ConversationMessage(
            role="user",
            content="Explain SQL."
        )
    )

    saved_copy = load_conversation(sample_session.session_id)

    assert len(saved_copy.messages) == 2

    save_conversation(restored)

    saved_copy = load_conversation(sample_session.session_id)

    assert len(saved_copy.messages) == 3
    assert saved_copy.messages[-1].content == "Explain SQL."


def test_saving_existing_conversation_updates_saved_copy(
    storage_db,
    sample_session
):
    save_conversation(sample_session)

    original_created_at = sample_session.created_at

    sample_session.title = "Updated Python Learning"
    sample_session.system_prompt = "You are a programming mentor."

    sample_session.add_message(
        ConversationMessage(
            role="user",
            content="What is SQL?"
        )
    )

    save_conversation(sample_session)

    restored = load_conversation(sample_session.session_id)

    assert restored.title == "Updated Python Learning"
    assert restored.system_prompt == "You are a programming mentor."
    assert restored.created_at == original_created_at
    assert len(restored.messages) == 3


def test_list_saved_conversations(storage_db, sample_session):
    save_conversation(sample_session)

    conversations = list_saved_conversations()

    assert len(conversations) == 1

    item = conversations[0]

    assert item["id"] == sample_session.session_id
    assert item["title"] == sample_session.title
    assert item["message_count"] == 2
    assert "content" not in item


def test_delete_conversation(storage_db, sample_session):
    save_conversation(sample_session)

    result = delete_conversation(sample_session.session_id)

    assert result is True
    assert load_conversation(sample_session.session_id) is None
    assert list_saved_conversations() == []


def test_delete_nonexistent_conversation(storage_db):
    assert delete_conversation("unknown-session") is False


@pytest.mark.parametrize("invalid_id", [None, 123, []])
def test_load_rejects_invalid_id_type(storage_db, invalid_id):
    with pytest.raises(TypeError):
        load_conversation(invalid_id)


@pytest.mark.parametrize("invalid_id", ["", "   "])
def test_load_rejects_empty_id(storage_db, invalid_id):
    with pytest.raises(ValueError):
        load_conversation(invalid_id)


@pytest.mark.parametrize("invalid_id", [None, 123, []])
def test_delete_rejects_invalid_id_type(storage_db, invalid_id):
    with pytest.raises(TypeError):
        delete_conversation(invalid_id)


@pytest.mark.parametrize("invalid_id", ["", "   "])
def test_delete_rejects_empty_id(storage_db, invalid_id):
    with pytest.raises(ValueError):
        delete_conversation(invalid_id)


def test_save_rolls_back_when_message_insert_fails(
    storage_db,
    sample_session
):
    save_conversation(sample_session)

    original = load_conversation(sample_session.session_id)

    with database.get_connection() as connection:
        connection.execute("""
            CREATE TRIGGER reject_second_message
            BEFORE INSERT ON conversation_messages
            WHEN NEW.message_index = 1
            BEGIN
                SELECT RAISE(ABORT, 'Forced test failure');
            END;
        """)

    sample_session.title = "This update must roll back"

    with pytest.raises(Exception):
        save_conversation(sample_session)

    restored = load_conversation(sample_session.session_id)

    assert restored.title == original.title
    assert len(restored.messages) == 2

    assert (
        restored.messages[0].content
        == original.messages[0].content
    )

    assert (
        restored.messages[1].content
        == original.messages[1].content
    )
