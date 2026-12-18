"""P2-N regression: graph-driven memory hints do not capture 34D/KX108 authority."""
from __future__ import annotations

from copy import deepcopy

import pytest

from test_obsidia_p2j_graph_deep_cognition import _graph_snapshot, _signals, _run


def test_graph_memory_hint_preserves_tree_34d_projection(tmp_path):
    graph, rid = _graph_snapshot(tmp_path)
    base = _signals(False, 0.2)
    with_graph = _run(graph, base)
    no_graph = _run(None, base)
    assert with_graph["tree_34d_signal_snapshot"] == no_graph["tree_34d_signal_snapshot"]
    assert with_graph["deep_cognitive_signal_snapshot"]["point_cloud_21d_snapshot"]["memory_packet_required"] is True
    assert no_graph["deep_cognitive_signal_snapshot"]["point_cloud_21d_snapshot"]["memory_packet_required"] is False
    assert "obsidia:native_graph:" + rid in with_graph["context_packet_v2"]["source_refs"]
    assert with_graph["decision_authority"] == no_graph["decision_authority"] == "KX108_ONLY"
    assert with_graph["emits_act"] is no_graph["emits_act"] is False
    assert with_graph["memory_write"] is no_graph["memory_write"] is False


@pytest.mark.parametrize("guard", ["coordinator_hold", "coordinator_avoid", "point_cloud_forbidden"])
def test_existing_hold_and_forbidden_layers_override_relational_activation(tmp_path, guard):
    graph, _ = _graph_snapshot(tmp_path)
    signals = _signals(False, 0.2)
    if guard == "coordinator_hold":
        signals["balance"]["coordinator"]["hold_required"] = True
    elif guard == "coordinator_avoid":
        signals["balance"]["coordinator"]["layers_to_avoid"] = ["memory_selector_layer"]
    else:
        signals["point_cloud"]["forbidden_layers"] = ["memory_selector_layer"]
    with pytest.raises(ValueError, match="P2L_MEMORY_LAYER_HOLD_OR_FORBIDDEN"):
        _run(graph, signals)


def test_no_graph_does_not_rewrite_34d_or_deep_signals(tmp_path):
    base = _signals(False, 0.2)
    copy = deepcopy(base)
    result = _run(None, base)
    assert base == copy
    assert result["deep_cognitive_signal_snapshot"]["point_cloud_21d_snapshot"]["memory_packet_required"] is False
    assert result["decision_authority"] == "KX108_ONLY"
    assert result["memory_write"] is result["emits_act"] is False
