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
| `python-dotenv` | Loads optional settings from a `.env` file |
| `pytest` | Runs the automated tests |

Structured output is checked by a hand-written `validate_output()` function in `src/chains/structured_chain.py`.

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

### Troubleshooting startup

Run the application from the project root with:

```powershell
python -m src.main
```

Do not add `main` after the command. `main` is the Python module being run,
not one of the application's modes. To start a specific mode, use one of the
commands listed above, such as `python -m src.main chat`.

If Python reports `No module named dotenv`, select the same interpreter used
by your terminal in VS Code, then install the project dependencies:

```powershell
python -m pip install -r requirements.txt
```

If a chat reports that Ollama is unavailable, confirm that Ollama is installed,
running, and that the model name is spelled exactly `llama3.2`:

```powershell
ollama pull llama3.2
ollama list
```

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

### Memory chat

The memory chat acts as a trip planner. Tell it your name, destination, budget, and interests, and it uses those details in later answers. It uses LangChain's `RunnableWithMessageHistory` with an `InMemoryChatMessageHistory`, so the whole conversation is sent to the model on every turn.

Type `history` to print every message stored in memory.

Example conversation:

```
You: Hi, I'm Tom. I want to go to Chicago in December, budget about $800, and I love food and museums.
You: What should I do on my first day?
You: What's my name, and how much did I say I can spend?
```

The memory chat answers the last question correctly. The basic chat (`python -m src.main chat`) cannot, because it does not keep any history.

### Tool chat

The model reads your request and replies with JSON naming a tool and its arguments. The program parses that JSON, prints which tool was selected, and runs the matching Python function:

| Tool | Example request |
|---|---|
| `add_numbers` | `what is 2 plus 3` |
| `convert_temperature` | `34 degrees F in C`, `100 celsius to F` |
| `calculate_tip` | `20% tip on $45` |

Example:

```
You: 20% tip on $45
[Tool selected: calculate_tip | args: {"bill": 45, "percent": 20}]
Assistant: Tip on $45.00 at 20% = $9.00 (total $54.00)
```

## Configuration

All settings live in `src/config.py` and are imported where needed instead of being hard-coded:

| Setting | Default | Purpose |
|---|---|---|
| `MODEL_NAME` | `llama3.2` | Ollama model to use |
| `OLLAMA_BASE_URL` | `http://localhost:11434` | Address of the Ollama server |
| `PRECISE_TEMPERATURE` | `0.0` | Used for structured output, tools, and memory chat |
| `CHAT_TEMPERATURE` | `0.7` | Used for the templated chain and basic chat |
| `EXIT_COMMANDS` | `exit`, `quit` | Words that quit the program |
| `MENU_COMMANDS` | `menu`, `back` | Words that return to the main menu |

You can override the model settings without editing code by setting environment variables or adding a `.env` file in the project root:

```
OLLAMA_MODEL=llama3.1
OLLAMA_BASE_URL=http://localhost:11434
OLLAMA_TEMPERATURE=0.5
```

## Project structure

```
src/
  main.py            Command-line entry point and main menu
  config.py          Shared settings: model, Ollama URL, temperatures, command words
  utils.py           Shared helper that turns a model reply into plain text
  chains/            Templated and structured-output chains
  chat/              Basic chat and memory chat
  tools/             Tool chat and its tools
tests/               Automated tests for non-LLM logic (pytest)
screenshots/         Screenshots of each mode running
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
| `tests/test_utils.py` | Shared `response_text` helper |

To run one test by name, add `::` and the function name, for example `python -m pytest tests/test_tools.py::test_calculate_tip -v`.

## Screenshots

Screenshots of each mode are in the `screenshots/` folder. Each one shows the command that was typed and the program's output.

| File | What it shows |
|---|---|
| `01_help.png` | `python -m src.main --help` listing every mode |
| `02_template.png` | Templated chain explaining a topic |
| `03_structured.png` | Structured output passing validation |
| `04_basic_chat.png` | Multi-turn basic chat and exiting |
| `05_memory_chat.png` | Memory chat recalling earlier details, plus the `history` command |
| `06_basic_chat_no_memory.png` | Basic chat failing to recall the same details |
| `07_tool_chat.png` | Tool chat selecting two different tools |
| `08_tests.png` | All tests passing with `pytest` |
