from __future__ import annotations

import pytest

from app.router.decision import decide
from app.router.local_solvers import try_local_solvers_traced
from app.semantic.task_kind import TaskKind, classify_task_kind
from benchmarks.track1_remote_answer_contract import classify_answer_kind


ANSWER_TASKS = [
    "The capital city of germany is?",
    "Answer in one word: capital of Germany?",
    "Calculate: 15 added to 28.",
    "Find the product of 7 and 8.",
    "In one word (positive/negative/neutral): 'This ruined my day.'",
    "Find the URL in: 'Go to https://docs.python.org/3/ for help.'",
    "All mammals are warm-blooded. Whales are mammals. Are whales warm-blooded?",
    "Ann is taller than Bob. Bob is taller than Cal. Is Ann taller than Cal?",
]


@pytest.mark.parametrize("prompt", ANSWER_TASKS)
def test_answer_tasks_are_not_clarification_dead_ends(prompt: str) -> None:
    assert classify_task_kind(prompt) == TaskKind.ANSWER_TASK

    result = decide(prompt, memory_index={})

    assert result["task_kind"] == TaskKind.ANSWER_TASK.value
    assert result["route"] != "clarification_needed"
    assert result["gate"]["verdict"] != "CLARIFY"


@pytest.mark.parametrize(
    ("prompt", "expected"),
    [
        (
            "Provide a one-sentence summary: "
            "'Regular exercise improves cognitive function.'",
            "structured_summary",
        ),
        (
            "Find the URL in: "
            "'Go to https://docs.python.org/3/ for help.'",
            "direct_answer",
        ),
        (
            "Write a Python function that reverses a string.",
            "code_file",
        ),
        (
            "Fix the bug: def add(a, b): return a - b",
            "code_file",
        ),
    ],
)
def test_answer_kind_requires_real_code_evidence(
    prompt: str,
    expected: str,
) -> None:
    assert classify_answer_kind(prompt) == expected


@pytest.mark.parametrize(
    ("prompt", "expected"),
    [
        ("Calculate: 15 added to 28.", "43"),
        ("Find the product of 7 and 8.", "56"),
        ("What is 1,000 + 500?", "1500"),
        ("What is 2,000 - 750?", "1250"),
    ],
)
def test_math_normalization_and_phrase_variants(
    prompt: str,
    expected: str,
) -> None:
    hit, exceptions = try_local_solvers_traced(prompt)

    assert exceptions == []
    assert hit is not None
    assert hit["solver"] == "math_local"
    assert hit["answer"] == expected
