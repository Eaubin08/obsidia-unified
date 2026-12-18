"""PHASE 5 — ALLOWED_MODELS dynamic contract + FIREWORKS_BASE_URL.

All tests use mocks only. No real Fireworks calls.
"""
from __future__ import annotations

import app.adapters.fireworks as fw


# ── Helpers ───────────────────────────────────────────────────────────────────

def _fw_dry():
    return {
        "dry_run": True, "model": "x", "text": "[dry-run] no key",
        "prompt_tokens": 0, "completion_tokens": 0, "total_tokens": 0,
        "latency_s": 0.0,
    }


# ── Cas A — ALLOWED_MODELS with two entries ───────────────────────────────────

def test_cas_a_two_allowed_models_count(monkeypatch):
    monkeypatch.setenv("ALLOWED_MODELS", "model-a,model-b")
    result = fw.allowed_models()
    assert result is not None
    assert len(result) == 2
    assert result[0] == "model-a"
    assert result[1] == "model-b"


def test_cas_a_attempt_uses_allowed_model(monkeypatch):
    """Attempt 1 must use only a model from ALLOWED_MODELS."""
    from benchmarks.official_resolver import RuntimeContext, resolve_task
    allowed = ["model-a", "model-b"]
    used: list[str] = []

    monkeypatch.delenv("FIREWORKS_API_KEY", raising=False)
    monkeypatch.setattr(fw, "chat", lambda m, p, **kw: (
        used.append(m) or {
            "dry_run": False, "error": None, "text": "ok",
            "final_content_present": True, "truncated": False,
            "finish_reason": "stop", "prompt_tokens": 5, "completion_tokens": 3,
            "total_tokens": 8, "latency_s": 0.05,
            "reasoning_content_present": False, "reasoning_content_chars": 0,
        }
    ))
    ctx = RuntimeContext(allowed_models=allowed)
    resolve_task({"task_id": "a1", "prompt": "Explain CAP theorem."}, ctx)
    for m in used:
        assert m in allowed, f"Model {m!r} not in ALLOWED_MODELS {allowed}"


def test_cas_a_retry_uses_allowed_model(monkeypatch):
    """Retry must also use a model from ALLOWED_MODELS."""
    from benchmarks.official_resolver import RuntimeContext, resolve_task
    allowed = ["model-a", "model-b"]
    call_n = [0]
    used: list[str] = []

    def _mock(m, p, **kw):
        used.append(m)
        call_n[0] += 1
        if call_n[0] == 1:
            return {
                "dry_run": False, "error": "no_final_content",
                "text": "[error] no final answer content",
                "final_content_present": False, "truncated": False,
                "finish_reason": "stop", "prompt_tokens": 5, "completion_tokens": 2,
                "total_tokens": 7, "latency_s": 0.05,
                "reasoning_content_present": False, "reasoning_content_chars": 0,
            }
        return {
            "dry_run": False, "error": None, "text": "ok",
            "final_content_present": True, "truncated": False,
            "finish_reason": "stop", "prompt_tokens": 5, "completion_tokens": 3,
            "total_tokens": 8, "latency_s": 0.05,
            "reasoning_content_present": False, "reasoning_content_chars": 0,
        }

    monkeypatch.delenv("FIREWORKS_API_KEY", raising=False)
    monkeypatch.setattr(fw, "chat", _mock)
    ctx = RuntimeContext(allowed_models=allowed)
    resolve_task({"task_id": "a2", "prompt": "Explain CAP theorem."}, ctx)
    assert len(used) >= 1
    for m in used:
        assert m in allowed, f"Retry used model {m!r} not in ALLOWED_MODELS {allowed}"


# ── Cas B — single model only ─────────────────────────────────────────────────

def test_cas_b_single_model_parsing(monkeypatch):
    monkeypatch.setenv("ALLOWED_MODELS", "model-only")
    result = fw.allowed_models()
    assert result == ["model-only"]


def test_cas_b_both_attempts_use_single_model(monkeypatch):
    from benchmarks.official_resolver import RuntimeContext, resolve_task
    single = ["model-only"]
    call_n = [0]
    used: list[str] = []

    def _mock(m, p, **kw):
        used.append(m)
        call_n[0] += 1
        if call_n[0] == 1:
            return {
                "dry_run": False, "error": "no_final_content",
                "text": "[error] no final answer content",
                "final_content_present": False, "truncated": False,
                "finish_reason": "stop", "prompt_tokens": 5, "completion_tokens": 2,
                "total_tokens": 7, "latency_s": 0.05,
                "reasoning_content_present": False, "reasoning_content_chars": 0,
            }
        return {
            "dry_run": False, "error": None, "text": "ok",
            "final_content_present": True, "truncated": False,
            "finish_reason": "stop", "prompt_tokens": 5, "completion_tokens": 3,
            "total_tokens": 8, "latency_s": 0.05,
            "reasoning_content_present": False, "reasoning_content_chars": 0,
        }

    monkeypatch.delenv("FIREWORKS_API_KEY", raising=False)
    monkeypatch.setattr(fw, "chat", _mock)
    ctx = RuntimeContext(allowed_models=single)
    resolve_task({"task_id": "b1", "prompt": "Explain CAP theorem."}, ctx)
    for m in used:
        assert m == "model-only", f"Used unexpected model {m!r}"


# ── Cas C — empty or whitespace ALLOWED_MODELS ───────────────────────────────

def test_cas_c_empty_allowed_models_returns_none(monkeypatch):
    monkeypatch.setenv("ALLOWED_MODELS", "")
    assert fw.allowed_models() is None


def test_cas_c_whitespace_only_returns_none(monkeypatch):
    monkeypatch.setenv("ALLOWED_MODELS", "   ")
    assert fw.allowed_models() is None


def test_cas_c_commas_only_returns_none(monkeypatch):
    monkeypatch.setenv("ALLOWED_MODELS", ",,,")
    assert fw.allowed_models() is None


def test_cas_c_no_hardcoded_model_invented(monkeypatch):
    """When ALLOWED_MODELS is absent, no hardcoded model bypasses the ladder."""
    from benchmarks.official_resolver import RuntimeContext
    monkeypatch.delenv("ALLOWED_MODELS", raising=False)
    ctx = RuntimeContext(allowed_models=None)
    # Falls back to DEFAULT_MODEL_LADDER — not empty, not invented
    assert len(ctx.ladder) > 0
    assert ctx.model_set_status == "NON_OFFICIAL_FALLBACK_LADDER"


# ── Cas D — FIREWORKS_BASE_URL injected ──────────────────────────────────────

def test_cas_d_base_url_used_in_request(monkeypatch):
    """chat() must use the injected FIREWORKS_BASE_URL authority."""
    custom_base = "https://custom-fw.example.com/inference/v1"
    monkeypatch.setenv("FIREWORKS_BASE_URL", custom_base)
    monkeypatch.setenv("FIREWORKS_API_KEY", "fake-test-key")
    captured_urls: list[str] = []

    import urllib.request as urlreq
    original_urlopen = urlreq.urlopen

    def _mock_urlopen(req, timeout=None):
        captured_urls.append(getattr(req, "full_url", str(req)))
        from io import BytesIO
        import json
        body = json.dumps({
            "choices": [{"message": {"content": "test"}, "finish_reason": "stop"}],
            "usage": {"prompt_tokens": 5, "completion_tokens": 3, "total_tokens": 8},
        }).encode()
        class _Resp:
            def read(self): return body
            def __enter__(self): return self
            def __exit__(self, *_): pass
        return _Resp()

    monkeypatch.setattr(urlreq, "urlopen", _mock_urlopen)

    fw.chat("test-model", "Hello", max_tokens=5)
    assert len(captured_urls) == 1
    assert "custom-fw.example.com" in captured_urls[0], (
        f"Expected custom base URL in request, got: {captured_urls[0]}"
    )


# ── Cas E — FIREWORKS_BASE_URL absent → stays dry or uses default ─────────────

def test_cas_e_no_base_url_no_key_stays_dry(monkeypatch):
    """Without BASE_URL and without API key, adapter returns dry-run."""
    monkeypatch.delenv("FIREWORKS_BASE_URL", raising=False)
    monkeypatch.delenv("FIREWORKS_API_KEY", raising=False)
    result = fw.chat("model-x", "Hello", max_tokens=5)
    assert result["dry_run"] is True
    assert "[dry-run]" in result["text"]


def test_cas_e_no_base_url_uses_default_authority(monkeypatch):
    """Without BASE_URL, the default authority is used (not blank, not invented)."""
    monkeypatch.delenv("FIREWORKS_BASE_URL", raising=False)
    monkeypatch.setenv("FIREWORKS_API_KEY", "fake-key")
    captured_urls: list[str] = []

    import urllib.request as urlreq

    def _mock_urlopen(req, timeout=None):
        captured_urls.append(getattr(req, "full_url", str(req)))
        from io import BytesIO
        import json
        body = json.dumps({
            "choices": [{"message": {"content": "test"}, "finish_reason": "stop"}],
            "usage": {"prompt_tokens": 5, "completion_tokens": 3, "total_tokens": 8},
        }).encode()
        class _Resp:
            def read(self): return body
            def __enter__(self): return self
            def __exit__(self, *_): pass
        return _Resp()

    monkeypatch.setattr(urlreq, "urlopen", _mock_urlopen)
    fw.chat("test-model", "Hello", max_tokens=5)
    assert len(captured_urls) == 1
    assert fw.DEFAULT_BASE_URL.split("//")[1].split("/")[0] in captured_urls[0], (
        f"Default base URL authority not found in: {captured_urls[0]}"
    )
