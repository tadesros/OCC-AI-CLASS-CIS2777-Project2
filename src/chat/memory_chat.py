"""Module 4: Chat with memory.

This module runs a chat loop like basic_chat.py, but it will keep the
conversation history so the model can remember earlier turns. The assignment
requires RunnableWithMessageHistory and InMemoryChatMessageHistory.
For now the "reply" just echoes the message.

Called by main.py when the user runs:
    python -m src.main memory-chat
or picks option 4 from the main menu.
"""

# Shared command words, defined once in config.py.
from src.config import EXIT_COMMANDS, MENU_COMMANDS


def run_memory_chat() -> str:
    """Run the memory chat loop and return "menu" or "exit"."""
    print("\n--- Module 4: Memory Chat ---")
    print("Type 'menu' to return to the main menu or 'exit' to quit.\n")

    # TODO: create an InMemoryChatMessageHistory here, wrap the chain in
    #       RunnableWithMessageHistory, and reuse the same session_id on every
    #       turn so the history carries forward.
    # Demo idea: tell the model your name early, then ask for it later.

    while True:
        user_text = input("You: ").strip()
        if not user_text:
            continue

        # Check for leave commands before sending anything to the model.
        command = user_text.lower()
        if command in EXIT_COMMANDS:
            return "exit"
        if command in MENU_COMMANDS:
            return "menu"

        # TODO: replace this echo with the memory-enabled chain.
        print(f"Assistant: (placeholder) You said: {user_text}")
