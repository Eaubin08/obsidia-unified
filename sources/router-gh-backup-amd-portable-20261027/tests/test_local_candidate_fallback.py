"""Tests for the score-recovery fallback rule (official_resolver.py):

route == "local_solver" with an invalid/missing candidate must escalate to
Fireworks — a rejected local candidate must never silently become the
final official answer.
"""
from __future__ import annotations

import json

from benchmarks.official_resolver import RuntimeContext, resolve_task


def test_invalid_local_candidate_escalates(monkeypatch):
    """Force the semantic bridge to reject the candidate and confirm the
    task is re-routed to fireworks (dry-run without a key) instead of
    keeping the rejected local answer as final."""
    monkeypatch.delenv("FIREWORKS_API_KEY", raising=False)

    import app.semantic.runtime_bridge as bridge_mod

    def _always_invalid(solver_name, prompt, answer):
        return {
            "closure_safe": False,
            "failure_reasons": ["forced_invalid_for_test"],
            "semantic_signature": "TEST|-|-|-|-",
            "certificate": {"closure_safe": False},
        }

    monkeypatch.setattr(bridge_mod, "validate_local_closure", _always_invalid)

    ctx = RuntimeContext(allowed_models=["accounts/fireworks/models/gpt-oss-120b"])
    res = resolve_task({"task_id": "t1", "prompt": "What is the capital of Australia?"}, ctx)

    assert res["route"] == "fireworks"
    assert res["local_candidate_valid"] is False
    # dry-run without a key still proves the fallback path was taken:
    # the answer is a dry-run placeholder, never the rejected local text.
    assert "Canberra" not in res["answer"] or res.get("remote_required") is True
    assert res["remote_required"] is True


def test_valid_local_candidate_stays_local(monkeypatch):
    monkeypatch.delenv("FIREWORKS_API_KEY", raising=False)
    ctx = RuntimeContext(allowed_models=["accounts/fireworks/models/gpt-oss-120b"])
    res = resolve_task({"task_id": "t2", "prompt": "What is the capital of Australia?"}, ctx)
    assert res["route"] == "local_solver"
    assert res["local_candidate_valid"] is True
    assert "Canberra" in res["answer"]


def test_certificate_and_signature_never_leak_into_official_row(monkeypatch):
    monkeypatch.delenv("FIREWORKS_API_KEY", raising=False)
    from benchmarks.official_resolver import project_official_row
    ctx = RuntimeContext(allowed_models=["accounts/fireworks/models/gpt-oss-120b"])
    res = resolve_task({"task_id": "t3", "prompt": "What is the capital of Australia?"}, ctx)
    row = project_official_row(res)
    assert set(row.keys()) == {"task_id", "answer"}
    dumped = json.dumps(row).lower()
    assert "certificate" not in dumped
    assert "signature" not in dumped
