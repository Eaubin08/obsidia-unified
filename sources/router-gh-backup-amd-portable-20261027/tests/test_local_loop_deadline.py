"""Tests — local loop time-based termination."""
import time
from app.router.local_loop import run_local_loop, LocalMode, SAFE_REMOTE_RESERVE_S


def test_exhausted_deadline_terminates():
    past = time.perf_counter() - 10.0
    result = run_local_loop(
        "What is 2+2?",
        mode=LocalMode.SAFE,
        global_deadline=past,
        remaining_tasks=1,
    )
    assert result.local_elapsed_ms >= 0
    assert result.final_status in ("VALID", "TIMEOUT", "PLATEAU", "ABSTAINED", "ZERO_BLOCKED")


def test_result_has_budget_fields():
    result = run_local_loop("What is 2+2?", mode=LocalMode.SAFE, remaining_tasks=5)
    assert result.task_soft_budget_s > 0
    assert result.local_budget_s > 0
    assert result.remote_reserve_s >= 0


def test_safe_mode_reserves_time_for_remote():
    result = run_local_loop("What is 2+2?", mode=LocalMode.SAFE, remaining_tasks=1)
    assert result.remote_reserve_s == SAFE_REMOTE_RESERVE_S


def test_zero_mode_no_remote_reserve():
    result = run_local_loop("What is 2+2?", mode=LocalMode.ZERO, remaining_tasks=1)
    assert result.remote_reserve_s == 0.0
