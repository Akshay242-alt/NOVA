
import pytest

import core.assistant as assistant_module
from core.assistant import NOVAAssistant


@pytest.fixture
def assistant():
    return NOVAAssistant()


def test_assistant_initial_state(assistant):

    assert assistant.settings is None
    assert assistant.logger is None
    assert assistant.is_running is False


def test_successful_initialization(assistant, monkeypatch):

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

    result = assistant.initialize()

    assert result is True
    assert assistant.settings == fake_settings
    assert assistant.logger is not None
    assert assistant.is_running is True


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
    assert assistant.is_running is False


def test_shutdown(assistant):

    class FakeLogger:

        def __init__(self):
            self.shutdown_logged = False

        def info(self, message):
            self.shutdown_logged = True

    assistant.logger = FakeLogger()
    assistant.is_running = True

    assistant.shutdown()

    assert assistant.is_running is False
    assert assistant.logger.shutdown_logged is True
