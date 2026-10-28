# LangChain AI Assistant

A modular command-line AI assistant built with LangChain and a local Ollama model (`llama3.2`). It has five modes: a templated prompt chain, structured JSON output, a basic chat, a chat with memory, and a tool-calling chat.

## Requirements

- Python 3.10 or newer
- [Ollama](https://ollama.com) installed and running
- The `llama3.2` model pulled locally

### Python dependencies

All dependencies are pinned in `requirements.txt`. The main ones are:

| Package | Purpose |
|---|---|
| `langchain`, `langchain-core` | Prompt templates, chains, and message types |
| `langchain-ollama` | `ChatOllama` connection to the local model |
| `ollama` | Ollama client library |
| `pydantic` | Validation of structured output |
| `python-dotenv` | Loading environment settings |

## Installation

From the project root (the folder that contains `src/`):

```powershell
# 1. Create and activate a virtual environment
python -m venv .venv
.venv\Scripts\Activate.ps1          # macOS/Linux: source .venv/bin/activate

# 2. Install the dependencies
python -m pip install -r requirements.txt

# 3. Download the model (Ollama must be running)
ollama pull llama3.2
```

If PowerShell blocks the activate script, run `Set-ExecutionPolicy -Scope Process RemoteSigned` first.

## Running

Always run the program as a module from the project root, so the `src` imports resolve:

```powershell
python -m src.main
```

With no mode, this opens the interactive main menu. You can also run a mode directly.

### Modes and example commands

| Mode | Command | What it does |
|---|---|---|
| Menu | `python -m src.main` or `python -m src.main menu` | Shows the numbered main menu |
| Templated chain | `python -m src.main template --topic "volcanoes"` | Explains a topic using a prompt template |
| Structured output | `python -m src.main structured --input "photosynthesis"` | Builds a study guide as validated JSON |
| Basic chat | `python -m src.main chat` | Multi-turn chat with no memory of earlier turns |
| Memory chat | `python -m src.main memory-chat` | Multi-turn chat that remembers the conversation |
| Tool chat | `python -m src.main tool-chat` | The model picks a tool to run for your request |

Run `python -m src.main --help` to list every mode.

### Main menu

```
1. Templated Chain
2. Structured output
3. Basic chat (no memory)
4. Chat with memory
5. Tool chat
6. Exit
```

Type a number to choose a mode. Inside a chat, type `menu` (or `back`) to return to the menu, or `exit` (or `quit`) to leave the program.

### Tool chat

The model reads your request, picks one of these tools, and the program runs it:

| Tool | Example request |
|---|---|
| `add_numbers` | `what is 2 plus 3` |
| `convert_temperature` | `34 degrees F in C`, `100 celsius to F` |
| `calculate_tip` | `20% tip on $45` |

## Project structure

```
src/
  main.py            Command-line entry point and main menu
  config.py          Shared settings (exit and menu commands)
  chains/            Templated and structured-output chains
  chat/              Basic chat and memory chat
  tools/             Tool chat and its tools
tests/               Automated tests for non-LLM logic (pytest)
requirements.txt     Pinned Python dependencies
```

## Running the tests

The tests cover logic that does not call the model: the tool functions, the structured-output validation, and command-line parsing. They do not need Ollama to be running.

```powershell
python -m pytest tests -v
```

Run this from the project root with the virtual environment active.

### Running a single test file

Pass the file path instead of the folder:

```powershell
python -m pytest tests/test_tools.py -v
python -m pytest tests/test_validation.py -v
python -m pytest tests/test_parser.py -v
```

| Test file | What it covers |
|---|---|
| `tests/test_tools.py` | Tool functions and the tool dispatcher |
| `tests/test_validation.py` | Structured-output validation |
| `tests/test_parser.py` | Command-line argument parsing |

To run one test by name, add `::` and the function name, for example `python -m pytest tests/test_tools.py::test_calculate_tip -v`.

