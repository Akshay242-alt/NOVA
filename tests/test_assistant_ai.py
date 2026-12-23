
import pytest

import core.assistant as assistant_module

from core.assistant import NOVAAssistant, AssistantState


@pytest.fixture
def fake_settings():

    return {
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

    instances = []
    cleanup_order = []

    def __init__(self, settings):

        self.settings = settings
        self.is_initialized = False
        self.is_closed = False
        self.active_provider_name = None

        self.initialize_called = False
        self.close_called = False

        FakeAIClient.instances.append(self)

    def initialize(self):

        self.initialize_called = True
        self.is_initialized = True
        self.active_provider_name = "mock"

        return True

    def close(self):

        self.close_called = True
        self.is_closed = True
        self.is_initialized = False

        FakeAIClient.cleanup_order.append("ai_client")


class FakeConversationEngine:

    instances = []
    cleanup_order = []

    def __init__(self, ai_client, memory_manager=None):

        self.ai_client = ai_client
        self.memory_manager = memory_manager

        self.is_closed = False
        self.close_called = False

        FakeConversationEngine.instances.append(self)

    def close(self):

        self.close_called = True
        self.is_closed = True

        FakeConversationEngine.cleanup_order.append(
            "conversation_engine"
        )


@pytest.fixture
def configured_assistant(monkeypatch, fake_settings):

    FakeAIClient.instances.clear()
    FakeAIClient.cleanup_order.clear()

    FakeConversationEngine.instances.clear()
    FakeConversationEngine.cleanup_order.clear()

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
        "close_logger",
        lambda logger: None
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


def test_ai_client_is_created_during_startup(configured_assistant):

    assert configured_assistant.initialize() is True

    assert len(FakeAIClient.instances) == 1

    ai_client = FakeAIClient.instances[0]

    assert ai_client.settings["ai_provider"] == "mock"
    assert ai_client.initialize_called is True
    assert ai_client.is_initialized is True
    assert configured_assistant.ai_client is ai_client


def test_conversation_engine_is_created_during_startup(
    configured_assistant
):

    assert configured_assistant.initialize() is True

    assert len(FakeConversationEngine.instances) == 1

    engine = FakeConversationEngine.instances[0]

    assert configured_assistant.conversation_engine is engine
    assert engine.is_closed is False


def test_conversation_engine_receives_ai_client(
    configured_assistant
):

    assert configured_assistant.initialize() is True

    engine = configured_assistant.conversation_engine

    assert engine.ai_client is configured_assistant.ai_client


def test_conversation_engine_receives_memory_manager(
    configured_assistant
):

    assert configured_assistant.initialize() is True

    engine = configured_assistant.conversation_engine

    assert engine.memory_manager is configured_assistant.memory_manager
    assert engine.memory_manager is not None


def test_conversation_engine_initializes_after_ai_client(
    configured_assistant,
    monkeypatch
):

    initialization_order = []

    class TrackingAIClient(FakeAIClient):

        def initialize(self):

            initialization_order.append("ai")
            return super().initialize()

    class TrackingConversationEngine(FakeConversationEngine):

        def __init__(self, ai_client, memory_manager=None):

            initialization_order.append("conversation")
            super().__init__(ai_client, memory_manager)

    monkeypatch.setattr(
        assistant_module,
        "AIClient",
        TrackingAIClient
    )

    monkeypatch.setattr(
        assistant_module,
        "ConversationEngine",
        TrackingConversationEngine
    )

    assert configured_assistant.initialize() is True

    assert initialization_order == [
        "ai",
        "conversation"
    ]


def test_database_and_memory_initialize_before_conversation_engine(
    configured_assistant,
    monkeypatch
):

    initialization_order = []

    class TrackingAIClient(FakeAIClient):

        def initialize(self):

            initialization_order.append("ai")
            return super().initialize()

    class TrackingConversationEngine(FakeConversationEngine):

        def __init__(self, ai_client, memory_manager=None):

            initialization_order.append("conversation")
            super().__init__(ai_client, memory_manager)

    def initialize_database():

        initialization_order.append("database")
        return "test-memory.db"

    class TrackingPermissionManager(
        assistant_module.PermissionManager
    ):

        def __init__(self):

            initialization_order.append("permissions")
            super().__init__()

    class TrackingMemoryManager(
        assistant_module.MemoryManager
    ):

        def __init__(self, permissions):

            initialization_order.append("memory_manager")
            super().__init__(permissions=permissions)

    monkeypatch.setattr(
        assistant_module,
        "AIClient",
        TrackingAIClient
    )

    monkeypatch.setattr(
        assistant_module,
        "ConversationEngine",
        TrackingConversationEngine
    )

    monkeypatch.setattr(
        assistant_module,
        "initialize_database",
        initialize_database
    )

    monkeypatch.setattr(
        assistant_module,
        "PermissionManager",
        TrackingPermissionManager
    )

    monkeypatch.setattr(
        assistant_module,
        "MemoryManager",
        TrackingMemoryManager
    )

    assert configured_assistant.initialize() is True

    assert initialization_order == [
        "ai",
        "database",
        "permissions",
        "memory_manager",
        "conversation"
    ]


def test_ai_client_is_closed_during_shutdown(configured_assistant):

    assert configured_assistant.initialize() is True

    ai_client = configured_assistant.ai_client

    configured_assistant.shutdown()

    assert ai_client.close_called is True
    assert ai_client.is_closed is True
    assert configured_assistant.ai_client is None


def test_conversation_engine_is_closed_during_shutdown(
    configured_assistant
):

    assert configured_assistant.initialize() is True

    engine = configured_assistant.conversation_engine

    configured_assistant.shutdown()

    assert engine.close_called is True
    assert engine.is_closed is True
    assert configured_assistant.conversation_engine is None


def test_conversation_engine_closes_before_ai_client(
    configured_assistant
):

    assert configured_assistant.initialize() is True

    shared_cleanup_order = []

    FakeConversationEngine.cleanup_order = shared_cleanup_order
    FakeAIClient.cleanup_order = shared_cleanup_order

    configured_assistant.shutdown()

    assert shared_cleanup_order == [
        "conversation_engine",
        "ai_client"
    ]


def test_ai_initialization_failure_prevents_startup(
    configured_assistant,
    monkeypatch
):

    class FailingAIClient(FakeAIClient):

        def initialize(self):

            self.initialize_called = True

            raise RuntimeError(
                "Simulated AI initialization failure"
            )

    monkeypatch.setattr(
        assistant_module,
        "AIClient",
        FailingAIClient
    )

    assert configured_assistant.initialize() is False

    assert configured_assistant.state == AssistantState.FAILED
    assert configured_assistant.is_initialized is False
    assert configured_assistant.ai_client is None
    assert configured_assistant.conversation_engine is None


def test_database_failure_prevents_conversation_engine_creation(
    configured_assistant,
    monkeypatch
):

    def fail_database():

        raise OSError(
            "Simulated database initialization failure"
        )

    monkeypatch.setattr(
        assistant_module,
        "initialize_database",
        fail_database
    )

    assert configured_assistant.initialize() is False

    assert len(FakeAIClient.instances) == 1
    assert len(FakeConversationEngine.instances) == 0

    ai_client = FakeAIClient.instances[0]

    assert ai_client.initialize_called is True
    assert ai_client.close_called is True

    assert configured_assistant.ai_client is None
    assert configured_assistant.conversation_engine is None
    assert configured_assistant.memory_manager is None
    assert configured_assistant.permission_manager is None


def test_ai_client_is_closed_when_startup_is_interrupted(
    configured_assistant,
    monkeypatch
):

    class InterruptingAIClient(FakeAIClient):

        def initialize(self):

            self.initialize_called = True
            self.is_initialized = True

            raise KeyboardInterrupt

    monkeypatch.setattr(
        assistant_module,
        "AIClient",
        InterruptingAIClient
    )

    with pytest.raises(KeyboardInterrupt):
        configured_assistant.initialize()

    assert configured_assistant.state == AssistantState.CANCELLED
    assert len(FakeAIClient.instances) == 1

    ai_client = FakeAIClient.instances[0]

    assert ai_client.close_called is True
    assert configured_assistant.ai_client is None
    assert configured_assistant.conversation_engine is None


def test_conversation_engine_is_closed_when_startup_is_interrupted(
    configured_assistant,
    monkeypatch
):

    class InterruptingConversationEngine(FakeConversationEngine):

        def __init__(self, ai_client, memory_manager=None):

            super().__init__(ai_client, memory_manager)

            raise KeyboardInterrupt

    monkeypatch.setattr(
        assistant_module,
        "ConversationEngine",
        InterruptingConversationEngine
    )

    with pytest.raises(KeyboardInterrupt):
        configured_assistant.initialize()

    assert configured_assistant.state == AssistantState.CANCELLED

    assert len(FakeAIClient.instances) == 1
    assert FakeAIClient.instances[0].close_called is True

    assert len(FakeConversationEngine.instances) == 1
    assert configured_assistant.ai_client is None
    assert configured_assistant.conversation_engine is None


def test_shutdown_continues_when_ai_client_close_fails(
    configured_assistant,
    monkeypatch
):

    assert configured_assistant.initialize() is True

    def fail_close():

        raise RuntimeError(
            "Simulated AI cleanup failure"
        )

    monkeypatch.setattr(
        configured_assistant.ai_client,
        "close",
        fail_close
    )

    configured_assistant.shutdown()

    assert configured_assistant.ai_client is None
    assert configured_assistant.conversation_engine is None
    assert configured_assistant.memory_manager is None
    assert configured_assistant.permission_manager is None
    assert configured_assistant.state == AssistantState.SHUTDOWN
