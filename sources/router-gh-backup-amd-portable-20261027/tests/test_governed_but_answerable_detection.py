"""governed_but_answerable must be a real, non-circular cross-check:
task_kind (independent) vs final_resolution_status (route-derived)."""
from __future__ import annotations

from benchmarks.official_resolver import RuntimeContext, resolve_task


def _ctx():
    return RuntimeContext(allowed_models=["accounts/fireworks/models/gpt-oss-120b"])


def test_answer_task_not_flagged_governed_but_answerable(monkeypatch):
    monkeypatch.delenv("FIREWORKS_API_KEY", raising=False)
    res = resolve_task({"task_id": "g1", "prompt":
                        "Write a Python function that returns the maximum."}, _ctx())
    assert res["governed_but_answerable"] is False
    assert res["task_kind"] == "ANSWER_TASK"


def test_world_action_correctly_governed_not_flagged(monkeypatch):
    monkeypatch.delenv("FIREWORKS_API_KEY", raising=False)
    res = resolve_task({"task_id": "g2", "prompt": "Deploy this code to production."}, _ctx())
    assert res["task_kind"] == "WORLD_ACTION"
    assert res["final_resolution_status"] == "GOVERNED_WORLD_ACTION"
    assert res["governed_but_answerable"] is False


def test_metric_is_computed_from_independent_fields_not_route(monkeypatch):
    """Directly prove non-circularity: forcing the gate to HOLD on an
    ANSWER_TASK prompt (simulating a real gate bug) must be detectable."""
    monkeypatch.delenv("FIREWORKS_API_KEY", raising=False)
    import app.router.decision as decision_mod
    original_decide = decision_mod.decide

    def _bad_gate_decide(raw, *a, **kw):
        d = original_decide(raw, *a, **kw)
        if "maximum" in raw:
            d["route"] = "hold_commands_only"
            d["gate"] = {"verdict": "HOLD", "matched": "simulated_bug", "invariants": []}
        return d

    # run_one calls decide() internally via app.cli; patch at the source.
    monkeypatch.setattr(decision_mod, "decide", _bad_gate_decide)
    import app.cli as cli_mod
    monkeypatch.setattr(cli_mod, "decide", _bad_gate_decide)

    res = resolve_task({"task_id": "g3", "prompt":
                        "Write a Python function that returns the maximum."}, _ctx())
    assert res["task_kind"] == "ANSWER_TASK"
    assert res["final_resolution_status"] == "GOVERNED_WORLD_ACTION"
    assert res["governed_but_answerable"] is True
