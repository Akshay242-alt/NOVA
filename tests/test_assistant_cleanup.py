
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

    def __init__(self, interrupt_on_info=False):
        self.interrupt_on_info = interrupt_on_info

    def info(self, *args, **kwargs):

        if self.interrupt_on_info:
            raise KeyboardInterrupt

    def warning(self, *args, **kwargs):
        pass

    def exception(self, *args, **kwargs):
        pass


class FakeConversationEngine:

    def __init__(self, ai_client, memory_manager=None):
        self.ai_client = ai_client
        self.memory_manager = memory_manager
        self.is_closed = False
        self.close_called = False

    def close(self):
        self.close_called = True
        self.is_closed = True


@pytest.fixture
def mock_ai_client(monkeypatch):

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


def test_shutdown_calls_close_logger(
    monkeypatch,
    fake_settings,
    mock_ai_client
):

    fake_logger = FakeLogger()
    cleanup_calls = []

    monkeypatch.setattr(
        assistant_module,
        "load_settings",
        lambda: fake_settings
    )

    monkeypatch.setattr(
        assistant_module,
        "setup_logger",
        lambda level: fake_logger
    )

    monkeypatch.setattr(
        assistant_module,
        "close_logger",
        lambda logger: cleanup_calls.append(logger)
    )

    assistant = NOVAAssistant()

    assert assistant.initialize() is True

    assistant.shutdown()

    assert assistant.state == AssistantState.SHUTDOWN
    assert assistant.ai_client is None
    assert assistant.conversation_engine is None
    assert cleanup_calls == [fake_logger]


def test_interrupted_initialization_closes_logger(
    monkeypatch,
    fake_settings,
    mock_ai_client
):

    fake_logger = FakeLogger(interrupt_on_info=True)
    cleanup_calls = []

    monkeypatch.setattr(
        assistant_module,
        "load_settings",
        lambda: fake_settings
    )

    monkeypatch.setattr(
        assistant_module,
        "setup_logger",
        lambda level: fake_logger
    )

    monkeypatch.setattr(
        assistant_module,
        "close_logger",
        lambda logger: cleanup_calls.append(logger)
    )

    assistant = NOVAAssistant()

    with pytest.raises(KeyboardInterrupt):
        assistant.initialize()

    assert assistant.state == AssistantState.CANCELLED
    assert assistant.ai_client is None
    assert assistant.conversation_engine is None
    assert cleanup_calls == [fake_logger]


def test_startup_failure_closes_logger(
    monkeypatch,
    fake_settings,
    mock_ai_client
):

    fake_logger = FakeLogger()
    cleanup_calls = []

    def fail_during_startup(*args, **kwargs):
        raise RuntimeError("Simulated startup failure")

    monkeypatch.setattr(
        assistant_module,
        "load_settings",
        lambda: fake_settings
    )

    monkeypatch.setattr(
        assistant_module,
        "setup_logger",
        lambda level: fake_logger
    )

    monkeypatch.setattr(
        fake_logger,
        "info",
        fail_during_startup
    )

    monkeypatch.setattr(
        assistant_module,
        "close_logger",
        lambda logger: cleanup_calls.append(logger)
    )

    assistant = NOVAAssistant()

    result = assistant.initialize()

    assert result is False
    assert assistant.state == AssistantState.FAILED
    assert assistant.ai_client is None
    assert assistant.conversation_engine is None
    assert cleanup_calls == [fake_logger]
