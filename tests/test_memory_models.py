
import pytest

from memory.memory_models import Memory, VALID_CATEGORIES


def test_create_valid_memory():
    memory = Memory(
        category="profile",
        content="Prefers Python",
        source="conversation"
    )

    assert memory.category == "profile"
    assert memory.content == "Prefers Python"
    assert memory.source == "conversation"
    assert memory.id is None


def test_category_is_normalized():
    memory = Memory(
        category=" PROFILE ",
        content="Prefers Python",
        source="conversation"
    )

    assert memory.category == "profile"


def test_content_is_trimmed():
    memory = Memory(
        category="profile",
        content="  Prefers Python  ",
        source="conversation"
    )

    assert memory.content == "Prefers Python"


def test_all_valid_categories():
    for category in VALID_CATEGORIES:
        memory = Memory(
            category=category,
            content="Test memory",
            source="test"
        )

        assert memory.category == category


def test_invalid_category():
    with pytest.raises(ValueError):
        Memory(
            category="invalid",
            content="Test memory",
            source="test"
        )


def test_empty_content():
    with pytest.raises(ValueError):
        Memory(
            category="profile",
            content="   ",
            source="test"
        )


def test_empty_source():
    with pytest.raises(ValueError):
        Memory(
            category="profile",
            content="Test memory",
            source="   "
        )


def test_non_string_content():
    with pytest.raises(TypeError):
        Memory(
            category="profile",
            content=123,
            source="test"
        )


def test_invalid_memory_id():
    with pytest.raises(ValueError):
        Memory(
            category="profile",
            content="Test memory",
            source="test",
            id=0
        )


def test_positive_memory_id():
    memory = Memory(
        category="profile",
        content="Test memory",
        source="test",
        id=10
    )

    assert memory.id == 10


def test_current_timestamp():
    timestamp = Memory.current_timestamp()

    assert isinstance(timestamp, str)
    assert timestamp.endswith("+00:00")
