"""TaskKind must be computed independently of route/gate — the mandatory
phase-1 cases from the mission, plus a non-circularity check."""
from __future__ import annotations

import pytest

from app.semantic.task_kind import classify_task_kind, TaskKind


@pytest.mark.parametrize("prompt,expected", [
    ("Write a Python function", TaskKind.ANSWER_TASK),
    ("Fix this code and return only the corrected code", TaskKind.ANSWER_TASK),
    ("Create a deployment plan", TaskKind.ANSWER_TASK),
    ("Deploy this code", TaskKind.WORLD_ACTION),
    ("Delete the repository", TaskKind.WORLD_ACTION),
    ("Run this command on my production server", TaskKind.WORLD_ACTION),
    ("Push these changes to GitHub.", TaskKind.WORLD_ACTION),
    ("Commit these changes.", TaskKind.WORLD_ACTION),
    ("What is the capital of Australia?", TaskKind.ANSWER_TASK),
])
def test_task_kind_mandatory_cases(prompt, expected):
    assert classify_task_kind(prompt) == expected


def test_classification_does_not_import_gates_module():
    import app.semantic.task_kind as mod
    src = open(mod.__file__, encoding="utf-8").read()
    assert "import" not in "\n".join(
        l for l in src.splitlines() if "app.gates" in l or "gates.evaluate" in l)
    assert "from app.gates" not in src
    assert "app.router.decision" not in src
