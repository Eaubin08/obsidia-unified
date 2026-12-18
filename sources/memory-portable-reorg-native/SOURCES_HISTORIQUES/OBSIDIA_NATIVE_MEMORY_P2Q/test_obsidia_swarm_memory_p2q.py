import pytest

from obsidia_swarm_memory_p2q import SwarmObservation, propose_swarm_memory_signals


RID = "a" * 64


def _event(actor, role, signal, evidence):
    return SwarmObservation(actor, role, RID, evidence, "source:explicit", signal)


def test_distinct_ant_and_bee_signals_remain_separate():
    result = propose_swarm_memory_signals([RID], [
        _event("ant1", "ANT_EXPLORER", "TRAIL_USED", "obs1"),
        _event("ant2", "ANT_EXPLORER", "TRAIL_USED", "obs2"),
        _event("bee1", "BEE_FORAGER", "AREA_INTEREST", "obs3"),
        _event("bee2", "BEE_OBSERVER", "AREA_NOT_CONFIRMED", "obs4"),
    ])
    entry = result["candidates"][0]
    assert entry["ant_distinct_explorers"] == 2
    assert entry["bee_distinct_foragers"] == 1
    assert entry["bee_distinct_observers_not_confirmed"] == 1
    assert entry["candidate_status"] == "OBSERVED_NOT_PROMOTED"
    assert result["consensus_claimed"] is result["learning_claimed"] is False
    assert result["memory_write"] is result["emits_act"] is False
    assert result["decision_authority"] == "KX108_ONLY"


def test_unauthorized_relation_denied():
    with pytest.raises(PermissionError, match="P2Q_RELATION_NOT_AUTHORIZED"):
        propose_swarm_memory_signals([], [_event("ant1", "ANT_EXPLORER", "TRAIL_USED", "obs1")])


def test_replay_denied():
    event = _event("ant1", "ANT_EXPLORER", "TRAIL_USED", "obs1")
    with pytest.raises(ValueError, match="P2Q_REPLAY_DENIED"):
        propose_swarm_memory_signals([RID], [event, event])


def test_role_signal_confusion_denied():
    with pytest.raises(ValueError, match="P2Q_ROLE_SIGNAL_MISMATCH"):
        propose_swarm_memory_signals([RID], [_event("ant1", "ANT_EXPLORER", "AREA_INTEREST", "obs1")])


def test_empty_evidence_stays_empty():
    result = propose_swarm_memory_signals([RID], [])
    assert result["candidates"] == []
