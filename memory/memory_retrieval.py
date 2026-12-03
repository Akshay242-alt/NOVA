
import re

from memory.database import get_connection
from memory.memory_models import Memory, VALID_CATEGORIES


def search_memories(
    query: str,
    category: str | None = None,
    limit: int = 10
) -> list[Memory]:
    """Search memories using keyword matching and relevance ranking."""

    if not isinstance(query, str):
        raise TypeError("Search query must be a string.")

    query = query.strip().lower()

    if not query:
        raise ValueError("Search query cannot be empty.")

    if category is not None:
        if not isinstance(category, str):
            raise TypeError("Category must be a string.")

        category = category.strip().lower()

        if category not in VALID_CATEGORIES:
            raise ValueError(f"Invalid memory category: {category}")

    if type(limit) is not int or limit <= 0:
        raise ValueError("Limit must be a positive integer.")

    keywords = list(dict.fromkeys(re.findall(r"\b\w+\b", query)))

    if not keywords:
        raise ValueError("Search query must contain searchable words.")

    sql = "SELECT * FROM memories"
    parameters = []

    if category is not None:
        sql += " WHERE category = ?"
        parameters.append(category)

    with get_connection() as connection:
        rows = connection.execute(
            sql,
            parameters
        ).fetchall()

    scored_memories = []

    for row in rows:
        content = row["content"].lower()

        matched_keywords = [
            keyword
            for keyword in keywords
            if re.search(
                rf"\b{re.escape(keyword)}\b",
                content
            )
        ]

        if not matched_keywords:
            continue

        score = len(matched_keywords)

        memory = Memory(
            id=row["id"],
            category=row["category"],
            content=row["content"],
            source=row["source"],
            created_at=row["created_at"],
            updated_at=row["updated_at"]
        )

        scored_memories.append(
            (score, row["updated_at"], memory)
        )

    scored_memories.sort(
        key=lambda item: (item[0], item[1]),
        reverse=True
    )

    return [
        item[2]
        for item in scored_memories[:limit]
    ]
