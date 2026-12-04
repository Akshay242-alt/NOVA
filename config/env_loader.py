
import os
from pathlib import Path

from dotenv import load_dotenv


# Project directory
BASE_DIR = Path(__file__).resolve().parent.parent

# Environment file location
ENV_PATH = BASE_DIR / ".env"


def load_environment():
    """Load environment variables from the project's .env file."""

    if not ENV_PATH.exists():
        raise FileNotFoundError(
            f"Environment file not found: {ENV_PATH}"
        )

    load_dotenv(dotenv_path=ENV_PATH, override=False)


def get_openai_api_key():
    """Retrieve and validate the OpenAI API key."""

    api_key = os.getenv("OPENAI_API_KEY")

    if not api_key:
        raise ValueError(
            "OPENAI_API_KEY is missing from the environment."
        )

    api_key = api_key.strip()

    if not api_key or api_key == "your_openai_api_key_here":
        raise ValueError(
            "OPENAI_API_KEY is missing or contains the placeholder value."
        )

    return api_key