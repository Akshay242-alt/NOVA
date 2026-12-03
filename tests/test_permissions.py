
import pytest

from privacy.permissions import PermissionManager


# --------------------------------------------------
# DEFAULT PERMISSIONS
# --------------------------------------------------

def test_all_permissions_are_disabled_by_default():
    permissions = PermissionManager()

    assert permissions.memory_access_enabled is False
    assert permissions.memory_suggestions_enabled is False
    assert permissions.memory_modifications_enabled is False


def test_default_permission_snapshot():
    permissions = PermissionManager()

    assert permissions.get_permissions() == {
        "memory_access": False,
        "memory_suggestions": False,
        "memory_modifications": False
    }


# --------------------------------------------------
# PERMISSION CONFIGURATION
# --------------------------------------------------

def test_permissions_can_be_enabled_independently():
    permissions = PermissionManager()

    permissions.set_memory_access(True)

    assert permissions.memory_access_enabled is True
    assert permissions.memory_suggestions_enabled is False
    assert permissions.memory_modifications_enabled is False


def test_suggestion_permission_can_be_enabled_independently():
    permissions = PermissionManager()

    permissions.set_memory_suggestions(True)

    assert permissions.memory_access_enabled is False
    assert permissions.memory_suggestions_enabled is True
    assert permissions.memory_modifications_enabled is False


def test_modification_permission_can_be_enabled_independently():
    permissions = PermissionManager()

    permissions.set_memory_modifications(True)

    assert permissions.memory_access_enabled is False
    assert permissions.memory_suggestions_enabled is False
    assert permissions.memory_modifications_enabled is True


def test_all_permissions_can_be_enabled():
    permissions = PermissionManager()

    permissions.set_memory_access(True)
    permissions.set_memory_suggestions(True)
    permissions.set_memory_modifications(True)

    assert all(permissions.get_permissions().values())


def test_permissions_can_be_disabled_again():
    permissions = PermissionManager(
        memory_access=True,
        memory_suggestions=True,
        memory_modifications=True
    )

    permissions.set_memory_access(False)
    permissions.set_memory_suggestions(False)
    permissions.set_memory_modifications(False)

    assert not any(permissions.get_permissions().values())


def test_constructor_accepts_explicit_boolean_values():
    permissions = PermissionManager(
        memory_access=True,
        memory_suggestions=False,
        memory_modifications=True
    )

    assert permissions.get_permissions() == {
        "memory_access": True,
        "memory_suggestions": False,
        "memory_modifications": True
    }


# --------------------------------------------------
# PERMISSION CHECKS
# --------------------------------------------------

def test_can_methods_report_current_permission_state():
    permissions = PermissionManager()

    assert permissions.can_access_memory() is False
    assert permissions.can_suggest_memory() is False
    assert permissions.can_modify_memory() is False

    permissions.set_memory_access(True)
    permissions.set_memory_suggestions(True)
    permissions.set_memory_modifications(True)

    assert permissions.can_access_memory() is True
    assert permissions.can_suggest_memory() is True
    assert permissions.can_modify_memory() is True


def test_memory_access_is_required():
    permissions = PermissionManager()

    with pytest.raises(PermissionError):
        permissions.require_memory_access()


def test_memory_suggestions_are_required():
    permissions = PermissionManager()

    with pytest.raises(PermissionError):
        permissions.require_memory_suggestions()


def test_memory_modifications_are_required():
    permissions = PermissionManager()

    with pytest.raises(PermissionError):
        permissions.require_memory_modifications()


def test_enabled_permissions_pass_require_checks():
    permissions = PermissionManager(
        memory_access=True,
        memory_suggestions=True,
        memory_modifications=True
    )

    permissions.require_memory_access()
    permissions.require_memory_suggestions()
    permissions.require_memory_modifications()


def test_disabling_permission_blocks_future_access():
    permissions = PermissionManager(memory_access=True)

    permissions.require_memory_access()

    permissions.set_memory_access(False)

    with pytest.raises(PermissionError):
        permissions.require_memory_access()


# --------------------------------------------------
# INPUT VALIDATION
# --------------------------------------------------

@pytest.mark.parametrize(
    "invalid_value",
    [1, 0, "true", "false", None, [], {}]
)
def test_constructor_rejects_non_boolean_permissions(invalid_value):
    with pytest.raises(TypeError):
        PermissionManager(memory_access=invalid_value)


@pytest.mark.parametrize(
    "invalid_value",
    [1, 0, "true", "false", None, [], {}]
)
def test_setters_reject_non_boolean_values(invalid_value):
    permissions = PermissionManager()

    with pytest.raises(TypeError):
        permissions.set_memory_access(invalid_value)

    with pytest.raises(TypeError):
        permissions.set_memory_suggestions(invalid_value)

    with pytest.raises(TypeError):
        permissions.set_memory_modifications(invalid_value)


# --------------------------------------------------
# STATE ISOLATION AND RESET
# --------------------------------------------------

def test_separate_managers_have_independent_permissions():
    first = PermissionManager()
    second = PermissionManager()

    first.set_memory_access(True)

    assert first.memory_access_enabled is True
    assert second.memory_access_enabled is False


def test_get_permissions_returns_independent_snapshot():
    permissions = PermissionManager(memory_access=True)

    snapshot = permissions.get_permissions()
    snapshot["memory_access"] = False

    assert permissions.memory_access_enabled is True


def test_reset_all_disables_every_permission():
    permissions = PermissionManager(
        memory_access=True,
        memory_suggestions=True,
        memory_modifications=True
    )

    permissions.reset_all()

    assert permissions.get_permissions() == {
        "memory_access": False,
        "memory_suggestions": False,
        "memory_modifications": False
    }


def test_new_manager_starts_with_permissions_disabled():
    first = PermissionManager(memory_access=True)
    second = PermissionManager()

    assert first.memory_access_enabled is True
    assert second.memory_access_enabled is False
