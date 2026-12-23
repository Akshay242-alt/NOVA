import logging
import platform
import time

from enum import Enum, auto

from config_loader import load_settings
from core.logger import setup_logger, close_logger
from ai.ai_client import AIClient
from ai.conversation_engine import ConversationEngine
from memory.database import initialize_database
from memory.memory_manager import MemoryManager
from privacy.permissions import PermissionManager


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

        self.ai_client = None
        self.conversation_engine = None

        self.permission_manager = None
        self.memory_manager = None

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

    def _require_conversation_engine(self):
        """Return the engine only when NOVA is initialized."""

        if (
            not self.is_initialized
            or self.conversation_engine is None
        ):
            raise RuntimeError(
                "NOVA is not initialized. "
                "Initialize NOVA before managing conversations."
            )

        return self.conversation_engine

    # ---------------------------------------------------------
    # Conversation Management
    # ---------------------------------------------------------

    def create_conversation(
        self,
        title="New conversation",
        system_prompt=None
    ):
        """Create a new active conversation."""

        engine = self._require_conversation_engine()

        return engine.create_session(
            title=title,
            system_prompt=system_prompt
        )

    def get_active_conversation(self):
        """Return the currently active conversation."""

        engine = self._require_conversation_engine()

        return engine.get_active_session()

    def list_conversations(self):
        """List all active in-memory conversations."""

        engine = self._require_conversation_engine()

        return engine.list_sessions()

    def switch_conversation(self, session_id):
        """Switch to an existing active conversation."""

        engine = self._require_conversation_engine()

        return engine.switch_session(session_id)

    def close_conversation(self, session_id):
        """Close an active conversation."""

        engine = self._require_conversation_engine()

        return engine.close_session(session_id)

    def send_message(
        self,
        user_message,
        session_id=None,
        **kwargs
    ):
        """Send a message using conversation context."""

        engine = self._require_conversation_engine()

        return engine.process_session_message(
            user_message,
            session_id=session_id,
            **kwargs
        )

    def clear_conversation(self, session_id=None):
        """Clear messages from an active conversation."""

        engine = self._require_conversation_engine()

        return engine.clear_session(session_id)

    def rename_conversation(self, session_id, new_title):
        """Rename an active conversation."""

        engine = self._require_conversation_engine()

        return engine.rename_session(
            session_id,
            new_title
        )

    # ---------------------------------------------------------
    # Saved Conversation Management
    # ---------------------------------------------------------

    def save_conversation(self, session_id=None):
        """Explicitly save an active conversation."""

        engine = self._require_conversation_engine()

        return engine.save_session(session_id)

    def restore_conversation(self, conversation_id):
        """Restore a saved conversation into active memory."""

        engine = self._require_conversation_engine()

        return engine.restore_saved_conversation(
            conversation_id
        )

    def list_saved_conversations(self):
        """List saved conversations without loading their content."""

        engine = self._require_conversation_engine()

        return engine.list_saved_conversations()

    def delete_saved_conversation(self, conversation_id):
        """Explicitly delete a saved conversation."""

        engine = self._require_conversation_engine()

        return engine.delete_saved_conversation(
            conversation_id
        )

    # ---------------------------------------------------------
    # Resource Cleanup
    # ---------------------------------------------------------

    def _close_conversation_engine(self):
        """Close the Conversation Engine without closing the AI Client."""

        if self.conversation_engine is None:
            return

        engine = self.conversation_engine
        self.conversation_engine = None

        try:
            engine.close()

        except Exception:
            logging.exception(
                "Could not close Conversation Engine."
            )

    def _close_ai_client(self):
        """Close the AI Client and release its provider."""

        if self.ai_client is None:
            return

        client = self.ai_client
        self.ai_client = None

        try:
            client.close()

        except Exception:
            logging.exception(
                "Could not close AI Client."
            )

    # ---------------------------------------------------------
    # Initialization
    # ---------------------------------------------------------

    def initialize(self):
        """Load configuration and initialize NOVA."""

        if self.state != AssistantState.CREATED:
            raise RuntimeError(
                f"Cannot initialize NOVA from state: {self.state.name}"
            )

        self.state = AssistantState.INITIALIZING
        self.startup_time = time.perf_counter()

        try:
            # Load application configuration.
            self.settings = load_settings()

            # Initialize application logging.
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

            # Initialize the AI Client.
            self.ai_client = AIClient(self.settings)
            self.ai_client.initialize()

            self.logger.info(
                "AI Client initialized with provider: %s",
                self.ai_client.active_provider_name
            )

            # Initialize the persistent memory database.
            database_path = initialize_database()

            self.logger.info(
                "Memory database initialized: %s",
                database_path
            )

            # Create privacy permissions.
            # All permissions are disabled by default.
            self.permission_manager = PermissionManager()

            # Create the Memory Manager using those permissions.
            self.memory_manager = MemoryManager(
                permissions=self.permission_manager
            )

            self.logger.info(
                "Memory and privacy systems initialized."
            )

            # Initialize the Conversation Engine with the
            # existing Memory Manager instance.
            self.conversation_engine = ConversationEngine(
                self.ai_client,
                memory_manager=self.memory_manager
            )

            self.logger.info(
                "Conversation Engine initialized."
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
                # Release partially initialized components.
                self._close_conversation_engine()
                self._close_ai_client()

                self.memory_manager = None
                self.permission_manager = None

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

            # Release partially initialized components.
            self._close_conversation_engine()
            self._close_ai_client()

            self.memory_manager = None
            self.permission_manager = None

            try:
                close_logger(self.logger)
            except Exception:
                logging.exception(
                    "Could not close logging handlers after startup failure."
                )

            return False

    # ---------------------------------------------------------
    # Shutdown
    # ---------------------------------------------------------

    def shutdown(self):
        """Safely shut down NOVA and release resources."""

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
            # Close the Conversation Engine first.
            self._close_conversation_engine()

            # Then close the AI Client and active provider.
            self._close_ai_client()

            # Discard temporary memory proposals and permissions.
            self.memory_manager = None
            self.permission_manager = None

            try:
                close_logger(self.logger)
            except Exception:
                logging.exception(
                    "NOVA encountered an error while closing logging handlers."
                )

            self.state = AssistantState.SHUTDOWN