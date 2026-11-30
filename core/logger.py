
import logging
from pathlib import Path


# Project directories
BASE_DIR = Path(__file__).resolve().parent.parent
LOG_DIR = BASE_DIR / "logs"

LOG_DIR.mkdir(parents=True, exist_ok=True)


def setup_logger(log_level="INFO"):
    """Initialize or reconfigure NOVA logging."""

    logger = logging.getLogger("NOVA")

    # Validate logging level
    numeric_level = getattr(logging, log_level.upper(), None)

    if not isinstance(numeric_level, int):
        raise ValueError(f"Invalid logging level: {log_level}")

    # Configure logger
    logger.setLevel(numeric_level)
    logger.propagate = False

    # Remove and close existing handlers
    for handler in logger.handlers[:]:
        logger.removeHandler(handler)
        handler.close()

    # Log formatting
    formatter = logging.Formatter(
        "%(asctime)s | %(levelname)s | %(message)s"
    )

    # File handler
    file_handler = logging.FileHandler(
        LOG_DIR / "nova.log",
        encoding="utf-8"
    )

    # Console handler
    console_handler = logging.StreamHandler()

    file_handler.setLevel(numeric_level)
    console_handler.setLevel(numeric_level)

    file_handler.setFormatter(formatter)
    console_handler.setFormatter(formatter)

    logger.addHandler(file_handler)
    logger.addHandler(console_handler)

    return logger


def close_logger(logger):
    """Flush and close all handlers attached to a logger."""

    if logger is None:
        return

    for handler in logger.handlers[:]:

        try:
            handler.flush()

        finally:
            logger.removeHandler(handler)
            handler.close()
