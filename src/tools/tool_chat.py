"""Module 5: Tool-based chat.

This module will define at least two tools as regular Python functions. The
model reads the user's message and decides which tool to use; this code then
parses that choice and calls the matching function.
For now the "reply" just echoes the message.

Called by main.py when the user runs:
    python -m src.main tool-chat
or picks option 5 from the main menu.
"""

# Shared command words, defined once in config.py.
from src.config import EXIT_COMMANDS, MENU_COMMANDS


def run_tool_chat() -> str:
    """Run the tool chat loop and return "menu" or "exit"."""
    print("\n--- Module 5: Tool Chat ---")
    print("Type 'menu' to return to the main menu or 'exit' to quit.\n")

    # TODO: 1. Write two (or more) clearly different tool functions,
    #          e.g. a calculator and a unit converter.
    #       2. Keep a dictionary mapping tool names to those functions.
    #       3. Ask the model which tool to use, parse its answer, look up the
    #          function in the dictionary, and call it.
    # Tip: the tool functions and the parsing are easy targets for tests/.

    while True:
        user_text = input("You: ").strip()
        if not user_text:
            continue

        command = user_text.lower()
        if command in EXIT_COMMANDS:
            return "exit"
        if command in MENU_COMMANDS:
            return "menu"

        # TODO: replace this echo with: ask the model -> pick tool -> run it.
        print(f"Assistant: (placeholder) You said: {user_text}")
