"""Module 1: Templated chain.

This module will build a LangChain chain from a PromptTemplate and a basic
output parser (StrOutputParser). For now it only prints a placeholder message
so the command-line dispatcher in main.py can be tested.

Called by main.py when the user runs:
    python -m src.main template --topic "your topic here"
"""


# main.py imports this function by name and passes it the --topic value.
# It takes the topic as a plain string, so this module never touches argparse
# (the assignment says only main.py should parse the command line).
def run_templated_chain(topic: str) -> None:
    """Run the templated chain on a topic (placeholder for now)."""
    # TODO: build the PromptTemplate, connect it to the model and the output
    #       parser (prompt | llm | parser), then invoke it with the topic.
    # {topic!r} prints the value in quotes, so you can see exactly what came in.
    print(f"Module 1: Templated Chain (topic = {topic!r})")
