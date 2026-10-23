"""Module 3: Basic chat loop (no memory).

This module runs a multi-turn chat: the user types a message, the program
replies, and this repeats until the user types a command to leave.
"""

from langchain_ollama import ChatOllama

from src.config import EXIT_COMMANDS, MENU_COMMANDS


def _response_text(response: object) -> str:
    """Convert a LangChain response into plain text for printing."""
    if response is None:
        return ""

    content = getattr(response, "content", None)
    if isinstance(content, str):
        return content.strip()
    if isinstance(content, list):
        parts = []
        for item in content:
            if isinstance(item, str):
                parts.append(item)
            else:
                parts.append(str(item))
        return " ".join(parts).strip()
    return str(response).strip()


def run_basic_chat() -> str:
    """Run the chat loop and return "menu" or "exit" depending on how the user left."""
    llm = ChatOllama(model="llama3.2")  # change to a model from `ollama list`

    print("\n--- Module 3: Basic Chat ---")
    print("Type 'menu' to return to the main menu or 'exit' to quit.\n")

    while True:
        user_text = input("You: ").strip()

        if not user_text:
            continue

        command = user_text.lower()
        if command in EXIT_COMMANDS:
            return "exit"
        if command in MENU_COMMANDS:
            return "menu"

        try:
            response = llm.invoke(user_text)
            assistant_reply = _response_text(response)
            if not assistant_reply:
                assistant_reply = f"(no response) You said: {user_text}"
        except Exception as exc:  # Keep the app usable even if Ollama is down.
            assistant_reply = f"(LLM unavailable: {exc}) You said: {user_text}"

        print(f"Assistant: {assistant_reply}")
