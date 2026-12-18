"""Tests for the sentiment label-set policy in app.router.local_solvers.

Policy:
- explicit fixed label set in the prompt -> answer must use one of those
  labels ("mixed" is not valid unless it is itself in the set);
- no explicit label set -> "mixed" is a valid answer for clearly mixed
  sentiment.
"""
from __future__ import annotations

from app.router.local_solvers import solve_sentiment, _extract_label_set


def test_extracts_three_way_label_set():
    labels = _extract_label_set(
        "Classify the sentiment as positive, negative, or neutral: text")
    assert labels == ["positive", "negative", "neutral"]


def test_no_label_set_when_prompt_has_none():
    labels = _extract_label_set("Classify the sentiment of this review: text")
    assert labels is None


def test_forced_label_when_three_way_set_present():
    result = solve_sentiment(
        "Classify the sentiment of this review as positive, negative, or "
        "neutral: 'The battery lasts forever and the screen is gorgeous, "
        "but the keyboard feels cheap.'"
    )
    assert result is not None
    assert result.lower().startswith(("positive", "negative", "neutral"))
    assert "cheap" in result.lower()


def test_mixed_allowed_without_explicit_label_set():
    result = solve_sentiment(
        "Classify the sentiment of this review: The battery life is "
        "great, but the screen scratches too easily."
    )
    assert result is not None
    assert result.lower().startswith("mixed")


def test_mixed_allowed_when_explicitly_in_label_set():
    result = solve_sentiment(
        "Classify the sentiment as positive, negative, neutral, or mixed: "
        "great battery but disappointing screen."
    )
    assert result is not None
    assert result.lower().startswith("mixed")


def test_justification_mentions_both_aspects_when_forced():
    result = solve_sentiment(
        "Classify the sentiment as positive, negative, or neutral: "
        "the screen is gorgeous but the keyboard feels cheap."
    )
    assert "gorgeous" in result.lower()
    assert "cheap" in result.lower()
