
import logging

import pytest

import core.logger as nova_logger


@pytest.fixture
def isolated_logger(tmp_path, monkeypatch):
    """Create an isolated NOVA logger for each test."""

    monkeypatch.setattr(
        nova_logger,
        "LOG_DIR",
        tmp_path
    )

    logger = logging.getLogger("NOVA")

    # Remove existing handlers before testing
    for handler in logger.handlers[:]:
        logger.removeHandler(handler)
        handler.close()

    yield logger

    # Clean up after each test
    for handler in logger.handlers[:]:
        logger.removeHandler(handler)
        handler.close()


def test_logger_initialization(isolated_logger):

    logger = nova_logger.setup_logger("INFO")

    assert logger.name == "NOVA"
    assert logger.level == logging.INFO
    assert len(logger.handlers) == 2


def test_logger_debug_level(isolated_logger, capsys):

    logger = nova_logger.setup_logger("DEBUG")

    logger.debug("DEBUG test message")

    captured = capsys.readouterr()

    assert "DEBUG test message" in captured.err
    assert "DEBUG" in captured.err


def test_logger_error_level(isolated_logger, capsys):

    logger = nova_logger.setup_logger("ERROR")

    logger.info("This should not appear")
    logger.error("ERROR test message")

    captured = capsys.readouterr()

    assert "ERROR test message" in captured.err
    assert "This should not appear" not in captured.err


def test_logger_reinitialization(isolated_logger):

    logger = nova_logger.setup_logger("DEBUG")

    assert len(logger.handlers) == 2

    nova_logger.setup_logger("ERROR")

    assert len(logger.handlers) == 2
    assert logger.level == logging.ERROR


def test_logger_file_output(isolated_logger, tmp_path):

    logger = nova_logger.setup_logger("INFO")

    logger.info("NOVA file logging test")

    # Flush buffered log messages
    for handler in logger.handlers:
        handler.flush()

    log_file = tmp_path / "nova.log"

    assert log_file.exists()

    content = log_file.read_text(encoding="utf-8")

    assert "NOVA file logging test" in content


def test_close_logger_removes_and_closes_handlers(isolated_logger):

    logger = nova_logger.setup_logger("INFO")

    handlers = logger.handlers[:]

    assert len(handlers) == 2

    nova_logger.close_logger(logger)

    # All handlers should be removed
    assert logger.handlers == []

    # All previously attached handlers should be closed
    assert all(handler._closed for handler in handlers)


def test_close_logger_can_be_called_repeatedly(isolated_logger):

    logger = nova_logger.setup_logger("INFO")

    nova_logger.close_logger(logger)
    nova_logger.close_logger(logger)

    assert logger.handlers == []


def test_close_logger_handles_none():

    nova_logger.close_logger(None)
