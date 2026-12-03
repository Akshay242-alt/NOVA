
import pytest

from memory.memory_manager import MemoryManager
from memory.memory_models import Memory
from memory.memory_storage import (
    save_memory,
    get_memory,
    get_all_memories,
    delete_all_memories
)
from privacy.permissions import PermissionManager


@pytest.fixture(autouse=True)
def clean_database():
    """Keep permission tests isolated from existing database records."""

    delete_all_memories()
    yield
    delete_all_memories()


@pytest.fixture
def manager():
    """Create a manager with all permissions disabled."""

    return MemoryManager()


@pytest.fixture
def enabled_manager():
    """Create a manager with all permissions enabled."""

    permissions = PermissionManager(
        memory_access=True,
        memory_suggestions=True,
        memory_modifications=True
    )

    return MemoryManager(permissions=permissions)


@pytest.fixture
def saved_memory():
    """Create one existing database memory."""

    return save_memory(
        Memory(
            category="profile",
            content="User is learning Python.",
            source="test"
        )
    )


# --------------------------------------------------
# DEFAULT PERMISSIONS
# --------------------------------------------------

def test_all_permissions_are_disabled_by_default(manager):
    assert manager.permissions.get_permissions() == {
        "memory_access": False,
        "memory_suggestions": False,
        "memory_modifications": False
    }


def test_manager_accepts_permission_manager():
    permissions = PermissionManager(memory_access=True)

    manager = MemoryManager(permissions=permissions)

    assert manager.permissions is permissions


def test_manager_rejects_invalid_permissions_argument():
    with pytest.raises(TypeError):
        MemoryManager(permissions="invalid")


# --------------------------------------------------
# MEMORY SUGGESTION PERMISSION
# --------------------------------------------------

def test_suggest_memory_requires_suggestion_permission(manager):
    with pytest.raises(PermissionError):
        manager.suggest_memory(
            category="profile",
            content="Learning Python.",
            source="test"
        )


def test_suggest_memory_works_when_permission_enabled(manager):
    manager.permissions.set_memory_suggestions(True)

    suggestion_id = manager.suggest_memory(
        category="profile",
        content="Learning Python.",
        source="test"
    )

    assert isinstance(suggestion_id, str)
    assert suggestion_id


# --------------------------------------------------
# MEMORY ACCESS PERMISSION
# --------------------------------------------------

def test_get_memory_requires_access_permission(manager, saved_memory):
    with pytest.raises(PermissionError):
        manager.get_memory(saved_memory.id)


def test_get_all_memories_requires_access_permission(manager):
    with pytest.raises(PermissionError):
        manager.get_all_memories()


def test_search_memories_requires_access_permission(manager):
    with pytest.raises(PermissionError):
        manager.search_memories("Python")


def test_get_pending_suggestions_requires_access_permission(manager):
    manager.permissions.set_memory_suggestions(True)

    manager.suggest_memory(
        category="profile",
        content="Learning Python.",
        source="test"
    )

    with pytest.raises(PermissionError):
        manager.get_pending_suggestions()


def test_get_memory_works_when_access_enabled(manager, saved_memory):
    manager.permissions.set_memory_access(True)

    result = manager.get_memory(saved_memory.id)

    assert result == saved_memory


def test_get_all_memories_works_when_access_enabled(
    manager,
    saved_memory
):
    manager.permissions.set_memory_access(True)

    results = manager.get_all_memories()

    assert len(results) == 1
    assert results[0] == saved_memory


# --------------------------------------------------
# MEMORY MODIFICATION PERMISSION
# --------------------------------------------------

def test_approve_suggestion_requires_modification_permission(
    manager
):
    manager.permissions.set_memory_suggestions(True)
    manager.permissions.set_memory_access(True)

    suggestion_id = manager.suggest_memory(
        category="profile",
        content="Learning Python.",
        source="test"
    )

    with pytest.raises(PermissionError):
        manager.approve_suggestion(suggestion_id)

    assert get_all_memories() == []


def test_approve_suggestion_saves_when_modification_enabled(
    manager
):
    manager.permissions.set_memory_suggestions(True)
    manager.permissions.set_memory_modifications(True)

    suggestion_id = manager.suggest_memory(
        category="profile",
        content="Learning Python.",
        source="test"
    )

    result = manager.approve_suggestion(suggestion_id)

    assert result is not None
    assert result.content == "Learning Python."
    assert len(get_all_memories()) == 1


# --------------------------------------------------
# UPDATE PERMISSIONS
# --------------------------------------------------

def test_suggest_update_requires_suggestion_permission(
    manager,
    saved_memory
):
    manager.permissions.set_memory_access(True)

    with pytest.raises(PermissionError):
        manager.suggest_memory_update(
            saved_memory.id,
            "Learning Python and SQL."
        )


def test_suggest_update_requires_access_permission(
    manager,
    saved_memory
):
    manager.permissions.set_memory_suggestions(True)

    with pytest.raises(PermissionError):
        manager.suggest_memory_update(
            saved_memory.id,
            "Learning Python and SQL."
        )


def test_approve_update_requires_modification_permission(
    manager,
    saved_memory
):
    manager.permissions.set_memory_access(True)
    manager.permissions.set_memory_suggestions(True)

    suggestion_id = manager.suggest_memory_update(
        saved_memory.id,
        "Learning Python and SQL."
    )

    with pytest.raises(PermissionError):
        manager.approve_update(suggestion_id)

    assert get_memory(saved_memory.id) == saved_memory


# --------------------------------------------------
# DELETION PERMISSIONS
# --------------------------------------------------

def test_suggest_deletion_requires_suggestion_permission(
    manager,
    saved_memory
):
    manager.permissions.set_memory_access(True)

    with pytest.raises(PermissionError):
        manager.suggest_memory_deletion(saved_memory.id)


def test_suggest_deletion_requires_access_permission(
    manager,
    saved_memory
):
    manager.permissions.set_memory_suggestions(True)

    with pytest.raises(PermissionError):
        manager.suggest_memory_deletion(saved_memory.id)


def test_approve_deletion_requires_modification_permission(
    manager,
    saved_memory
):
    manager.permissions.set_memory_access(True)
    manager.permissions.set_memory_suggestions(True)

    suggestion_id = manager.suggest_memory_deletion(
        saved_memory.id
    )

    with pytest.raises(PermissionError):
        manager.approve_deletion(suggestion_id)

    assert get_memory(saved_memory.id) == saved_memory


# --------------------------------------------------
# DELETE ALL PERMISSIONS
# --------------------------------------------------

def test_request_delete_all_requires_suggestion_permission(
    manager,
    saved_memory
):
    manager.permissions.set_memory_access(True)

    with pytest.raises(PermissionError):
        manager.request_delete_all()


def test_request_delete_all_requires_access_permission(
    manager,
    saved_memory
):
    manager.permissions.set_memory_suggestions(True)

    with pytest.raises(PermissionError):
        manager.request_delete_all()


def test_confirm_delete_all_requires_modification_permission(
    manager,
    saved_memory
):
    manager.permissions.set_memory_access(True)
    manager.permissions.set_memory_suggestions(True)

    confirmation_id = manager.request_delete_all()

    with pytest.raises(PermissionError):
        manager.confirm_delete_all(confirmation_id)

    assert get_memory(saved_memory.id) == saved_memory


# --------------------------------------------------
# REJECTION AND CANCELLATION
# --------------------------------------------------

def test_reject_suggestion_works_without_permissions(manager):
    manager.permissions.set_memory_suggestions(True)

    suggestion_id = manager.suggest_memory(
        category="profile",
        content="Learning Python.",
        source="test"
    )

    manager.permissions.reset_all()

    assert manager.reject_suggestion(suggestion_id) is True


def test_reject_update_works_without_permissions(
    enabled_manager,
    saved_memory
):
    suggestion_id = enabled_manager.suggest_memory_update(
        saved_memory.id,
        "Learning Python and SQL."
    )

    enabled_manager.permissions.reset_all()

    assert enabled_manager.reject_update(suggestion_id) is True


def test_reject_deletion_works_without_permissions(
    enabled_manager,
    saved_memory
):
    suggestion_id = enabled_manager.suggest_memory_deletion(
        saved_memory.id
    )

    enabled_manager.permissions.reset_all()

    assert enabled_manager.reject_deletion(suggestion_id) is True


def test_cancel_delete_all_works_without_permissions(
    enabled_manager,
    saved_memory
):
    confirmation_id = enabled_manager.request_delete_all()

    enabled_manager.permissions.reset_all()

    assert enabled_manager.cancel_delete_all(confirmation_id) is True
    assert get_memory(saved_memory.id) == saved_memory


# --------------------------------------------------
# RUNTIME PERMISSION CHANGES
# --------------------------------------------------

def test_permission_changes_take_effect_immediately(manager):
    with pytest.raises(PermissionError):
        manager.search_memories("Python")

    manager.permissions.set_memory_access(True)

    assert manager.search_memories("Python") == []

    manager.permissions.set_memory_access(False)

    with pytest.raises(PermissionError):
        manager.search_memories("Python")


def test_modification_permission_can_be_revoked_before_approval(
    manager
):
    manager.permissions.set_memory_suggestions(True)

    suggestion_id = manager.suggest_memory(
        category="profile",
        content="Learning Python.",
        source="test"
    )

    manager.permissions.set_memory_modifications(True)
    assert manager.approve_suggestion(suggestion_id) is not None

    assert len(get_all_memories()) == 1
