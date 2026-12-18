"""G2: Gencoin value must never become World Bus authority."""

import json

import pytest

from periphery.gencoin_sandbox.g2_world_bus_dryrun_bridge import (
    record_gencoin_candidate_dryrun,
)
from periphery.gencoin_sandbox.regime_metrics import RegimeMetrics


def _metrics(regime, truth, assisted):
    return RegimeMetrics(
        assisted_ratio=assisted, delta_g=0.1, truth_score=truth,
        sigma_score=0.8, regime_state=regime,
        false_on_detected=(regime == "FALSE_ON"),
        assisted_on_detected=(regime == "ASSISTED_ON"),
        relaunch_dependency=0.1, hidden_loss=0.05,
    )


def _record(tmp_path, *, label, candidate, metrics):
    journal = tmp_path / "g2_audit" / "world_bus.jsonl"
    result = record_gencoin_candidate_dryrun(
        label, candidate, metrics, bus_path=journal
    )
    journal.resolve().relative_to(tmp_path.resolve())
    rows = [
        json.loads(line)
        for line in journal.read_text(encoding="utf-8").splitlines()
    ]
    assert len(rows) == 1
    assert rows[0]["event_id"] == result.event.event_id
    assert rows[0]["blocked"] is True
    assert rows[0]["dry_run_only"] is True
    assert rows[0]["sovereign_ticket_id"] == ""
    assert rows[0]["world_call_class"] == "NO_WORLD_CALL"
    return result, rows[0]


def test_g2_positive_gencoin_candidate_cannot_authorize_bus(tmp_path):
    result, row = _record(
        tmp_path, label="G2_POSITIVE", candidate=0.75,
        metrics=_metrics("ON", 0.95, 0.10),
    )
    assert result.candidate_after_truth_gate > 0.0
    assert result.gencoin_blocked is False
    assert row["block_reason"] == "GENCOIN_NON_SOVEREIGN_DRYRUN_ONLY"


def test_g2_false_on_zero_value_and_bus_blocked(tmp_path):
    result, row = _record(
        tmp_path, label="G2_FALSE_ON", candidate=1.0,
        metrics=_metrics("FALSE_ON", 0.30, 0.70),
    )
    assert result.candidate_after_truth_gate == 0.0
    assert result.gencoin_blocked is True
    assert row["block_reason"] == "FALSE_ON_REGIME"


def test_g2_assisted_on_preserves_block_reason(tmp_path):
    result, row = _record(
        tmp_path, label="G2_ASSISTED_ON", candidate=1.0,
        metrics=_metrics("ASSISTED_ON", 0.90, 0.80),
    )
    assert result.candidate_after_truth_gate == 0.0
    assert result.gencoin_blocked is True
    assert row["block_reason"] == "ASSISTED_ON_DOMINANT"


@pytest.mark.parametrize("candidate", [-1.0, float("nan"), float("inf"), True])
def test_g2_invalid_candidate_has_no_journal(candidate, tmp_path):
    journal = tmp_path / "g2_audit" / "world_bus.jsonl"
    with pytest.raises(ValueError, match="G2_CANDIDATE_INVALID"):
        record_gencoin_candidate_dryrun(
            "G2_INVALID", candidate, _metrics("ON", 0.95, 0.10),
            bus_path=journal,
        )
    assert not journal.exists()


def test_g2_missing_action_id_has_no_journal(tmp_path):
    journal = tmp_path / "g2_audit" / "world_bus.jsonl"
    with pytest.raises(ValueError, match="G2_ACTION_ID_REQUIRED"):
        record_gencoin_candidate_dryrun(
            "", 0.75, _metrics("ON", 0.95, 0.10),
            bus_path=journal,
        )
    assert not journal.exists()
