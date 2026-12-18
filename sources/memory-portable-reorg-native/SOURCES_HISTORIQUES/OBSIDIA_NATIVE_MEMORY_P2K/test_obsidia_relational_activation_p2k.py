from copy import deepcopy

import pytest

from obsidia_relational_activation_p2k import propose_relational_memory_activation
from obsidia_native_graph_context_p2g import project_authorized_graph_context
from obsidia_native_relation_graph_p2a import NativeRelationGraphP2A
from test_obsidia_p2i_graph_to_cognitive_join import _create_persisted_graph


def _snapshot(tmp_path, grants=("fr", "hanzi")):
    store, rid = _create_persisted_graph(tmp_path)
    graph = NativeRelationGraphP2A(store, "relation_graph.sqlite")
    return project_authorized_graph_context(graph, principal="operator", grants=grants), rid


def test_persisted_semantic_graph_proposes_memory_layer(tmp_path):
    snapshot, rid = _snapshot(tmp_path)
    result = propose_relational_memory_activation(snapshot, requested_domain="memory")
    assert result["activation_status"] == "PROPOSE_MEMORY_RELATIONAL_LAYER"
    assert result["memory_packet_required_hint"] is True
    assert result["suggested_layers"] == ["memory_selector_layer"]
    assert result["evidence_relation_ids"] == [rid]
    assert result["relation_type_counts"] == {"TRANSLATES_TO": 1}
    assert result["numeric_21d_reweighting"] is False
    assert result["translation_certified"] is False
    assert result["memory_write"] is result["emits_act"] is False
    assert result["decision_authority"] == "KX108_ONLY"


def test_partial_permission_does_not_activate(tmp_path):
    snapshot, _ = _snapshot(tmp_path, grants=("fr",))
    result = propose_relational_memory_activation(snapshot)
    assert result["activation_status"] == "NO_RELATIONAL_ACTIVATION"
    assert result["memory_packet_required_hint"] is False


def test_unrelated_domain_does_not_activate(tmp_path):
    snapshot, _ = _snapshot(tmp_path)
    result = propose_relational_memory_activation(snapshot, requested_domain="finance")
    assert result["memory_packet_required_hint"] is False


def test_promotion_attempt_denied(tmp_path):
    snapshot, _ = _snapshot(tmp_path)
    forged = deepcopy(snapshot)
    forged["relation_evidence"][0]["fidelity_status"] = "VERIFIED"
    with pytest.raises(ValueError, match="P2K_RELATION_PROMOTION_DENIED"):
        propose_relational_memory_activation(forged)
