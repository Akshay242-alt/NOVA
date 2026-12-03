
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

    return DB_PATH
