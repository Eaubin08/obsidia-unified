"""G5: native World Bus capabilities are executed and accounted for."""

import json

import pytest

from periphery.world_calls.g5_native_workflow import run_native_workflow


def _inputs():
    return dict(
        purity={"freshness_score": 0.98, "source_count": 2, "clean_json_ready": True},
        formula={"formula_id": "FORMULA-1", "units": ["kg", "m", "s"], "formula_status": "measured"},
        economy={"gross_value": 100, "total_debt": 25},
    )


def test_native_obidia_organs_produce_results_then_economic_projection(tmp_path):
    path = tmp_path / "g5_world.jsonl"
    result = run_native_workflow("ACTION-001", bus_path=path, **_inputs())
    assert result.status == "LOCAL_NATIVE_WORK_DONE_ECONOMY_UNVERIFIED"
    assert result.executed_organs == ("DATA_PURITY_AGENT", "DIMENSIONAL_HYGIENE")
    assert result.native_results[0]["recommended_gate"] == "NONE"
    assert result.native_results[1]["units_consistent"] is True
    assert result.economic_projection["completed_steps"][0]["result"]["net_value_projection"] == "75"
    assert result.economic_projection["completed_steps"][1]["result"]["human_share_projection"] == "37.5"
    assert result.real_world_actions == 0 and result.gencoin_issued == 0
    events = [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines()]
    assert len(events) == 4
    assert all(e["blocked"] and e["dry_run_only"] and not e["sovereign_ticket_id"] for e in events)


def test_real_data_purity_agent_holds_and_skips_economic_projection(tmp_path):
    args = _inputs()
    args["purity"]["freshness_score"] = 0.0
    result = run_native_workflow("ACTION-002", bus_path=tmp_path / "world.jsonl", **args)
    assert result.status == "LOCAL_HOLD"
    assert result.executed_organs == ("DATA_PURITY_AGENT",)
    assert result.economic_projection is None
    assert len((tmp_path / "world.jsonl").read_text().splitlines()) == 1


def test_real_dimensional_hygiene_holds_and_skips_economic_projection(tmp_path):
    args = _inputs()
    args["formula"]["units"] = ["banana"]
    result = run_native_workflow("ACTION-003", bus_path=tmp_path / "world.jsonl", **args)
    assert result.status == "LOCAL_HOLD"
    assert result.executed_organs == ("DATA_PURITY_AGENT", "DIMENSIONAL_HYGIENE")
    assert result.native_results[-1]["units_consistent"] is False
    assert result.economic_projection is None
    assert len((tmp_path / "world.jsonl").read_text().splitlines()) == 2


@pytest.mark.parametrize("key,value", [
    ("purity", {"freshness_score": float("nan")}),
    ("purity", {"source_count": True}),
    ("purity", {"critical": "yes"}),
    ("formula", {"formula_id": "x", "units": [], "formula_status": "measured"}),
    ("formula", {"formula_id": "x", "units": ["kg"], "formula_status": "AUTHORITY"}),
    ("economy", {"gross_value": -1, "total_debt": 0}),
])
def test_invalid_input_does_no_work_or_journal(tmp_path, key, value):
    args = _inputs()
    args[key] = value
    journal = tmp_path / "world.jsonl"
    with pytest.raises(ValueError):
        run_native_workflow("ACTION-004", bus_path=journal, **args)
    assert not journal.exists()


def test_journal_failure_has_no_success_claim(tmp_path, monkeypatch):
    from periphery.world_calls import g5_native_workflow as mod
    def fail(*args, **kwargs):
        raise OSError("G5_JOURNAL_FAILED")
    monkeypatch.setattr(mod, "publish_event", fail)
    with pytest.raises(OSError):
        run_native_workflow("ACTION-005", bus_path=tmp_path / "world.jsonl", **_inputs())
