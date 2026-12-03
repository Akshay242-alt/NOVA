
import pytest

from memory.database import initialize_database, get_connection
from memory.memory_models import Memory
from memory.memory_storage import (
    save_memory,
    get_memory,
    update_memory,
    delete_memory,
    get_all_memories
)


@pytest.fixture(autouse=True)
def setup_database():
    """Prepare a clean database for every test."""

    initialize_database()

    with get_connection() as connection:
        connection.execute("DELETE FROM memories")


def test_save_memory():
    memory = Memory(
        category="profile",
        content="User prefers Python.",
        source="conversation"
    )

    saved = save_memory(memory)

    assert saved.id is not None
    assert saved.created_at is not None
    assert saved.updated_at is not None


def test_get_memory():
    memory = Memory(
        category="knowledge",
        content="Python supports object-oriented programming.",
        source="conversation"
    )

    saved = save_memory(memory)
    retrieved = get_memory(saved.id)

    assert retrieved is not None
    assert retrieved.content == memory.content
    assert retrieved.category == memory.category


def test_get_nonexistent_memory():
    assert get_memory(99999) is None


def test_update_memory():
    memory = Memory(
        category="profile",
        content="Old content",
        source="conversation"
    )

    saved = save_memory(memory)

    updated = update_memory(
        saved.id,
        "Updated content"
    )

    assert updated is not None
    assert updated.content == "Updated content"
    assert updated.updated_at is not None

    retrieved = get_memory(saved.id)

    assert retrieved.content == "Updated content"


def test_update_memory_category():
    memory = Memory(
        category="profile",
        content="Some information",
        source="conversation"
    )

    saved = save_memory(memory)

    updated = update_memory(
        saved.id,
        "Updated information",
        category="knowledge"
    )

    assert updated.category == "knowledge"


def test_update_nonexistent_memory():
    assert update_memory(99999, "New content") is None


def test_delete_memory():
    memory = Memory(
        category="task",
        content="Complete NOVA memory system.",
        source="conversation"
    )

    saved = save_memory(memory)

    assert delete_memory(saved.id) is True
    assert get_memory(saved.id) is None


def test_delete_nonexistent_memory():
    assert delete_memory(99999) is False


def test_get_all_memories():
    save_memory(
        Memory("profile", "User prefers Python.", "conversation")
    )

    save_memory(
        Memory("knowledge", "Python is interpreted.", "conversation")
    )

    memories = get_all_memories()

    assert len(memories) == 2


def test_get_memories_by_category():
    save_memory(
        Memory("profile", "User prefers Python.", "conversation")
    )

    save_memory(
        Memory("knowledge", "Python is interpreted.", "conversation")
    )

    profiles = get_all_memories(category="profile")

    assert len(profiles) == 1
    assert profiles[0].category == "profile"


def test_get_all_memories_empty():
    assert get_all_memories() == []
