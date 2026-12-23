
import pytest

import core.assistant as assistant_module
from core.assistant import NOVAAssistant, AssistantState


@pytest.fixture
def assistant():
    return NOVAAssistant()


@pytest.fixture
def mock_successful_initialization(monkeypatch):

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

    monkeypatch.setattr(
        assistant_module,
        "close_logger",
        lambda logger: None
    )


def test_assistant_initial_state(assistant):

    assert assistant.state == AssistantState.CREATED
    assert assistant.is_initialized is False
    assert assistant.is_running is False
    assert assistant.ai_client is None
    assert assistant.conversation_engine is None


def test_successful_initialization(
    assistant,
    mock_successful_initialization
):

    result = assistant.initialize()

    assert result is True
    assert assistant.state == AssistantState.INITIALIZED
    assert assistant.is_initialized is True
    assert assistant.is_running is True
    assert assistant.settings is not None
    assert assistant.logger is not None

    assert assistant.ai_client is not None
    assert assistant.ai_client.is_initialized is True
    assert assistant.ai_client.active_provider_name == "mock"

    assert assistant.conversation_engine is not None
    assert assistant.conversation_engine.ai_client is assistant.ai_client
    assert assistant.conversation_engine.memory_manager is assistant.memory_manager
    assert assistant.conversation_engine.is_closed is False


def test_duplicate_initialization(
    assistant,
    mock_successful_initialization
):

    assistant.initialize()

    with pytest.raises(RuntimeError, match="Cannot initialize NOVA"):
        assistant.initialize()


def test_initialization_failure(assistant, monkeypatch):

    def raise_error():
        raise ValueError("Configuration error")

    monkeypatch.setattr(
        assistant_module,
        "load_settings",
        raise_error
    )

    result = assistant.initialize()

    assert result is False
    assert assistant.state == AssistantState.FAILED
    assert assistant.is_initialized is False
    assert assistant.is_running is False
    assert assistant.ai_client is None
    assert assistant.conversation_engine is None


def test_logger_initialization_failure(assistant, monkeypatch):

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

    monkeypatch.setattr(
        assistant_module,
        "load_settings",
        lambda: fake_settings
    )

    monkeypatch.setattr(
        assistant_module,
        "setup_logger",
        lambda level: (_ for _ in ()).throw(
            OSError("Logger initialization failed")
        )
    )

    result = assistant.initialize()

    assert result is False
    assert assistant.state == AssistantState.FAILED
    assert assistant.logger is None
    assert assistant.is_initialized is False
    assert assistant.ai_client is None
    assert assistant.conversation_engine is None


def test_unexpected_error_after_logger_initialization(
    assistant,
    monkeypatch
):

    class FakeLogger:

        def info(self, *args, **kwargs):
            raise RuntimeError("Simulated diagnostic failure")

        def exception(self, *args, **kwargs):
            self.exception_called = True

    fake_logger = FakeLogger()
    fake_logger.exception_called = False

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
        "AIClient",
        lambda settings: pytest.fail(
            "AI Client should not initialize after logger failure."
        )
    )

    monkeypatch.setattr(
        assistant_module,
        "close_logger",
        lambda logger: None
    )

    result = assistant.initialize()

    assert result is False
    assert assistant.state == AssistantState.FAILED
    assert assistant.logger is fake_logger
    assert fake_logger.exception_called is True
    assert assistant.ai_client is None
    assert assistant.conversation_engine is None


def test_initialization_interrupted(assistant, monkeypatch):

    def interrupt_initialization():
        raise KeyboardInterrupt

    monkeypatch.setattr(
        assistant_module,
        "load_settings",
        interrupt_initialization
    )

    with pytest.raises(KeyboardInterrupt):
        assistant.initialize()

    assert assistant.state == AssistantState.CANCELLED
    assert assistant.is_initialized is False
    assert assistant.is_running is False
    assert assistant.ai_client is None
    assert assistant.conversation_engine is None


def test_shutdown(
    assistant,
    mock_successful_initialization
):

    assistant.initialize()

    engine = assistant.conversation_engine

    assistant.shutdown()

    assert assistant.state == AssistantState.SHUTDOWN
    assert assistant.is_initialized is False
    assert assistant.is_running is False
    assert assistant.ai_client is None
    assert assistant.conversation_engine is None
    assert engine.is_closed is True


def test_shutdown_before_initialization(assistant):

    with pytest.raises(RuntimeError, match="Cannot shut down NOVA"):
        assistant.shutdown()


def test_repeated_shutdown(
    assistant,
    mock_successful_initialization
):

    assistant.initialize()

    assistant.shutdown()
    assistant.shutdown()

    assert assistant.state == AssistantState.SHUTDOWN
    assert assistant.ai_client is None
    assert assistant.conversation_engine is None


def test_shutdown_when_logger_fails(
    assistant,
    mock_successful_initialization,
    monkeypatch
):

    assistant.initialize()

    def raise_logging_error(*args, **kwargs):
        raise OSError("Simulated shutdown logging failure")

    monkeypatch.setattr(
        assistant.logger,
        "info",
        raise_logging_error
    )

    assistant.shutdown()

    assert assistant.state == AssistantState.SHUTDOWN
    assert assistant.is_initialized is False
    assert assistant.is_running is False
    assert assistant.ai_client is None
    assert assistant.conversation_engine is None
