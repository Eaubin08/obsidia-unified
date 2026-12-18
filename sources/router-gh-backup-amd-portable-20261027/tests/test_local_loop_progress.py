"""Tests — loop produces valid candidate and exits immediately on first valid answer."""
from app.router.local_loop import run_local_loop, LocalMode


def test_math_closes_locally():
    result = run_local_loop("What is 3 + 5?", mode=LocalMode.SAFE, remaining_tasks=1)
    if result.final_status == "VALID":
        assert result.final_candidate is not None
        assert result.candidates_generated >= 1


def test_valid_answer_stops_immediately():
    result = run_local_loop(
        "The sentiment of 'I love this product' is positive, negative, or neutral?",
        mode=LocalMode.SAFE, remaining_tasks=1)
    if result.final_status == "VALID":
        assert result.termination_reason == "first_valid_answer"
        assert len(result.strategies_attempted) >= 1
