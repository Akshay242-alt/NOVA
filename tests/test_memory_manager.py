
import pytest

from memory.database import initialize_database, get_connection
from memory.memory_manager import MemoryManager
from memory.memory_storage import (
    get_all_memories,
    save_memory,
    get_memory,
    update_memory
)
from memory.memory_models import Memory
from privacy.permissions import PermissionManager


@pytest.fixture(autouse=True)
def setup_database():
    """Prepare a clean database for every test."""

    initialize_database()

    with get_connection() as connection:
        connection.execute("DELETE FROM memories")


@pytest.fixture
def manager():
    """Create a manager with explicitly enabled test permissions."""

    permissions = PermissionManager(
        memory_access=True,
        memory_suggestions=True,
        memory_modifications=True
    )

    return MemoryManager(permissions=permissions)


# --------------------------------------------------
# NEW MEMORY SUGGESTION TESTS
# --------------------------------------------------

def test_suggest_memory_creates_pending_suggestion(manager):
    suggestion_id = manager.suggest_memory(
        "profile",
        "User prefers Python.",
        "conversation"
    )

    pending = manager.get_pending_suggestions()

    assert suggestion_id
    assert len(pending) == 1
    assert pending[0].suggestion_id == suggestion_id
    assert pending[0].memory.content == "User prefers Python."


def test_multiple_suggestions_can_remain_pending(manager):
    first_id = manager.suggest_memory(
        "profile",
        "User prefers Python.",
        "conversation"
    )

    second_id = manager.suggest_memory(
        "knowledge",
        "Python supports object-oriented programming.",
        "conversation"
    )

    pending = manager.get_pending_suggestions()

    assert len(pending) == 2
    assert first_id != second_id


def test_pending_suggestions_are_not_saved_automatically(manager):
    manager.suggest_memory(
        "profile",
        "User prefers Python.",
        "conversation"
    )

    assert get_all_memories() == []


def test_approving_one_suggestion_saves_only_that_suggestion(manager):
    first_id = manager.suggest_memory(
        "profile",
        "User prefers Python.",
        "conversation"
    )

    second_id = manager.suggest_memory(
        "knowledge",
        "Python supports object-oriented programming.",
        "conversation"
    )

    approved = manager.approve_suggestion(first_id)

    saved_memories = get_all_memories()
    pending = manager.get_pending_suggestions()

    assert approved is not None
    assert approved.content == "User prefers Python."
    assert len(saved_memories) == 1
    assert saved_memories[0].content == "User prefers Python."
    assert len(pending) == 1
    assert pending[0].suggestion_id == second_id


def test_rejecting_one_suggestion_does_not_affect_others(manager):
    first_id = manager.suggest_memory(
        "profile",
        "User prefers Python.",
        "conversation"
    )

    second_id = manager.suggest_memory(
        "knowledge",
        "Python supports object-oriented programming.",
        "conversation"
    )

    assert manager.reject_suggestion(first_id) is True

    pending = manager.get_pending_suggestions()

    assert len(pending) == 1
    assert pending[0].suggestion_id == second_id
    assert get_all_memories() == []


def test_approving_unknown_suggestion_returns_none(manager):
    assert manager.approve_suggestion("unknown-id") is None
    assert get_all_memories() == []


def test_rejecting_unknown_suggestion_returns_false(manager):
    assert manager.reject_suggestion("unknown-id") is False


def test_approved_suggestion_cannot_be_approved_twice(manager):
    suggestion_id = manager.suggest_memory(
        "profile",
        "User prefers Python.",
        "conversation"
    )

    first_approval = manager.approve_suggestion(suggestion_id)
    second_approval = manager.approve_suggestion(suggestion_id)

    assert first_approval is not None
    assert second_approval is None
    assert len(get_all_memories()) == 1


def test_rejected_suggestion_cannot_be_rejected_twice(manager):
    suggestion_id = manager.suggest_memory(
        "profile",
        "User prefers Python.",
        "conversation"
    )

    first_rejection = manager.reject_suggestion(suggestion_id)
    second_rejection = manager.reject_suggestion(suggestion_id)

    assert first_rejection is True
    assert second_rejection is False
    assert get_all_memories() == []


def test_invalid_memory_suggestion_is_rejected(manager):
    with pytest.raises(ValueError):
        manager.suggest_memory(
            "invalid-category",
            "Some information",
            "conversation"
        )

    assert manager.get_pending_suggestions() == []
    assert get_all_memories() == []


def test_pending_suggestions_are_separate_between_managers():
    first_manager = MemoryManager(
        permissions=PermissionManager(
            memory_access=True,
            memory_suggestions=True,
            memory_modifications=True
        )
    )

    second_manager = MemoryManager(
        permissions=PermissionManager(
            memory_access=True,
            memory_suggestions=True,
            memory_modifications=True
        )
    )

    first_manager.suggest_memory(
        "profile",
        "User prefers Python.",
        "conversation"
    )

    assert len(first_manager.get_pending_suggestions()) == 1
    assert second_manager.get_pending_suggestions() == []


def test_modifying_returned_suggestion_does_not_change_internal_suggestion(
    manager
):
    suggestion_id = manager.suggest_memory(
        "profile",
        "User prefers Python.",
        "conversation"
    )

    returned_suggestions = manager.get_pending_suggestions()
    returned_suggestions[0].memory.content = "Modified externally."

    approved = manager.approve_suggestion(suggestion_id)

    assert approved.content == "User prefers Python."


def test_approval_rejects_non_string_suggestion_id(manager):
    with pytest.raises(TypeError):
        manager.approve_suggestion(123)


def test_rejection_rejects_empty_suggestion_id(manager):
    with pytest.raises(ValueError):
        manager.reject_suggestion("   ")


# --------------------------------------------------
# MEMORY UPDATE PROPOSAL TESTS
# --------------------------------------------------

def create_saved_memory(
    content="User prefers Python.",
    category="profile"
):
    """Create a saved memory for update tests."""

    return save_memory(
        Memory(
            category=category,
            content=content,
            source="conversation"
        )
    )


def test_suggest_memory_update_creates_pending_proposal(manager):
    original = create_saved_memory()

    suggestion_id = manager.suggest_memory_update(
        original.id,
        "User prefers Python and SQL."
    )

    pending = manager.get_pending_updates()

    assert suggestion_id
    assert len(pending) == 1
    assert pending[0].suggestion_id == suggestion_id
    assert pending[0].memory_id == original.id
    assert pending[0].original_memory.content == "User prefers Python."
    assert pending[0].proposed_memory.content == (
        "User prefers Python and SQL."
    )


def test_update_proposal_does_not_modify_database(manager):
    original = create_saved_memory()

    manager.suggest_memory_update(
        original.id,
        "Updated content."
    )

    current = get_memory(original.id)

    assert current.content == "User prefers Python."


def test_update_proposal_can_change_category(manager):
    original = create_saved_memory()

    suggestion_id = manager.suggest_memory_update(
        original.id,
        "Python supports object-oriented programming.",
        category="knowledge"
    )

    pending = manager.get_pending_updates()

    assert pending[0].suggestion_id == suggestion_id
    assert pending[0].proposed_memory.category == "knowledge"
    assert pending[0].proposed_memory.content == (
        "Python supports object-oriented programming."
    )


def test_update_proposal_preserves_category_when_not_provided(manager):
    original = create_saved_memory(category="profile")

    suggestion_id = manager.suggest_memory_update(
        original.id,
        "Updated profile information."
    )

    pending = manager.get_pending_updates()

    assert pending[0].suggestion_id == suggestion_id
    assert pending[0].proposed_memory.category == "profile"


def test_approving_update_changes_database(manager):
    original = create_saved_memory()

    suggestion_id = manager.suggest_memory_update(
        original.id,
        "User prefers Python and SQL.",
        category="knowledge"
    )

    updated = manager.approve_update(suggestion_id)

    assert updated is not None
    assert updated.content == "User prefers Python and SQL."
    assert updated.category == "knowledge"

    stored = get_memory(original.id)

    assert stored.content == "User prefers Python and SQL."
    assert stored.category == "knowledge"


def test_rejecting_update_keeps_original_memory_unchanged(manager):
    original = create_saved_memory()

    suggestion_id = manager.suggest_memory_update(
        original.id,
        "Updated content.",
        category="knowledge"
    )

    assert manager.reject_update(suggestion_id) is True

    stored = get_memory(original.id)

    assert stored.content == original.content
    assert stored.category == original.category
    assert manager.get_pending_updates() == []


def test_multiple_update_proposals_are_independent(manager):
    first = create_saved_memory("First memory.")
    second = create_saved_memory("Second memory.")

    first_id = manager.suggest_memory_update(
        first.id,
        "Updated first memory."
    )

    second_id = manager.suggest_memory_update(
        second.id,
        "Updated second memory."
    )

    assert first_id != second_id
    assert len(manager.get_pending_updates()) == 2

    manager.approve_update(first_id)

    pending = manager.get_pending_updates()

    assert len(pending) == 1
    assert pending[0].suggestion_id == second_id
    assert get_memory(second.id).content == "Second memory."


def test_approving_unknown_update_returns_none(manager):
    assert manager.approve_update("unknown-id") is None


def test_rejecting_unknown_update_returns_false(manager):
    assert manager.reject_update("unknown-id") is False


def test_update_cannot_be_approved_twice(manager):
    original = create_saved_memory()

    suggestion_id = manager.suggest_memory_update(
        original.id,
        "Updated content."
    )

    first = manager.approve_update(suggestion_id)
    second = manager.approve_update(suggestion_id)

    assert first is not None
    assert second is None


def test_update_cannot_be_rejected_twice(manager):
    original = create_saved_memory()

    suggestion_id = manager.suggest_memory_update(
        original.id,
        "Updated content."
    )

    assert manager.reject_update(suggestion_id) is True
    assert manager.reject_update(suggestion_id) is False


def test_update_of_nonexistent_memory_returns_none(manager):
    assert manager.suggest_memory_update(
        99999,
        "Updated content."
    ) is None

    assert manager.get_pending_updates() == []


def test_update_rejects_invalid_memory_id(manager):
    with pytest.raises(ValueError):
        manager.suggest_memory_update(
            0,
            "Updated content."
        )


def test_update_rejects_invalid_category(manager):
    original = create_saved_memory()

    with pytest.raises(ValueError):
        manager.suggest_memory_update(
            original.id,
            "Updated content.",
            category="invalid"
        )

    assert manager.get_pending_updates() == []


def test_modifying_returned_update_does_not_change_internal_proposal(
    manager
):
    original = create_saved_memory()

    suggestion_id = manager.suggest_memory_update(
        original.id,
        "Approved content."
    )

    returned_updates = manager.get_pending_updates()
    returned_updates[0].proposed_memory.content = "Modified externally."

    approved = manager.approve_update(suggestion_id)

    assert approved.content == "Approved content."


def test_outdated_update_proposal_cannot_overwrite_newer_memory(manager):
    original = create_saved_memory()

    suggestion_id = manager.suggest_memory_update(
        original.id,
        "Proposed content."
    )

    update_memory(
        original.id,
        "Newer content from another operation."
    )

    result = manager.approve_update(suggestion_id)

    assert result is None
    assert get_memory(original.id).content == (
        "Newer content from another operation."
    )

    assert len(manager.get_pending_updates()) == 1


def test_update_approval_rejects_non_string_suggestion_id(manager):
    with pytest.raises(TypeError):
        manager.approve_update(123)


def test_update_rejection_rejects_empty_suggestion_id(manager):
    with pytest.raises(ValueError):
        manager.reject_update("   ")
