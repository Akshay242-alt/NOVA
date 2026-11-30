
import json
from pathlib import Path


# Project directory
BASE_DIR = Path(__file__).resolve().parent

# Settings file location
SETTINGS_PATH = BASE_DIR / "config" / "settings.json"


def load_settings():
    """Load and validate NOVA configuration."""

    # Check whether settings file exists
    if not SETTINGS_PATH.exists():
        raise FileNotFoundError(
            f"Settings file not found: {SETTINGS_PATH}"
        )

    # Load JSON configuration
    try:
        with open(SETTINGS_PATH, "r", encoding="utf-8") as file:
            settings = json.load(file)

    except json.JSONDecodeError as error:
        raise ValueError(
            f"Invalid JSON configuration: {error}"
        ) from error

    # Ensure configuration is a dictionary
    if not isinstance(settings, dict):
        raise ValueError(
            "Configuration must contain a JSON object."
        )

    # Required configuration fields and expected types
    required_settings = {
        "assistant_name": str,
        "owner_name": str,
        "mode": str,
        "voice_enabled": bool,
        "memory_enabled": bool,
        "auto_git_enabled": bool,
        "notifications_enabled": bool,
        "log_level": str
    }

    # Validate required settings
    for key, expected_type in required_settings.items():

        if key not in settings:
            raise ValueError(
                f"Missing configuration setting: {key}"
            )

        if not isinstance(settings[key], expected_type):
            raise TypeError(
                f"Invalid type for '{key}'. "
                f"Expected {expected_type.__name__}."
            )

    # Validate log level
    valid_log_levels = ["DEBUG", "INFO", "WARNING", "ERROR", "CRITICAL"]

    if settings["log_level"].upper() not in valid_log_levels:
        raise ValueError(
            f"Invalid log level: {settings['log_level']}"
        )

    # Validate important string values
    for key in ["assistant_name", "owner_name", "mode"]:
        if not settings[key].strip():
            raise ValueError(
                f"Configuration value '{key}' cannot be empty."
            )

    return settings
