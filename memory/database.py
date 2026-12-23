
import sqlite3
from contextlib import contextmanager
from pathlib import Path


# Project and database paths
BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "data"
DB_PATH = DATA_DIR / "memory.db"


@contextmanager
def get_connection():
    """Provide a safely managed SQLite database connection."""

    connection = sqlite3.connect(DB_PATH)
    connection.row_factory = sqlite3.Row

    # Enable foreign-key enforcement for this connection.
    connection.execute("PRAGMA foreign_keys = ON")

    try:
        yield connection
        connection.commit()

    except Exception:
        connection.rollback()
        raise

    finally:
        connection.close()


def initialize_database():
    """Create the database and initialize its schema."""

    DATA_DIR.mkdir(parents=True, exist_ok=True)

    with get_connection() as connection:

        # Existing long-term memory table.
        connection.execute("""
            CREATE TABLE IF NOT EXISTS memories (
                id INTEGER PRIMARY KEY AUTOINCREMENT,

                category TEXT NOT NULL
                    CHECK (
                        category IN (
                            'profile',
                            'episodic',
                            'knowledge',
                            'task'
                        )
                    ),

                content TEXT NOT NULL
                    CHECK (length(trim(content)) > 0),

                source TEXT NOT NULL
                    CHECK (length(trim(source)) > 0),

                created_at TEXT NOT NULL,

                updated_at TEXT NOT NULL
            )
        """)

        connection.execute("""
            CREATE INDEX IF NOT EXISTS
            idx_memories_category
            ON memories(category)
        """)

        # Explicitly saved conversation metadata.
        connection.execute("""
            CREATE TABLE IF NOT EXISTS conversations (
                id TEXT PRIMARY KEY,

                title TEXT NOT NULL
                    CHECK (length(trim(title)) > 0),

                system_prompt TEXT,

                created_at TEXT NOT NULL,

                updated_at TEXT NOT NULL
            )
        """)

        # Messages belonging to saved conversations.
        connection.execute("""
            CREATE TABLE IF NOT EXISTS conversation_messages (
                id INTEGER PRIMARY KEY AUTOINCREMENT,

                conversation_id TEXT NOT NULL,

                message_index INTEGER NOT NULL
                    CHECK (message_index >= 0),

                role TEXT NOT NULL
                    CHECK (role IN ('user', 'assistant')),

                content TEXT NOT NULL
                    CHECK (length(trim(content)) > 0),

                timestamp TEXT NOT NULL,

                UNIQUE (conversation_id, message_index),

                FOREIGN KEY (conversation_id)
                    REFERENCES conversations(id)
                    ON DELETE CASCADE
            )
        """)

        connection.execute("""
            CREATE INDEX IF NOT EXISTS
            idx_conversation_messages_conversation_id
            ON conversation_messages(conversation_id)
        """)

    return DB_PATH
