
import pytest

from memory.database import initialize_database
from memory.memory_models import Memory
from memory.memory_storage import (
    save_memory,
    get_memory,
    update_memory,
    delete_memory,
    get_all_memories,
    delete_all_memories
)
from memory.memory_manager import MemoryManager
from privacy.permissions import PermissionManager


@pytest.fixture(autouse=True)
def clean_database():
    """Start each test with an empty memory database."""

    initialize_database()
    delete_all_memories()
    yield
    delete_all_memories()


@pytest.fixture
def manager():
    """Create a manager with explicitly enabled test permissions."""

    permissions = PermissionManager(
        memory_access=True,
        memory_suggestions=True,
        memory_modifications=True
    )

    return MemoryManager(permissions=permissions)


def create_memory(content="Original memory"):
    """Create and save a test memory."""

    return save_memory(
        Memory(
            category="profile",
            content=content,
            source="test"
        )
    )


# --------------------------------------------------
# INDIVIDUAL MEMORY DELETION
# --------------------------------------------------

def test_suggest_deletion_creates_pending_proposal(manager):
    memory = create_memory()

    suggestion_id = manager.suggest_memory_deletion(memory.id)

    assert isinstance(suggestion_id, str)
    assert len(manager.get_pending_deletions()) == 1


def test_suggest_deletion_does_not_delete_memory(manager):
    memory = create_memory()

    manager.suggest_memory_deletion(memory.id)

    assert get_memory(memory.id) is not None


def test_multiple_deletion_proposals_are_independent(manager):
    first = create_memory("First")
    second = create_memory("Second")

    first_id = manager.suggest_memory_deletion(first.id)
    second_id = manager.suggest_memory_deletion(second.id)

    assert first_id != second_id
    assert len(manager.get_pending_deletions()) == 2


def test_approving_deletion_removes_only_selected_memory(manager):
    first = create_memory("First")
    second = create_memory("Second")

    first_id = manager.suggest_memory_deletion(first.id)
    manager.suggest_memory_deletion(second.id)

    assert manager.approve_deletion(first_id) is True
    assert get_memory(first.id) is None
    assert get_memory(second.id) is not None


def test_rejecting_deletion_preserves_memory(manager):
    memory = create_memory()

    suggestion_id = manager.suggest_memory_deletion(memory.id)

    assert manager.reject_deletion(suggestion_id) is True
    assert get_memory(memory.id) is not None


def test_cancelling_deletion_preserves_memory(manager):
    memory = create_memory()

    suggestion_id = manager.suggest_memory_deletion(memory.id)

    assert manager.cancel_deletion(suggestion_id) is True
    assert get_memory(memory.id) is not None


def test_unknown_deletion_approval_returns_none(manager):
    assert manager.approve_deletion("unknown") is None


def test_unknown_deletion_rejection_returns_false(manager):
    assert manager.reject_deletion("unknown") is False


def test_unknown_deletion_cancellation_returns_false(manager):
    assert manager.cancel_deletion("unknown") is False


def test_deletion_cannot_be_approved_twice(manager):
    memory = create_memory()

    suggestion_id = manager.suggest_memory_deletion(memory.id)

    assert manager.approve_deletion(suggestion_id) is True
    assert manager.approve_deletion(suggestion_id) is None


def test_deletion_of_nonexistent_memory_returns_none(manager):
    assert manager.suggest_memory_deletion(9999) is None


def test_deletion_rejects_invalid_memory_id(manager):
    with pytest.raises(ValueError):
        manager.suggest_memory_deletion(0)


def test_deletion_rejects_non_integer_memory_id(manager):
    with pytest.raises(ValueError):
        manager.suggest_memory_deletion("1")


def test_outdated_deletion_proposal_cannot_delete_changed_memory(manager):
    memory = create_memory()

    suggestion_id = manager.suggest_memory_deletion(memory.id)

    update_memory(
        memory_id=memory.id,
        content="Updated memory"
    )

    assert manager.approve_deletion(suggestion_id) is None
    assert get_memory(memory.id) is not None


def test_modifying_returned_deletion_does_not_change_proposal(manager):
    memory = create_memory()

    suggestion_id = manager.suggest_memory_deletion(memory.id)

    pending = manager.get_pending_deletions()
    pending[0].original_memory.content = "Tampered"

    assert manager.approve_deletion(suggestion_id) is True
    assert get_memory(memory.id) is None


def test_deletion_approval_rejects_invalid_suggestion_id(manager):
    with pytest.raises(ValueError):
        manager.approve_deletion(" ")


def test_deletion_rejection_rejects_empty_suggestion_id(manager):
    with pytest.raises(ValueError):
        manager.reject_deletion(" ")


# --------------------------------------------------
# DELETE ALL MEMORIES
# --------------------------------------------------

def test_request_delete_all_creates_confirmation_request(manager):
    create_memory()

    confirmation_id = manager.request_delete_all()

    assert isinstance(confirmation_id, str)
    assert len(manager.get_pending_delete_all()) == 1


def test_request_delete_all_does_not_delete_memories(manager):
    memory = create_memory()

    manager.request_delete_all()

    assert get_memory(memory.id) is not None


def test_request_delete_all_returns_none_when_database_is_empty(manager):
    assert manager.request_delete_all() is None


def test_confirm_delete_all_removes_every_memory(manager):
    create_memory("First")
    create_memory("Second")
    create_memory("Third")

    confirmation_id = manager.request_delete_all()

    assert manager.confirm_delete_all(confirmation_id) == 3
    assert get_all_memories() == []


def test_unknown_delete_all_confirmation_returns_none(manager):
    assert manager.confirm_delete_all("unknown") is None


def test_delete_all_confirmation_cannot_be_reused(manager):
    create_memory()

    confirmation_id = manager.request_delete_all()

    assert manager.confirm_delete_all(confirmation_id) == 1
    assert manager.confirm_delete_all(confirmation_id) is None


def test_cancel_delete_all_preserves_every_memory(manager):
    first = create_memory("First")
    second = create_memory("Second")

    confirmation_id = manager.request_delete_all()

    assert manager.cancel_delete_all(confirmation_id) is True
    assert get_memory(first.id) is not None
    assert get_memory(second.id) is not None


def test_unknown_delete_all_cancellation_returns_false(manager):
    assert manager.cancel_delete_all("unknown") is False


def test_delete_all_refuses_if_database_changes_after_request(manager):
    create_memory("Original")

    confirmation_id = manager.request_delete_all()

    create_memory("New memory")

    assert manager.confirm_delete_all(confirmation_id) is None
    assert len(get_all_memories()) == 2


def test_delete_all_refuses_if_existing_memory_changes(manager):
    memory = create_memory()

    confirmation_id = manager.request_delete_all()

    update_memory(
        memory_id=memory.id,
        content="Changed memory"
    )

    assert manager.confirm_delete_all(confirmation_id) is None
    assert get_memory(memory.id) is not None


def test_delete_all_refuses_if_memory_is_removed_after_request(manager):
    memory = create_memory()

    confirmation_id = manager.request_delete_all()

    delete_memory(memory.id)

    assert manager.confirm_delete_all(confirmation_id) is None


def test_delete_all_confirmation_rejects_invalid_id(manager):
    with pytest.raises(ValueError):
        manager.confirm_delete_all(" ")


def test_delete_all_cancellation_rejects_empty_id(manager):
    with pytest.raises(ValueError):
        manager.cancel_delete_all(" ")


def test_modifying_returned_delete_all_request_does_not_change_snapshot(
    manager
):
    create_memory("Original")

    confirmation_id = manager.request_delete_all()

    pending = manager.get_pending_delete_all()
    pending[0].original_memories[0].content = "Tampered"

    assert manager.confirm_delete_all(confirmation_id) == 1
    assert get_all_memories() == []
