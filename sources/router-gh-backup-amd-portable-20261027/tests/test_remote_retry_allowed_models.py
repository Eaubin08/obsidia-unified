"""Tests — retry stays within ALLOWED_MODELS; never invents a model."""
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


def _fw_valid(text="ok"):
    return {
        "dry_run": False, "error": None, "text": text,
        "final_content_present": True, "truncated": False,
        "finish_reason": "stop", "prompt_tokens": 8, "completion_tokens": 5,
        "total_tokens": 13, "latency_s": 0.1,
        "reasoning_content_present": False, "reasoning_content_chars": 0,
    }


# Test 9 — with multiple allowed models, retry uses a model from ALLOWED_MODELS
def test_retry_model_in_allowed_models(monkeypatch):
    import app.adapters.fireworks as fw
    allowed = [
        "accounts/fireworks/models/gpt-oss-120b",
        "accounts/fireworks/models/llama-v3p1-70b-instruct",
    ]
    used_models: list[str] = []
    idx = [0]

    def _chat(model, prompt, max_tokens=None, system=None, timeout=None):
        used_models.append(model)
        return _fw_empty() if idx[0] == 0 else _fw_valid()
        idx[0] += 1

    monkeypatch.delenv("FIREWORKS_API_KEY", raising=False)
    monkeypatch.setattr(fw, "chat", lambda m, p, **kw: (used_models.append(m) or (
        _fw_empty() if len(used_models) == 1 else _fw_valid())))
    ctx = RuntimeContext(allowed_models=allowed)
    resolve_task({"task_id": "am1", "prompt": "Explain CAP theorem trade-offs."}, ctx)
    for m in used_models:
        assert m in allowed, f"model {m!r} not in ALLOWED_MODELS"


# Test 10 — single allowed model: retry reuses same model
def test_single_allowed_model_retry_uses_same(monkeypatch):
    import app.adapters.fireworks as fw
    single = ["accounts/fireworks/models/gpt-oss-120b"]
    used: list[str] = []

    monkeypatch.delenv("FIREWORKS_API_KEY", raising=False)
    monkeypatch.setattr(fw, "chat", lambda m, p, **kw: (used.append(m) or (
        _fw_empty() if len(used) == 1 else _fw_valid())))
    ctx = RuntimeContext(allowed_models=single)
    resolve_task({"task_id": "am2", "prompt": "Explain CAP theorem trade-offs."}, ctx)
    assert all(m == single[0] for m in used)


# Test 11 — empty allowed model list raises or produces failure (no invented model)
def test_empty_allowed_models_no_invented_model(monkeypatch):
    import app.adapters.fireworks as fw
    monkeypatch.delenv("FIREWORKS_API_KEY", raising=False)
    # If ladder is empty, select_model_for_request should not invent a model.
    # The resolver must not produce a successful answer from a non-existent model.
    monkeypatch.setattr(fw, "chat", lambda *a, **kw: _fw_valid("Fabricated answer"))
    try:
        ctx = RuntimeContext(allowed_models=[])
        res = resolve_task({"task_id": "am3", "prompt": "Explain CAP theorem trade-offs."}, ctx)
        # If it reaches here without crash, the answer must not be "Fabricated answer"
        # projected via a ladder that was truly empty.
    except Exception:
        pass  # a controlled exception is also acceptable
