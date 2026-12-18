from __future__ import annotations

import json

import pytest

from app.semantic.candidate_promotion import (
    receipt_json,
    validate_candidate,
)


def test_math_comma_output_is_verified_and_normalized() -> None:
    receipt = validate_candidate(
        "What is 1,000 + 500?",
        "1,500",
        answer_kind="direct_answer",
    )

    assert receipt.family == "math"
    assert receipt.format_valid is True
    assert receipt.semantic_status == "VERIFIED"
    assert receipt.candidate == "1500"
    assert receipt.promotable_strict is True
    assert "normalize_numeric_output" in receipt.repair_operations


def test_math_wrong_value_is_rejected() -> None:
    receipt = validate_candidate(
        "What is 1,000 + 500?",
        "500",
        answer_kind="direct_answer",
    )

    assert receipt.semantic_status == "REJECTED"
    assert receipt.promotable_strict is False
    assert "numeric_value_mismatch" in receipt.reasons


def test_math_phrase_variant_is_verified() -> None:
    receipt = validate_candidate(
        "Calculate: 15 added to 28.",
        "15 + 28 = 43",
        answer_kind="direct_answer",
    )

    assert receipt.semantic_status == "VERIFIED"
    assert receipt.candidate == "43"


def test_fenced_code_is_repaired_then_ast_verified() -> None:
    receipt = validate_candidate(
        "Write a Python function that adds two numbers.",
        "```python\ndef add(a, b):\n    return a + b\n```",
        answer_kind="code_file",
    )

    assert receipt.family == "code"
    assert receipt.format_valid is True
    assert receipt.semantic_status == "VERIFIED"
    assert receipt.candidate.startswith("def add")
    assert "extract_code_fence" in receipt.repair_operations
    assert receipt.evidence["ast_parse"] is True


def test_invalid_python_is_rejected() -> None:
    receipt = validate_candidate(
        "Write a Python function that adds two numbers.",
        "def add(a, b):\nreturn a + b",
        answer_kind="code_file",
    )

    assert receipt.semantic_status == "REJECTED"
    assert receipt.promotable_strict is False
    assert "python_syntax_invalid" in receipt.reasons


def test_code_without_definition_is_rejected() -> None:
    receipt = validate_candidate(
        "Write a Python function that returns the absolute value.",
        "lambda x: abs(x)",
        answer_kind="code_file",
    )

    assert receipt.semantic_status == "REJECTED"
    assert receipt.format_valid is False
    assert "code_only_violated" in receipt.reasons
    assert "code_definition_missing" in receipt.reasons
    assert receipt.promotable_strict is False
    assert receipt.promotable_bounded is False


def test_email_extraction_is_verified_and_reduced() -> None:
    receipt = validate_candidate(
        "Extract the email from: 'Write to info@test.com today.'",
        "Write to info@test.com today.",
        answer_kind="direct_answer",
    )

    assert receipt.family == "ner"
    assert receipt.semantic_status == "VERIFIED"
    assert receipt.candidate == "info@test.com"
    assert "extract_requested_entities" in receipt.repair_operations


def test_multiple_emails_are_verified() -> None:
    receipt = validate_candidate(
        "Extract email addresses from: 'Send to a@b.com or c@d.org'",
        "a@b.com, c@d.org",
        answer_kind="direct_answer",
    )

    assert receipt.semantic_status == "VERIFIED"
    assert receipt.promotable_strict is True


def test_missing_email_absence_is_verified() -> None:
    receipt = validate_candidate(
        "Extract email addresses from: 'Please contact the support team.'",
        "INSUFFICIENT",
        answer_kind="direct_answer",
    )

    assert receipt.semantic_status == "VERIFIED"


def test_url_extraction_is_verified() -> None:
    receipt = validate_candidate(
        "Find the URL in: 'Go to https://docs.python.org/3/ for help.'",
        "https://docs.python.org/3/",
        answer_kind="direct_answer",
    )

    assert receipt.family == "ner"
    assert receipt.semantic_status == "VERIFIED"
    assert receipt.promotable_strict is True


@pytest.mark.parametrize(
    ("prompt", "candidate", "expected"),
    [
        (
            "Classify as positive, negative, or neutral: 'Worst purchase ever.'",
            "negative",
            "negative",
        ),
        (
            "Classify as positive, negative, or neutral: 'Worst purchase ever.'",
            "Negative.",
            "negative",
        ),
    ],
)
def test_sentiment_label_is_verified_and_normalized(
    prompt: str,
    candidate: str,
    expected: str,
) -> None:
    receipt = validate_candidate(
        prompt,
        candidate,
        answer_kind="direct_answer",
    )

    assert receipt.family == "sentiment"
    assert receipt.semantic_status == "VERIFIED"
    assert receipt.candidate == expected


def test_summary_format_can_pass_while_semantics_remain_unverified() -> None:
    receipt = validate_candidate(
        "Summarize in one sentence: 'Solar panels convert sunlight into electricity.'",
        "Solar panels convert sunlight into electricity.",
        answer_kind="structured_summary",
    )

    assert receipt.family == "summary"
    assert receipt.format_valid is True
    assert receipt.semantic_status == "UNVERIFIED"
    assert receipt.promotable_strict is False
    assert receipt.promotable_bounded is True


def test_factual_candidate_is_explicitly_unverified() -> None:
    receipt = validate_candidate(
        "What is the capital of Vatican City?",
        "Rome",
        answer_kind="direct_answer",
    )

    assert receipt.family == "factual"
    assert receipt.format_valid is True
    assert receipt.semantic_status == "UNVERIFIED"
    assert receipt.promotable_strict is False


def test_logic_candidate_is_verified_when_locally_decidable() -> None:
    receipt = validate_candidate(
        "Ann is taller than Bob. Bob is taller than Cal. "
        "Is Ann taller than Cal?",
        "Yes",
        answer_kind="direct_answer",
    )

    assert receipt.family == "logic"
    assert receipt.semantic_status == "VERIFIED"
    assert receipt.promotable_strict is True
    assert receipt.evidence["expected_logic_answer"] == "Yes"



def test_receipt_json_is_serializable() -> None:
    receipt = validate_candidate(
        "What is 7 * 8?",
        "56",
        answer_kind="direct_answer",
    )

    payload = json.loads(receipt_json(receipt))

    assert payload["family"] == "math"
    assert payload["semantic_verified"] is True
    assert payload["promotable_strict"] is True
