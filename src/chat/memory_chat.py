"""Module 4: Chat with memory.

This module runs a chat loop like basic_chat.py, but it keeps the
conversation history so the model can remember earlier turns.
"""
import warnings

from langchain_ollama import ChatOllama
# Stores the list of past messages for one conversation.
from langchain_core.chat_history import InMemoryChatMessageHistory
# Build the prompt; MessagesPlaceholder is where the saved history gets inserted.
from langchain_core.prompts import ChatPromptTemplate, MessagesPlaceholder
# Wraps a chain so it automatically loads and saves history on every call.
from langchain_core.runnables.history import RunnableWithMessageHistory

# Shared command words, defined once in config.py.
from src.config import EXIT_COMMANDS, MENU_COMMANDS, MODEL_NAME, OLLAMA_BASE_URL, PRECISE_TEMPERATURE

# Hide the deprecation warning for RunnableWithMessageHistory. It still works for this assignment.
warnings.filterwarnings("ignore", message=".*RunnableWithMessageHistory is deprecated.*")

# This helper function converts a LangChain model response into a plain string so it can be printed cleanly. The function is careful because chat-model responses are not always simple strings—they may be None, a single string, a list of content parts, or a richer object with a .content attribute.
def _response_text(response: object) -> str:
    """Convert a LangChain response into plain text for printing."""
    # No response at all: return an empty string so the caller can show a fallback.
    if response is None:
        return ""

    # Chat model replies keep their text in a .content attribute.
    content = getattr(response, "content", None)
    if isinstance(content, str):
        return content.strip()
    # Content can also be a list of pieces; turn each piece into text and join them.
    if isinstance(content, list):
        parts = []
        for item in content:
            if isinstance(item, str):
                parts.append(item)
            else:
                parts.append(str(item))
        return " ".join(parts).strip()
    # Last resort: no usable .content, so print the whole object as text.
    return str(response).strip()


def run_memory_chat() -> str:
    """Run the memory chat loop and return "menu" or "exit"."""

    # Load the local model from config (temperature 0.0 makes replies as consistent as possible)
    llm = ChatOllama(model=MODEL_NAME, base_url=OLLAMA_BASE_URL, temperature=PRECISE_TEMPERATURE)

    # Prompt with placeholder for the conversation history. The model will see the entire
    # history on every turn, which is how it "remembers" earlier messages.
    prompt = ChatPromptTemplate.from_messages(
        [
            (
                "system",
                "You are a friendly trip-planning assistant. Early in the conversation, learn the "
                "user's name, where they want to go, their budget, and what they enjoy. "
                "In every later answer, use those details: greet them by name and tailor "
                "suggestions to their destination, budget, and interests. Keep answers brief.",
            ),
            MessagesPlaceholder(variable_name="history"),
            ("human", "{input}"),
        ]
    )
    # Only build the memory chain if the model supports the | (pipe) operator.
    if hasattr(llm, "__or__"):

        # Chain the Prompt and model   
        chain = prompt | llm

        # Store the conversation history in memory. Each session has its own history.
        session_store: dict[str, InMemoryChatMessageHistory] = {}

        # Function to get the history for a given session ID. If the session ID doesn't exist, create a new InMemoryChatMessageHistory.
        def get_history(session_id: str) -> InMemoryChatMessageHistory:
            if session_id not in session_store:
                session_store[session_id] = InMemoryChatMessageHistory()
            return session_store[session_id]
        # Wrap the chain with RunnableWithMessageHistory to manage the conversation history. The input_messages_key and history_messages_key parameters specify the keys in the input dictionary that correspond to the user's input and the conversation history, respectively.
        memory_chain = RunnableWithMessageHistory(
            chain,
            get_history,
            input_messages_key="input",
            history_messages_key="history",
        )
    else:
        # No pipe support: fall back to calling the model directly, without memory.
        memory_chain = None

    print("\n--- Module 4: Memory Chat ---")
    print("I'm your trip planner. Tell me your name, destination, budget, and interests.")
    print("Type 'history' to see what I remember, 'menu' to return, or 'exit' to quit.\n")

    # One fixed session ID, so every message in this chat shares the same history.
    session_id = "default-session"

    # Start the chat loop. The user can type messages, and the model will respond. The conversation history is maintained across turns.
    while True:
        user_text = input("You: ").strip()
        # Ignore empty input and ask again.
        if not user_text:
            continue

        # Compare in lowercase so "Menu" and "EXIT" also work.
        command = user_text.lower()
        if command in EXIT_COMMANDS:
            return "exit"
        if command in MENU_COMMANDS:
            return "menu"
        # Show every message stored in memory so far, to prove memory is working.
        if command == "history":
            messages = get_history(session_id).messages
            if not messages:
                print("(memory is empty)\n")
            for msg in messages:
                speaker = "You" if msg.type == "human" else "Assistant"
                print(f"  {speaker}: {msg.content}")
            print()
            continue

        try:
            if memory_chain is not None:
                # The session_id tells the wrapper which saved history to load and update.
                response = memory_chain.invoke(
                    {"input": user_text},
                    config={"configurable": {"session_id": session_id}},
                )
            
            else:
                response = llm.invoke(user_text)
            assistant_reply = _response_text(response)
            # Show a placeholder if the model returned nothing.
            if not assistant_reply:
                assistant_reply = f"(no response) You said: {user_text}"
        except Exception as exc:  # Keep the app usable even if Ollama is down.
            assistant_reply = f"(LLM unavailable: {exc}) You said: {user_text}"

        print(f"Assistant: {assistant_reply}")
