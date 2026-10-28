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

from src.config import MODEL_NAME, OLLAMA_BASE_URL, CHAT_TEMPERATURE

# main.py imports this function by name and passes it the --topic value.
# It takes the topic as a plain string, so this module never touches argparse
# (the assignment says only main.py should parse the command line).
def run_templated_chain(topic: str) -> None:

    # 1. Create a dynamic prompt with passed variable.
    # The prompt gives the model a persona (an analogy-loving teacher) and a
    # fixed three-line format, so every reply is short and easy to check.
    prompt = PromptTemplate.from_template(
        "You are a patient teacher who explains ideas using everyday analogies. "
        "Explain {topic} to a curious beginner using ONE analogy only. "
        "Reply with exactly three lines and nothing else: no introduction, "
        "no extra analogies, and nothing after the third line. "
        "Keep each line under 25 words:\n"
        "Analogy: <one comparison to something from daily life>\n"
        "Explanation: <two short sentences that follow the analogy>\n"
        "Remember it: <one short sentence they can repeat later>"
    )

    # 2. Model and parser
    # Model name and settings come from src/config.py.
    llm = ChatOllama(model=MODEL_NAME, base_url=OLLAMA_BASE_URL, temperature=CHAT_TEMPERATURE)

    # 3 Parse the output as plain text
    output_parser = StrOutputParser()

    # 4. Chain: Prompt -> LLM -> Parser
    chain = prompt | llm | output_parser

    # 5. Run the chain with an input. The dict key must match the
    # {topic} placeholder in the template.
    result = chain.invoke({"topic": topic})
    print(result)
