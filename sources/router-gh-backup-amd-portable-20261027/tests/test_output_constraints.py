"""Tests for benchmarks.output_constraints — generic prompt-derived constraints."""
from __future__ import annotations

from benchmarks.output_constraints import parse_output_constraints


def test_sentence_count_one():
    c = parse_output_constraints("Summarize the following in exactly one sentence: text")
    assert c.sentence_count == 1


def test_sentence_count_two():
    c = parse_output_constraints("Summarize in two sentences: text")
    assert c.sentence_count == 2


def test_bullet_count():
    c = parse_output_constraints("Return three bullet points about the topic")
    assert c.bullet_count == 3


def test_max_words_per_bullet():
    c = parse_output_constraints("no more than 15 words each, in bullets")
    assert c.max_words_per_bullet == 15


def test_allowed_labels_extracted():
    c = parse_output_constraints(
        "Classify the sentiment as positive, negative, or neutral: text")
    assert c.allowed_labels == ("positive", "negative", "neutral")


def test_no_label_set_when_absent():
    c = parse_output_constraints("Classify the sentiment of this review: text")
    assert c.allowed_labels is None


def test_entity_types_default_to_common_three():
    c = parse_output_constraints(
        "Extract all named entities and their types from: text")
    assert set(c.required_entity_types) >= {"PERSON", "ORGANIZATION", "LOCATION"}


def test_code_only_detected():
    c = parse_output_constraints("Answer with code only, no prose")
    assert c.code_only is True


def test_explanation_required_detected():
    c = parse_output_constraints("Who owns the cat? Briefly explain your reasoning.")
    assert c.explanation_required is True


def test_explanation_not_required_by_default():
    c = parse_output_constraints("What is the capital of France?")
    assert c.explanation_required is False


def test_required_language_always_english():
    c = parse_output_constraints("Resume en une phrase: texte")
    assert c.required_language == "en"
