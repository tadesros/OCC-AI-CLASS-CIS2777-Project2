"""Tests for the structured-output validation logic (no LLM needed)."""

import json

import pytest

from src.chains.structured_chain import validate_output

VALID = {
    "topic": "Volcanoes",
    "summary": "Openings in the crust where magma escapes.",
    "key_points": ["magma", "lava", "eruptions"],
    "difficulty": "beginner",
}


def test_valid_output_is_returned_as_dict():
    assert validate_output(json.dumps(VALID)) == VALID


def test_code_fences_are_stripped():
    fenced = "```json\n" + json.dumps(VALID) + "\n```"
    assert validate_output(fenced) == VALID


def test_not_json_raises():
    with pytest.raises(ValueError, match="not valid JSON"):
        validate_output("this is not json")


def test_top_level_list_raises():
    with pytest.raises(ValueError, match="JSON object"):
        validate_output("[1, 2, 3]")


def test_missing_key_raises():
    data = {k: v for k, v in VALID.items() if k != "summary"}
    with pytest.raises(ValueError, match="Missing keys"):
        validate_output(json.dumps(data))


def test_wrong_number_of_key_points_raises():
    data = {**VALID, "key_points": ["only one"]}
    with pytest.raises(ValueError, match="exactly 3"):
        validate_output(json.dumps(data))


def test_non_string_summary_raises():
    data = {**VALID, "summary": 42}
    with pytest.raises(ValueError, match="must be strings"):
        validate_output(json.dumps(data))


def test_invalid_difficulty_raises():
    data = {**VALID, "difficulty": "expert"}
    with pytest.raises(ValueError, match="difficulty"):
        validate_output(json.dumps(data))


def test_capitalized_difficulty_is_accepted_and_lowercased():
    data = {**VALID, "difficulty": "Beginner"}
    assert validate_output(json.dumps(data))["difficulty"] == "beginner"


def test_non_string_key_point_raises():
    data = {**VALID, "key_points": ["magma", 42, "eruptions"]}
    with pytest.raises(ValueError, match="non-empty string"):
        validate_output(json.dumps(data))


def test_empty_key_point_raises():
    data = {**VALID, "key_points": ["magma", "  ", "eruptions"]}
    with pytest.raises(ValueError, match="non-empty string"):
        validate_output(json.dumps(data))
