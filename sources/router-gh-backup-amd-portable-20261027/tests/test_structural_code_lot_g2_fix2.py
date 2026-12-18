from __future__ import annotations

from app.router.local_solvers import (
    try_local_solvers,
    try_local_solvers_traced,
)
from app.semantic.candidate_promotion import (
    validate_candidate,
)


def test_specific_average_solver_keeps_priority() -> None:
    prompt = """
Find and fix the bug in this Python function:

def average(numbers):
    total = sum(numbers)
    return total / len(numbers) + 1
""".strip()

    traced_hit, exceptions = (
        try_local_solvers_traced(prompt)
    )

    direct_hit = try_local_solvers(prompt)

    assert exceptions == []
    assert traced_hit is not None
    assert direct_hit == traced_hit

    assert (
        traced_hit["solver"]
        == "code_debug_average_local"
    )

    receipt = validate_candidate(
        prompt,
        traced_hit["answer"],
        answer_kind="code_file",
    )

    assert receipt.semantic_status == "VERIFIED"
    assert receipt.promotable_strict is True


def test_structural_code_remains_final_local_fallback() -> None:
    prompt = (
        "Write a Python function that reverses a string."
    )

    traced_hit, exceptions = (
        try_local_solvers_traced(prompt)
    )

    direct_hit = try_local_solvers(prompt)

    assert exceptions == []
    assert traced_hit is not None
    assert direct_hit == traced_hit

    assert (
        traced_hit["solver"]
        == "code_structural_local"
    )

    receipt = validate_candidate(
        prompt,
        traced_hit["answer"],
        answer_kind="code_file",
    )

    assert receipt.semantic_status == "VERIFIED"
    assert receipt.promotable_strict is True


def test_unsupported_complex_code_still_abstains() -> None:
    prompt = (
        "Implement a distributed lock service "
        "with leader election, persistence, "
        "network recovery and tests."
    )

    traced_hit, exceptions = (
        try_local_solvers_traced(prompt)
    )

    direct_hit = try_local_solvers(prompt)

    assert exceptions == []
    assert traced_hit is None
    assert direct_hit is None
