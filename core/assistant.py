
import logging
import platform
import time

from enum import Enum, auto

from config_loader import load_settings
from core.logger import setup_logger, close_logger


APP_VERSION = "0.1.0"


class AssistantState(Enum):
    """Possible lifecycle states of NOVA."""

    CREATED = auto()
    INITIALIZING = auto()
    INITIALIZED = auto()
    SHUTDOWN = auto()
    FAILED = auto()
    CANCELLED = auto()


class NOVAAssistant:
    """Main lifecycle controller for the NOVA assistant."""

    def __init__(self):

        self.settings = None
        self.logger = None

        self.state = AssistantState.CREATED
        self.startup_time = None

    @property
    def is_initialized(self):
        """Check whether NOVA initialized successfully."""

        return self.state == AssistantState.INITIALIZED

    @property
    def is_running(self):
        """Compatibility property for existing application code."""

        return self.is_initialized

    def initialize(self):
        """Load configuration and initialize NOVA."""

        if self.state != AssistantState.CREATED:
            raise RuntimeError(
                f"Cannot initialize NOVA from state: {self.state.name}"
            )

        self.state = AssistantState.INITIALIZING
        self.startup_time = time.perf_counter()

        try:
            self.settings = load_settings()

            self.logger = setup_logger(
                self.settings["log_level"]
            )

            assistant_name = self.settings["assistant_name"]

            self.logger.info("=" * 50)
            self.logger.info("%s is starting...", assistant_name)
            self.logger.info("Application version: %s", APP_VERSION)
            self.logger.info(
                "Python version: %s",
                platform.python_version()
            )
            self.logger.info(
                "Operating system: %s",
                platform.platform()
            )

            self.logger.info("Configuration loaded successfully.")
            self.logger.info("Logger initialized successfully.")
            self.logger.info("NOVA foundation initialized.")

            startup_duration = (
                time.perf_counter() - self.startup_time
            )

            self.logger.info(
                "Startup completed in %.4f seconds.",
                startup_duration
            )

            self.logger.info("NOVA initialization status: SUCCESS")
            self.logger.info("=" * 50)

            self.state = AssistantState.INITIALIZED

            return True

        except KeyboardInterrupt:

            self.state = AssistantState.CANCELLED

            try:
                if self.logger:
                    self.logger.warning(
                        "NOVA initialization interrupted by user."
                    )
                else:
                    logging.warning(
                        "NOVA initialization interrupted by user."
                    )

            except Exception:
                logging.warning(
                    "NOVA initialization interrupted; "
                    "error reporting also failed."
                )

            finally:
                try:
                    close_logger(self.logger)
                except Exception:
                    logging.exception(
                        "Could not close logging handlers after interruption."
                    )

            raise

        except Exception:

            self.state = AssistantState.FAILED

            if self.logger:
                try:
                    self.logger.exception(
                        "NOVA failed to initialize."
                    )
                except Exception:
                    logging.exception(
                        "NOVA failed during initialization and error logging."
                    )
            else:
                logging.basicConfig(level=logging.ERROR)
                logging.exception(
                    "NOVA failed before logger initialization."
                )

            try:
                close_logger(self.logger)
            except Exception:
                logging.exception(
                    "Could not close logging handlers after startup failure."
                )

            return False

    def shutdown(self):
        """Safely shut down NOVA and release logging resources."""

        if self.state == AssistantState.SHUTDOWN:
            return

        if self.state != AssistantState.INITIALIZED:
            raise RuntimeError(
                f"Cannot shut down NOVA from state: {self.state.name}"
            )

        try:
            if self.logger:
                self.logger.info("NOVA is shutting down.")

        except Exception:
            logging.exception(
                "NOVA encountered an error while logging shutdown."
            )

        finally:
            try:
                close_logger(self.logger)
            except Exception:
                logging.exception(
                    "NOVA encountered an error while closing logging handlers."
                )

            self.state = AssistantState.SHUTDOWN
