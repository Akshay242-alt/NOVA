
from dataclasses import dataclass
from datetime import datetime, timezone


VALID_CATEGORIES = {
    "profile",
    "episodic",
    "knowledge",
    "task"
}


@dataclass
class Memory:
    """Represent a validated NOVA memory."""

    category: str
    content: str
    source: str

    id: int | None = None
    created_at: str | None = None
    updated_at: str | None = None

    def __post_init__(self):
        """Validate memory fields after initialization."""

        if not isinstance(self.category, str):
            raise TypeError("Memory category must be a string.")

        if not isinstance(self.content, str):
            raise TypeError("Memory content must be a string.")

        if not isinstance(self.source, str):
            raise TypeError("Memory source must be a string.")

        self.category = self.category.strip().lower()
        self.content = self.content.strip()
        self.source = self.source.strip()

        if self.category not in VALID_CATEGORIES:
            raise ValueError(
                f"Invalid memory category: {self.category}"
            )

        if not self.content:
            raise ValueError("Memory content cannot be empty.")

        if not self.source:
            raise ValueError("Memory source cannot be empty.")

        if self.id is not None:
            if type(self.id) is not int or self.id <= 0:
                raise ValueError("Memory ID must be a positive integer.")

        for field_name in ["created_at", "updated_at"]:
            value = getattr(self, field_name)

            if value is not None and not isinstance(value, str):
                raise TypeError(
                    f"{field_name} must be a string or None."
                )

    @staticmethod
    def current_timestamp():
        """Return the current UTC timestamp."""

        return datetime.now(timezone.utc).isoformat()
