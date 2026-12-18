from copy import deepcopy

import pytest

from apps.obsidia_api.brody_real_cognitive_join import run_real_cognitive_join
from obsidia_swarm_graph_bridge_p2r import project_authorized_swarm_graph
from obsidia_swarm_memory_p2q import SwarmObservation
from test_obsidia_temporal_ars_ard_p2o import _add, _graph


def _snapshot(tmp_path):
    graph = _graph(tmp_path)
    rid = _add(graph, "a", "b", "PRECEDES")["relation_id"]
    events = [
        SwarmObservation("ant-1", "ANT_EXPLORER", rid, "e1", "local:p2s", "TRAIL_USED"),
        SwarmObservation("bee-1", "BEE_FORAGER", rid, "e2", "local:p2s", "AREA_INTEREST"),
    ]
    return project_authorized_swarm_graph(
        _graph(tmp_path), principal="reader", grants=("a", "b", "c"),
        observations=events,
    ), rid


def _join(snapshot):
    return run_real_cognitive_join(
        message="Explorer les signaux locaux fourmis abeilles",
        language="fr", session_id="p2s-swarm",
        precomputed_swarm_graph=snapshot,
    )


def test_verified_swarm_signals_reach_real_cognitive_context(tmp_path):
    snapshot, rid = _snapshot(tmp_path)
    result = _join(snapshot)
    packet = result["context_packet_v2"]
    assert "SWARM_LOCAL_OBSERVATION:" + rid + ":1:1:0" in packet["context_items"]
    assert "obsidia:swarm_observation:" + rid in packet["source_refs"]
    assert result["memory_write"] is result["emits_act"] is False
    assert result["decision_authority"] == "KX108_ONLY"


def test_optional_absent_preserves_old_cognitive_surface():
    refs = _join(None)["context_packet_v2"]["source_refs"]
    assert not any(ref.startswith("obsidia:swarm_observation:") for ref in refs)


@pytest.mark.parametrize("change,expected", [
    ({"decision_authority": "SWARM_SOVEREIGN"}, "P2S_AUTHORITY_CONTRACT_INVALID"),
    ({"consensus_claimed": True}, "P2S_AUTHORITY_CONTRACT_INVALID"),
    ({"memory_write": True}, "P2S_AUTHORITY_CONTRACT_INVALID"),
    ({"source_refs": []}, "P2S_PROVENANCE_CONTRACT_INVALID"),
])
def test_forged_swarm_snapshot_fails_closed(tmp_path, change, expected):
    snapshot, _ = _snapshot(tmp_path)
    snapshot = deepcopy(snapshot)
    snapshot.update(change)
    with pytest.raises(ValueError, match=expected):
        _join(snapshot)


def test_numeric_21d_not_reweighted_by_swarm(tmp_path):
    snapshot, _ = _snapshot(tmp_path)
    with_swarm = _join(snapshot)
    without_swarm = _join(None)
    assert (with_swarm["deep_cognitive_signal_snapshot"]
            == without_swarm["deep_cognitive_signal_snapshot"])
