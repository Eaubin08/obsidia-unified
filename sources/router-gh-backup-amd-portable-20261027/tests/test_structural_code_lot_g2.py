from __future__ import annotations

from benchmarks.hidden_like_benchmark import (
    ALL_CASES,
)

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


def test_structural_code_closes_hidden_like_code_surface() -> None:
    cases = [
        case
        for case in ALL_CASES
        if case[2] in {
            "code_debug",
            "code_gen",
        }
    ]

    assert len(cases) == 32

    for task_id, prompt, category, grader in cases:
        answer = solve_structural_code(
            prompt
        )

        assert answer is not None, task_id
        assert grader(answer), task_id

        receipt = validate_candidate(
            prompt,
            answer,
            answer_kind="code_file",
        )

        assert (
            receipt.semantic_status
            == "VERIFIED"
        ), task_id

        assert (
            receipt.promotable_strict
            is True
        ), task_id


def test_structural_code_is_connected_to_local_cascade() -> None:
    prompt = (
        "Fix the bug: "
        "def add(a, b): return a - b"
    )

    hit, exceptions = try_local_solvers_traced(
        prompt
    )

    assert exceptions == []
    assert hit is not None
    assert hit["solver"] == "code_structural_local"
    assert "return a + b" in hit["answer"]

    direct = try_local_solvers(prompt)

    assert direct is not None
    assert direct["solver"] == "code_structural_local"


def test_unrelated_code_request_still_abstains() -> None:
    prompt = (
        "Implement a distributed lock service "
        "with leader election and persistence."
    )

    assert solve_structural_code(prompt) is None


def test_binary_search_tree_still_abstains() -> None:
    prompt = (
        "Implement a binary search tree in Python "
        "with insert and search methods and tests "
        "in bst.py"
    )

    assert solve_structural_code(prompt) is None


def test_no_task_id_or_expected_answer_surface() -> None:
    import inspect

    source = inspect.getsource(
        solve_structural_code
    )

    assert "task_id" not in source
    assert "expected_answer" not in source
