"""Tests — route revert when semantic bridge rejects loop candidate."""
from unittest.mock import patch
from benchmarks.official_resolver import RuntimeContext, resolve_task
import os


def _ctx_zero(monkeypatch):
    monkeypatch.setenv("TRACK1_LOCAL_MODE", "ZERO")
    monkeypatch.delenv("FIREWORKS_API_KEY", raising=False)
    return RuntimeContext(allowed_models=["accounts/fireworks/models/gpt-oss-120b"])


def _ctx_safe(monkeypatch):
    monkeypatch.delenv("TRACK1_LOCAL_MODE", raising=False)
    monkeypatch.delenv("FIREWORKS_API_KEY", raising=False)
    return RuntimeContext(allowed_models=["accounts/fireworks/models/gpt-oss-120b"])


def test_bridge_reject_zero_mode_does_not_project_rejected_candidate(monkeypatch):
    """If bridge2 rejects the loop candidate in ZERO mode, the original route is
    restored and the rejected candidate is never the final answer."""
    import app.semantic.runtime_bridge as rb

    original_validate = rb.validate_local_closure

    rejected_once = [False]

    def _mock_validate(solver_name, prompt, answer):
        # Reject the first loop-originated call only
        if not rejected_once[0] and answer == "INJECTED_BAD_CANDIDATE":
            rejected_once[0] = True
            return {"closure_safe": False, "failure_reasons": ["mock_reject"],
                    "semantic_signature": "mock_sig", "certificate": {}}
        return original_validate(solver_name, prompt, answer)

    monkeypatch.setattr(rb, "validate_local_closure", _mock_validate)

    # Inject a loop result with a bad candidate
    import app.router.local_loop as ll
    original_run = ll.run_local_loop

    def _mock_loop(*a, **kw):
        result = original_run(*a, **kw)
        # Override the result to simulate a loop producing a bad candidate
        from app.router.local_loop import LocalLoopResult, LocalMode
        return LocalLoopResult(
            final_candidate="INJECTED_BAD_CANDIDATE",
            final_status="VALID",
            strategies_attempted=["SOLVER_CASCADE"],
            candidates_generated=1,
            local_elapsed_ms=1.0,
            termination_reason="first_valid_answer",
            remote_required=False,
            mode="ZERO",
            progress_trace=[],
            task_soft_budget_s=5.0,
            local_budget_s=4.0,
            remote_reserve_s=0.0,
        )

    monkeypatch.setattr(ll, "run_local_loop", _mock_loop)

    res = resolve_task(
        {"task_id": "rr1",
         "prompt": "Compare the economic policies of 15th-century Venice with modern Singapore."},
        _ctx_zero(monkeypatch),
    )
    # The rejected candidate must NOT be the answer
    assert "INJECTED_BAD_CANDIDATE" not in res["answer"]
    # The route must not be "local_solver" with an invalid candidate
    if res.get("local_candidate_valid") is False:
        assert res["route"] != "local_solver" or res.get("final_resolution_status") in (
            "LOCAL_INVALID", "LOCAL_UNAVAILABLE", "GOVERNED_WORLD_ACTION",
        )
