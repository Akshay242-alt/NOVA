
import json
import pytest

import config_loader
from config_loader import load_settings


@pytest.fixture
def valid_settings():
    """Return a valid NOVA configuration."""

    return {
        "assistant_name": "NOVA",
        "owner_name": "User",
        "mode": "development",
        "voice_enabled": False,
        "memory_enabled": False,
        "auto_git_enabled": False,
        "notifications_enabled": True,
        "log_level": "INFO"
    }


@pytest.fixture
def settings_path(tmp_path, monkeypatch):
    """Create a temporary settings file location."""

    path = tmp_path / "settings.json"

    monkeypatch.setattr(
        config_loader,
        "SETTINGS_PATH",
        path
    )

    return path


def test_valid_configuration(settings_path, valid_settings):

    settings_path.write_text(
        json.dumps(valid_settings),
        encoding="utf-8"
    )

    settings = load_settings()

    assert settings == valid_settings


def test_invalid_log_level(settings_path, valid_settings):

    valid_settings["log_level"] = "INVALID"

    settings_path.write_text(
        json.dumps(valid_settings),
        encoding="utf-8"
    )

    with pytest.raises(ValueError, match="Invalid log level"):
        load_settings()


def test_missing_setting(settings_path, valid_settings):

    valid_settings.pop("assistant_name")

    settings_path.write_text(
        json.dumps(valid_settings),
        encoding="utf-8"
    )

    with pytest.raises(ValueError, match="Missing configuration setting"):
        load_settings()


def test_invalid_data_type(settings_path, valid_settings):

    valid_settings["voice_enabled"] = "True"

    settings_path.write_text(
        json.dumps(valid_settings),
        encoding="utf-8"
    )

    with pytest.raises(TypeError, match="Invalid type"):
        load_settings()


def test_boolean_field_rejects_integer(settings_path, valid_settings):

    valid_settings["voice_enabled"] = 1

    settings_path.write_text(
        json.dumps(valid_settings),
        encoding="utf-8"
    )

    with pytest.raises(TypeError, match="Invalid type"):
        load_settings()


def test_log_level_is_normalized(settings_path, valid_settings):

    valid_settings["log_level"] = "info"

    settings_path.write_text(
        json.dumps(valid_settings),
        encoding="utf-8"
    )

    settings = load_settings()

    assert settings["log_level"] == "INFO"


def test_empty_assistant_name(settings_path, valid_settings):

    valid_settings["assistant_name"] = "   "

    settings_path.write_text(
        json.dumps(valid_settings),
        encoding="utf-8"
    )

    with pytest.raises(ValueError, match="cannot be empty"):
        load_settings()


def test_malformed_json(settings_path):

    settings_path.write_text(
        '{"assistant_name": "NOVA"',
        encoding="utf-8"
    )

    with pytest.raises(ValueError, match="Invalid JSON configuration"):
        load_settings()


def test_invalid_structure(settings_path):

    settings_path.write_text(
        '["NOVA", "development"]',
        encoding="utf-8"
    )

    with pytest.raises(ValueError, match="must contain a JSON object"):
        load_settings()


def test_missing_file(settings_path):

    with pytest.raises(FileNotFoundError, match="Settings file not found"):
        load_settings()
