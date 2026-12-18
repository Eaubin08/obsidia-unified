"""Tests — single bounded retry policy via official_resolver."""
from __future__ import annotations

from benchmarks.official_resolver import RuntimeContext, resolve_task


def _ctx():
    return RuntimeContext(allowed_models=["accounts/fireworks/models/gpt-oss-120b"])


def _make_seq(*responses):
    """Return a mock fireworks.chat that returns each response in sequence."""
    calls = []
    idx = [0]

    def _chat(model, prompt, max_tokens=None, system=None, timeout=None):
        calls.append({"model": model, "max_tokens": max_tokens, "system": system})
        resp = responses[min(idx[0], len(responses) - 1)]
        idx[0] += 1
        return resp

    return _chat, calls


def _fw_empty():
    return {
        "dry_run": False, "error": "no_final_content",
        "text": "[error] no final answer content",
        "final_content_present": False, "truncated": False,
        "finish_reason": "stop", "prompt_tokens": 8, "completion_tokens": 3,
        "total_tokens": 11, "latency_s": 0.1,
        "reasoning_content_present": False, "reasoning_content_chars": 0,
    }


def _fw_valid(text="Astana."):
    return {
        "dry_run": False, "error": None, "text": text,
        "final_content_present": True, "truncated": False,
        "finish_reason": "stop", "prompt_tokens": 8, "completion_tokens": 5,
        "total_tokens": 13, "latency_s": 0.1,
        "reasoning_content_present": False, "reasoning_content_chars": 0,
    }


# Test 8 — valid first attempt → no retry
def test_valid_first_attempt_no_retry(monkeypatch):
    import app.adapters.fireworks as fw
    # Use a prompt that reliably requires Fireworks (no local solver coverage).
    mock, calls = _make_seq(_fw_valid("Consistency, Availability, Partition-tolerance."))
    monkeypatch.delenv("FIREWORKS_API_KEY", raising=False)
    monkeypatch.setattr(fw, "chat", mock)
    res = resolve_task({"task_id": "r1",
                        "prompt": "Explain the CAP theorem trade-offs in distributed systems."},
                       _ctx())
    assert len(calls) == 1
    assert "Consistency" in res["answer"]


# Test 6 — first empty, second valid → REMOTE_VALID, second answer used
def test_first_empty_second_valid_projects_retry_answer(monkeypatch):
    import app.adapters.fireworks as fw
    mock, calls = _make_seq(_fw_empty(), _fw_valid("Astana, and the Ishim River."))
    monkeypatch.delenv("FIREWORKS_API_KEY", raising=False)
    monkeypatch.setattr(fw, "chat", mock)
    res = resolve_task(
        {"task_id": "r2",
         "prompt": "What is the capital of Kazakhstan, and what river runs through it?"},
        _ctx())
    assert len(calls) == 2
    assert "Astana" in res["answer"]


# Test 7 — first empty, second empty → REMOTE_INVALID
def test_first_empty_second_empty_remote_invalid(monkeypatch):
    import app.adapters.fireworks as fw
    mock, calls = _make_seq(_fw_empty(), _fw_empty())
    monkeypatch.delenv("FIREWORKS_API_KEY", raising=False)
    monkeypatch.setattr(fw, "chat", mock)
    res = resolve_task({"task_id": "r3", "prompt": "Explain the CAP theorem trade-offs."}, _ctx())
    assert res["final_resolution_status"] == "REMOTE_INVALID"


# Retry count never exceeds 1
def test_retry_max_one(monkeypatch):
    import app.adapters.fireworks as fw
    mock, calls = _make_seq(_fw_empty(), _fw_empty(), _fw_valid("should not reach"))
    monkeypatch.delenv("FIREWORKS_API_KEY", raising=False)
    monkeypatch.setattr(fw, "chat", mock)
    resolve_task({"task_id": "r4", "prompt": "Explain the CAP theorem trade-offs."}, _ctx())
    assert len(calls) <= 2
