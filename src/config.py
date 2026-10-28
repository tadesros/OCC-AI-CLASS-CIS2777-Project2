"""Central configuration for the whole application.

Values that more than one module needs live here, so they are defined once and
imported where needed instead of being hard-coded in several files.

Model settings can be overridden without editing code by setting environment
variables (or a .env file), e.g.  OLLAMA_MODEL=llama3.1
"""

import os

from dotenv import load_dotenv

# Read a .env file if one exists (python-dotenv is already in requirements.txt).
load_dotenv()

# --- Model settings -------------------------------------------------------
# Name of the local Ollama model. Run `ollama list` to see what's installed.
MODEL_NAME = os.getenv("OLLAMA_MODEL", "llama3.2")

# Where the Ollama server is running (this is Ollama's default address).
OLLAMA_BASE_URL = os.getenv("OLLAMA_BASE_URL", "http://localhost:11434")

# 0.0 = consistent, predictable replies (good for tools and JSON output).
# Higher values (e.g. 0.7) = more varied, creative replies (good for chat).
PRECISE_TEMPERATURE = 0.0
CHAT_TEMPERATURE = float(os.getenv("OLLAMA_TEMPERATURE", "0.7"))

# --- Command words --------------------------------------------------------
# frozenset = a set that can't be changed by accident elsewhere in the code.
# Words that quit the whole program, from the main menu or from inside a chat.
EXIT_COMMANDS = frozenset({"exit", "quit"})

# Words that leave a chat and go back to the main menu.
MENU_COMMANDS = frozenset({"menu", "back"})
