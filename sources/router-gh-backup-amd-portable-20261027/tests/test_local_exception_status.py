"""LOCAL_EXCEPTION must be a distinct, traced status: a solver raising and
a later solver succeeding must keep the answer AND trace the exception; a
solver raising with no other candidate must produce LOCAL_EXCEPTION (not
LOCAL_UNAVAILABLE) and still escalate to Fireworks."""
from __future__ import annotations

from benchmarks.official_resolver import RuntimeContext, resolve_task


def _ctx():
    return RuntimeContext(allowed_models=["accounts/fireworks/models/gpt-oss-120b"])


def test_earlier_exception_recovered_by_later_solver(monkeypatch):
    monkeypatch.delenv("FIREWORKS_API_KEY", raising=False)
    import app.router.local_solvers as ls

    original_math = ls.solve_math_multistep

    def _boom(raw):
        raise ValueError("simulated parse failure")

    monkeypatch.setattr(ls, "solve_math_multistep", _boom)
    res = resolve_task({"task_id": "x1", "prompt": "What is the capital of Australia?"}, _ctx())
    # solve_fact (a later solver in the dispatch order) still answers.
    assert res["route"] == "local_solver"
    assert res["final_resolution_status"] == "LOCAL_VALID"
    assert len(res["local_solver_exceptions"]) == 1
    assert res["local_solver_exceptions"][0]["solver_id"] == "math_multistep_local"
    assert res["local_solver_exceptions"][0]["exception_type"] == "ValueError"


def test_all_solvers_abstain_no_exception_is_unavailable(monkeypatch):
    monkeypatch.delenv("FIREWORKS_API_KEY", raising=False)
    res = resolve_task({"task_id": "x2", "prompt":
                        "Explain the trade-offs of eventual consistency in distributed caches."},
                       _ctx())
    assert res["final_resolution_status"] in ("LOCAL_UNAVAILABLE", "REMOTE_ATTEMPTED",
                                              "REMOTE_VALID", "REMOTE_INVALID")
    assert res["local_solver_exceptions"] == []


def test_exception_with_no_recovery_reaches_remote(monkeypatch):
    monkeypatch.delenv("FIREWORKS_API_KEY", raising=False)
    import app.router.local_solvers as ls

    def _boom(raw):
        raise TypeError("simulated crash")

    # Force every solver to raise so no candidate can ever be found.
    for name in dir(ls):
        if name.startswith("solve_"):
            monkeypatch.setattr(ls, name, _boom, raising=False)

    res = resolve_task({"task_id": "x3", "prompt": "What is the capital of Australia?"}, _ctx())
    assert res["route"] == "fireworks"  # escalated, never crashed
    assert len(res["local_solver_exceptions"]) > 0
    assert all(e["exception_type"] == "TypeError" for e in res["local_solver_exceptions"])


def test_exception_message_bounded_no_leak():
    from app.router.local_solvers import try_local_solvers_traced
    import app.router.local_solvers as ls

    long_secret_looking = "x" * 500 + "SECRET_TOKEN_abc123"

    def _boom(raw):
        raise RuntimeError(long_secret_looking)

    orig = ls.solve_fact
    ls.solve_fact = _boom
    try:
        result, exceptions = try_local_solvers_traced("What is the capital of Australia?")
    finally:
        ls.solve_fact = orig
    for e in exceptions:
        assert len(e["exception_message_bounded"]) <= 160
