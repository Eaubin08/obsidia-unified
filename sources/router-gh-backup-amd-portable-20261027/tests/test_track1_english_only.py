"""Tests that the official Track 1 remote contract always requires English,
regardless of detected request language — no per-language branch remains
in the judged escalation path.
"""
from __future__ import annotations

from benchmarks.track1_remote_answer_contract import (
    build_contract_prompt,
    build_compact_override,
)


def test_structured_summary_contract_prompt_is_english_for_french_request():
    prompt = build_contract_prompt(
        answer_kind="structured_summary",
        missing_referent=False,
        code_only=False,
        language="fr",
        target_words=60,
    )
    assert "Answer in English." in prompt
    assert "Answer in French." not in prompt


def test_structured_summary_contract_prompt_is_english_for_english_request():
    prompt = build_contract_prompt(
        answer_kind="structured_summary",
        missing_referent=False,
        code_only=False,
        language="en",
        target_words=60,
    )
    assert "Answer in English." in prompt


def test_compact_override_always_english_for_every_kind():
    for kind in ("direct_answer", "comparison", "structured_summary",
                 "code_file", "clarification"):
        result = build_compact_override("un texte en francais", kind)
        assert "Answer in English." in result["compact_system"]


def test_no_french_branch_survives_in_any_compact_system():
    for kind in ("direct_answer", "comparison", "structured_summary",
                 "code_file", "clarification"):
        result = build_compact_override("resume ce texte", kind)
        assert "French" not in result["compact_system"]
