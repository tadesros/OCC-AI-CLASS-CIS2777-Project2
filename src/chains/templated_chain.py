"""Module 1: Templated chain.

PromptTemplate (one of the simplest chains) is a chain that takes a prompt template, fills in the variables, sends it to an LLM, and parses the output.
Injects a topic into a prompt

Prompt -> LLM -> Parser -> Output

Called by main.py when the user runs:
    python -m src.main template --topic "your topic here"
"""
from langchain_core.prompts import PromptTemplate
from langchain_core.output_parsers import StrOutputParser
from langchain_ollama import ChatOllama

# main.py imports this function by name and passes it the --topic value.
# It takes the topic as a plain string, so this module never touches argparse
# (the assignment says only main.py should parse the command line).
def run_templated_chain(topic: str) -> None:

    # 1. Create a dynamic prompt with passed variable
    prompt = PromptTemplate.from_template(
        "Write a short, friendly explanation of {topic} for a beginner."
    )

    # 2. Model and parser
    llm = ChatOllama(model="llama3.2")  # change to a model from `ollama list`

    # 3 Parse the output as plain text
    output_parser = StrOutputParser()

    # 4. Chain: Prompt -> LLM -> Parser
    chain = prompt | llm | output_parser

    # 5. Run the chain with an input. The dict key must match the
    # {topic} placeholder in the template.
    result = chain.invoke({"topic": topic})
    print(result)
