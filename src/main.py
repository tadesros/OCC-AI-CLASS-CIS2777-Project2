# argparse is Python’s built-in library for reading the words you type after the program name on the command line and turning them into variables your code can use.
import argparse

# sys is another built-in Python module. It gives your program access to things about the Python interpreter and the environment it’s running in.
import sys

# A Sequence is any ordered collection you can index into
from collections.abc import Sequence

#  1. Call Templated Chain
def _run_template(args: argparse.Namespace) -> None:
    # Lazy import: only load the templated chain when this mode is selected.
    from src.chains.templated_chain import run_templated_chain

    # Pass the --topic value from the command line to the chain.
    run_templated_chain(args.topic)

#  2. Call Structured Output Chain
def _run_structured(args: argparse.Namespace) -> None:
    # Lazy import: only load the structured-output chain when needed.
    from src.chains.structured_chain import run_structured_chain

    # Pass the --input text from the command line to the chain.
    run_structured_chain(args.input)

# 3. Call Basic Chat Loop
def _run_chat(args: argparse.Namespace) -> str | None:
    # Lazy import: only load the basic chat module when needed.
    from src.chat.basic_chat import run_basic_chat

    # Start a multi-turn chat loop that does not remember earlier turns.
    # Return what the loop returned ("menu" or "exit") so the main menu knows
    # whether to show itself again or quit.
    return run_basic_chat()

# 4. Call Memory Chat Loop
def _run_memory_chat(args: argparse.Namespace) -> str | None:
    # Lazy import: only load the memory chat module when needed.
    from src.chat.memory_chat import run_memory_chat

    # Start a multi-turn chat loop that keeps the conversation history.
    return run_memory_chat()

# 5. Call Tool Chat Loop
def _run_tool_chat(args: argparse.Namespace) -> str | None:
    # Lazy import: only load the tool-calling module when needed.
    from src.tools.tool_chat import run_tool_chat

    # Start a chat where the model decides which tool to call.
    return run_tool_chat()

# Main Menu Text
MENU_TEXT = """
==========================================
   LangChain AI Assistant - Main Menu
==========================================
  1. Templated Chain
  2. Structured output
  3. Basic chat (no memory)
  4. Chat with memory
  5. Tool chat
  6. Exit
==========================================
Inside a chat, type 'menu' to come back here or 'exit' to quit."""

#  --- Main menu ------------------------------------------------------------
#  The menu runs when the user starts the program with no mode:
#
#     python -m src.main
#     python -m src.main menu
#
# It shows a numbered list, runs the chosen mode, and then shows the list
# again. It reuses the same _run_* handlers as the command line, so each
# feature is still written in only one place.
#
# How the user moves around:
#   - In the menu, type a number to pick a mode, or 6 / "exit" to quit.
#   - template and structured run once, then return to the menu on their own.
#   - Inside a chat, type "menu" to come back here or "exit" to quit.
#     The chat loop returns "menu" or "exit" so the menu knows what to do.
def _run_menu(args: argparse.Namespace) -> None:
    """Show the main menu in a loop until the user chooses to exit."""
    # Imported here (lazily) like the feature modules above.
    from src.config import EXIT_COMMANDS

    # Map each chat option number to its handler. Each one returns
    # "menu" or "exit" when its chat loop ends.
    chat_modes = {
        "3": _run_chat,
        "4": _run_memory_chat,
        "5": _run_tool_chat,
    }

    # Enter Loop for Menu
    while True:
        print(MENU_TEXT)
        # .strip() removes extra spaces; .lower() makes "EXIT" match "exit".
        choice = input("Choose an option: ").strip().lower()

        if choice in ("0", "6") or choice in EXIT_COMMANDS:
            print("Goodbye!")
            return

        if choice == "1":
            # The command line would supply --topic, so ask for it here and
            # wrap it in a Namespace so the same handler can be reused.
            topic = input("Enter a topic: ").strip()
            # An empty topic gives the model nothing to explain, so go back
            # to the menu instead of running the chain.
            if not topic:
                print("Please enter a topic.")
                continue
            # Run the templated chain with the topic. The handler expects a Namespace
            _run_template(argparse.Namespace(topic=topic))
        elif choice == "2":
            text = input("Enter a topic to build a study guide for: ").strip()
            # An empty topic gives the model nothing to work with, so go back
            # to the menu instead of running the chain.
            if not text:
                print("Please enter a topic.")
                continue
            # Run the structured chain with the text. 
            _run_structured(argparse.Namespace(input=text))
        elif choice in chat_modes:
            # Run the chat; when it ends, check how the user left it.
            result = chat_modes[choice](args)
            # If the user typed "exit" in the chat.
            if result == "exit":
                print("Goodbye!")
                return
            # Otherwise ("menu"), the loop repeats and the menu shows again.
        else:
            print("Invalid choice. Please enter a number from 1 to 6.")

#  This function builds the command-line interface for the application using Python’s argparse library. It creates a top-level parser with a human-friendly name and description, then registers one subcommand for each operating mode: template, structured, chat, memory-chat, tool-chat, and menu. The parser is designed around the idea that each mode corresponds to a different behavior of the app, and users select the behavior by typing a command such as template, chat, or memory-chat.
def build_parser() -> argparse.ArgumentParser:
    """Create the top-level parser and one subparser per mode."""
    # Top-level parser: `prog` is the name shown in usage/help text.
    parser = argparse.ArgumentParser(
        prog="python -m src.main",
        description="Modular command-line AI assistant built with LangChain.",
    )
    # If no mode is typed, args.func defaults to the main menu. A mode's own
    # set_defaults(func=...) below overrides this when a mode is chosen.
    parser.set_defaults(func=_run_menu)

    # Each mode (template, chat, ...) is a subcommand; `dest` stores which one
    # was chosen in args.command. It is optional so the menu can run instead.
    subparsers = parser.add_subparsers(
        dest="command",
        required=False,
        metavar="MODE",
        help="Mode to run",
    )

    # Mode: template — requires --topic. set_defaults(func=...) attaches the
    # handler so main() can call args.func(args) without an if/elif chain.
    template = subparsers.add_parser(
        "template",
        help="Run the templated prompt chain on a topic.",
    )
    template.add_argument(
        "--topic",
        required=True,
        help="Topic to send to the prompt template.",
    )
    template.set_defaults(func=_run_template)

    # Mode: structured — requires --input text to process.
    structured = subparsers.add_parser(
        "structured",
        help="Generate and validate structured output.",
    )
    structured.add_argument(
        "--input",
        required=True,
        help="Text the structured chain should process.",
    )
    structured.set_defaults(func=_run_structured)

    # Modes below take no extra arguments, only a handler.
    chat = subparsers.add_parser(
        "chat",
        help="Start a multi-turn chat (no memory).",
    )
    chat.set_defaults(func=_run_chat)

    memory_chat = subparsers.add_parser(
        "memory-chat",
        help="Start a multi-turn chat that remembers the conversation.",
    )
    memory_chat.set_defaults(func=_run_memory_chat)

    tool_chat = subparsers.add_parser(
        "tool-chat",
        help="Chat where the model chooses which tool to run.",
    )
    tool_chat.set_defaults(func=_run_tool_chat)

    # Mode: menu — the same interactive menu you get with no mode at all.
    menu = subparsers.add_parser(
        "menu",
        help="Show the interactive main menu (also the default).",
    )
    menu.set_defaults(func=_run_menu)

    return parser

# This function is the program’s top-level entry point. It accepts an optional list of command-line arguments, argv, and returns an integer exit code. The type annotation Sequence[str] | None means it can accept either a sequence of strings such as a list, or no value at all, in which case argparse will automatically read from sys.argv. The function creates a parser with build_parser(), parses the incoming arguments, and stores the result in args.
def main(argv: Sequence[str] | None = None) -> int:
    """Parse arguments, run the selected mode, and return an exit code."""
    parser = build_parser()
    # argv=None makes argparse read from sys.argv; tests can pass a list instead.
    args = parser.parse_args(argv)

    try:
        # Call the handler registered for the chosen mode.
        args.func(args)
    except KeyboardInterrupt:
        # Ctrl+C: exit quietly with 130, the conventional code for SIGINT.
        print("\nInterrupted. Goodbye!")
        return 130
    except EOFError:
        # Ctrl+Z then Enter (Windows) or Ctrl+D (Mac/Linux) ends input().
        # Treat it as a normal exit instead of an error.
        print("\nGoodbye!")
        return 0
    except Exception as exc:  # Show a clean message instead of a traceback.
        print(f"Error: {exc}", file=sys.stderr)
        return 1
    # 0 means success.
    return 0

# Run main() only when executed as a script, and pass its return value to the
# OS as the process exit code.
if __name__ == "__main__":
    sys.exit(main())
