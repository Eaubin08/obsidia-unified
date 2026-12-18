"""Tests — REMOTE_NO_FINAL_CONTENT classification and retry trigger."""
from __future__ import annotations

from app.adapters.fireworks import chat
from app.semantic.remote_failure import classify_remote_failure, RemoteFailureReason, is_retryable


def _fw_no_content(finish_reason="stop"):
    return {
        "dry_run": False, "error": "no_final_content",
        "text": "[error] no final answer content",
        "prompt_tokens": 10, "completion_tokens": 5, "total_tokens": 15,
        "final_content_present": False, "truncated": False,
        "reasoning_content_present": False, "reasoning_content_chars": 0,
        "finish_reason": finish_reason, "latency_s": 0.1,
    }


def test_no_final_content_classified_correctly():
    reason = classify_remote_failure(_fw_no_content())
    assert reason == RemoteFailureReason.REMOTE_NO_FINAL_CONTENT


def test_no_final_content_is_retryable():
    reason = classify_remote_failure(_fw_no_content())
    assert is_retryable(reason) is True


def test_valid_response_not_classified_as_no_content():
    fw = {
        "dry_run": False, "error": None, "text": "Paris.",
        "final_content_present": True, "truncated": False,
        "finish_reason": "stop",
    }
    reason = classify_remote_failure(fw)
    assert reason == RemoteFailureReason.REMOTE_VALID
    assert not is_retryable(reason)
