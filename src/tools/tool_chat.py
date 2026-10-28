"""Module 5: Tool-based chat.

This module defines a small set of tools and asks the model to choose between
those tools based on the user request. The selected tool runs and its return
value is shown to the user.
"""

import json

from langchain_ollama import ChatOllama
from langchain_core.prompts import ChatPromptTemplate

from src.config import EXIT_COMMANDS, MENU_COMMANDS, MODEL_NAME, OLLAMA_BASE_URL, PRECISE_TEMPERATURE

# This function adds two numbers and returns the result as a formatted string. It takes two parameters, left and right, which are both floats. The function computes the sum of these two numbers and returns a string that shows the original numbers and their sum in a readable format.
def add_numbers(left: float, right: float) -> str:
    """Add two numbers and return the result as text."""
    left, right = float(left), float(right)

    return f"{left} + {right} = {left + right}"

# This function converts a temperature from Celsius to Fahrenheit or vice versa. It takes two parameters: value, which is the numeric temperature, and unit, which indicates whether the input is in Celsius ("C") or Fahrenheit ("F"). The function performs the appropriate conversion based on the unit and returns a formatted string showing both the original and converted temperatures.
def convert_temperature(value: float, unit: str) -> str:
    """Convert a temperature from its given unit ("C" or "F") to the other one."""
    value = float(value)
    if unit.strip().upper().startswith("F"):
        celsius = (value - 32) * 5 / 9
        return f"{value}°F = {celsius:.1f}°C"
    fahrenheit = (value * 9 / 5) + 32
    return f"{value}°C = {fahrenheit:.1f}°F"

# This function calculates a tip based on a bill amount and a tip percentage, then returns a formatted string summarizing the result. It begins by converting both inputs to floats:
def calculate_tip(bill: float, percent: float) -> str:
    """Calculate the tip and total for a bill and a tip percentage."""
    bill = float(bill)
    percent = float(percent)
    tip = bill * percent / 100
    return f"Tip on ${bill:.2f} at {percent:g}% = ${tip:.2f} (total ${bill + tip:.2f})"

# Shown when the request doesn't match any tool, so the user knows what to ask.
HELP_MESSAGE = (
    "I can add two numbers, convert a temperature between C and F, or calculate a tip. "
    "Try: 'what is 2 plus 3', '100 celsius to F', or '20% tip on $45'."
)

# `TOOLS` is a dictionary that maps tool names to their corresponding functions.
TOOLS = {
    "add_numbers": add_numbers,
    "convert_temperature": convert_temperature,
    "calculate_tip": calculate_tip,
}

# This function takes a tool name and a dictionary of arguments, looks up the corresponding function in the TOOLS dictionary, and calls it with the provided arguments. If the tool name is not found, it raises a ValueError. The function returns the result of the tool call as a string.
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

# This function takes a tool name and a dictionary of arguments, looks up the corresponding function in the TOOLS dictionary, and calls it with the provided arguments. If the tool name is not found, it raises a ValueError. The function returns the result of the tool call as a string.
def _call_tool(tool_name: str, args: dict) -> str:
    """Call a named tool with the parsed argument dictionary."""
    if tool_name not in TOOLS:
        raise ValueError(f"Unknown tool: {tool_name}")

    fn = TOOLS[tool_name]
    return str(fn(**args))

# This function runs an interactive chat loop where the user can type messages, and the model decides which tool to call based on the input. The model's response is expected to be valid JSON containing the tool name and arguments. The function handles user commands to exit or return to the menu, and it gracefully manages errors in tool routing or model responses.
def run_tool_chat() -> str:
    """Run the tool chat loop and return "menu" or "exit"."""
    # format="json" makes Ollama emit valid JSON only (no prose or code fences).
    llm = ChatOllama(model=MODEL_NAME, base_url=OLLAMA_BASE_URL, format="json", temperature=PRECISE_TEMPERATURE)
    router_prompt = ChatPromptTemplate.from_messages(
        [
            (
                "system",
                "Return ONLY valid JSON with two keys: 'tool' and 'args'. "
                "Available tools: add_numbers(left, right), "
                "convert_temperature(value, unit) where unit is the unit of the number "
                "the user gives: 'C' for Celsius or 'F' for Fahrenheit. "
                "calculate_tip(bill, percent) where bill is the amount in dollars and "
                "percent is the tip percentage. "
                "value and numbers must be plain numbers, not strings. "
                'Examples: {{"tool": "add_numbers", "args": {{"left": 2, "right": 3}}}} '
                'and {{"tool": "convert_temperature", "args": {{"value": 34, "unit": "F"}}}} '
                'and {{"tool": "calculate_tip", "args": {{"bill": 45, "percent": 20}}}}. '
                "If the request does not match any tool (for example a greeting or a "
                'general question), return {{"tool": "none", "args": {{}}}}.',
            ),
            ("human", "{input}"),
        ]
    )
    # Chain the prompt and model. The model's reply is JSON naming a tool.
    router = router_prompt | llm

    print("\n--- Module 5: Tool Chat ---")
    print(HELP_MESSAGE)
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
            response = router.invoke({"input": user_text})
        except Exception as exc:  # Keep the app usable even if Ollama is down.
            print(f"Assistant: (model unavailable: {exc})")
            continue

        try:
            raw = _response_text(response)
            payload = json.loads(raw)
            if not isinstance(payload, dict):
                raise ValueError("reply was not a JSON object")
        except ValueError:  # json.JSONDecodeError is a kind of ValueError.
            print(f"Assistant: Sorry, I couldn't understand that. {HELP_MESSAGE}")
            continue

        tool_name = payload.get("tool")
        tool_args = payload.get("args", {})
        if not isinstance(tool_args, dict):
            tool_args = {}

        # Off-topic request (e.g. "hello"): the model picked "none" or a tool
        # that doesn't exist, so explain what the tools can do instead.
        if not isinstance(tool_name, str) or tool_name not in TOOLS:
            print(f"Assistant: {HELP_MESSAGE}")
            continue

        # Show which tool the model picked and the arguments it sent.
        print(f"[Tool selected: {tool_name} | args: {json.dumps(tool_args)}]")

        try:
            assistant_reply = _call_tool(tool_name, tool_args)
        except (TypeError, ValueError) as exc:  # Missing or non-numeric arguments.
            assistant_reply = f"I picked {tool_name}, but couldn't use those values ({exc}). {HELP_MESSAGE}"

        print(f"Assistant: {assistant_reply}")
