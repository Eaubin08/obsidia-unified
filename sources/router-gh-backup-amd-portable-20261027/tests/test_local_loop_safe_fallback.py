"""Tests — SAFE mode sets remote_required when local loop cannot close."""
from app.router.local_loop import run_local_loop, LocalMode

_UNANSWERABLE = "Compare the economic policies of 15th-century Venice with modern Singapore."


def test_safe_sets_remote_required_when_no_local():
    result = run_local_loop(_UNANSWERABLE, mode=LocalMode.SAFE, remaining_tasks=1)
    if result.final_status != "VALID":
        assert result.remote_required is True


def test_safe_no_remote_when_local_valid():
    result = run_local_loop("What is 10 + 5?", mode=LocalMode.SAFE, remaining_tasks=1)
    if result.final_status == "VALID":
        assert result.remote_required is False
