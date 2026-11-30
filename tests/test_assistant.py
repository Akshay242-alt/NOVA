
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
        "log_level": "INFO"
    }

    class FakeLogger:

        def info(self, *args, **kwargs):
            pass

        def warning(self, *args, **kwargs):
            pass

        def exception(self, *args, **kwargs):
            pass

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


def test_assistant_initial_state(assistant):

    assert assistant.state == AssistantState.CREATED
    assert assistant.is_initialized is False
    assert assistant.is_running is False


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


def test_logger_initialization_failure(assistant, monkeypatch):

    monkeypatch.setattr(
        assistant_module,
        "load_settings",
        lambda: {
            "assistant_name": "NOVA",
            "owner_name": "User",
            "mode": "development",
            "voice_enabled": False,
            "memory_enabled": False,
            "auto_git_enabled": False,
            "notifications_enabled": True,
            "log_level": "INFO"
        }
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
        "log_level": "INFO"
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

    result = assistant.initialize()

    assert result is False
    assert assistant.state == AssistantState.FAILED
    assert assistant.logger is fake_logger
    assert fake_logger.exception_called is True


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


def test_shutdown(
    assistant,
    mock_successful_initialization
):

    assistant.initialize()

    assistant.shutdown()

    assert assistant.state == AssistantState.SHUTDOWN
    assert assistant.is_initialized is False
    assert assistant.is_running is False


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
