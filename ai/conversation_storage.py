
import sqlite3

from ai.conversation_models import (
    ConversationMessage,
    ConversationSession,
)
from memory.database import get_connection


def save_conversation(
    session: ConversationSession
) -> ConversationSession:
    """
    Explicitly save a conversation.

    If the conversation already exists, replace its saved messages
    and update its metadata within one database transaction.
    """

    if not isinstance(session, ConversationSession):
        raise TypeError(
            "Expected a ConversationSession object."
        )

    with get_connection() as connection:

        # Preserve the original creation timestamp on updates.
        existing = connection.execute(
            """
            SELECT created_at
            FROM conversations
            WHERE id = ?
            """,
            (session.session_id,)
        ).fetchone()

        created_at = (
            existing["created_at"]
            if existing is not None
            else session.created_at
        )

        connection.execute(
            """
            INSERT INTO conversations (
                id,
                title,
                system_prompt,
                created_at,
                updated_at
            )
            VALUES (?, ?, ?, ?, ?)

            ON CONFLICT(id) DO UPDATE SET
                title = excluded.title,
                system_prompt = excluded.system_prompt,
                updated_at = excluded.updated_at
            """,
            (
                session.session_id,
                session.title,
                session.system_prompt,
                created_at,
                session.updated_at
            )
        )

        # Replace the saved message snapshot.
        connection.execute(
            """
            DELETE FROM conversation_messages
            WHERE conversation_id = ?
            """,
            (session.session_id,)
        )

        connection.executemany(
            """
            INSERT INTO conversation_messages (
                conversation_id,
                message_index,
                role,
                content,
                timestamp
            )
            VALUES (?, ?, ?, ?, ?)
            """,
            [
                (
                    session.session_id,
                    index,
                    message.role,
                    message.content,
                    message.timestamp
                )
                for index, message in enumerate(session.messages)
            ]
        )

    return session


def load_conversation(
    conversation_id: str
) -> ConversationSession | None:
    """
    Load a saved conversation as a new in-memory session object.

    Changes to the returned object do not affect the database
    unless save_conversation() is explicitly called again.
    """

    if not isinstance(conversation_id, str):
        raise TypeError(
            "Conversation ID must be a string."
        )

    conversation_id = conversation_id.strip()

    if not conversation_id:
        raise ValueError(
            "Conversation ID cannot be empty."
        )

    with get_connection() as connection:

        conversation = connection.execute(
            """
            SELECT *
            FROM conversations
            WHERE id = ?
            """,
            (conversation_id,)
        ).fetchone()

        if conversation is None:
            return None

        rows = connection.execute(
            """
            SELECT role, content, timestamp
            FROM conversation_messages
            WHERE conversation_id = ?
            ORDER BY message_index
            """,
            (conversation_id,)
        ).fetchall()

    messages = [
        ConversationMessage(
            role=row["role"],
            content=row["content"],
            timestamp=row["timestamp"]
        )
        for row in rows
    ]

    return ConversationSession(
        session_id=conversation["id"],
        title=conversation["title"],
        system_prompt=conversation["system_prompt"],
        messages=messages,
        created_at=conversation["created_at"],
        updated_at=conversation["updated_at"]
    )


def list_saved_conversations() -> list[dict]:
    """
    List saved conversations without loading their message content.
    """

    with get_connection() as connection:
        rows = connection.execute(
            """
            SELECT
                c.id,
                c.title,
                c.created_at,
                c.updated_at,
                COUNT(m.id) AS message_count
            FROM conversations AS c
            LEFT JOIN conversation_messages AS m
                ON c.id = m.conversation_id
            GROUP BY c.id
            ORDER BY c.updated_at DESC
            """
        ).fetchall()

    return [
        {
            "id": row["id"],
            "title": row["title"],
            "created_at": row["created_at"],
            "updated_at": row["updated_at"],
            "message_count": row["message_count"]
        }
        for row in rows
    ]


def delete_conversation(
    conversation_id: str
) -> bool:
    """
    Explicitly delete a saved conversation.

    Its messages are deleted automatically through the
    database foreign-key cascade.
    """

    if not isinstance(conversation_id, str):
        raise TypeError(
            "Conversation ID must be a string."
        )

    conversation_id = conversation_id.strip()

    if not conversation_id:
        raise ValueError(
            "Conversation ID cannot be empty."
        )

    with get_connection() as connection:
        cursor = connection.execute(
            """
            DELETE FROM conversations
            WHERE id = ?
            """,
            (conversation_id,)
        )

    return cursor.rowcount > 0
