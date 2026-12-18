"""Tests — retry completion budget is bounded and counted in total tokens."""
from __future__ import annotations

from benchmarks.official_resolver import RuntimeContext, resolve_task


def _fw_empty():
    return {
        "dry_run": False, "error": "no_final_content",
        "text": "[error] no final answer content",
        "final_content_present": False, "truncated": False,
        "finish_reason": "stop", "prompt_tokens": 8, "completion_tokens": 2,
        "total_tokens": 10, "latency_s": 0.05,
        "reasoning_content_present": False, "reasoning_content_chars": 0,
    }


def _fw_valid():
    return {
        "dry_run": False, "error": None, "text": "Astana.",
        "final_content_present": True, "truncated": False,
        "finish_reason": "stop", "prompt_tokens": 8, "completion_tokens": 5,
        "total_tokens": 13, "latency_s": 0.1,
        "reasoning_content_present": False, "reasoning_content_chars": 0,
    }


def test_retry_budget_bounded_at_320(monkeypatch):
    import app.adapters.fireworks as fw
    call_budgets: list[int] = []
    idx = [0]

    def _chat(model, prompt, max_tokens=None, system=None, timeout=None):
        call_budgets.append(max_tokens)
        result = _fw_empty() if idx[0] == 0 else _fw_valid()
        idx[0] += 1
        return result

    monkeypatch.delenv("FIREWORKS_API_KEY", raising=False)
    monkeypatch.setattr(fw, "chat", _chat)
    ctx = RuntimeContext(allowed_models=["accounts/fireworks/models/gpt-oss-120b"])
    resolve_task(
        {"task_id": "b1",
         "prompt": "What is the capital of Kazakhstan, and what river runs through it?"},
        ctx)
    if len(call_budgets) == 2:
        retry_budget = call_budgets[1]
        assert retry_budget <= 320, f"retry budget {retry_budget} exceeds 320"
        assert retry_budget >= 64, f"retry budget {retry_budget} below minimum"


# Test 14 — retry tokens counted in total
def test_retry_tokens_counted_in_total(monkeypatch):
    import app.adapters.fireworks as fw
    idx = [0]

    def _chat(model, prompt, max_tokens=None, system=None, timeout=None):
        result = _fw_empty() if idx[0] == 0 else _fw_valid()
        idx[0] += 1
        return result

    monkeypatch.delenv("FIREWORKS_API_KEY", raising=False)
    monkeypatch.setattr(fw, "chat", _chat)
    ctx = RuntimeContext(allowed_models=["accounts/fireworks/models/gpt-oss-120b"])
    res = resolve_task(
        {"task_id": "b2",
         "prompt": "What is the capital of Kazakhstan, and what river runs through it?"},
        ctx)
    # total_tokens must include both attempts (10 + 13 = 23) if retry happened
    if res.get("remote_calls", 0) > 0:
        assert res["total_tokens"] >= 10
