"""G1: API cannot present a fake-ticket event as unblocked."""

import asyncio
import json
from uuid import uuid4


def test_bus_dispatch_fake_ticket_remains_blocked(tmp_path, monkeypatch):
    from apps.obsidia_api.routes import blockchain as route

    journal = tmp_path / "isolated_api_world_bus.jsonl"
    real_publish = route.publish_event
    ticket_id = "G1_NO_TICKET_" + uuid4().hex

    # Redirect ONLY local journal output to pytest tmp_path.
    # Keep the actual ticket lookup, decision verifier, and egress policy.
    def private_journal(**kwargs):
        assert "bus_path" not in kwargs
        return real_publish(**kwargs, bus_path=str(journal))

    payload = route.BusDispatchPayload(
        action_id="G1_API_UNVERIFIED",
        sovereign_ticket_id=ticket_id,
        world_call_class="NO_WORLD_CALL",
        action_risk_class="READ_ONLY",
        autonomy_level=0,
        intent="gencoin_value_candidate",
        domain="gencoin",
        blocked=False,
        block_reason="",
    )

    with monkeypatch.context() as patch:
        patch.setattr(route, "publish_event", private_journal)
        result = asyncio.run(route.blockchain_world_bus_dispatch(payload))

    rows = [json.loads(s) for s in journal.read_text(encoding="utf-8").splitlines()]
    assert len(rows) == 1
    row = rows[0]
    assert row["sovereign_ticket_id"] == ticket_id
    assert row["blocked"] is True
    assert row["dry_run_only"] is True
    assert row["block_reason"] == "WORLD_BUS_NO_VERIFIED_KX108_DECISION"
    assert result["blocked"] is True
    assert result["dry_run_only"] is True
    assert result["egress_gate"] == "BLOCK"
    assert result["decision_authority"] == "KX108_ONLY"
    assert result["real_action"] is False
    assert result["emits_act"] is False
