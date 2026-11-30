
import logging
import platform
import time

from config_loader import load_settings
from core.logger import setup_logger


APP_VERSION = "0.1.0"


class NOVAAssistant:
    """Main controller for the NOVA assistant."""

    def __init__(self):

        self.settings = None
        self.logger = None
        self.is_running = False

        self.startup_time = None

    def initialize(self):
        """Load configuration and initialize NOVA."""

        self.startup_time = time.perf_counter()

        try:
            # Load configuration
            self.settings = load_settings()

            # Initialize logger
            self.logger = setup_logger(
                self.settings["log_level"]
            )

            assistant_name = self.settings["assistant_name"]

            # Startup diagnostics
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

            # Calculate startup duration
            startup_duration = (
                time.perf_counter() - self.startup_time
            )

            self.logger.info(
                "Startup completed in %.4f seconds.",
                startup_duration
            )

            self.logger.info("NOVA initialization status: SUCCESS")
            self.logger.info("=" * 50)

            self.is_running = True

            return True

        except Exception:

            if self.logger:
                self.logger.exception(
                    "NOVA failed to initialize."
                )
            else:
                logging.basicConfig(level=logging.ERROR)
                logging.exception(
                    "NOVA failed before logger initialization."
                )

            self.is_running = False

            return False

    def shutdown(self):
        """Safely shut down NOVA."""

        if self.logger:
            self.logger.info("NOVA is shutting down.")

        self.is_running = False
