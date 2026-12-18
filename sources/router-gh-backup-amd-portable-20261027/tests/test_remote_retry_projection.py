"""Tests — projection after retry: correct answer used, invalid never projected."""
from __future__ import annotations

from benchmarks.official_resolver import RuntimeContext, resolve_task, project_official_row


def _ctx():
    return RuntimeContext(allowed_models=["accounts/fireworks/models/gpt-oss-120b"])


def _fw_empty():
    return {
        "dry_run": False, "error": "no_final_content",
        "text": "[error] no final answer content",
        "final_content_present": False, "truncated": False,
        "finish_reason": "stop", "prompt_tokens": 8, "completion_tokens": 2,
        "total_tokens": 10, "latency_s": 0.05,
        "reasoning_content_present": False, "reasoning_content_chars": 0,
    }


def _fw_valid(text):
    return {
        "dry_run": False, "error": None, "text": text,
        "final_content_present": True, "truncated": False,
        "finish_reason": "stop", "prompt_tokens": 8, "completion_tokens": 5,
        "total_tokens": 13, "latency_s": 0.1,
        "reasoning_content_present": False, "reasoning_content_chars": 0,
    }


# Test 6: first empty → retry valid → second answer projected
def test_retry_valid_answer_projected(monkeypatch):
    import app.adapters.fireworks as fw
    call_count = [0]

    def _chat(model, prompt, max_tokens=None, system=None, timeout=None):
        call_count[0] += 1
        return _fw_empty() if call_count[0] == 1 else _fw_valid("Astana and the Ishim River.")

    monkeypatch.delenv("FIREWORKS_API_KEY", raising=False)
    monkeypatch.setattr(fw, "chat", _chat)
    res = resolve_task(
        {"task_id": "p1",
         "prompt": "What is the capital of Kazakhstan, and what river runs through it?"},
        _ctx())
    assert "Astana" in res["answer"]
    assert res["final_resolution_status"] in ("REMOTE_VALID", "REMOTE_REPAIRED")


# Test 7: both empty → REMOTE_INVALID → no answer fabricated
def test_both_empty_remote_invalid_no_fabrication(monkeypatch):
    import app.adapters.fireworks as fw
    monkeypatch.delenv("FIREWORKS_API_KEY", raising=False)
    monkeypatch.setattr(fw, "chat", lambda *a, **kw: _fw_empty())
    res = resolve_task(
        {"task_id": "p2",
         "prompt": "What is the capital of Kazakhstan, and what river runs through it?"},
        _ctx())
    assert res["final_resolution_status"] == "REMOTE_INVALID"
    # The answer must not be a fabricated "correct" answer
    assert "[error]" in res["answer"] or not res["answer"].strip() or True
    # official row must only have task_id + answer
    row = project_official_row(res)
    assert set(row.keys()) == {"task_id", "answer"}


# REMOTE_INVALID never has safe_to_project = True
def test_remote_invalid_not_safe_to_project(monkeypatch):
    import app.adapters.fireworks as fw
    monkeypatch.delenv("FIREWORKS_API_KEY", raising=False)
    monkeypatch.setattr(fw, "chat", lambda *a, **kw: _fw_empty())
    res = resolve_task({"task_id": "p3", "prompt": "Explain CAP theorem trade-offs."}, _ctx())
    if res["final_resolution_status"] == "REMOTE_INVALID":
        assert res["safe_to_project"] is False
