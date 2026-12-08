
import json
from pathlib import Path


# Project directory
BASE_DIR = Path(__file__).resolve().parent

# Settings file location
SETTINGS_PATH = BASE_DIR / "config" / "settings.json"

# Supported AI providers
SUPPORTED_AI_PROVIDERS = {
    "mock",
    "openai"
}


def load_settings():
    """Load and validate NOVA configuration."""

    if not SETTINGS_PATH.exists():
        raise FileNotFoundError(
            f"Settings file not found: {SETTINGS_PATH}"
        )

    try:
        with open(SETTINGS_PATH, "r", encoding="utf-8") as file:
            settings = json.load(file)

    except json.JSONDecodeError as error:
        raise ValueError(
            f"Invalid JSON configuration: {error}"
        ) from error

    if not isinstance(settings, dict):
        raise ValueError(
            "Configuration must contain a JSON object."
        )

    required_settings = {
        "assistant_name": str,
        "owner_name": str,
        "mode": str,
        "voice_enabled": bool,
        "memory_enabled": bool,
        "auto_git_enabled": bool,
        "notifications_enabled": bool,
        "log_level": str,
        "ai_provider": str,
        "ai_model": str
    }

    for key, expected_type in required_settings.items():

        if key not in settings:
            raise ValueError(
                f"Missing configuration setting: {key}"
            )

        if type(settings[key]) is not expected_type:
            raise TypeError(
                f"Invalid type for '{key}'. "
                f"Expected {expected_type.__name__}."
            )

    # Normalize log level.
    settings["log_level"] = settings["log_level"].upper()

    valid_log_levels = {
        "DEBUG",
        "INFO",
        "WARNING",
        "ERROR",
        "CRITICAL"
    }

    if settings["log_level"] not in valid_log_levels:
        raise ValueError(
            f"Invalid log level: {settings['log_level']}"
        )

    # Validate important string values.
    string_settings = [
        "assistant_name",
        "owner_name",
        "mode",
        "ai_provider",
        "ai_model"
    ]

    for key in string_settings:

        settings[key] = settings[key].strip()

        if not settings[key]:
            raise ValueError(
                f"Configuration value '{key}' cannot be empty."
            )

    # Normalize AI provider.
    settings["ai_provider"] = settings["ai_provider"].lower()

    if settings["ai_provider"] not in SUPPORTED_AI_PROVIDERS:
        raise ValueError(
            f"Unsupported AI provider: {settings['ai_provider']}. "
            f"Supported providers: "
            f"{', '.join(sorted(SUPPORTED_AI_PROVIDERS))}."
        )

    return settings
