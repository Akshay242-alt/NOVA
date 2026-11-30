
import time
import sys

from core.assistant import APP_VERSION, NOVAAssistant


def main():
    """Application entry point for NOVA."""

    assistant = NOVAAssistant()

    try:
        # Initialize NOVA
        initialization_successful = assistant.initialize()

        if not initialization_successful:
            print("\nNOVA encountered a startup error.")
            print("Check logs/nova.log or the console error output.")
            return 1

        assistant_name = assistant.settings["assistant_name"]

        # Calculate startup duration
        startup_duration = (
            time.perf_counter() - assistant.startup_time
        )

        # Display startup information
        print(f"\n{assistant_name} foundation initialized.")
        print(f"Version: {APP_VERSION}")
        print(f"Startup time: {startup_duration:.4f} seconds")
        print("Core system initialized successfully.")
        print("Interactive assistant loop: not yet implemented.")

        return 0

    except KeyboardInterrupt:
        print("\nNOVA startup interrupted by user.")
        return 130

    finally:
        # Shut down if initialization was successful
        if assistant.is_initialized:
            assistant.shutdown()
            print("NOVA has shut down.")


if __name__ == "__main__":
    sys.exit(main())
