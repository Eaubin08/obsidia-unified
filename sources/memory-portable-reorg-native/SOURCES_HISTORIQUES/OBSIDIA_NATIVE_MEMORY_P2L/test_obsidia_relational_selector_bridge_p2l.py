from copy import deepcopy

import pytest

from obsidia_relational_activation_p2k import propose_relational_memory_activation
from obsidia_relational_selector_bridge_p2l import route_relational_hint_to_cognitive_signals
from test_obsidia_p2j_graph_deep_cognition import _signals, _run, _graph_snapshot


def _build(snapshot, signals):
    proposal = propose_relational_memory_activation(snapshot, requested_domain="memory")
    return route_relational_hint_to_cognitive_signals(
        proposal, balance=signals["balance"], point_cloud=signals["point_cloud"],
        memzum=signals["memzum"],
    )


def test_relation_activates_cognitive_memory_route_without_21d_reweight(tmp_path):
    snapshot, rid = _graph_snapshot(tmp_path)
    original = _signals(False, 0.2)
    original_copy = deepcopy(original)
    routed = _build(snapshot, original)
    assert routed["routed"] is True
    assert routed["evidence_relation_ids"] == [rid]
    assert routed["signals"]["point_cloud"]["vector_21d"] == original["point_cloud"]["vector_21d"]
    assert routed["signals"]["point_cloud"]["memory_packet_required"] is True
    assert routed["signals"]["memzum"]["memory_required"] is True
    assert "memory_selector_layer" in routed["signals"]["point_cloud"]["active_layers"]
    assert original == original_copy
    result = _run(snapshot, routed["signals"])
    assert "obsidia:native_graph:" + rid in result["context_packet_v2"]["source_refs"]
    assert result["deep_cognitive_signal_snapshot"]["point_cloud_21d_snapshot"]["memory_packet_required"] is True
    assert result["decision_authority"] == "KX108_ONLY"
    assert result["memory_write"] is result["emits_act"] is False


def test_missing_relation_does_not_change_cognitive_signals(tmp_path):
    snapshot, _ = _graph_snapshot(tmp_path)
    empty = deepcopy(snapshot)
    empty["relation_evidence"] = []
    empty["source_refs"] = []
    empty["context_items"] = []
    empty["relation_count"] = 0
    original = _signals(False, 0.2)
    routed = _build(empty, original)
    assert routed["routed"] is False
    assert routed["signals"] == original


@pytest.mark.parametrize("forbidden", ["balance", "point_cloud"])
def test_memory_layer_hold_or_forbidden_denied(tmp_path, forbidden):
    snapshot, _ = _graph_snapshot(tmp_path)
    signals = _signals(False, 0.2)
    if forbidden == "balance":
        signals["balance"]["coordinator"]["hold_required"] = True
    else:
        signals["point_cloud"]["forbidden_layers"] = ["memory_selector_layer"]
    with pytest.raises(ValueError, match="P2L_MEMORY_LAYER_HOLD_OR_FORBIDDEN"):
        _build(snapshot, signals)
