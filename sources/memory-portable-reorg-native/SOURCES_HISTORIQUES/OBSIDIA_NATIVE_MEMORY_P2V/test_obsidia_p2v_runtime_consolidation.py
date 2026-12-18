from copy import deepcopy

import pytest

from apps.obsidia_api.brody_real_cognitive_join import run_real_cognitive_join
from obsidia_consolidation_graph_bridge_p2u import project_authorized_graph_consolidation
from obsidia_memory_consolidation_p2t import MemoryTrace
from test_obsidia_temporal_ars_ard_p2o import _add, _graph


def _snapshot(tmp_path, negative=False):
    graph = _graph(tmp_path)
    rid = _add(graph, "a", "b", "PRECEDES")["relation_id"]
    kind = "NEGATIVE_MEMORY" if negative else "SUPPORT"
    traces = [MemoryTrace("trace-1", rid, "a", "evidence-1", 1, kind, "p2v:local")]
    return project_authorized_graph_consolidation(
        _graph(tmp_path), principal="reader", grants=("a", "b", "c"),
        traces=traces, window_end=100, stale_after=20,
    ), rid


def _join(snapshot):
    return run_real_cognitive_join(
        message="Explorer consolidation et memoire negative",
        language="fr", session_id="p2v-consolidation",
        precomputed_graph_consolidation=snapshot,
    )


def test_consolidation_reaches_real_cognitive_context(tmp_path):
    snapshot, rid = _snapshot(tmp_path)
    result = _join(snapshot)
    packet = result["context_packet_v2"]
    assert ("MEMORY_CONSOLIDATION:" + rid
            + ":DEPRIORITIZE_VIEW_ONLY:SUPPORT=1:NEGATIVE=0:CONTRADICTION=0:RETRACTED=0") in packet["context_items"]
    assert "obsidia:consolidation_observation:" + rid in packet["source_refs"]
    assert result["decision_authority"] == "KX108_ONLY"
    assert result["memory_write"] is result["emits_act"] is False


def test_negative_memory_remains_visible(tmp_path):
    snapshot, rid = _snapshot(tmp_path, negative=True)
    items = _join(snapshot)["context_packet_v2"]["context_items"]
    assert any(x.startswith("MEMORY_CONSOLIDATION:" + rid + ":KEEP_VISIBLE:")
               and "NEGATIVE=1" in x for x in items)


def test_optional_absence_keeps_previous_surface():
    packet = _join(None)["context_packet_v2"]
    assert not any(x.startswith("obsidia:consolidation_observation:")
                   for x in packet["source_refs"])


@pytest.mark.parametrize("field,value,error", [
    ("decision_authority", "CONSOLIDATION_ONLY", "P2V_AUTHORITY_CONTRACT_INVALID"),
    ("history_deleted", True, "P2V_AUTHORITY_CONTRACT_INVALID"),
    ("source_refs", [], "P2V_SOURCE_REFS_INVALID"),
])
def test_forged_snapshot_denied(tmp_path, field, value, error):
    snapshot, _ = _snapshot(tmp_path)
    tampered = deepcopy(snapshot)
    tampered[field] = value
    with pytest.raises(ValueError, match=error):
        _join(tampered)


def test_negative_memory_cannot_be_hidden_by_forged_forgetting(tmp_path):
    snapshot, _ = _snapshot(tmp_path, negative=True)
    tampered = deepcopy(snapshot)
    tampered["consolidation_snapshot"]["candidates"][0]["forgetting_proposal"] = "DEPRIORITIZE_VIEW_ONLY"
    with pytest.raises(ValueError, match="P2V_NEGATIVE_MEMORY_SUPPRESSION_DENIED"):
        _join(tampered)


def test_21d_snapshot_independent_of_consolidation(tmp_path):
    snapshot, _ = _snapshot(tmp_path)
    assert (_join(snapshot)["deep_cognitive_signal_snapshot"]
            == _join(None)["deep_cognitive_signal_snapshot"])
