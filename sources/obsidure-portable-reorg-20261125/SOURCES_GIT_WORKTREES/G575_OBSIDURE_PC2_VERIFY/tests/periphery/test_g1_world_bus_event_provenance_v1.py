"""G1: unverified callers cannot publish an unblocked World Bus event."""

import json

import pytest

from periphery.world_calls.world_action_bus import publish_event


@pytest.mark.parametrize("requested", [False, 0, None, "false"])
def test_unverified_event_cannot_claim_unblocked(tmp_path, requested):
    journal = tmp_path / "unverified.jsonl"
    event = publish_event(
        action_id="G1_UNVERIFIED_ACTION",
        sovereign_ticket_id="G1_FAKE_TICKET_NO_VERIFIED_DECISION",
        world_call_class="NO_WORLD_CALL",
        action_risk_class="READ_ONLY",
        autonomy_level=0,
        intent="gencoin_candidate_only",
        domain="gencoin",
        blocked=requested,
        block_reason="",
        bus_path=str(journal),
    )
    records = [json.loads(x) for x in journal.read_text(encoding="utf-8").splitlines()]
    assert len(records) == 1
    assert event.blocked is True
    assert records[0]["blocked"] is True
    assert event.block_reason == "WORLD_BUS_NO_VERIFIED_KX108_DECISION"
    assert records[0]["block_reason"] == event.block_reason
    assert event.dry_run_only is True
    assert records[0]["dry_run_only"] is True


def test_explicit_hold_remains_a_dry_run_event(tmp_path):
    journal = tmp_path / "hold.jsonl"
    event = publish_event(
        action_id="G1_ALREADY_BLOCKED",
        sovereign_ticket_id="no_ticket",
        world_call_class="NO_WORLD_CALL",
        action_risk_class="READ_ONLY",
        autonomy_level=0,
        intent="gencoin_hold",
        domain="gencoin",
        blocked=True,
        block_reason="KX108_VERIFIED_DECISION_REQUIRED",
        bus_path=str(journal),
    )
    assert event.blocked is True
    assert event.dry_run_only is True
    assert event.block_reason == "KX108_VERIFIED_DECISION_REQUIRED"
    assert json.loads(journal.read_text(encoding="utf-8"))["blocked"] is True
