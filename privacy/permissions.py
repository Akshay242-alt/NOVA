
class PermissionManager:
    """
    Manage NOVA's independent privacy permissions.

    All permissions are disabled by default and exist only in memory.
    They reset to their defaults when a new manager is created.
    """

    def __init__(
        self,
        memory_access: bool = False,
        memory_suggestions: bool = False,
        memory_modifications: bool = False
    ):
        self._validate_permission_value(memory_access)
        self._validate_permission_value(memory_suggestions)
        self._validate_permission_value(memory_modifications)

        self._memory_access = memory_access
        self._memory_suggestions = memory_suggestions
        self._memory_modifications = memory_modifications

    @staticmethod
    def _validate_permission_value(enabled: bool) -> None:
        """Accept only actual Boolean permission values."""

        if type(enabled) is not bool:
            raise TypeError("Permission value must be a Boolean.")

    @property
    def memory_access_enabled(self) -> bool:
        """Whether NOVA may retrieve and use saved memories."""
        return self._memory_access

    @property
    def memory_suggestions_enabled(self) -> bool:
        """Whether NOVA may propose new memories or updates."""
        return self._memory_suggestions

    @property
    def memory_modifications_enabled(self) -> bool:
        """Whether NOVA may perform approved memory modifications."""
        return self._memory_modifications

    def set_memory_access(self, enabled: bool) -> None:
        """Enable or disable memory retrieval and use."""

        self._validate_permission_value(enabled)
        self._memory_access = enabled

    def set_memory_suggestions(self, enabled: bool) -> None:
        """Enable or disable memory suggestions."""

        self._validate_permission_value(enabled)
        self._memory_suggestions = enabled

    def set_memory_modifications(self, enabled: bool) -> None:
        """Enable or disable memory modifications."""

        self._validate_permission_value(enabled)
        self._memory_modifications = enabled

    def can_access_memory(self) -> bool:
        """Return whether memory access is permitted."""
        return self._memory_access

    def can_suggest_memory(self) -> bool:
        """Return whether memory suggestions are permitted."""
        return self._memory_suggestions

    def can_modify_memory(self) -> bool:
        """Return whether memory modifications are permitted."""
        return self._memory_modifications

    def require_memory_access(self) -> None:
        """Raise an error if memory access is not permitted."""

        if not self._memory_access:
            raise PermissionError("Memory access permission is disabled.")

    def require_memory_suggestions(self) -> None:
        """Raise an error if memory suggestions are not permitted."""

        if not self._memory_suggestions:
            raise PermissionError(
                "Memory suggestion permission is disabled."
            )

    def require_memory_modifications(self) -> None:
        """Raise an error if memory modifications are not permitted."""

        if not self._memory_modifications:
            raise PermissionError(
                "Memory modification permission is disabled."
            )

    def get_permissions(self) -> dict[str, bool]:
        """Return a snapshot of all current permission states."""

        return {
            "memory_access": self._memory_access,
            "memory_suggestions": self._memory_suggestions,
            "memory_modifications": self._memory_modifications
        }

    def reset_all(self) -> None:
        """Disable all permissions."""

        self._memory_access = False
        self._memory_suggestions = False
        self._memory_modifications = False
