from __future__ import annotations

from app.semantic.candidate_promotion import validate_candidate


def test_verified_logic_candidate_is_promotable() -> None:
    receipt = validate_candidate(
        "Ann is taller than Bob. Bob is taller than Cal. "
        "Is Ann taller than Cal?",
        "Yes.",
        answer_kind="direct_answer",
    )

    assert receipt.family == "logic"
    assert receipt.semantic_status == "VERIFIED"
    assert receipt.promotable_strict is True
    assert receipt.evidence["expected_logic_answer"] == "Yes"


def test_wrong_logic_candidate_is_rejected() -> None:
    receipt = validate_candidate(
        "Ann is taller than Bob. Bob is taller than Cal. "
        "Is Ann taller than Cal?",
        "No.",
        answer_kind="direct_answer",
    )

    assert receipt.family == "logic"
    assert receipt.semantic_status == "REJECTED"
    assert receipt.promotable_strict is False
    assert "logic_answer_mismatch" in receipt.reasons


def test_unparsed_logic_remains_unverified() -> None:
    receipt = validate_candidate(
        "A very unusual puzzle with unsupported operators. "
        "What follows?",
        "Unknown",
        answer_kind="direct_answer",
    )

    assert receipt.semantic_status == "UNVERIFIED"



def test_logic_receipts_cover_all_structural_families() -> None:
    cases = [
        (
            "Three colleagues Ada, Ryo, Kim each use a different tool: "
            "git, docker, vim. Ada does not use vim. Ryo uses docker. "
            "Who uses vim?",
            "Kim",
        ),
        (
            "There are three boxes: red, green, blue. "
            "Each holds one item: ball, cube, ring. "
            "The red box does not hold the ball. "
            "The green box holds the cube. "
            "What does the red box hold?",
            "ring",
        ),
        (
            "No fish are mammals. Salmon is a fish. "
            "Is salmon a mammal?",
            "No",
        ),
        (
            "Two people flip coins. "
            "What is the probability both land heads?",
            "1/4",
        ),
    ]

    for prompt, candidate in cases:
        receipt = validate_candidate(
            prompt,
            candidate,
            answer_kind="direct_answer",
        )

        assert receipt.family == "logic"
        assert receipt.semantic_status == "VERIFIED"
        assert receipt.promotable_strict is True
        assert receipt.evidence["expected_logic_answer"] is not None
