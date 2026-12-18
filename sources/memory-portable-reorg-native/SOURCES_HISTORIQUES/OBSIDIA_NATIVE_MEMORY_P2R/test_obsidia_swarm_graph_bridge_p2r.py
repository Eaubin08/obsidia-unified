import pytest

from obsidia_native_relation_graph_p2a import NativeRelationGraphP2A
from obsidia_swarm_graph_bridge_p2r import project_authorized_swarm_graph
from obsidia_swarm_memory_p2q import SwarmObservation
from test_obsidia_temporal_ars_ard_p2o import _add, _graph


def _event(relation_id, role="ANT_EXPLORER", signal="TRAIL_USED", actor="ant-1", evidence="ev-1"):
    return SwarmObservation(actor, role, relation_id, evidence, "P2R:local-observation", signal)


def _run(graph, events, grants=("a", "b", "c"), principal="reader"):
    return project_authorized_swarm_graph(
        graph, principal=principal, grants=grants, observations=events,
    )


def test_real_persisted_relation_ant_and_bee_observations(tmp_path):
    graph = _graph(tmp_path)
    rid = _add(graph, "a", "b", "PRECEDES")["relation_id"]
    reopened = _graph(tmp_path)
    result = _run(reopened, [
        _event(rid),
        _event(rid, "BEE_FORAGER", "AREA_INTEREST", "bee-1", "ev-2"),
        _event(rid, "BEE_OBSERVER", "AREA_NOT_CONFIRMED", "bee-2", "ev-3"),
    ])
    candidate = result["swarm_signal_snapshot"]["candidates"][0]
    assert result["authorized_relation_count"] == 1
    assert result["source_refs"] == ["obsidia:native_graph:" + rid]
    assert candidate["ant_distinct_explorers"] == 1
    assert candidate["bee_distinct_foragers"] == 1
    assert candidate["bee_distinct_observers_not_confirmed"] == 1
    assert result["consensus_claimed"] is result["memory_write"] is result["emits_act"] is False
    assert result["decision_authority"] == "KX108_ONLY"


def test_partial_permission_denies_observation_of_hidden_relation(tmp_path):
    graph = _graph(tmp_path)
    rid = _add(graph, "a", "b", "PRECEDES")["relation_id"]
    assert _run(graph, [], grants=("a",))["authorized_relation_count"] == 0
    with pytest.raises(PermissionError, match="P2Q_RELATION_NOT_AUTHORIZED"):
        _run(graph, [_event(rid)], grants=("a",))


def test_unknown_reader_denied_before_swarm_projection(tmp_path):
    graph = _graph(tmp_path)
    _add(graph, "a", "b", "PRECEDES")
    with pytest.raises(PermissionError, match="READER_DENIED"):
        _run(graph, [], principal="unknown")


def test_forged_relation_and_replayed_evidence_rejected(tmp_path):
    graph = _graph(tmp_path)
    rid = _add(graph, "a", "b", "PRECEDES")["relation_id"]
    with pytest.raises(PermissionError, match="P2Q_RELATION_NOT_AUTHORIZED"):
        _run(graph, [_event("f" * 64)])
    with pytest.raises(ValueError, match="P2Q_REPLAY_DENIED"):
        _run(graph, [_event(rid), _event(rid)])


def test_source_mutation_blocks_swarm_reuse(tmp_path):
    graph = _graph(tmp_path)
    rid = _add(graph, "a", "b", "PRECEDES")["relation_id"]
    graph.memory_store.data["a"]["content_hash"] = "mutated"
    with pytest.raises(ValueError, match="RELATION_SOURCE_VERSION_MISMATCH"):
        _run(graph, [_event(rid)])


def test_empty_graph_does_not_create_relations(tmp_path):
    graph = _graph(tmp_path)
    result = _run(graph, [])
    assert result["authorized_relation_count"] == 0
    assert result["swarm_signal_snapshot"]["candidates"] == []
    assert not graph.graph_database.exists()
