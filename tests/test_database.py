
import sqlite3

import pytest

from memory import database


def test_database_initialization_creates_schema(tmp_path, monkeypatch):
    db_path = tmp_path / "memory.db"

    monkeypatch.setattr(database, "DB_PATH", db_path)
    monkeypatch.setattr(database, "DATA_DIR", tmp_path)

    result = database.initialize_database()

    assert result == db_path
    assert db_path.exists()

    with database.get_connection() as connection:
        tables = connection.execute(
            """
            SELECT name
            FROM sqlite_master
            WHERE type = 'table'
            """
        ).fetchall()

        table_names = [row["name"] for row in tables]

    assert "memories" in table_names


def test_database_initialization_is_repeatable(tmp_path, monkeypatch):
    db_path = tmp_path / "memory.db"

    monkeypatch.setattr(database, "DB_PATH", db_path)
    monkeypatch.setattr(database, "DATA_DIR", tmp_path)

    database.initialize_database()
    database.initialize_database()

    assert db_path.exists()

    with database.get_connection() as connection:
        result = connection.execute(
            "SELECT COUNT(*) AS count FROM memories"
        ).fetchone()

    assert result["count"] == 0


def test_database_has_expected_columns(tmp_path, monkeypatch):
    db_path = tmp_path / "memory.db"

    monkeypatch.setattr(database, "DB_PATH", db_path)
    monkeypatch.setattr(database, "DATA_DIR", tmp_path)

    database.initialize_database()

    with database.get_connection() as connection:
        columns = connection.execute(
            "PRAGMA table_info(memories)"
        ).fetchall()

    column_names = [column["name"] for column in columns]

    assert column_names == [
        "id",
        "category",
        "content",
        "source",
        "created_at",
        "updated_at"
    ]


def test_database_rejects_invalid_category(tmp_path, monkeypatch):
    db_path = tmp_path / "memory.db"

    monkeypatch.setattr(database, "DB_PATH", db_path)
    monkeypatch.setattr(database, "DATA_DIR", tmp_path)

    database.initialize_database()

    with pytest.raises(sqlite3.IntegrityError):
        with database.get_connection() as connection:
            connection.execute(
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
                    "invalid",
                    "Test memory",
                    "test",
                    "2026-12-01T00:00:00+00:00",
                    "2026-12-01T00:00:00+00:00"
                )
            )


def test_database_rolls_back_failed_transaction(tmp_path, monkeypatch):
    db_path = tmp_path / "memory.db"

    monkeypatch.setattr(database, "DB_PATH", db_path)
    monkeypatch.setattr(database, "DATA_DIR", tmp_path)

    database.initialize_database()

    with pytest.raises(RuntimeError):
        with database.get_connection() as connection:
            connection.execute(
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
                    "profile",
                    "Temporary memory",
                    "test",
                    "2026-12-01T00:00:00+00:00",
                    "2026-12-01T00:00:00+00:00"
                )
            )

            raise RuntimeError("Simulated database failure")

    with database.get_connection() as connection:
        result = connection.execute(
            """
            SELECT COUNT(*) AS count
            FROM memories
            WHERE content = ?
            """,
            ("Temporary memory",)
        ).fetchone()

    assert result["count"] == 0


def test_database_connection_closes_after_use(tmp_path, monkeypatch):
    db_path = tmp_path / "memory.db"

    monkeypatch.setattr(database, "DB_PATH", db_path)
    monkeypatch.setattr(database, "DATA_DIR", tmp_path)

    database.initialize_database()

    connection = None

    with database.get_connection() as connection_context:
        connection = connection_context

        assert connection.execute(
            "SELECT 1"
        ).fetchone()[0] == 1

    with pytest.raises(sqlite3.ProgrammingError):
        connection.execute("SELECT 1")
