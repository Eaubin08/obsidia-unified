"""Tests — REMOTE_LENGTH_EXHAUSTED classification."""
from __future__ import annotations

from app.semantic.remote_failure import classify_remote_failure, RemoteFailureReason, is_retryable


def _fw_truncated(final_present=False):
    return {
        "dry_run": False, "error": "truncated_before_final_content",
        "text": "[error] no final answer content",
        "final_content_present": final_present, "truncated": True,
        "finish_reason": "length", "prompt_tokens": 10,
        "completion_tokens": 50, "total_tokens": 60, "latency_s": 0.2,
    }


def test_length_finish_reason_classified_exhausted():
    reason = classify_remote_failure(_fw_truncated(final_present=False))
    assert reason == RemoteFailureReason.REMOTE_LENGTH_EXHAUSTED


def test_length_exhausted_is_retryable():
    reason = classify_remote_failure(_fw_truncated(final_present=False))
    assert is_retryable(reason) is True


def test_truncated_but_content_present_classified_exhausted():
    fw = {
        "dry_run": False, "error": "truncated_completion",
        "text": "Partial answer...",
        "final_content_present": True, "truncated": True,
        "finish_reason": "length",
    }
    reason = classify_remote_failure(fw)
    assert reason == RemoteFailureReason.REMOTE_LENGTH_EXHAUSTED
