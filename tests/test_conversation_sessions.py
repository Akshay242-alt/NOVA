
import pytest
from unittest.mock import MagicMock

from ai.ai_client import AIClient
from ai.conversation_engine import ConversationEngine
from ai.conversation_models import ConversationSession


@pytest.fixture
def engine():
    ai_client = MagicMock(spec=AIClient)
    return ConversationEngine(ai_client)


# ------------------------------------------
# Session creation tests
# ------------------------------------------

def test_create_session(engine):
    session = engine.create_session()

    assert isinstance(session, ConversationSession)
    assert session.session_id
    assert engine.get_active_session() is session


def test_create_multiple_independent_sessions(engine):
    first = engine.create_session()
    second = engine.create_session()

    assert first.session_id != second.session_id
    assert first is not second
    assert len(engine.list_sessions()) == 2


def test_create_session_with_title_and_system_prompt(engine):
    session = engine.create_session(
        title="Python Learning",
        system_prompt="You are a Python tutor."
    )

    assert session.title == "Python Learning"
    assert session.system_prompt == "You are a Python tutor."


def test_create_session_rejects_invalid_title(engine):
    with pytest.raises(TypeError):
        engine.create_session(title=123)


def test_create_session_rejects_empty_title(engine):
    with pytest.raises(ValueError):
        engine.create_session(title="   ")


def test_create_session_rejects_invalid_system_prompt(engine):
    with pytest.raises(TypeError):
        engine.create_session(system_prompt=123)


def test_create_session_rejects_empty_system_prompt(engine):
    with pytest.raises(ValueError):
        engine.create_session(system_prompt="   ")


# ------------------------------------------
# Session retrieval tests
# ------------------------------------------

def test_get_session(engine):
    session = engine.create_session()

    assert engine.get_session(session.session_id) is session


def test_get_session_returns_none_for_unknown_id(engine):
    assert engine.get_session("unknown-session") is None


def test_get_session_rejects_invalid_id(engine):
    with pytest.raises(TypeError):
        engine.get_session(123)


# ------------------------------------------
# Active session tests
# ------------------------------------------

def test_switch_session(engine):
    first = engine.create_session()
    second = engine.create_session()

    result = engine.switch_session(first.session_id)

    assert result is first
    assert engine.get_active_session() is first


def test_switch_session_rejects_unknown_id(engine):
    with pytest.raises(KeyError):
        engine.switch_session("unknown-session")


def test_get_active_session_without_sessions(engine):
    assert engine.get_active_session() is None


def test_list_sessions(engine):
    first = engine.create_session()
    second = engine.create_session()

    sessions = engine.list_sessions()

    assert len(sessions) == 2
    assert first in sessions
    assert second in sessions


# ------------------------------------------
# Session closing tests
# ------------------------------------------

def test_close_session(engine):
    first = engine.create_session()
    second = engine.create_session()

    result = engine.close_session(first.session_id)

    assert result is True
    assert engine.get_session(first.session_id) is None
    assert engine.get_active_session() is second


def test_close_active_session(engine):
    first = engine.create_session()

    result = engine.close_session(first.session_id)

    assert result is True
    assert engine.get_active_session() is None


def test_close_unknown_session(engine):
    assert engine.close_session("unknown-session") is False


def test_close_session_rejects_invalid_id(engine):
    with pytest.raises(TypeError):
        engine.close_session(123)


# ------------------------------------------
# Engine lifecycle tests
# ------------------------------------------

def test_session_operations_reject_closed_engine(engine):
    engine.close()

    with pytest.raises(RuntimeError):
        engine.create_session()

    with pytest.raises(RuntimeError):
        engine.get_session("session-001")

    with pytest.raises(RuntimeError):
        engine.switch_session("session-001")

    with pytest.raises(RuntimeError):
        engine.list_sessions()

    with pytest.raises(RuntimeError):
        engine.get_active_session()

    with pytest.raises(RuntimeError):
        engine.close_session("session-001")


def test_closing_engine_discards_active_sessions(engine):
    engine.create_session()

    engine.close()

    assert engine.is_closed is True
    assert engine._sessions == {}
    assert engine._active_session_id is None


def test_session_manager_does_not_close_ai_client(engine):
    engine.create_session()

    engine.close()

    engine.ai_client.close.assert_not_called()
