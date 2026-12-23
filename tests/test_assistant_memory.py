
import pytest

import core.assistant as assistant_module

from core.assistant import NOVAAssistant, AssistantState
from memory.memory_manager import MemoryManager
from privacy.permissions import PermissionManager


@pytest.fixture
def assistant(monkeypatch):

    fake_settings = {
        "assistant_name": "NOVA",
        "owner_name": "User",
        "mode": "development",
        "voice_enabled": False,
        "memory_enabled": False,
        "auto_git_enabled": False,
        "notifications_enabled": True,
        "log_level": "INFO",
        "ai_provider": "mock",
        "ai_model": "gpt-4.1-mini"
    }

    class FakeLogger:

        def info(self, *args, **kwargs):
            pass

        def warning(self, *args, **kwargs):
            pass

        def exception(self, *args, **kwargs):
            pass

    class FakeAIClient:

        def __init__(self, settings):
            self.settings = settings
            self.is_initialized = False
            self.is_closed = False
            self.active_provider_name = None

        def initialize(self):
            self.is_initialized = True
            self.active_provider_name = "mock"
            return True

        def close(self):
            self.is_closed = True
            self.is_initialized = False

    class FakeConversationEngine:

        def __init__(self, ai_client, memory_manager=None):
            self.ai_client = ai_client
            self.memory_manager = memory_manager
            self.is_closed = False

        def close(self):
            self.is_closed = True

    monkeypatch.setattr(
        assistant_module,
        "load_settings",
        lambda: fake_settings
    )

    monkeypatch.setattr(
        assistant_module,
        "setup_logger",
        lambda level: FakeLogger()
    )

    monkeypatch.setattr(
        assistant_module,
        "AIClient",
        FakeAIClient
    )

    monkeypatch.setattr(
        assistant_module,
        "ConversationEngine",
        FakeConversationEngine
    )

    monkeypatch.setattr(
        assistant_module,
        "initialize_database",
        lambda: "test-memory.db"
    )

    return NOVAAssistant()


def test_memory_components_are_created_during_startup(assistant):

    assert assistant.initialize() is True

    assert isinstance(
        assistant.permission_manager,
        PermissionManager
    )

    assert isinstance(
        assistant.memory_manager,
        MemoryManager
    )

    assert assistant.conversation_engine is not None
    assert assistant.conversation_engine.is_closed is False

    assert (
        assistant.conversation_engine.memory_manager
        is assistant.memory_manager
    )


def test_memory_manager_uses_assistants_permissions(assistant):

    assistant.initialize()

    assert (
        assistant.memory_manager.permissions
        is assistant.permission_manager
    )


def test_all_memory_permissions_start_disabled(assistant):

    assistant.initialize()

    assert assistant.permission_manager.get_permissions() == {
        "memory_access": False,
        "memory_suggestions": False,
        "memory_modifications": False
    }


def test_database_initialization_failure_prevents_startup(
    assistant,
    monkeypatch
):

    def raise_database_error():
        raise OSError("Database initialization failed")

    monkeypatch.setattr(
        assistant_module,
        "initialize_database",
        raise_database_error
    )

    result = assistant.initialize()

    assert result is False
    assert assistant.state == AssistantState.FAILED
    assert assistant.memory_manager is None
    assert assistant.permission_manager is None
    assert assistant.ai_client is None
    assert assistant.conversation_engine is None


def test_pending_suggestions_are_discarded_on_shutdown(assistant):

    assistant.initialize()

    assistant.permission_manager.set_memory_suggestions(True)

    suggestion_id = assistant.memory_manager.suggest_memory(
        category="profile",
        content="Learning Python.",
        source="test"
    )

    assert suggestion_id
    assert len(assistant.memory_manager._pending_suggestions) == 1

    engine = assistant.conversation_engine

    assistant.shutdown()

    assert assistant.state == AssistantState.SHUTDOWN
    assert assistant.memory_manager is None
    assert assistant.permission_manager is None
    assert assistant.ai_client is None
    assert assistant.conversation_engine is None
    assert engine.is_closed is True


def test_shutdown_releases_memory_components(assistant):

    assistant.initialize()

    engine = assistant.conversation_engine

    assistant.shutdown()

    assert assistant.memory_manager is None
    assert assistant.permission_manager is None
    assert assistant.ai_client is None
    assert assistant.conversation_engine is None
    assert engine.is_closed is True
    assert assistant.state == AssistantState.SHUTDOWN


def test_startup_failure_does_not_leave_memory_components(
    assistant,
    monkeypatch
):

    def raise_database_error():
        raise RuntimeError("Simulated database failure")

    monkeypatch.setattr(
        assistant_module,
        "initialize_database",
        raise_database_error
    )

    assert assistant.initialize() is False

    assert assistant.memory_manager is None
    assert assistant.permission_manager is None
    assert assistant.ai_client is None
    assert assistant.conversation_engine is None
