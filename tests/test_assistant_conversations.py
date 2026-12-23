
import pytest
from unittest.mock import Mock

from core.assistant import NOVAAssistant, AssistantState


@pytest.fixture
def assistant_with_engine():
    """Create an initialized assistant with a mock conversation engine."""

    assistant = NOVAAssistant()
    assistant.state = AssistantState.INITIALIZED
    assistant.conversation_engine = Mock()

    return assistant


def test_create_conversation(assistant_with_engine):

    assistant = assistant_with_engine

    assistant.create_conversation(
        title="Python Learning",
        system_prompt="You are a Python tutor."
    )

    assistant.conversation_engine.create_session.assert_called_once_with(
        title="Python Learning",
        system_prompt="You are a Python tutor."
    )


def test_get_active_conversation(assistant_with_engine):

    assistant = assistant_with_engine

    assistant.get_active_conversation()

    assistant.conversation_engine.get_active_session.assert_called_once()


def test_list_conversations(assistant_with_engine):

    assistant = assistant_with_engine

    assistant.list_conversations()

    assistant.conversation_engine.list_sessions.assert_called_once()


def test_switch_conversation(assistant_with_engine):

    assistant = assistant_with_engine

    assistant.switch_conversation("session-123")

    assistant.conversation_engine.switch_session.assert_called_once_with(
        "session-123"
    )


def test_close_conversation(assistant_with_engine):

    assistant = assistant_with_engine

    assistant.close_conversation("session-123")

    assistant.conversation_engine.close_session.assert_called_once_with(
        "session-123"
    )


def test_send_message(assistant_with_engine):

    assistant = assistant_with_engine

    assistant.send_message(
        "Hello NOVA",
        session_id="session-123"
    )

    assistant.conversation_engine.process_session_message.assert_called_once_with(
        "Hello NOVA",
        session_id="session-123"
    )


def test_clear_conversation(assistant_with_engine):

    assistant = assistant_with_engine

    assistant.clear_conversation("session-123")

    assistant.conversation_engine.clear_session.assert_called_once_with(
        "session-123"
    )


def test_rename_conversation(assistant_with_engine):

    assistant = assistant_with_engine

    assistant.rename_conversation(
        "session-123",
        "New title"
    )

    assistant.conversation_engine.rename_session.assert_called_once_with(
        "session-123",
        "New title"
    )


def test_save_conversation(assistant_with_engine):

    assistant = assistant_with_engine

    assistant.save_conversation("session-123")

    assistant.conversation_engine.save_session.assert_called_once_with(
        "session-123"
    )


def test_restore_conversation(assistant_with_engine):

    assistant = assistant_with_engine

    assistant.restore_conversation("saved-123")

    assistant.conversation_engine.restore_saved_conversation.assert_called_once_with(
        "saved-123"
    )


def test_list_saved_conversations(assistant_with_engine):

    assistant = assistant_with_engine

    assistant.list_saved_conversations()

    assistant.conversation_engine.list_saved_conversations.assert_called_once()


def test_delete_saved_conversation(assistant_with_engine):

    assistant = assistant_with_engine

    assistant.delete_saved_conversation("saved-123")

    assistant.conversation_engine.delete_saved_conversation.assert_called_once_with(
        "saved-123"
    )


@pytest.mark.parametrize(
    "method_name,args",
    [
        ("create_conversation", ()),
        ("get_active_conversation", ()),
        ("list_conversations", ()),
        ("switch_conversation", ("session-123",)),
        ("close_conversation", ("session-123",)),
        ("send_message", ("Hello NOVA",)),
        ("clear_conversation", ()),
        ("rename_conversation", ("session-123", "New title")),
        ("save_conversation", ()),
        ("restore_conversation", ("saved-123",)),
        ("list_saved_conversations", ()),
        ("delete_saved_conversation", ("saved-123",)),
    ]
)
def test_conversation_operations_require_initialized_assistant(
    method_name,
    args
):

    assistant = NOVAAssistant()

    method = getattr(assistant, method_name)

    with pytest.raises(RuntimeError):
        method(*args)


def test_conversation_operations_fail_after_shutdown(
    assistant_with_engine
):

    assistant = assistant_with_engine

    assistant.state = AssistantState.SHUTDOWN

    with pytest.raises(RuntimeError):
        assistant.create_conversation()
