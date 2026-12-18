"""Tests — multi-part prompt detection and adaptive budget."""
from __future__ import annotations

from app.semantic.remote_complexity import (
    classify_remote_complexity, adaptive_completion_budget,
    RemoteComplexityProfile, MULTI_PART_DIRECT_BUDGET_CEILING,
)


# Test 12 — multi-part prompt retains all sub-questions
def test_kazakhstan_is_multi_part():
    profile = classify_remote_complexity(
        "What is the capital of Kazakhstan, and what river runs through it?",
        "direct_answer")
    assert profile == RemoteComplexityProfile.MULTI_PART_DIRECT


def test_simple_capital_is_simple_closed():
    profile = classify_remote_complexity(
        "What is the capital of France?", "direct_answer")
    assert profile == RemoteComplexityProfile.SIMPLE_CLOSED


def test_and_what_triggers_multi_part():
    profile = classify_remote_complexity(
        "Who invented the telephone, and what year was it invented?", "direct_answer")
    assert profile == RemoteComplexityProfile.MULTI_PART_DIRECT


def test_code_profile_ignores_multi_part_signal():
    profile = classify_remote_complexity(
        "Implement a function, and what does it return?", "code_file")
    assert profile == RemoteComplexityProfile.CODE


def test_comparison_profile_not_bumped():
    profile = classify_remote_complexity(
        "Compare A and B, and what are the trade-offs?", "comparison")
    assert profile == RemoteComplexityProfile.STRUCTURED


def test_multi_part_budget_bumped_to_ceiling():
    budget, reason = adaptive_completion_budget(
        100, RemoteComplexityProfile.MULTI_PART_DIRECT)
    assert budget == MULTI_PART_DIRECT_BUDGET_CEILING
    assert reason != "unchanged"


def test_simple_closed_budget_unchanged():
    base = 150
    budget, reason = adaptive_completion_budget(base, RemoteComplexityProfile.SIMPLE_CLOSED)
    assert budget == base
    assert reason == "unchanged"


def test_multi_part_already_at_ceiling_unchanged():
    budget, reason = adaptive_completion_budget(
        MULTI_PART_DIRECT_BUDGET_CEILING, RemoteComplexityProfile.MULTI_PART_DIRECT)
    assert budget == MULTI_PART_DIRECT_BUDGET_CEILING
    assert reason == "unchanged"


def test_multi_part_budget_never_exceeds_320():
    budget, _ = adaptive_completion_budget(50, RemoteComplexityProfile.MULTI_PART_DIRECT)
    assert budget <= 320
