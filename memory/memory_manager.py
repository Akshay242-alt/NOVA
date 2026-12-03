
from copy import deepcopy
from dataclasses import dataclass
from uuid import uuid4

from memory.memory_models import Memory
from memory.memory_storage import (
    save_memory,
    get_memory as storage_get_memory,
    update_memory,
    delete_memory,
    get_all_memories as storage_get_all_memories,
    delete_all_memories
)
from memory.memory_retrieval import (
    search_memories as retrieval_search_memories
)
from privacy.permissions import PermissionManager


@dataclass(frozen=True)
class PendingMemorySuggestion:
    """Represent a temporary new memory awaiting approval."""

    suggestion_id: str
    memory: Memory


@dataclass(frozen=True)
class PendingMemoryUpdate:
    """Represent a proposed update awaiting approval."""

    suggestion_id: str
    memory_id: int
    original_memory: Memory
    proposed_memory: Memory


@dataclass(frozen=True)
class PendingMemoryDeletion:
    """Represent a proposed deletion awaiting approval."""

    suggestion_id: str
    memory_id: int
    original_memory: Memory


@dataclass(frozen=True)
class PendingDeleteAll:
    """Represent a delete-all request awaiting confirmation."""

    confirmation_id: str
    original_memories: tuple


class MemoryManager:
    """Coordinate memory operations and enforce privacy permissions."""

    def __init__(
        self,
        permissions: PermissionManager | None = None
    ):
        """Initialize approval queues and privacy permissions."""

        if permissions is None:
            permissions = PermissionManager()

        if not isinstance(permissions, PermissionManager):
            raise TypeError(
                "permissions must be a PermissionManager instance."
            )

        self.permissions = permissions

        self._pending_suggestions = {}
        self._pending_updates = {}
        self._pending_deletions = {}
        self._pending_delete_all = {}

    @staticmethod
    def _validate_suggestion_id(suggestion_id: str):
        """Validate a pending suggestion identifier."""

        if not isinstance(suggestion_id, str):
            raise TypeError("Suggestion ID must be a string.")

        if not suggestion_id.strip():
            raise ValueError("Suggestion ID cannot be empty.")

    @staticmethod
    def _validate_memory_id(memory_id: int):
        """Validate a database memory identifier."""

        if type(memory_id) is not int or memory_id <= 0:
            raise ValueError("Memory ID must be a positive integer.")

    # --------------------------------------------------
    # PROTECTED MEMORY RETRIEVAL
    # --------------------------------------------------

    def get_memory(self, memory_id: int) -> Memory | None:
        """Retrieve one saved memory when access is permitted."""

        self.permissions.require_memory_access()
        self._validate_memory_id(memory_id)

        return storage_get_memory(memory_id)

    def get_all_memories(
        self,
        category: str | None = None
    ) -> list[Memory]:
        """Retrieve saved memories when access is permitted."""

        self.permissions.require_memory_access()

        if category is None:
            return storage_get_all_memories()

        return storage_get_all_memories(category=category)

    def search_memories(
        self,
        query: str,
        category: str | None = None,
        limit: int = 10
    ) -> list[Memory]:
        """Search saved memories when access is permitted."""

        self.permissions.require_memory_access()

        return retrieval_search_memories(
            query=query,
            category=category,
            limit=limit
        )

    # --------------------------------------------------
    # NEW MEMORY SUGGESTIONS
    # --------------------------------------------------

    def suggest_memory(
        self,
        category: str,
        content: str,
        source: str
    ) -> str:
        """Create a temporary new memory suggestion."""

        self.permissions.require_memory_suggestions()

        memory = Memory(
            category=category,
            content=content,
            source=source
        )

        suggestion_id = uuid4().hex

        suggestion = PendingMemorySuggestion(
            suggestion_id=suggestion_id,
            memory=memory
        )

        self._pending_suggestions[suggestion_id] = suggestion

        return suggestion_id

    def get_pending_suggestions(
        self
    ) -> list[PendingMemorySuggestion]:
        """Return independent copies of pending new memories."""

        self.permissions.require_memory_access()

        return deepcopy(
            list(self._pending_suggestions.values())
        )

    def approve_suggestion(
        self,
        suggestion_id: str
    ) -> Memory | None:
        """Save one specifically approved new memory."""

        self.permissions.require_memory_modifications()
        self._validate_suggestion_id(suggestion_id)

        suggestion = self._pending_suggestions.get(suggestion_id)

        if suggestion is None:
            return None

        saved_memory = save_memory(suggestion.memory)

        del self._pending_suggestions[suggestion_id]

        return saved_memory

    def reject_suggestion(
        self,
        suggestion_id: str
    ) -> bool:
        """Discard one specific pending new memory."""

        self._validate_suggestion_id(suggestion_id)

        if suggestion_id not in self._pending_suggestions:
            return False

        del self._pending_suggestions[suggestion_id]

        return True

    # --------------------------------------------------
    # MEMORY UPDATE PROPOSALS
    # --------------------------------------------------

    def suggest_memory_update(
        self,
        memory_id: int,
        content: str,
        category: str | None = None
    ) -> str | None:
        """Create a temporary proposal to update an existing memory."""

        self.permissions.require_memory_suggestions()
        self.permissions.require_memory_access()
        self._validate_memory_id(memory_id)

        original_memory = storage_get_memory(memory_id)

        if original_memory is None:
            return None

        proposed_category = (
            category
            if category is not None
            else original_memory.category
        )

        proposed_memory = Memory(
            category=proposed_category,
            content=content,
            source=original_memory.source,
            id=original_memory.id,
            created_at=original_memory.created_at,
            updated_at=original_memory.updated_at
        )

        suggestion_id = uuid4().hex

        proposal = PendingMemoryUpdate(
            suggestion_id=suggestion_id,
            memory_id=memory_id,
            original_memory=deepcopy(original_memory),
            proposed_memory=proposed_memory
        )

        self._pending_updates[suggestion_id] = proposal

        return suggestion_id

    def get_pending_updates(
        self
    ) -> list[PendingMemoryUpdate]:
        """Return independent copies of pending update proposals."""

        self.permissions.require_memory_access()

        return deepcopy(
            list(self._pending_updates.values())
        )

    def approve_update(
        self,
        suggestion_id: str
    ) -> Memory | None:
        """Apply one specifically approved memory update."""

        self.permissions.require_memory_modifications()
        self._validate_suggestion_id(suggestion_id)

        proposal = self._pending_updates.get(suggestion_id)

        if proposal is None:
            return None

        current_memory = storage_get_memory(proposal.memory_id)

        if current_memory is None:
            return None

        if current_memory != proposal.original_memory:
            return None

        updated_memory = update_memory(
            memory_id=proposal.memory_id,
            content=proposal.proposed_memory.content,
            category=proposal.proposed_memory.category
        )

        if updated_memory is None:
            return None

        del self._pending_updates[suggestion_id]

        return updated_memory

    def reject_update(
        self,
        suggestion_id: str
    ) -> bool:
        """Discard one specific pending update proposal."""

        self._validate_suggestion_id(suggestion_id)

        if suggestion_id not in self._pending_updates:
            return False

        del self._pending_updates[suggestion_id]

        return True

    # --------------------------------------------------
    # INDIVIDUAL MEMORY DELETION
    # --------------------------------------------------

    def suggest_memory_deletion(
        self,
        memory_id: int
    ) -> str | None:
        """Create a temporary proposal to delete one memory."""

        self.permissions.require_memory_suggestions()
        self.permissions.require_memory_access()
        self._validate_memory_id(memory_id)

        original_memory = storage_get_memory(memory_id)

        if original_memory is None:
            return None

        suggestion_id = uuid4().hex

        proposal = PendingMemoryDeletion(
            suggestion_id=suggestion_id,
            memory_id=memory_id,
            original_memory=deepcopy(original_memory)
        )

        self._pending_deletions[suggestion_id] = proposal

        return suggestion_id

    def get_pending_deletions(
        self
    ) -> list[PendingMemoryDeletion]:
        """Return independent copies of deletion proposals."""

        self.permissions.require_memory_access()

        return deepcopy(
            list(self._pending_deletions.values())
        )

    def approve_deletion(
        self,
        suggestion_id: str
    ) -> bool | None:
        """Delete one memory after checking its approval proposal."""

        self.permissions.require_memory_modifications()
        self._validate_suggestion_id(suggestion_id)

        proposal = self._pending_deletions.get(suggestion_id)

        if proposal is None:
            return None

        current_memory = storage_get_memory(proposal.memory_id)

        if current_memory is None:
            return None

        if current_memory != proposal.original_memory:
            return None

        deleted = delete_memory(proposal.memory_id)

        if not deleted:
            return None

        del self._pending_deletions[suggestion_id]

        return True

    def reject_deletion(
        self,
        suggestion_id: str
    ) -> bool:
        """Reject and discard one deletion proposal."""

        self._validate_suggestion_id(suggestion_id)

        if suggestion_id not in self._pending_deletions:
            return False

        del self._pending_deletions[suggestion_id]

        return True

    def cancel_deletion(
        self,
        suggestion_id: str
    ) -> bool:
        """Cancel and withdraw one pending deletion proposal."""

        self._validate_suggestion_id(suggestion_id)

        if suggestion_id not in self._pending_deletions:
            return False

        del self._pending_deletions[suggestion_id]

        return True

    # --------------------------------------------------
    # DELETE ALL MEMORIES
    # --------------------------------------------------

    def request_delete_all(self) -> str | None:
        """Create a separate confirmation request for deleting all memories."""

        self.permissions.require_memory_suggestions()
        self.permissions.require_memory_access()

        current_memories = storage_get_all_memories()

        if not current_memories:
            return None

        confirmation_id = uuid4().hex

        request = PendingDeleteAll(
            confirmation_id=confirmation_id,
            original_memories=tuple(
                deepcopy(current_memories)
            )
        )

        self._pending_delete_all[confirmation_id] = request

        return confirmation_id

    def get_pending_delete_all(
        self
    ) -> list[PendingDeleteAll]:
        """Return independent copies of delete-all requests."""

        self.permissions.require_memory_access()

        return deepcopy(
            list(self._pending_delete_all.values())
        )

    def confirm_delete_all(
        self,
        confirmation_id: str
    ) -> int | None:
        """Delete all memories after explicit confirmation."""

        self.permissions.require_memory_modifications()
        self._validate_suggestion_id(confirmation_id)

        request = self._pending_delete_all.get(confirmation_id)

        if request is None:
            return None

        current_memories = storage_get_all_memories()

        if current_memories != list(request.original_memories):
            return None

        deleted_count = delete_all_memories()

        del self._pending_delete_all[confirmation_id]

        return deleted_count

    def cancel_delete_all(
        self,
        confirmation_id: str
    ) -> bool:
        """Cancel a pending delete-all confirmation request."""

        self._validate_suggestion_id(confirmation_id)

        if confirmation_id not in self._pending_delete_all:
            return False

        del self._pending_delete_all[confirmation_id]

        return True