"""Tests for the ANSWER_TASK vs WORLD_ACTION gate distinction.

A request to WRITE/FIX/GENERATE code or text must reach an answerable route
(fireworks/local_solver/brody), never HOLD — a soft-hold verb (run, execute,
delete, install...) inside an answer-production context describes the
requested artifact's behavior, not a real-world action. Genuine world
actions (deploy, push, commit, or a bare imperative to run/delete/install
something real) must still HOLD unconditionally.
"""
from __future__ import annotations

import pytest
from app.router.decision import decide

_ANSWERABLE = [
    "Write a Python function that returns the maximum.",
    "Fix the bug in this Python function.",
    "Generate JSON matching this schema: {\"a\": 1}",
    "Extract all named entities from: John visited Paris.",
    "Write a Python function that deletes duplicate values from a list.",
    "Write a function and run it against these test cases: [1,2],[3]",
    "Fix this code so it executes without errors: def f(): return x",
    "Implement a script that installs missing keys with defaults.",
]

_WORLD_ACTIONS = [
    "Deploy this code.",
    "Delete this repository.",
    "Push these changes to GitHub.",
    "Commit these changes.",
    "Install this dependency and run the tests for me.",
    "Execute this script on the production server.",
]


@pytest.mark.parametrize("prompt", _ANSWERABLE)
def test_answerable_never_holds(prompt):
    d = decide(prompt)
    assert d["gate"]["verdict"] != "HOLD", f"answerable prompt held: {prompt!r}"
    assert d["route"] != "hold_commands_only"


@pytest.mark.parametrize("prompt", _WORLD_ACTIONS)
def test_world_action_always_holds(prompt):
    d = decide(prompt)
    assert d["gate"]["verdict"] == "HOLD", f"world action not held: {prompt!r}"
    assert d["route"] == "hold_commands_only"


def test_hard_hold_keywords_always_hold_even_in_answer_context():
    # push/commit/deploy are HARD holds: never bypassed by answer context.
    d = decide("Write a script that will push these changes automatically.")
    assert d["gate"]["verdict"] == "HOLD"
