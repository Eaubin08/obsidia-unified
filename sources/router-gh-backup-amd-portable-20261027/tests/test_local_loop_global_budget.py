"""Tests — per-task budget computation is fair and bounded."""
import time
from app.router.local_loop import (
    compute_task_budget, LocalMode,
    TASK_HARD_CEILING_S, MIN_STRATEGY_BUDGET_S,
)


def test_fair_share_more_tasks_less_budget():
    deadline = time.perf_counter() + 300.0
    _, b_10, _, _ = compute_task_budget(0, deadline, 10, LocalMode.SAFE)
    _, b_1, _, _ = compute_task_budget(0, deadline, 1, LocalMode.SAFE)
    assert b_1 >= b_10


def test_budget_never_exceeds_hard_ceiling():
    deadline = time.perf_counter() + 600.0
    soft, _, _, _ = compute_task_budget(0, deadline, 1, LocalMode.SAFE)
    assert soft <= TASK_HARD_CEILING_S


def test_budget_positive_even_past_deadline():
    past = time.perf_counter() - 1.0
    _, local_b, _, _ = compute_task_budget(0, past, 1, LocalMode.SAFE)
    assert local_b >= MIN_STRATEGY_BUDGET_S


def test_zero_mode_no_remote_reserve_in_budget():
    deadline = time.perf_counter() + 300.0
    _, _, reserve, _ = compute_task_budget(0, deadline, 1, LocalMode.ZERO)
    assert reserve == 0.0


def test_safe_mode_positive_remote_reserve():
    deadline = time.perf_counter() + 300.0
    _, _, reserve, _ = compute_task_budget(0, deadline, 1, LocalMode.SAFE)
    assert reserve > 0.0
