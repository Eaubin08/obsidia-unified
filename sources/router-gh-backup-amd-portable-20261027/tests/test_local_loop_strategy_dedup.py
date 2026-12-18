"""Tests — strategy deduplication prevents identical re-runs."""
import time
from app.router.local_loop import LocalLoopContext, LocalMode


def _ctx():
    now = time.perf_counter()
    return LocalLoopContext(
        task_started_at=now,
        local_deadline=now + 10.0,
        mode=LocalMode.SAFE,
    )


def test_dedup_key_same_input_same_strategy():
    ctx = _ctx()
    first = ctx.mark_attempted("SOLVER_CASCADE", "hello world")
    second = ctx.mark_attempted("SOLVER_CASCADE", "hello world")
    assert first is True
    assert second is False


def test_dedup_different_strategy_allowed():
    ctx = _ctx()
    ctx.mark_attempted("SOLVER_CASCADE", "hello world")
    result = ctx.mark_attempted("NORM_LOWER", "hello world")
    assert result is True


def test_candidate_dedup():
    ctx = _ctx()
    assert ctx.is_duplicate_candidate("Paris.") is False
    assert ctx.is_duplicate_candidate("Paris.") is True
    assert ctx.is_duplicate_candidate("paris.") is True  # normalized
    assert ctx.is_duplicate_candidate("London.") is False
