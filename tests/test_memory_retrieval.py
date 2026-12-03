
import pytest

from memory.database import initialize_database, get_connection
from memory.memory_models import Memory
from memory.memory_storage import save_memory
from memory.memory_retrieval import search_memories


@pytest.fixture(autouse=True)
def setup_database():
    """Prepare a clean database for every test."""

    initialize_database()

    with get_connection() as connection:
        connection.execute("DELETE FROM memories")


def add_memory(category, content):
    """Helper to save a test memory."""

    return save_memory(
        Memory(
            category=category,
            content=content,
            source="test"
        )
    )


def test_search_by_keyword():
    add_memory("profile", "User prefers Python.")
    add_memory("knowledge", "Java supports object-oriented programming.")

    results = search_memories("Python")

    assert len(results) == 1
    assert results[0].content == "User prefers Python."


def test_search_multiple_keywords():
    add_memory("profile", "User prefers Python for backend development.")
    add_memory("knowledge", "Python is a programming language.")
    add_memory("task", "Complete NOVA documentation.")

    results = search_memories("Python backend")

    assert len(results) == 2
    assert "backend" in results[0].content
    assert "Python" in results[1].content


def test_relevance_ranking():
    add_memory("profile", "User prefers Python.")
    add_memory("knowledge", "Python backend development with Python.")
    add_memory("task", "Learn backend development.")

    results = search_memories("Python backend")

    assert "Python backend development" in results[0].content


def test_category_filter():
    add_memory("profile", "User prefers Python.")
    add_memory("knowledge", "Python is a programming language.")

    results = search_memories(
        "Python",
        category="profile"
    )

    assert len(results) == 1
    assert results[0].category == "profile"


def test_category_is_normalized():
    add_memory("profile", "User prefers Python.")

    results = search_memories(
        "Python",
        category=" PROFILE "
    )

    assert len(results) == 1


def test_result_limit():
    add_memory("profile", "Python development.")
    add_memory("knowledge", "Python programming.")
    add_memory("task", "Python project.")

    results = search_memories("Python", limit=2)

    assert len(results) == 2


def test_no_matching_results():
    add_memory("profile", "User prefers Python.")

    results = search_memories("Java")

    assert results == []


def test_empty_database():
    assert search_memories("Python") == []


def test_empty_query():
    with pytest.raises(ValueError):
        search_memories("   ")


def test_non_string_query():
    with pytest.raises(TypeError):
        search_memories(123)


def test_invalid_category():
    with pytest.raises(ValueError):
        search_memories("Python", category="invalid")


def test_invalid_limit():
    with pytest.raises(ValueError):
        search_memories("Python", limit=0)


def test_limit_rejects_boolean():
    with pytest.raises(ValueError):
        search_memories("Python", limit=True)


def test_duplicate_query_keywords():
    add_memory("profile", "Python development.")

    results = search_memories("Python Python Python")

    assert len(results) == 1


def test_newer_memory_wins_tie():
    older = add_memory("profile", "Python development.")
    newer = add_memory("knowledge", "Python programming.")

    results = search_memories("Python")

    assert results[0].id == newer.id
    assert results[1].id == older.id
