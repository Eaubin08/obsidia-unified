from __future__ import annotations

import pytest

import app.router.local_solvers as local_solvers


def test_structural_code_exception_is_traced_and_abstains(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    def boom(raw: str) -> str:
        raise TypeError(
            "simulated structural code crash"
        )

    monkeypatch.setattr(
        local_solvers,
        "solve_structural_code",
        boom,
    )

    hit, exceptions = (
        local_solvers.try_local_solvers_traced(
            "What is the capital of Zylophoria?"
        )
    )

    assert hit is None
    assert exceptions

    structural_errors = [
        item
        for item in exceptions
        if item.get("solver")
        == "code_structural_local"
    ]

    assert len(structural_errors) == 1

    error = structural_errors[0]

    assert error["exception_type"] == "TypeError"
    assert (
        "simulated structural code crash"
        in error["message"]
    )


def test_structural_code_success_preserves_prior_exception_trace(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    original = (
        local_solvers.solve_structural_code
    )

    def structural(raw: str) -> str | None:
        return original(raw)

    monkeypatch.setattr(
        local_solvers,
        "solve_structural_code",
        structural,
    )

    hit, exceptions = (
        local_solvers.try_local_solvers_traced(
            "Write a Python function "
            "that reverses a string."
        )
    )

    assert hit is not None
    assert (
        hit["solver"]
        == "code_structural_local"
    )
    assert exceptions == []
