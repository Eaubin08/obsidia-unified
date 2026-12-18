"""Tests — candidate validation rejects errors and empties."""
from app.router.local_loop import _validate_candidate


def test_valid_candidate_accepted():
    assert _validate_candidate("Paris is the capital of France.") is True


def test_empty_rejected():
    assert _validate_candidate("") is False
    assert _validate_candidate("   ") is False
    assert _validate_candidate(None) is False


def test_error_marker_rejected():
    assert _validate_candidate("[error] no final answer content") is False
    assert _validate_candidate("[dry-run] no key") is False


def test_short_valid_candidate_accepted():
    assert _validate_candidate("42") is True
    assert _validate_candidate("positive") is True
