
# NOVA

### Next-generation Observant Virtual Assistant

NOVA is a Python-based AI desktop assistant for Windows, designed to evolve into an intelligent, context-aware assistant with voice interaction, persistent memory, proactive assistance, and privacy-controlled PC automation.

---

## Current Development Status

- Version: 0.1.0
- Current phase: Phase 2 - Memory System
- Python version: 3.12
- Automated tests: 205 passing

### Implemented

**Phase 1 - Core Foundation**
- Project structure and configuration management
- JSON configuration loading and validation
- File and console logging
- Assistant lifecycle controller
- Startup and shutdown management
- Error and interruption handling
- Logging resource cleanup
- Git version control

**Phase 2 - Memory System**
- SQLite database initialization
- Persistent memory storage
- Memory model and input validation
- Four memory categories:
  - `profile`
  - `episodic`
  - `knowledge`
  - `task`
- Memory creation, retrieval, updating and deletion
- Keyword-based memory search with relevance ranking
- Category-based filtering
- Independent pending memory suggestions
- Explicit approval before saving new memories
- Explicit approval before updating or deleting memories
- Separate confirmation for deleting all memories
- Protection against outdated update and deletion proposals
- Independent privacy permissions
- Memory database initialization during application startup
- Temporary pending suggestions discarded during shutdown

### Planned

- AI conversation engine
- Automatic memory suggestion generation using AI
- Semantic memory search and embeddings
- Voice interaction
- Ambient context awareness
- Proactive assistance
- Privacy-controlled PC automation
- GitHub intelligence
- Desktop interface

---

## Memory Architecture

NOVA uses SQLite for persistent memory storage.

### Memory categories

| Category | Purpose |
|---|---|
| `profile` | Stable user preferences and information |
| `episodic` | Relevant events and past interactions |
| `knowledge` | Useful facts and learned information |
| `task` | Ongoing tasks and project context |

### Memory approval workflow

NOVA follows an explicit approval model.

1. A memory suggestion is created.
2. The suggestion remains temporarily pending.
3. The user reviews the proposed memory.
4. The user explicitly approves or rejects it.
5. Only approved memories are saved to SQLite.

Multiple suggestions can remain pending simultaneously. Each has its own unique identifier and independent approval decision.

Pending suggestions are stored in application memory, not SQLite. They are discarded when NOVA shuts down.

Updates and deletions also require explicit approval.

### Privacy permissions

NOVA has three independent memory permissions:

| Permission | Purpose |
|---|---|
| Memory access | Retrieve and use saved memories |
| Memory suggestions | Propose new memories and updates |
| Memory modifications | Approve saving, updating and deleting memories |

All permissions are disabled by default.

Permission changes take effect immediately and the permissions reset when a new permission manager is created.

The current permission manager is an application-level control, not a security boundary against arbitrary Python code with direct access to internal modules.

---

## Technology Stack

- Python 3.12
- SQLite
- JSON
- Python Logging
- OpenAI Python SDK (dependency; integration planned)
- python-dotenv (dependency; environment loading planned)
- pytest
- Git and GitHub

---

## Project Structure

```text
NOVA/
|
|-- config/
|   `-- settings.json
|
|-- core/
|   |-- __init__.py
|   |-- assistant.py
|   `-- logger.py
|
|-- data/
|   `-- memory.db (generated locally)
|
|-- interfaces/
|
|-- logs/
|
|-- memory/
|   |-- database.py
|   |-- memory_models.py
|   |-- memory_storage.py
|   |-- memory_retrieval.py
|   `-- memory_manager.py
|
|-- privacy/
|   `-- permissions.py
|
|-- tools/
|
|-- tests/
|   |-- test_assistant.py
|   |-- test_assistant_cleanup.py
|   |-- test_assistant_memory.py
|   |-- test_config.py
|   |-- test_database.py
|   |-- test_logger.py
|   |-- test_memory_deletion.py
|   |-- test_memory_manager.py
|   |-- test_memory_manager_permissions.py
|   |-- test_memory_models.py
|   |-- test_memory_retrieval.py
|   |-- test_memory_storage.py
|   `-- test_permissions.py
|
|-- .env.example
|-- .gitignore
|-- app.py
|-- config_loader.py
|-- requirements.txt
|-- requirements-dev.txt
`-- README.md
```

The local database and log files are excluded from Git.

---

## Installation

### 1. Clone the repository

```powershell
git clone https://github.com/Akshay242-alt/NOVA.git
cd NOVA
```

### 2. Create a virtual environment

```powershell
python -m venv venv
```

### 3. Activate the virtual environment

```powershell
.\venv\Scripts\Activate.ps1
```

### 4. Install development dependencies

```powershell
python -m pip install -r requirements-dev.txt
```

---

## Configuration

NOVA uses `config/settings.json` for application configuration.

Available settings include:

- `assistant_name`
- `owner_name`
- `mode`
- `voice_enabled`
- `memory_enabled`
- `auto_git_enabled`
- `notifications_enabled`
- `log_level`

The `.env.example` file provides a template for future environment-variable configuration.

OpenAI API integration and automatic `.env` loading have not yet been implemented.

Never commit actual API keys or other secrets to Git.

---

## Running NOVA

Run the application from the project root:

```powershell
python app.py
```

During startup, NOVA initializes its SQLite memory database and creates its memory and privacy components.

All memory permissions remain disabled by default.

---

## Testing

Run the complete test suite:

```powershell
python -m pytest tests -v
```

Run individual test modules:

```powershell
python -m pytest tests/test_memory_manager.py -v
python -m pytest tests/test_memory_storage.py -v
python -m pytest tests/test_memory_retrieval.py -v
python -m pytest tests/test_permissions.py -v
```

Latest verified test result:

**205 passed**

---

## Logging

NOVA maintains application logs in:

```text
logs/nova.log
```

Supported logging levels:

- DEBUG
- INFO
- WARNING
- ERROR
- CRITICAL

Both console and file logging are supported.

---

## Development Principles

- Modular and maintainable architecture
- Explicit application lifecycle management
- Reliable resource cleanup
- Privacy-first design
- Separate permissions for observing, remembering and executing
- Explicit approval for sensitive operations
- Independent approval for individual memory proposals
- Automated testing before introducing new features

---

## Current Limitations

NOVA currently has a functional core foundation and a basic persistent memory infrastructure.

The following capabilities have not yet been implemented:

- Interactive AI conversation
- OpenAI API integration
- Automatic AI-driven memory extraction
- Semantic memory search and embeddings
- Voice recognition and speech synthesis
- Ambient monitoring
- Proactive intelligence
- PC automation
- Desktop user interface

Memory suggestions must currently be created through the Python memory manager API. There is no user-facing approval interface yet.

These capabilities are planned for future development phases.

---

## License

License not yet specified.
```

Save the file.

### Verify the documentation change

Run:

```powershell
git diff -- README.md
```