
from dataclasses import dataclass, field
from datetime import datetime, timezone


VALID_MESSAGE_ROLES = {
    "user",
    "assistant"
}


@dataclass
class ConversationMessage:
    """Represent one message in a NOVA conversation."""

    role: str
    content: str

    timestamp: str | None = None

    def __post_init__(self):
        """Validate message fields."""

        if not isinstance(self.role, str):
            raise TypeError("Message role must be a string.")

        if not isinstance(self.content, str):
            raise TypeError("Message content must be a string.")

        self.role = self.role.strip().lower()
        self.content = self.content.strip()

        if self.role not in VALID_MESSAGE_ROLES:
            raise ValueError(
                f"Invalid conversation message role: {self.role}"
            )

        if not self.content:
            raise ValueError("Message content cannot be empty.")

        if self.timestamp is not None:
            if not isinstance(self.timestamp, str):
                raise TypeError(
                    "Message timestamp must be a string or None."
                )

        if self.timestamp is None:
            self.timestamp = self.current_timestamp()

    @staticmethod
    def current_timestamp():
        """Return the current UTC timestamp."""

        return datetime.now(timezone.utc).isoformat()


@dataclass
class ConversationSession:
    """Represent an active NOVA conversation session."""

    session_id: str

    title: str = "New conversation"
    system_prompt: str | None = None

    messages: list[ConversationMessage] = field(
        default_factory=list
    )

    created_at: str | None = None
    updated_at: str | None = None

    def __post_init__(self):
        """Validate conversation session fields."""

        if not isinstance(self.session_id, str):
            raise TypeError("Session ID must be a string.")

        self.session_id = self.session_id.strip()

        if not self.session_id:
            raise ValueError("Session ID cannot be empty.")

        if not isinstance(self.title, str):
            raise TypeError("Conversation title must be a string.")

        self.title = self.title.strip()

        if not self.title:
            raise ValueError("Conversation title cannot be empty.")

        if self.system_prompt is not None:
            if not isinstance(self.system_prompt, str):
                raise TypeError(
                    "System prompt must be a string or None."
                )

            self.system_prompt = self.system_prompt.strip()

            if not self.system_prompt:
                raise ValueError(
                    "System prompt cannot be empty."
                )

        if not isinstance(self.messages, list):
            raise TypeError(
                "Conversation messages must be a list."
            )

        for message in self.messages:
            if not isinstance(message, ConversationMessage):
                raise TypeError(
                    "Every conversation message must be a "
                    "ConversationMessage instance."
                )

        for field_name in ["created_at", "updated_at"]:
            value = getattr(self, field_name)

            if value is not None and not isinstance(value, str):
                raise TypeError(
                    f"{field_name} must be a string or None."
                )

        timestamp = self.current_timestamp()

        if self.created_at is None:
            self.created_at = timestamp

        if self.updated_at is None:
            self.updated_at = self.created_at

    def add_message(self, message: ConversationMessage) -> None:
        """Add a validated message to the conversation."""

        if not isinstance(message, ConversationMessage):
            raise TypeError(
                "Expected a ConversationMessage object."
            )

        self.messages.append(message)
        self.updated_at = self.current_timestamp()

    @staticmethod
    def current_timestamp():
        """Return the current UTC timestamp."""

        return datetime.now(timezone.utc).isoformat()
