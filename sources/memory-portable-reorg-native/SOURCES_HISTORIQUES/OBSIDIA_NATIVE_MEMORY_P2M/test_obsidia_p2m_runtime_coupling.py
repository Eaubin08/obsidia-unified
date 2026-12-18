"""Checks P2-M actual runtime automatic routing when deep signals are provided."""
from copy import deepcopy

from test_obsidia_p2j_graph_deep_cognition import _graph_snapshot, _signals, _run


def test_graph_automatically_routes_memory_layer_in_real_join(tmp_path):
    graph, rid = _graph_snapshot(tmp_path)
    original = _signals(False, 0.2)
    saved = deepcopy(original)
    with_graph = _run(graph, original)
    no_graph = _run(None, original)
    on = with_graph["deep_cognitive_signal_snapshot"]
    off = no_graph["deep_cognitive_signal_snapshot"]
    assert off["point_cloud_21d_snapshot"]["memory_packet_required"] is False
    assert on["point_cloud_21d_snapshot"]["memory_packet_required"] is True
    assert on["memzum_activation_snapshot"]["memory_required"] is True
    assert "obsidia:native_graph:" + rid in with_graph["context_packet_v2"]["source_refs"]
    assert original == saved
    assert with_graph["memory_write"] is with_graph["emits_act"] is False
    assert with_graph["decision_authority"] == "KX108_ONLY"
