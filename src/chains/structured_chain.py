"""Module 2: Structured output chain.

This module will ask the model for output in a fixed format (for example JSON
or labeled fields) and then validate that the output matches that format.
For now it only prints a placeholder message.

Called by main.py when the user runs:
    python -m src.main structured --input "your input here"
"""


# main.py passes the --input text to this function as a plain string.
def run_structured_chain(text: str) -> None:
    """Run the structured output chain on the input text (placeholder for now)."""
    # TODO: build a prompt that asks for a clearly defined format,
    #       run the chain, then check the result (parse the JSON, count the
    #       items, confirm the required fields are present).
    # Tip: put the validation in its own function so tests/ can test it
    #      without calling the model.
    print(f"Module 2: Structured Output Chain (input = {text!r})")
