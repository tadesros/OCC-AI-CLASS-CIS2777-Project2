"""Module 2: Structured output chain.

Asks the model for a study guide in a fixed JSON format, then validates the
reply (valid JSON, required keys, exactly 3 key points, allowed difficulty)
before printing it.
"""
import json

from langchain_core.prompts import PromptTemplate
from langchain_core.output_parsers import StrOutputParser
from langchain_ollama import ChatOllama

from src.config import MODEL_NAME, OLLAMA_BASE_URL, PRECISE_TEMPERATURE

# What a valid reply must look like. Change these if the prompt's format changes.
REQUIRED_KEYS = {"topic", "summary", "key_points", "difficulty"}
DIFFICULTIES = ("beginner", "intermediate", "advanced")


def validate_output(raw: str) -> dict:
    """Parse the model's reply as JSON and check it has the expected structure.
    Returns the parsed dictionary, or raises ValueError with a descriptive message.
    """
    # Some models wrap JSON in ```json code fences, so strip them.
    cleaned = raw.strip()
    if cleaned.startswith("```"):
        cleaned = cleaned[3:].strip()  # remove the opening fence
        if cleaned.lower().startswith("json"):
            cleaned = cleaned[4:].strip()  # remove the "json" language tag
        cleaned = cleaned.rstrip("`").strip()  # remove the closing fence

    # Check 1: the text must parse as JSON at all.
    try:
        data = json.loads(cleaned)
    except json.JSONDecodeError as e:
        raise ValueError(f"Output is not valid JSON: {e}")

    # Check 2: the top level must be an object ({...}), not a list or a string.
    if not isinstance(data, dict):
        raise ValueError("Output must be a JSON object.")

    # Check 3: every required key is present (set difference = what is absent).
    missing = REQUIRED_KEYS - data.keys()
    if missing:
        raise ValueError(f"Missing keys: {sorted(missing)}")

    # Check 4: the text fields must actually be strings.
    if not isinstance(data["topic"], str) or not isinstance(data["summary"], str):
        raise ValueError("'topic' and 'summary' must be strings.")

    # Check 5: key_points must be a list with exactly 3 entries.
    key_points = data["key_points"]
    if not isinstance(key_points, list) or len(key_points) != 3:
        raise ValueError("'key_points' must be a list of exactly 3 items.")
    # Each key point must be non-empty text, not a number or a nested object.
    if not all(isinstance(point, str) and point.strip() for point in key_points):
        raise ValueError("Each item in 'key_points' must be a non-empty string.")

    # Check 6: difficulty must be one of the allowed values. Compare in
    # lowercase so "Beginner" is accepted, then store the lowercase form.
    difficulty = data["difficulty"]
    if not isinstance(difficulty, str) or difficulty.strip().lower() not in DIFFICULTIES:
        raise ValueError(f"'difficulty' must be one of {DIFFICULTIES}.")
    data["difficulty"] = difficulty.strip().lower()

    return data


# main.py passes the --input text to this function as a plain string.
def run_structured_chain(text: str) -> None:

    # 1. Create a dynamic prompt with passed variable.
    # The prompt spells out the exact JSON shape we want. Literal braces are
    # doubled ({{ }}) so LangChain doesn't mistake them for placeholders;
    # {text} is the only real variable.
    prompt = PromptTemplate.from_template(
        """
        You are a study-guide generator. Based on the topic below, return ONLY valid JSON.
        Do not add explanations, markdown, or code fences.

        Use exactly this format:
        {{
        "topic": "<the topic>",
        "summary": "<one sentence, under 25 words>",
        "key_points": ["<point 1>", "<point 2>", "<point 3>"],
        "difficulty": "<beginner | intermediate | advanced>"
        }}

        Rules:
        - key_points must contain exactly 3 items.
        - difficulty must be one of the three listed values.

        Topic: {text}
        """
    )

    # 2. Model and parser
    # format="json" makes Ollama emit syntactically valid JSON (llama3.2 was
    # dropping the closing brace without it). Field checks still happen below.
    # Model name and settings come from src/config.py; 0.0 keeps JSON output consistent.
    llm = ChatOllama(model=MODEL_NAME, base_url=OLLAMA_BASE_URL, format="json", temperature=PRECISE_TEMPERATURE)

    # 3. Parse the output as plain text (validated below).
    # The parser only turns the model message into a string; it does not check
    # the JSON. That is validate_output()'s job.
    output_parser = StrOutputParser()

    # 4. Chain: Prompt -> LLM -> Parser
    chain = prompt | llm | output_parser

    # 5. Run the chain with an input. The dict key must match the
    # {text} placeholder in the template.
    result = chain.invoke({"text": text})

    # 6. Validate the output structure before showing it.
    # On failure, show the reason and the raw reply so it is easy to debug.
    try:
        data = validate_output(result)
    except ValueError as e:
        print(f"Validation failed: {e}")
        print("Raw output was:")
        print(result)
        return

    print("Validation passed.")
    print(json.dumps(data, indent=2))
