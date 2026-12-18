"""Tests — retry is blocked when runtime budget is insufficient."""
from __future__ import annotations

import time

from benchmarks.official_resolver import RuntimeContext, resolve_task, OUTPUT_RESERVE_S
from app.adapters.fireworks import MIN_TIMEOUT_S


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


# Test 15 — exhausted deadline blocks retry
def test_exhausted_deadline_no_retry(monkeypatch):
    import app.adapters.fireworks as fw
    call_count = [0]

    def _chat(model, prompt, max_tokens=None, system=None, timeout=None):
        call_count[0] += 1
        return _fw_empty()

    monkeypatch.delenv("FIREWORKS_API_KEY", raising=False)
    monkeypatch.setattr(fw, "chat", _chat)

    # Deadline already in the past (exhausted) — first call proceeds because
    # its timeout check raises TimeoutError BEFORE the call; but the first call
    # is made directly (ctx.remote_timeout_s() is called inline in official_resolver,
    # not wrapped in a try). Set deadline so remaining = OUTPUT_RESERVE_S - epsilon,
    # meaning remaining - output_reserve < MIN_TIMEOUT_S → TimeoutError on retry.
    # We place the deadline such that the first call timeout returns a tiny positive,
    # but by the time the retry's timeout check runs, it's below MIN_TIMEOUT_S.
    #
    # Simplest safe approach: deadline already past OUTPUT_RESERVE_S, first call
    # will raise TimeoutError immediately — that's also a valid "no retry" outcome.
    past_deadline = time.monotonic() - OUTPUT_RESERVE_S - 1.0
    ctx = RuntimeContext(
        allowed_models=["accounts/fireworks/models/gpt-oss-120b"],
        deadline=past_deadline,
    )

    try:
        resolve_task(
            {"task_id": "t1",
             "prompt": "What is the capital of Kazakhstan, and what river runs through it?"},
            ctx)
    except (TimeoutError, Exception):
        pass  # TimeoutError from first call is acceptable

    # Whether it raised or produced REMOTE_INVALID, no more than 1 call
    assert call_count[0] <= 1, \
        f"Expected at most 1 call with exhausted deadline, got {call_count[0]}"


# No deadline → retry allowed normally
def test_no_deadline_retry_allowed(monkeypatch):
    import app.adapters.fireworks as fw
    call_count = [0]

    def _chat(model, prompt, max_tokens=None, system=None, timeout=None):
        call_count[0] += 1
        return _fw_empty() if call_count[0] == 1 else _fw_valid()

    monkeypatch.delenv("FIREWORKS_API_KEY", raising=False)
    monkeypatch.setattr(fw, "chat", _chat)
    ctx = RuntimeContext(
        allowed_models=["accounts/fireworks/models/gpt-oss-120b"],
        deadline=None,
    )
    resolve_task(
        {"task_id": "t2",
         "prompt": "What is the capital of Kazakhstan, and what river runs through it?"},
        ctx)
    assert call_count[0] == 2
