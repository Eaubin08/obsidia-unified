from __future__ import annotations

from app.semantic.candidate_promotion import validate_candidate


def test_named_entity_candidate_is_verified() -> None:
    prompt = (
        "Extract all named entities from: "
        "'Satya Nadella announced that Microsoft "
        "will open a center in Nairobi.'"
    )

    candidate = (
        "Satya Nadella - PERSON; "
        "Microsoft - ORGANIZATION; "
        "Nairobi - LOCATION"
    )

    receipt = validate_candidate(
        prompt,
        candidate,
        answer_kind="direct_answer",
    )

    assert receipt.family == "ner"
    assert receipt.semantic_status == "VERIFIED"
    assert receipt.promotable_strict is True
    assert receipt.evidence["expected_ner_answer"] == candidate


def test_wrong_named_entity_type_is_rejected() -> None:
    prompt = (
        "Extract named entities from: "
        "'Apple was founded by Steve Jobs in Cupertino.'"
    )

    receipt = validate_candidate(
        prompt,
        (
            "Apple - PERSON; "
            "Steve Jobs - ORGANIZATION; "
            "Cupertino - LOCATION"
        ),
        answer_kind="direct_answer",
    )

    assert receipt.family == "ner"
    assert receipt.semantic_status == "REJECTED"
    assert "ner_answer_mismatch" in receipt.reasons


def test_person_candidate_is_verified() -> None:
    receipt = validate_candidate(
        "Extract the person's name from: "
        "'The CEO, Lisa Thompson, announced layoffs.'",
        "Lisa Thompson",
        answer_kind="direct_answer",
    )

    assert receipt.family == "ner"
    assert receipt.semantic_status == "VERIFIED"
    assert receipt.promotable_strict is True


def test_date_candidate_is_verified() -> None:
    receipt = validate_candidate(
        "Extract the date from: "
        "'The event is on March 15, 2025.'",
        "March 15, 2025",
        answer_kind="direct_answer",
    )

    assert receipt.family == "ner"
    assert receipt.semantic_status == "VERIFIED"


def test_missing_email_none_is_verified() -> None:
    receipt = validate_candidate(
        "Extract email addresses from: "
        "'Please contact the support team.'",
        "NONE",
        answer_kind="direct_answer",
    )

    assert receipt.family == "ner"
    assert receipt.semantic_status == "VERIFIED"
    assert receipt.promotable_strict is True


def test_wrong_email_is_rejected() -> None:
    receipt = validate_candidate(
        "Extract the email from: "
        "'Write to info@test.com today.'",
        "wrong@test.com",
        answer_kind="direct_answer",
    )

    assert receipt.semantic_status == "REJECTED"
    assert "ner_answer_mismatch" in receipt.reasons
