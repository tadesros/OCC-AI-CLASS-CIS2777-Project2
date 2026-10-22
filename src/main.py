# argparse is Python’s built-in library for reading the words you type after the program name on the command line and turning them into variables your code can use.
import argparse
# sys is another built-in Python module. It gives your program access to things about the Python interpreter and the environment it’s running in.
import sys

# Using Sequence is more flexible than specifying list[str], because the function only requires an ordered, indexable collection—not specifically a list.
from collections.abc import Sequence

#from __future__ import annotations


# --- Mode handlers --------------------------------------------------------
# Each _run_* function below is the handler for one command-line mode, for
# example `python -m src.main tool-chat`.
#
# How they are called:
#   - build_parser() attaches each handler to its mode with set_defaults(func=...).
#   - main() then calls args.func(args), so the right handler runs without an
#     if/elif chain.
#   - Every handler takes `args` (the parsed command-line input) so they all
#     share one signature, even when a mode needs no arguments.
# What they do:
#   - Each handler imports its feature module only when that mode is chosen
#     (a "lazy import"), then calls that module's run function.
#   - This keeps startup fast, and `--help` still works even if a feature
#     module is unfinished or has an error.
def _run_template(args: argparse.Namespace) -> None:
    # Lazy import: only load the templated chain when this mode is selected.
    from src.chains.templated_chain import run_templated_chain

    # Pass the --topic value from the command line to the chain.
    run_templated_chain(args.topic)


def _run_structured(args: argparse.Namespace) -> None:
    # Lazy import: only load the structured-output chain when needed.
    from src.chains.structured_chain import run_structured_chain

    # Pass the --input text from the command line to the chain.
    run_structured_chain(args.input)


def _run_chat(args: argparse.Namespace) -> str | None:
    # Lazy import: only load the basic chat module when needed.
    from src.chat.basic_chat import run_basic_chat

    # Start a multi-turn chat loop that does not remember earlier turns.
    # Return what the loop returned ("menu" or "exit") so the main menu knows
    # whether to show itself again or quit.
    return run_basic_chat()


def _run_memory_chat(args: argparse.Namespace) -> str | None:
    # Lazy import: only load the memory chat module when needed.
    from src.chat.memory_chat import run_memory_chat

    # Start a multi-turn chat loop that keeps the conversation history.
    return run_memory_chat()


def _run_tool_chat(args: argparse.Namespace) -> str | None:
    # Lazy import: only load the tool-calling module when needed.
    from src.tools.tool_chat import run_tool_chat

    # Start a chat where the model decides which tool to call.
    return run_tool_chat()


# --- Main menu ------------------------------------------------------------
# The menu runs when the user starts the program with no mode:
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
            _run_template(argparse.Namespace(topic=topic))
        elif choice == "2":
            text = input("Enter a topic to build a study guide for: ").strip()
            # An empty topic gives the model nothing to work with, so go back
            # to the menu instead of running the chain.
            if not text:
                print("Please enter a topic.")
                continue
            _run_structured(argparse.Namespace(input=text))
        elif choice in chat_modes:
            # Run the chat; when it ends, check how the user left it.
            result = chat_modes[choice](args)
            if result == "exit":
                print("Goodbye!")
                return
            # Otherwise ("menu"), the loop repeats and the menu shows again.
        else:
            print("Invalid choice. Please enter a number from 1 to 6.")


# --- Argument parser ----------------------------------------------------

# How build_parser() 
#
# This program has several "modes" (template, structured, chat, memory-chat,
# tool-chat). The user picks one by typing its name after the program name:
#
#     python -m src.main chat
#     python -m src.main template --topic "volcanoes"
#
# build_parser() tells argparse which modes exist and what each one needs.
# It does not run anything. It only describes the command line.
## Step by step:
#   1. Create the main parser (ArgumentParser). This is the "front door" that
#      reads everything the user typed.
#   2. Add "subparsers". Think of each subparser as its own mini command-line
#      with its own rules. The mode name the user typed is saved in
#      args.command. required=False means the user may leave the mode out;
#      in that case the main menu runs instead (see parser.set_defaults).
#   3. For each mode, call subparsers.add_parser("name", ...) to register it.
#      The help text is what shows up when the user runs --help.
#   4. If a mode needs extra input, add it with add_argument(). Here,
#      `template` needs --topic and `structured` needs --input. required=True
#      makes argparse show an error if the user leaves it out.
#   5. Call set_defaults(func=...) to link the mode to its handler function
#      (the _run_* functions above). When the user picks that mode, the
#      handler is stored in args.func.
#   6. Return the finished parser so main() can use it to read the real
#      command line.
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

# How main() works (student explanation):
#
# main() is the entry point. It ties everything together: it builds the
# parser, reads what the user typed, runs the chosen mode, and reports
# whether it worked.
#
# Step by step:
#   1. build_parser() creates the parser that knows about all the modes.
#   2. parse_args(argv) reads the command line and returns `args`, an object
#      holding the mode and any options. If the user typed something invalid
#      (a missing --topic, an unknown mode), argparse prints an error and
#      exits on its own before the next step.
#      argv=None means "read the real command line". Passing a list, such as
#      main(["chat"]), lets tests run main() without typing anything.
#   3. args.func(args) calls the handler that set_defaults() attached to the
#      chosen mode, such as _run_chat. It runs inside a try block so any
#      problems can be handled in one place.
#   4. The except blocks catch two kinds of problems:
#        - KeyboardInterrupt: the user pressed Ctrl+C. We print a friendly
#          goodbye instead of a long error message.
#        - Exception: anything else that goes wrong. We print a short
#          "Error: ..." message to stderr (the error stream) instead of
#          dumping a traceback on the user.
#   5. The return value is an exit code, a number the operating system
#      receives when the program ends:
#        0   = success
#        1   = a general error
#        130 = stopped with Ctrl+C (the standard code for that)
#      The bottom of the file passes it to sys.exit(), so scripts and
#      terminals can tell whether the program succeeded.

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
