"""Robust parsing of Fireworks/OpenAI-compatible responses: string content,
list-of-segments content, reasoning-content diagnostics never projected."""
from __future__ import annotations

from app.adapters.fireworks import extract_text, _flatten_content_segments


def test_extract_text_plain_string():
    data = {"choices": [{"message": {"content": "Paris."}}]}
    assert extract_text(data) == "Paris."


def test_extract_text_segment_list():
    data = {"choices": [{"message": {"content": [
        {"type": "text", "text": "Paris"}, {"type": "text", "text": "."}
    ]}}]}
    assert extract_text(data) == "Paris."


def test_extract_text_ignores_reasoning_typed_segment():
    data = {"choices": [{"message": {"content": [
        {"type": "reasoning", "text": "internal thoughts..."},
        {"type": "text", "text": "Paris."},
    ]}}]}
    assert extract_text(data) == "Paris."


def test_extract_text_no_final_content():
    data = {"choices": [{"message": {"content": None,
                                     "reasoning_content": "long internal chain"}}]}
    assert extract_text(data) == "[error] no final answer content"


def test_extract_text_empty_choices():
    assert extract_text({"choices": []}) == "[error] no choices in response"


def test_flatten_ignores_non_text_segments():
    assert _flatten_content_segments([{"type": "tool_call", "text": "x"}]) == ""


def test_reasoning_content_never_appears_in_extracted_text():
    reasoning = "SECRET_INTERNAL_CHAIN_abc123"
    data = {"choices": [{"message": {"content": "Paris.",
                                     "reasoning_content": reasoning}}]}
    assert reasoning not in extract_text(data)
