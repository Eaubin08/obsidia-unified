"""Tests — LocalLoopResult contains all required fields."""
from app.router.local_loop import run_local_loop, LocalMode

_REQUIRED_FIELDS = [
    "final_candidate", "final_status", "strategies_attempted",
    "candidates_generated", "local_elapsed_ms", "termination_reason",
    "remote_required", "mode", "progress_trace",
    "task_soft_budget_s", "local_budget_s", "remote_reserve_s",
]


def test_result_has_required_fields():
    result = run_local_loop("What is 3+5?", mode=LocalMode.SAFE, remaining_tasks=1)
    for field in _REQUIRED_FIELDS:
        assert hasattr(result, field), f"Missing field: {field}"


def test_progress_trace_bounded():
    result = run_local_loop("What is 3+5?", mode=LocalMode.SAFE, remaining_tasks=1)
    assert len(result.progress_trace) <= 20


def test_strategies_attempted_is_list():
    result = run_local_loop("What is 3+5?", mode=LocalMode.SAFE, remaining_tasks=1)
    assert isinstance(result.strategies_attempted, list)


def test_valid_status_has_candidate():
    result = run_local_loop("What is 3+5?", mode=LocalMode.SAFE, remaining_tasks=1)
    if result.final_status == "VALID":
        assert result.final_candidate is not None
        assert len(result.final_candidate) > 0
