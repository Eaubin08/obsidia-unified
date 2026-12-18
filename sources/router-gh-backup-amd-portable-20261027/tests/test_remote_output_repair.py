"""Bounded remote-output repair: mechanical fixes only, then re-validated."""
from __future__ import annotations

from app.semantic.remote_repair import repair_remote_output
from app.semantic.remote_validation import validate_remote_output


def test_repair_extracts_json_from_surrounding_text():
    raw = 'Here is the answer: {"a": 1, "b": 2} Hope that helps!'
    rep = repair_remote_output(raw, json_required=True)
    assert rep.repair_applied
    assert '{"a": 1, "b": 2}' in rep.repaired or rep.repaired.strip().startswith("{")
    ok, _ = validate_remote_output(rep.repaired, json_required=True)
    assert ok


def test_repair_extracts_code_fence_when_code_only():
    raw = "Sure, here's the code:\n```python\ndef f(x):\n    return x + 1\n```"
    rep = repair_remote_output(raw, code_only=True)
    assert rep.repair_applied
    assert rep.repaired.startswith("def ")
    ok, _ = validate_remote_output(rep.repaired, code_only=True)
    assert ok


def test_repair_strips_preamble():
    rep = repair_remote_output("Here is the answer: Canberra.")
    assert "Here is the answer" not in rep.repaired
    assert rep.repaired == "Canberra."


def test_repair_never_invents_content_on_unrepairable_label():
    # wrong label with no recognizable allowed prefix — must NOT be repaired
    # into a guessed label; repair only normalizes casing of an existing match.
    rep = repair_remote_output("Unclear.", allowed_labels=("positive", "negative", "neutral"))
    ok, _ = validate_remote_output(rep.repaired, allowed_labels=("positive", "negative", "neutral"))
    assert ok is False  # correctly stays invalid, no invented label


def test_repair_keeps_first_sentence_only_when_requested():
    rep = repair_remote_output("Solar power is clean. It is also affordable.",
                               sentence_count=1)
    assert rep.repaired == "Solar power is clean."


def test_repair_bounded_step_count():
    from app.semantic.remote_repair import MAX_REPAIR_STEPS
    rep = repair_remote_output(
        "  Here is the answer: ```python\ndef f(): return 1\n```  ",
        code_only=True)
    assert len(rep.repair_operations) <= MAX_REPAIR_STEPS
