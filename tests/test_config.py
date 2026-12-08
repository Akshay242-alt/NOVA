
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
        "log_level": "INFO",
        "ai_provider": "mock",
        "ai_model": "gpt-4.1-mini"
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


def write_settings(path, settings):
    path.write_text(
        json.dumps(settings),
        encoding="utf-8"
    )


def test_valid_configuration(settings_path, valid_settings):

    write_settings(settings_path, valid_settings)

    settings = load_settings()

    assert settings == valid_settings


def test_invalid_log_level(settings_path, valid_settings):

    valid_settings["log_level"] = "INVALID"

    write_settings(settings_path, valid_settings)

    with pytest.raises(ValueError, match="Invalid log level"):
        load_settings()


def test_missing_setting(settings_path, valid_settings):

    valid_settings.pop("assistant_name")

    write_settings(settings_path, valid_settings)

    with pytest.raises(ValueError, match="Missing configuration setting"):
        load_settings()


def test_invalid_data_type(settings_path, valid_settings):

    valid_settings["voice_enabled"] = "True"

    write_settings(settings_path, valid_settings)

    with pytest.raises(TypeError, match="Invalid type"):
        load_settings()


def test_boolean_field_rejects_integer(settings_path, valid_settings):

    valid_settings["voice_enabled"] = 1

    write_settings(settings_path, valid_settings)

    with pytest.raises(TypeError, match="Invalid type"):
        load_settings()


def test_log_level_is_normalized(settings_path, valid_settings):

    valid_settings["log_level"] = "info"

    write_settings(settings_path, valid_settings)

    settings = load_settings()

    assert settings["log_level"] == "INFO"


def test_empty_assistant_name(settings_path, valid_settings):

    valid_settings["assistant_name"] = "   "

    write_settings(settings_path, valid_settings)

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


def test_valid_mock_provider(settings_path, valid_settings):

    write_settings(settings_path, valid_settings)

    settings = load_settings()

    assert settings["ai_provider"] == "mock"


def test_valid_openai_provider(settings_path, valid_settings):

    valid_settings["ai_provider"] = "openai"

    write_settings(settings_path, valid_settings)

    settings = load_settings()

    assert settings["ai_provider"] == "openai"


def test_provider_name_is_normalized(settings_path, valid_settings):

    valid_settings["ai_provider"] = "OPENAI"

    write_settings(settings_path, valid_settings)

    settings = load_settings()

    assert settings["ai_provider"] == "openai"


def test_invalid_provider(settings_path, valid_settings):

    valid_settings["ai_provider"] = "unsupported"

    write_settings(settings_path, valid_settings)

    with pytest.raises(ValueError, match="Unsupported AI provider"):
        load_settings()


@pytest.mark.parametrize("field", ["ai_provider", "ai_model"])
def test_missing_ai_setting(settings_path, valid_settings, field):

    valid_settings.pop(field)

    write_settings(settings_path, valid_settings)

    with pytest.raises(ValueError, match="Missing configuration setting"):
        load_settings()


@pytest.mark.parametrize("field", ["ai_provider", "ai_model"])
def test_invalid_ai_setting_type(settings_path, valid_settings, field):

    valid_settings[field] = 123

    write_settings(settings_path, valid_settings)

    with pytest.raises(TypeError, match="Invalid type"):
        load_settings()


@pytest.mark.parametrize("field", ["ai_provider", "ai_model"])
def test_empty_ai_setting(settings_path, valid_settings, field):

    valid_settings[field] = "   "

    write_settings(settings_path, valid_settings)

    with pytest.raises(ValueError, match="cannot be empty"):
        load_settings()
