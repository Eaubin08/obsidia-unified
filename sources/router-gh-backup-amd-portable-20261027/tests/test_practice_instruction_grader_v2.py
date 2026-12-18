"""Tests for benchmarks.practice_grader_v2 — layered grading authority."""
from __future__ import annotations

from benchmarks.practice_grader_v2 import grade_v2, GRADER_VERSION


def test_grader_version_stamped():
    g = grade_v2("t1", "factual_knowledge", "What is the capital of France?",
                 "Paris.", lambda a: (True, []))
    assert g["grader_version"] == GRADER_VERSION


def test_all_layers_pass_together():
    g = grade_v2(
        "t1", "sentiment_classification",
        "Classify the sentiment as positive, negative, or neutral: text",
        "positive - clearly upbeat language.",
        lambda a: (True, []),
    )
    assert g["schema_pass"] is True
    assert g["instruction_pass"] is True
    assert g["semantic_pass"] is True
    assert g["english_pass"] is True
    assert g["pass"] is True


def test_label_outside_allowed_set_fails_instruction():
    g = grade_v2(
        "t1", "sentiment_classification",
        "Classify the sentiment as positive, negative, or neutral: text",
        "mixed - both aspects present.",
        lambda a: (True, []),
    )
    assert g["instruction_pass"] is False
    assert g["pass"] is False


def test_empty_answer_fails_schema():
    g = grade_v2("t1", "factual_knowledge", "What is the capital of France?",
                 "", lambda a: (True, []))
    assert g["schema_pass"] is False
    assert g["pass"] is False


def test_dry_run_output_fails_schema():
    g = grade_v2("t1", "factual_knowledge", "What is the capital of France?",
                 "[dry-run] no FIREWORKS_API_KEY - call not sent",
                 lambda a: (True, []))
    assert g["schema_pass"] is False


def test_semantic_failure_reported_independently_of_instruction():
    g = grade_v2(
        "t1", "factual_knowledge", "What is the capital of France?",
        "Berlin.",  # syntactically fine, instruction-compliant, factually wrong
        lambda a: (False, ["wrong_fact"]),
    )
    assert g["instruction_pass"] is True
    assert g["semantic_pass"] is False
    assert g["pass"] is False


def test_overall_pass_requires_all_four_layers():
    g = grade_v2(
        "t1", "sentiment_classification",
        "Classify the sentiment as positive, negative, or neutral: text",
        "mixed",  # fails instruction (label not allowed)
        lambda a: (True, []),  # semantic would pass
    )
    assert g["semantic_pass"] is True
    assert g["instruction_pass"] is False
    assert g["pass"] is False
