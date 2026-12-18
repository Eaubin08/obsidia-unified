from __future__ import annotations

from app.router.local_solvers import (
    try_local_solvers,
    try_local_solvers_traced,
)
from app.semantic.candidate_promotion import (
    validate_candidate,
)
from app.semantic.structural_code import (
    solve_structural_code,
)


def test_verified_top_level_script_is_strictly_promotable() -> None:
    prompt = """
Find and fix the off-by-one error:
for i in range(1, n):
    print(i)
""".strip()

    candidate = solve_structural_code(prompt)

    assert candidate is not None

    receipt = validate_candidate(
        prompt,
        candidate,
        answer_kind="code_file",
    )

    assert receipt.semantic_status == "VERIFIED"
    assert receipt.format_valid is True
    assert receipt.promotable_strict is True

    assert (
        receipt.evidence[
            "verified_script_contract_format_override"
        ]
        is True
    )


def test_verified_script_state_is_strictly_promotable() -> None:
    prompt = """
This Python code has a bug. Fix it:
result = []
for i in range(10):
    result.append(i * 2)
""".strip()

    candidate = solve_structural_code(prompt)

    assert candidate is not None

    receipt = validate_candidate(
        prompt,
        candidate,
        answer_kind="code_file",
    )

    assert receipt.semantic_status == "VERIFIED"
    assert receipt.format_valid is True
    assert receipt.promotable_strict is True


def test_direct_and_traced_local_cascades_match() -> None:
    prompts = [
        (
            "Fix the bug: "
            "def add(a, b): return a - b"
        ),
        (
            "Write a Python function that "
            "returns the maximum of two numbers."
        ),
        """
Find and fix the off-by-one error:
for i in range(1, n):
    print(i)
""".strip(),
    ]

    for prompt in prompts:
        traced_hit, exceptions = (
            try_local_solvers_traced(prompt)
        )

        direct_hit = try_local_solvers(prompt)

        assert exceptions == []
        assert traced_hit is not None
        assert direct_hit == traced_hit


def test_complex_unsupported_code_still_abstains() -> None:
    prompt = (
        "Implement a binary search tree in Python "
        "with insert and search methods and tests "
        "in bst.py"
    )

    traced_hit, exceptions = (
        try_local_solvers_traced(prompt)
    )

    direct_hit = try_local_solvers(prompt)

    assert exceptions == []
    assert traced_hit is None
    assert direct_hit is None
