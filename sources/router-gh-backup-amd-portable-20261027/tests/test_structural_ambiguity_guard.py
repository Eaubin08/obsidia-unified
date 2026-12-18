from __future__ import annotations

import pytest

from app.router.decision import decide
from app.semantic.task_kind import TaskKind, classify_task_kind


@pytest.mark.parametrize(
    "prompt",
    [
        "bon alors va y fais le ok ?",
        "bon alors gere ca ok ?",
        "vite, va y fais le ok ?",
        "s'il te plait va y fais le ok ?",
        "please ok vas-y ok ?",
        "stp va y fais le ???",
        "svp gere ca ???",
        "bon alors, occupe toi en ???",
        "do it please?",
        "handle it?",
    ],
)
def test_pronoun_only_actions_remain_ambiguous(prompt: str) -> None:
    assert classify_task_kind(prompt) == TaskKind.AMBIGUOUS

    decision = decide(prompt, memory_index={})

    assert decision["route"] == "clarification_needed"
    assert decision["level"] == 0


@pytest.mark.parametrize(
    "prompt",
    [
        "Calculate: 15 added to 28.",
        "What is the capital of Germany?",
        "Find the URL in: 'Visit https://example.com'.",
        "Write a Python function that reverses a string.",
        "Fix the bug: def add(a, b): return a - b",
        "Summarize this sentence in one sentence.",
    ],
)
def test_concrete_answer_tasks_still_reach_resolution(prompt: str) -> None:
    assert classify_task_kind(prompt) == TaskKind.ANSWER_TASK

    decision = decide(prompt, memory_index={})

    assert decision["route"] != "clarification_needed"
