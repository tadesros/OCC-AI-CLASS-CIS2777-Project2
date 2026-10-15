# argparse is Python’s built-in library for reading the words you type after the program name on the command line and turning them into variables your code can use.
import argparse
# sys is another built-in Python module. It gives your program access to things about the Python interpreter and the environment it’s running in.
import sys



from collections.abc import Sequence
from __future__ import annotations


# Each handler imports its feature module only when that mode is chosen.
# This keeps startup fast and lets `--help` work even while a module is
# still being written.

def _run_template(args: argparse.Namespace) -> None:
    from src.chains.templated_chain import run_templated_chain

    run_templated_chain(args.topic)


def _run_structured(args: argparse.Namespace) -> None:
    from src.chains.structured_chain import run_structured_chain

    run_structured_chain(args.input)


def _run_chat(args: argparse.Namespace) -> None:
    from src.chat.basic_chat import run_basic_chat

    run_basic_chat()


def _run_memory_chat(args: argparse.Namespace) -> None:
    from src.chat.memory_chat import run_memory_chat

    run_memory_chat()


def _run_tool_chat(args: argparse.Namespace) -> None:
    from src.tools.tool_chat import run_tool_chat

    run_tool_chat()


# --- Argument parser ----------------------------------------------------


def build_parser() -> argparse.ArgumentParser:
    """Create the top-level parser and one subparser per mode."""
    parser = argparse.ArgumentParser(
        prog="python -m src.main",
        description="Modular command-line AI assistant built with LangChain.",
    )
    subparsers = parser.add_subparsers(
        dest="command",
        required=True,
        metavar="MODE",
        help="Mode to run",
    )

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

    return parser


def main(argv: Sequence[str] | None = None) -> int:
    """Parse arguments, run the selected mode, and return an exit code."""
    parser = build_parser()
    args = parser.parse_args(argv)

    try:
        args.func(args)
    except KeyboardInterrupt:
        print("\nInterrupted. Goodbye!")
        return 130
    except Exception as exc:  # Show a clean message instead of a traceback.
        print(f"Error: {exc}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
