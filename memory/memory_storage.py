
from memory.database import get_connection
from memory.memory_models import Memory


def save_memory(memory: Memory) -> Memory:
    """Save an approved memory to the database."""

    if not isinstance(memory, Memory):
        raise TypeError("Expected a Memory object.")

    timestamp = Memory.current_timestamp()

    with get_connection() as connection:
        cursor = connection.execute(
            """
            INSERT INTO memories (
                category,
                content,
                source,
                created_at,
                updated_at
            )
            VALUES (?, ?, ?, ?, ?)
            """,
            (
                memory.category,
                memory.content,
                memory.source,
                timestamp,
                timestamp
            )
        )

        memory.id = cursor.lastrowid
        memory.created_at = timestamp
        memory.updated_at = timestamp

    return memory


def get_memory(memory_id: int) -> Memory | None:
    """Retrieve a memory by its database ID."""

    with get_connection() as connection:
        row = connection.execute(
            "SELECT * FROM memories WHERE id = ?",
            (memory_id,)
        ).fetchone()

    if row is None:
        return None

    return Memory(
        id=row["id"],
        category=row["category"],
        content=row["content"],
        source=row["source"],
        created_at=row["created_at"],
        updated_at=row["updated_at"]
    )


def update_memory(
    memory_id: int,
    content: str,
    category: str | None = None
) -> Memory | None:
    """Update an existing memory."""

    existing = get_memory(memory_id)

    if existing is None:
        return None

    updated_category = (
        category if category is not None else existing.category
    )

    updated_memory = Memory(
        category=updated_category,
        content=content,
        source=existing.source,
        id=memory_id,
        created_at=existing.created_at,
        updated_at=Memory.current_timestamp()
    )

    with get_connection() as connection:
        connection.execute(
            """
            UPDATE memories
            SET category = ?,
                content = ?,
                updated_at = ?
            WHERE id = ?
            """,
            (
                updated_memory.category,
                updated_memory.content,
                updated_memory.updated_at,
                memory_id
            )
        )

    return updated_memory


def delete_memory(memory_id: int) -> bool:
    """Delete a memory by its database ID."""

    with get_connection() as connection:
        cursor = connection.execute(
            "DELETE FROM memories WHERE id = ?",
            (memory_id,)
        )

    return cursor.rowcount > 0


def delete_all_memories() -> int:
    """Delete all memories and return the number deleted."""

    with get_connection() as connection:
        cursor = connection.execute(
            "DELETE FROM memories"
        )

    return cursor.rowcount


def get_all_memories(
    category: str | None = None
) -> list[Memory]:
    """Retrieve all memories, optionally filtered by category."""

    with get_connection() as connection:

        if category is None:
            rows = connection.execute(
                "SELECT * FROM memories ORDER BY id"
            ).fetchall()

        else:
            if not isinstance(category, str):
                raise TypeError("Category must be a string.")

            category = category.strip().lower()

            rows = connection.execute(
                """
                SELECT * FROM memories
                WHERE category = ?
                ORDER BY id
                """,
                (category,)
            ).fetchall()

    return [
        Memory(
            id=row["id"],
            category=row["category"],
            content=row["content"],
            source=row["source"],
            created_at=row["created_at"],
            updated_at=row["updated_at"]
        )
        for row in rows
    ]
