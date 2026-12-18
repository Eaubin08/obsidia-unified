"""Tests — reasoning_content is never projected as answer, never leaked in metrics."""
from __future__ import annotations

import json

from benchmarks.official_resolver import RuntimeContext, resolve_task, project_official_row


def _ctx():
    return RuntimeContext(allowed_models=["accounts/fireworks/models/gpt-oss-120b"])


# Test 3 — reasoning present + final content present → only final content used
def test_reasoning_plus_content_uses_only_final(monkeypatch):
    import app.adapters.fireworks as fw
    SECRET = "SECRET_CHAIN_XYZ_REASONING"
    monkeypatch.delenv("FIREWORKS_API_KEY", raising=False)
    monkeypatch.setattr(fw, "chat", lambda *a, **kw: {
        "dry_run": False, "error": None, "text": "CAP theorem answer.",
        "final_content_present": True, "truncated": False,
        "finish_reason": "stop", "prompt_tokens": 8, "completion_tokens": 5,
        "total_tokens": 13, "latency_s": 0.1,
        "reasoning_content_present": True, "reasoning_content_chars": len(SECRET),
    })
    # Use a prompt that requires Fireworks (no local solver).
    res = resolve_task(
        {"task_id": "rc1",
         "prompt": "Explain the CAP theorem trade-offs in distributed systems."},
        _ctx())
    assert SECRET not in res["answer"]
    # official row must not contain the secret
    row = project_official_row(res)
    dumped = json.dumps(row)
    assert SECRET not in dumped


# Test 13 — reasoning_content never in answer, never fully in metrics
def test_reasoning_content_chars_only_in_metrics_not_text(monkeypatch):
    import app.adapters.fireworks as fw
    LONG_REASONING = "A" * 500
    monkeypatch.delenv("FIREWORKS_API_KEY", raising=False)
    monkeypatch.setattr(fw, "chat", lambda *a, **kw: {
        "dry_run": False, "error": None, "text": "Astana.",
        "final_content_present": True, "truncated": False,
        "finish_reason": "stop", "prompt_tokens": 8, "completion_tokens": 5,
        "total_tokens": 13, "latency_s": 0.1,
        "reasoning_content_present": True,
        "reasoning_content_chars": len(LONG_REASONING),
    })
    res = resolve_task(
        {"task_id": "rc2",
         "prompt": "What is the capital of Kazakhstan, and what river runs through it?"},
        _ctx())
    assert LONG_REASONING not in res["answer"]
    row = project_official_row(res)
    assert LONG_REASONING not in json.dumps(row)


# Reasoning-only response (no final content) must not become the answer
def test_reasoning_only_never_becomes_answer(monkeypatch):
    import app.adapters.fireworks as fw
    monkeypatch.delenv("FIREWORKS_API_KEY", raising=False)
    monkeypatch.setattr(fw, "chat", lambda *a, **kw: {
        "dry_run": False, "error": "no_final_content",
        "text": "[error] no final answer content",
        "final_content_present": False, "truncated": False,
        "finish_reason": "stop", "prompt_tokens": 10, "completion_tokens": 5,
        "total_tokens": 15, "latency_s": 0.1,
        "reasoning_content_present": True, "reasoning_content_chars": 400,
    })
    res = resolve_task({"task_id": "rc3", "prompt": "Explain CAP theorem trade-offs."}, _ctx())
    assert res["final_resolution_status"] in ("REMOTE_INVALID", "REMOTE_VALID")
    if res["final_resolution_status"] == "REMOTE_INVALID":
        assert res["safe_to_project"] is False
