# NOVA

### Next-generation Observant Virtual Assistant



NOVA is a Python-based AI desktop assistant for Windows, designed to evolve into an intelligent, context-aware assistant with voice interaction, persistent memory, proactive assistance, and privacy-controlled PC automation.



## Current Development Status



- Version: 0.1.0

- Current phase: Phase 1 - Core Foundation

- Python version: 3.12



### Implemented



- Project structure and configuration management

- JSON configuration loading and validation

- File and console logging

- Assistant lifecycle controller

- Startup and shutdown management

- Error and interruption handling

- Logging resource cleanup

- Automated testing with pytest

- Git version control



### Planned



- AI conversation engine

- Persistent memory

- Voice interaction

- Ambient context awareness

- Proactive assistance

- Privacy-controlled PC automation

- GitHub intelligence

- Desktop interface



## Technology Stack



- Python 3.12

- JSON

- Python Logging

- OpenAI Python SDK (dependency; integration planned)

- python-dotenv (dependency; environment loading planned)

- pytest



## Project Structure



```text

NOVA/

|-- config/

|   `-- settings.json

|-- core/

|   |-- \_\_init\_\_.py

|   |-- assistant.py

|   `-- logger.py

|-- data/

|-- interfaces/

|-- logs/

|-- memory/

|-- privacy/

|-- tools/

|-- tests/

|   |-- \_\_init\_\_.py

|   |-- test\_assistant.py

|   |-- test\_assistant\_cleanup.py

|   |-- test\_config.py

|   `-- test\_logger.py

|-- .env.example

|-- .gitignore

|-- app.py

|-- config\_loader.py

|-- requirements.txt

|-- requirements-dev.txt

`-- README.md

```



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

.\\venv\\Scripts\\Activate.ps1

```



### 4. Install development dependencies



```powershell

python -m pip install -r requirements-dev.txt

```



## Configuration



NOVA uses `config/settings.json` for application configuration.



Available settings include:



- assistant\_name

- owner\_name

- mode

- voice\_enabled

- memory\_enabled

- auto\_git\_enabled

- notifications\_enabled

- log\_level



The `.env.example` file provides a template for future environment-variable configuration.



OpenAI API integration and automatic `.env` loading have not yet been implemented.



Never commit actual API keys or other secrets to Git.



## Running NOVA



Run the application from the project root:



```powershell

python app.py

```



## Testing



Run the complete test suite:



```powershell

python -m pytest tests -v

```



Run configuration tests:



```powershell

python -m pytest tests\\test\_config.py -v

```



## Logging



NOVA maintains application logs in:



```text

logs/nova.log

```



Logging supports:



- DEBUG

- INFO

- WARNING

- ERROR

- CRITICAL



Both console and file logging are supported.



## Development Principles



- Modular and maintainable architecture

- Explicit application lifecycle management

- Reliable resource cleanup

- Privacy-first design

- Separate permissions for observing, remembering, and executing

- Automated testing before introducing new features

- Explicit approval for sensitive operations



## Current Limitations



NOVA is currently in its core foundation phase.



The following capabilities have not yet been implemented:



- Interactive AI conversation

- OpenAI API integration

- Voice recognition and speech synthesis

- Persistent memory

- Ambient monitoring

- Proactive intelligence

- PC automation

- Desktop user interface



These capabilities are planned for future development phases.



## License



License not yet specified.
