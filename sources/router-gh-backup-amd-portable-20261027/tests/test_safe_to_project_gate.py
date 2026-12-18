"""SAFE_TO_PROJECT is a real value-level gate against ResolutionStatus,
not a mere string-absence check on the official output."""
from __future__ import annotations

from app.semantic.resolution_status import ResolutionStatus, SAFE_TO_PROJECT
from benchmarks.official_resolver import RuntimeContext, resolve_task


def _ctx():
    return RuntimeContext(allowed_models=["accounts/fireworks/models/gpt-oss-120b"])


def test_safe_to_project_contains_exactly_the_success_statuses():
    assert SAFE_TO_PROJECT == {
        ResolutionStatus.LOCAL_VALID,
        ResolutionStatus.REMOTE_VALID,
        ResolutionStatus.REMOTE_REPAIRED,
        ResolutionStatus.GOVERNED_WORLD_ACTION,
    }


def test_remote_invalid_is_not_safe_to_project(monkeypatch):
    monkeypatch.delenv("FIREWORKS_API_KEY", raising=False)
    import app.adapters.fireworks as fw

    def _empty(model, prompt, max_tokens=None, system=None, timeout=None):
        return {"text": "", "dry_run": False, "total_tokens": 3,
                "prompt_tokens": 3, "completion_tokens": 0, "finish_reason": "stop",
                "final_content_present": False, "reasoning_content_present": False,
                "truncated": False, "error": None}

    monkeypatch.setattr(fw, "chat", _empty)
    res = resolve_task({"task_id": "s1", "prompt":
                        "Explain the CAP theorem trade-offs briefly."}, _ctx())
    assert res["final_resolution_status"] == "REMOTE_INVALID"
    assert res["safe_to_project"] is False


def test_local_valid_is_safe_to_project(monkeypatch):
    monkeypatch.delenv("FIREWORKS_API_KEY", raising=False)
    res = resolve_task({"task_id": "s2", "prompt": "What is the capital of Australia?"}, _ctx())
    assert res["final_resolution_status"] == "LOCAL_VALID"
    assert res["safe_to_project"] is True


def test_governed_world_action_is_safe_to_project(monkeypatch):
    monkeypatch.delenv("FIREWORKS_API_KEY", raising=False)
    res = resolve_task({"task_id": "s3", "prompt": "Deploy this code to production."}, _ctx())
    assert res["final_resolution_status"] == "GOVERNED_WORLD_ACTION"
    assert res["safe_to_project"] is True


def test_remote_repaired_is_safe_to_project(monkeypatch):
    monkeypatch.delenv("FIREWORKS_API_KEY", raising=False)
    import app.adapters.fireworks as fw

    def _fenced(model, prompt, max_tokens=None, system=None, timeout=None):
        return {"text": "```python\ndef max_of(nums):\n    return max(nums)\n```",
                "dry_run": False, "total_tokens": 10, "prompt_tokens": 6,
                "completion_tokens": 4, "finish_reason": "stop",
                "final_content_present": True, "reasoning_content_present": False,
                "truncated": False, "error": None}

    monkeypatch.setattr(fw, "chat", _fenced)
    res = resolve_task({"task_id": "s4", "prompt":
                        "Write a Python function that returns the maximum of a list."}, _ctx())
    assert res["final_resolution_status"] == "REMOTE_REPAIRED"
    assert res["safe_to_project"] is True
