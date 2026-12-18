"""Tests — ZERO mode: no remote escalation ever."""
from app.router.local_loop import run_local_loop, LocalMode, get_local_mode

_PROMPTS = [
    "Compare the economic policies of 15th-century Venice with modern Singapore.",
    "What is 3+5?",
    "Sentiment of: I love this product!",
]


def test_zero_mode_never_remote_required():
    for prompt in _PROMPTS:
        result = run_local_loop(prompt, mode=LocalMode.ZERO, remaining_tasks=1)
        assert result.remote_required is False, (
            f"ZERO mode set remote_required=True for: {prompt!r}"
        )


def test_get_local_mode_default_is_safe(monkeypatch):
    monkeypatch.delenv("TRACK1_LOCAL_MODE", raising=False)
    assert get_local_mode() == LocalMode.SAFE


def test_get_local_mode_zero(monkeypatch):
    monkeypatch.setenv("TRACK1_LOCAL_MODE", "ZERO")
    assert get_local_mode() == LocalMode.ZERO


def test_get_local_mode_safe_explicit(monkeypatch):
    monkeypatch.setenv("TRACK1_LOCAL_MODE", "SAFE")
    assert get_local_mode() == LocalMode.SAFE


def test_get_local_mode_unknown_defaults_safe(monkeypatch):
    monkeypatch.setenv("TRACK1_LOCAL_MODE", "UNKNOWN_VALUE")
    assert get_local_mode() == LocalMode.SAFE
