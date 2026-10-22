"""Module 3: Basic chat loop (no memory).

This module runs a multi-turn chat: the user types a message, the program
replies, and this repeats until the user types a command to leave.
For now the "reply" just echoes the message; the model will be added later.
Each turn is independent, so nothing is remembered between messages.

Called by main.py when the user runs:
    python -m src.main chat
or picks option 3 from the main menu.
"""

# Shared command words, defined once in config.py.
from src.config import EXIT_COMMANDS, MENU_COMMANDS


def run_basic_chat() -> str:
    """Run the chat loop and return "menu" or "exit" depending on how the user left."""
    print("\n--- Module 3: Basic Chat ---")
    print("Type 'menu' to return to the main menu or 'exit' to quit.\n")

    # Keep asking for input until the user types a leave command.
    while True:
        user_text = input("You: ").strip()

        # Skip empty lines (the user just pressed Enter).
        if not user_text:
            continue

        # Compare in lowercase so "Exit" and "EXIT" also work.
        command = user_text.lower()
        if command in EXIT_COMMANDS:
            return "exit"   # main.py's menu sees this and quits the program
        if command in MENU_COMMANDS:
            return "menu"   # main.py's menu sees this and shows itself again

        # TODO: replace this echo with a call to the model (llm.invoke(...)).
        print(f"Assistant: (placeholder) You said: {user_text}")
