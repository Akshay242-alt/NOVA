
import pytest

from config import env_loader


def test_load_environment_successfully(tmp_path, monkeypatch):
    """Environment variables should load from the .env file."""

    env_file = tmp_path / ".env"
    env_file.write_text(
        "OPENAI_API_KEY=test_key_123\n",
        encoding="utf-8"
    )

    monkeypatch.setattr(env_loader, "ENV_PATH", env_file)
    monkeypatch.delenv("OPENAI_API_KEY", raising=False)

    env_loader.load_environment()

    assert env_loader.get_openai_api_key() == "test_key_123"


def test_load_environment_missing_file(tmp_path, monkeypatch):
    """A missing .env file should raise FileNotFoundError."""

    missing_file = tmp_path / ".env"

    monkeypatch.setattr(env_loader, "ENV_PATH", missing_file)

    with pytest.raises(FileNotFoundError):
        env_loader.load_environment()


def test_get_openai_api_key_successfully(monkeypatch):
    """A configured API key should be returned."""

    monkeypatch.setenv("OPENAI_API_KEY", "test_key_456")

    assert env_loader.get_openai_api_key() == "test_key_456"


def test_get_openai_api_key_missing(monkeypatch):
    """A missing API key should raise ValueError."""

    monkeypatch.delenv("OPENAI_API_KEY", raising=False)

    with pytest.raises(
        ValueError,
        match="OPENAI_API_KEY is missing"
    ):
        env_loader.get_openai_api_key()


def test_get_openai_api_key_rejects_placeholder(monkeypatch):
    """The example placeholder should not be accepted."""

    monkeypatch.setenv(
        "OPENAI_API_KEY",
        "your_openai_api_key_here"
    )

    with pytest.raises(
        ValueError,
        match="placeholder value"
    ):
        env_loader.get_openai_api_key()


def test_get_openai_api_key_rejects_whitespace(monkeypatch):
    """A whitespace-only API key should be rejected."""

    monkeypatch.setenv("OPENAI_API_KEY", "   ")

    with pytest.raises(
        ValueError,
        match="placeholder value"
    ):
        env_loader.get_openai_api_key()


def test_get_openai_api_key_strips_whitespace(monkeypatch):
    """Leading and trailing whitespace should be removed."""

    monkeypatch.setenv(
        "OPENAI_API_KEY",
        "  test_key_789  "
    )

    assert env_loader.get_openai_api_key() == "test_key_789"
