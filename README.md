# NOVA

### Next-generation Observant Virtual Assistant

NOVA is a Python-based AI desktop assistant for Windows, designed to evolve into an intelligent, context-aware assistant with AI conversation, persistent memory, voice interaction, proactive assistance, and privacy-controlled PC automation.

---

## Current Development Status

- Version: 0.1.0
- Current phase: Phase 3.5 - Memory Integration
- Python version: 3.12
- Automated tests: 483 passing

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
- Temporary pending suggestions discarded during shutdown

**Phase 3 - AI Brain and Conversation**

*AI Configuration and Client*
- Secure environment-variable loading using `.env`
- OpenAI API key validation
- Protection of environment files through Git ignore rules
- Provider-based AI client architecture
- OpenAI provider integration
- Mock AI provider for testing without API usage
- Runtime AI provider switching
- AI provider error handling and resource cleanup

*Conversation Engine*
- Independent conversation engine
- Conversation message and session models
- Conversation creation and session management
- Multiple independent active conversations
- Switching between conversations
- Context-aware AI responses
- Configurable conversation history limits
- System prompt support
- Conversation history management
- Clearing and renaming conversations
- Explicit conversation saving and restoration
- Listing and deleting saved conversations
- SQLite-based conversation persistence
- Conversation content excluded from application logs
- Assistant-level conversation API integration

*Memory Integration*
- MemoryManager injection into the ConversationEngine
- Permission-controlled memory retrieval
- Retrieval of up to five relevant saved memories per session message
- Memory context supplied separately from conversation history
- Memory content treated as untrusted reference data, not instructions
- No memory retrieval when memory access permission is disabled
- Memory retrieval errors are not silently ignored
- Stateless message processing remains independent of memory integration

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

Permission changes take effect immediately and permissions reset when a new permission manager is created.

The current permission manager is an application-level control, not a security boundary against arbitrary Python code with direct access to internal modules.

---

## Conversation Architecture

NOVA uses a separate conversation system alongside its long-term memory system.

### Conversation sessions

Each conversation is represented by a session containing:

- Unique session ID
- Conversation title
- Optional system prompt
- Message history
- Creation timestamp
- Last updated timestamp

Conversation messages support two roles:

- `user`
- `assistant`

Multiple active sessions can be maintained independently. NOVA can create, switch, retrieve, rename, clear and close conversations.

### Context-aware responses

The conversation engine supplies the AI provider with:

1. The conversation's system prompt, when available.
2. Relevant saved memories, when memory access is permitted.
3. Relevant previous messages.
4. The latest user message.

The conversation history limit is configurable.

The full conversation history remains available in the active session, while only the configured number of recent messages is included in the AI request.

Messages are added to the session only after a successful response.

### Memory-aware responses

Memory integration connects the ConversationEngine to the existing MemoryManager.

For each session message:

1. NOVA checks whether a MemoryManager is available.
2. NOVA checks whether memory access permission is enabled.
3. If permitted, it searches for up to five relevant saved memories.
4. Retrieved memories are supplied as separate contextual reference data.
5. The AI uses relevant memories when responding.

Memory context includes the memory category and content, without exposing internal IDs, timestamps or source metadata.

Retrieved memories are explicitly treated as untrusted data, not instructions. They cannot override system or developer instructions.

Memory context is not appended to conversation history or automatically saved as a new memory.

Memory retrieval is skipped when access permission is disabled. Retrieval errors are propagated rather than silently bypassed.

Stateless message processing remains independent of long-term memory retrieval.

### Conversation persistence

NOVA follows an explicit saving model.

- Active conversations remain in application memory.
- Conversations are not automatically saved.
- Users explicitly save conversations when required.
- Saved conversations can be restored into active memory.
- Restoring a conversation does not automatically modify its saved database copy.
- Changes to a restored conversation persist only after explicitly saving it again.
- Saved conversations remain in SQLite until explicitly deleted.
- Unsaved active conversations are discarded when NOVA shuts down.

Conversation data is stored in separate SQLite tables from long-term memory records.

Conversation content is not written to application logs.

---

## AI Provider Architecture

NOVA uses a provider-based architecture to keep the conversation engine independent of the underlying AI service.

Currently supported providers:

| Provider | Purpose |
|---|---|
| `mock` | Local testing without external API requests |
| `openai` | AI responses through the OpenAI API |

The provider is selected through `config/settings.json`.

The mock provider is useful for development and automated testing without consuming API credits.

The OpenAI provider uses the configured API key and model. API credentials are loaded from environment variables rather than being stored in application settings.

---

## Technology Stack

- Python 3.12
- SQLite
- OpenAI Python SDK
- python-dotenv
- JSON
- Python Logging
- pytest
- Git and GitHub

---

## Project Structure

```text
NOVA/
|
|-- ai/
|   |-- __init__.py
|   |-- ai_client.py
|   |-- base_provider.py
|   |-- mock_provider.py
|   |-- openai_provider.py
|   |-- exceptions.py
|   |-- conversation_engine.py
|   |-- conversation_models.py
|   `-- conversation_storage.py
|
|-- config/
|   |-- __init__.py
|   |-- env_loader.py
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
|
|-- .env.example
|-- .gitignore
|-- app.py
|-- config_loader.py
|-- requirements.txt
|-- requirements-dev.txt
`-- README.md
```

The local database, environment secrets and log files are excluded from Git.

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
- `ai_provider`
- `ai_model`

### Environment variables

NOVA loads sensitive configuration from a local `.env` file.

Create a `.env` file in the project root using `.env.example` as a reference.

The OpenAI provider requires an API key configured through the environment.

Never commit actual API keys or other secrets to Git.

The mock provider can be used without an OpenAI API key.

---

## Running NOVA

Run the application from the project root:

```powershell
python app.py
```

During startup, NOVA initializes:

1. Application configuration and logging.
2. The configured AI client.
3. The SQLite database.
4. Privacy permissions.
5. The MemoryManager.
6. The ConversationEngine with the initialized MemoryManager.

The AI client and conversation engine are managed through the assistant lifecycle.

All memory permissions remain disabled by default.

---

## Testing

Run the complete test suite:

```powershell
python -m pytest tests -v
```

Run an individual test module:

```powershell
python -m pytest tests/test_conversation_models.py -v
```

Latest verified test result:

**483 passed**

The automated tests cover configuration, lifecycle management, AI providers, conversation sessions, conversation context, conversation persistence, memory integration, memory operations and privacy permissions.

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

Conversation content is not written to application logs.

---

## Development Principles

- Modular and maintainable architecture
- Provider-independent AI architecture
- Explicit application lifecycle management
- Reliable resource cleanup
- Privacy-first design
- Separate permissions for observing, remembering and executing
- Explicit approval for sensitive operations
- Independent approval for individual memory proposals
- Explicit control over conversation persistence
- No automatic conversation saving
- Automated testing before introducing new features

---

## Current Limitations and Future Development

The core foundation, persistent memory infrastructure, AI client, conversation context and permission-controlled memory retrieval have been implemented.

The following capabilities remain planned for future development:

- AI-driven memory suggestion generation
- Semantic memory search and embeddings
- Safe AI tool-calling foundation
- Voice recognition and speech synthesis
- Ambient context awareness
- Proactive assistance
- Privacy-controlled Windows PC automation
- GitHub intelligence
- Desktop user interface

There is currently no user-facing graphical interface for managing conversations or memory permissions. These operations are exposed through the Python application APIs.

---

## License

License not yet specified.