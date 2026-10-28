"""Tests for the shared response_text helper (no LLM needed)."""

from types import SimpleNamespace

from src.utils import response_text


def test_none_returns_empty_string():
    assert response_text(None) == ""


def test_string_content_is_stripped():
    reply = SimpleNamespace(content="  Hello there!  ")
    assert response_text(reply) == "Hello there!"


def test_list_content_is_joined():
    reply = SimpleNamespace(content=["Hello", "world"])
    assert response_text(reply) == "Hello world"


def test_object_without_content_uses_str():
    assert response_text("plain text ") == "plain text"
