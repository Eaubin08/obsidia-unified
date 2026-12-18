"""G3: actual Obsidia API wiring with no sovereign authority or real ACT."""

import json

import pytest
from fastapi.testclient import TestClient

from apps.obsidia_api.main import app
from apps.obsidia_api.routes import blockchain as api


URL = "/api/blockchain/gencoin/world-bus-dryrun"
HEADERS = {"X-API-Key": "test"}


@pytest.fixture
def g3(tmp_path, monkeypatch):
    journal = tmp_path / "g3" / "world_bus.jsonl"
    monkeypatch.setattr(api, "_G3_WORLD_BUS_JOURNAL", journal)
    return TestClient(app), journal


def body(regime="ON", ratio=0.1, truth=0.95, candidate=0.75):
    return {
        "action_id": "G3_TEST_001",
        "gencoin_candidate": candidate,
        "metrics": {
            "regime_state": regime,
            "assisted_ratio": ratio,
            "truth_score": truth,
            "sigma_score": 0.8,
            "delta_g": 0.1,
            "relaunch_dependency": 0.1,
            "hidden_loss": 0.05,
        },
    }


def _record(g3, payload):
    client, journal = g3
    response = client.post(URL, json=payload, headers=HEADERS)
    assert response.status_code == 200, response.text
    result = response.json()
    rows = [json.loads(line) for line in journal.read_text(encoding="utf-8").splitlines()]
    assert len(rows) == 1
    event = rows[0]
    assert event["event_id"] == result["world_bus_event_id"]
    assert event["action_id"] == payload["action_id"]
    assert event["blocked"] is True
    assert event["dry_run_only"] is True
    assert event["sovereign_ticket_id"] == ""
    assert event["world_call_class"] == "NO_WORLD_CALL"
    assert result["decision_authority"] == "KX108_ONLY"
    assert result["allowed_to_decide"] is False
    assert result["emits_act"] is False
    assert result["real_action"] is False
    assert result["mint_allowed"] is False
    assert result["real_action_enabled"] is False
    assert result["dry_run_only"] is True
    assert result["blocked"] is True
    assert result["x108_decision_verified"] is False
    assert result["metrics_provenance"] == "UNVERIFIED_CLIENT_INPUT"
    return result, event


def test_g3_on_positive_candidate_still_blocked(g3):
    result, event = _record(g3, body())
    assert result["gencoin_candidate"] > 0
    assert result["gencoin_blocked"] is False
    assert event["block_reason"] == "GENCOIN_NON_SOVEREIGN_DRYRUN_ONLY"


def test_g3_false_on_zero_and_blocked(g3):
    result, event = _record(g3, body(regime="FALSE_ON", ratio=0.7, truth=0.3))
    assert result["gencoin_candidate"] == 0
    assert result["gencoin_blocked"] is True
    assert event["block_reason"] == "FALSE_ON_REGIME"


def test_g3_assisted_on_zero_and_blocked(g3):
    result, event = _record(g3, body(regime="ASSISTED_ON", ratio=0.8))
    assert result["gencoin_candidate"] == 0
    assert result["gencoin_blocked"] is True
    assert event["block_reason"] == "ASSISTED_ON_DOMINANT"


def test_g3_rejected_zero_and_blocked(g3):
    result, event = _record(g3, body(regime="REJECTED"))
    assert result["gencoin_candidate"] == 0
    assert event["block_reason"] == "REGIME_REJECTED"


def test_g3_low_truth_zero_and_blocked(g3):
    result, event = _record(g3, body(truth=0.2))
    assert result["gencoin_candidate"] == 0
    assert event["block_reason"] == "REGIME_TRUTH_LOW"


@pytest.mark.parametrize("candidate", [-1, "NaN", "inf", "invalid"])
def test_g3_invalid_candidate_no_journal(g3, candidate):
    client, journal = g3
    response = client.post(URL, json=body(candidate=candidate), headers=HEADERS)
    assert response.status_code == 422
    assert not journal.exists()


@pytest.mark.parametrize("action_id", ["", "with space", "../bad/path"])
def test_g3_invalid_action_id_no_journal(g3, action_id):
    client, journal = g3
    payload = body()
    payload["action_id"] = action_id
    response = client.post(URL, json=payload, headers=HEADERS)
    assert response.status_code == 422
    assert not journal.exists()


@pytest.mark.parametrize("key,value", [
    ("bus_path", "C:/intruder/journal.jsonl"),
    ("sovereign_ticket_id", "FAKE_SOVEREIGN_TICKET"),
    ("x108_gate", "ALLOW"),
    ("real_action_enabled", True),
])
def test_g3_forbidden_authority_or_path_field_no_journal(g3, key, value):
    client, journal = g3
    payload = body()
    payload[key] = value
    response = client.post(URL, json=payload, headers=HEADERS)
    assert response.status_code == 422
    assert not journal.exists()


def test_g3_rejects_unknown_regime_without_journal(g3):
    client, journal = g3
    payload = body(regime="UNVERIFIED")
    response = client.post(URL, json=payload, headers=HEADERS)
    assert response.status_code == 422
    assert not journal.exists()


def test_g3_rejects_assisted_regime_contradiction(g3):
    client, journal = g3
    response = client.post(URL, json=body(regime="ASSISTED_ON", ratio=0.1), headers=HEADERS)
    assert response.status_code == 422
    assert not journal.exists()


def test_g3_journal_failure_fails_closed(g3, tmp_path, monkeypatch):
    client, _ = g3
    directory = tmp_path / "not_a_file"
    directory.mkdir()
    monkeypatch.setattr(api, "_G3_WORLD_BUS_JOURNAL", directory)
    response = client.post(URL, json=body(), headers=HEADERS)
    assert response.status_code == 503
    assert response.json()["detail"] == "G3_DRYRUN_JOURNAL_UNAVAILABLE"


def test_g3_never_calls_authority_or_world_executor(g3, monkeypatch):
    def forbidden(*args, **kwargs):
        raise AssertionError("G3_FORBIDDEN_REAL_OR_SOVEREIGN_CALL")

    with monkeypatch.context() as patch:
        patch.setattr(api, "issue_sovereign_ticket", forbidden)
        patch.setattr(api, "verify_and_consume_sovereign_ticket", forbidden)
        patch.setattr(api, "run_world_action_stub", forbidden)
        result, _ = _record(g3, body())

    assert result["blocked"] is True
    assert result["real_action_enabled"] is False
