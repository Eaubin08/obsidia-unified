"""Tests — plateau detection when no strategy yields a valid candidate."""
from app.router.local_loop import run_local_loop, LocalMode


_UNANSWERABLE = "Compare the economic policies of 15th-century Venice with modern Singapore."


def test_unanswerable_produces_plateau_or_abstained():
    result = run_local_loop(_UNANSWERABLE, mode=LocalMode.SAFE, remaining_tasks=1)
    assert result.final_status in ("PLATEAU", "ABSTAINED", "TIMEOUT")
    assert result.final_candidate is None


def test_plateau_sets_remote_required_in_safe():
    result = run_local_loop(_UNANSWERABLE, mode=LocalMode.SAFE, remaining_tasks=1)
    if result.final_status in ("PLATEAU", "ABSTAINED"):
        assert result.remote_required is True


def test_plateau_no_remote_in_zero():
    result = run_local_loop(_UNANSWERABLE, mode=LocalMode.ZERO, remaining_tasks=1)
    assert result.remote_required is False
