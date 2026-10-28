"""Tests for the tool functions and the tool dispatcher (no LLM needed)."""

import pytest

from src.tools.tool_chat import (
    _call_tool,
    add_numbers,
    calculate_tip,
    convert_temperature,
)


def test_add_numbers():
    assert add_numbers(2, 3) == "2.0 + 3.0 = 5.0"


def test_add_numbers_accepts_numeric_strings():
    # The model sometimes sends numbers as strings; they must be added, not joined.
    assert add_numbers("2", "3") == "2.0 + 3.0 = 5.0"


def test_add_numbers_floats():
    assert add_numbers(1.5, 2.5) == "1.5 + 2.5 = 4.0"


def test_convert_celsius_to_fahrenheit():
    assert convert_temperature(100, "C") == "100.0°C = 212.0°F"


def test_convert_fahrenheit_to_celsius():
    assert convert_temperature(34, "F") == "34.0°F = 1.1°C"


def test_convert_temperature_unit_is_case_insensitive():
    assert convert_temperature(212, "fahrenheit") == "212.0°F = 100.0°C"


def test_convert_temperature_accepts_numeric_string():
    # The model sometimes sends numbers as strings.
    assert convert_temperature("0", "C") == "0.0°C = 32.0°F"


def test_calculate_tip():
    assert calculate_tip(45, 20) == "Tip on $45.00 at 20% = $9.00 (total $54.00)"


def test_calculate_tip_zero_percent():
    assert calculate_tip(50, 0) == "Tip on $50.00 at 0% = $0.00 (total $50.00)"


def test_call_tool_runs_named_tool():
    assert _call_tool("add_numbers", {"left": 4, "right": 6}) == "4.0 + 6.0 = 10.0"


def test_call_tool_unknown_name_raises():
    with pytest.raises(ValueError, match="Unknown tool"):
        _call_tool("does_not_exist", {})


def test_call_tool_wrong_arguments_raises():
    with pytest.raises(TypeError):
        _call_tool("add_numbers", {"left": 1})
