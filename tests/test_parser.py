"""Tests for command-line argument parsing (no LLM needed)."""

import pytest

from src.main import _run_menu, _run_template, build_parser


def test_no_mode_defaults_to_menu():
    args = build_parser().parse_args([])
    assert args.func is _run_menu


def test_template_mode_reads_topic():
    args = build_parser().parse_args(["template", "--topic", "volcanoes"])
    assert args.func is _run_template
    assert args.topic == "volcanoes"


def test_template_requires_topic():
    with pytest.raises(SystemExit):
        build_parser().parse_args(["template"])


def test_structured_requires_input():
    with pytest.raises(SystemExit):
        build_parser().parse_args(["structured"])


def test_unknown_mode_exits():
    with pytest.raises(SystemExit):
        build_parser().parse_args(["nonsense"])
