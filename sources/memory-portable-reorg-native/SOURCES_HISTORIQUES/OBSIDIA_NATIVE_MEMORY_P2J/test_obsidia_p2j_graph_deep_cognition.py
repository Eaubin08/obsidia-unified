"""P2-J: material observation of graph evidence + deep cognitive signals.

Does not claim the graph selects 21D axes: that is a separate future feature.
"""
from __future__ import annotations

from copy import deepcopy
import importlib.util
from pathlib import Path

from apps.obsidia_api.brody_real_cognitive_join import run_real_cognitive_join
from obsidia_native_graph_context_p2g import project_authorized_graph_context
from obsidia_native_relation_graph_p2a import NativeRelationGraphP2A


def _p2i_helper():
    path = Path(__file__).with_name("test_obsidia_p2i_graph_to_cognitive_join.py")
    spec = importlib.util.spec_from_file_location("obsidia_p2i_helpers", path)
    assert spec is not None and spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def _signals(memory: bool, axis: float) -> dict:
    return {
        "balance": {
            "balance_engine_version": "V3_BLOCK_1", "balances_count": 11,
            "balances": {"balance_memoire": {"balance": "balance_memoire", "tension": 0.71}},
            "coordinator": {"dominant_balance": "balance_memoire" if memory else "balance_coherence",
                            "top3_balances": ["balance_memoire" if memory else "balance_coherence"],
                            "layers_to_activate": ["memory_selector_layer"] if memory else ["symbolic_layer"],
                            "layers_to_avoid": [], "balance_risk_level": 0.2, "hold_required": False},
            "advisory_only": True, "decision_authority": "KX108_ONLY",
        },
        "point_cloud": {
            "selector_version": "V3_BLOCK_1", "dimensions": 21,
            "vector_21d": {13: axis, 21: 0.4}, "dominant_axes": [13],
            "active_layers": ["memory_selector_layer"] if memory else ["symbolic_layer"],
            "forbidden_layers": [], "memory_packet_required": memory,
            "domain_packet_required": False,
            "advisory_only": True, "decision_authority": "KX108_ONLY",
        },
        "memzum": {
            "module": "MEMZUM", "version": "C2B_M2A_V0",
            "status": "MEMZUM_ACTIVATION_PASS", "memory_required": memory,
            "reason": "MEMORY_REQUIRED_COGNITIVE_SIGNAL" if memory else "MEMORY_NOT_REQUIRED",
            "activation_basis": {
                "memory_packet_required": memory, "axis_13_memory": axis,
                "memory_relevance_signal": 0.8 if memory else 0.2,
                "balance_memoire_tension": 0.71, "domain_detected": None,
                "intent_type": "information_request", "is_adversarial": False,
            },
            "advisory_only": True, "memory_write": False,
            "decision_authority": "KX108_ONLY",
        },
    }


def _run(graph_snapshot: dict | None, signals: dict) -> dict:
    return run_real_cognitive_join(
        message="Comparer la memoire fractale structurelle",
        language="fr", session_id="p2j-cognition",
        precomputed_native_graph_context=graph_snapshot,
        precomputed_balance_signal=signals["balance"],
        precomputed_point_cloud_21d=signals["point_cloud"],
        precomputed_memzum_activation=signals["memzum"],
    )


def _graph_snapshot(tmp_path):
    helper = _p2i_helper()
    store, rid = helper._create_persisted_graph(tmp_path)
    graph = NativeRelationGraphP2A(store, "relation_graph.sqlite")
    return project_authorized_graph_context(
        graph, principal="operator", grants=("fr", "hanzi")
    ), rid


def test_graph_and_deep_signals_coexist_in_real_context(tmp_path):
    graph, rid = _graph_snapshot(tmp_path)
    result = _run(graph, _signals(True, 0.82))
    packet = result["context_packet_v2"]
    assert "obsidia:native_graph:" + rid in packet["source_refs"]
    assert "NATIVE_GRAPH_RELATION:TRANSLATES_TO:" + rid in packet["context_items"]
    assert "brody:balance_engine" in packet["source_refs"]
    assert "brody:point_cloud_21d" in packet["source_refs"]
    assert "brody:memzum_activation" in packet["source_refs"]
    assert result["deep_cognitive_signal_snapshot"]["available"] == {
        "balance": True, "point_cloud_21d": True, "memzum": True,
    }
    assert result["decision_authority"] == "KX108_ONLY"
    assert result["memory_write"] is False
    assert result["emits_act"] is False


def test_graph_changes_context_without_forging_21d_activation(tmp_path):
    graph, rid = _graph_snapshot(tmp_path)
    signals = _signals(True, 0.82)
    with_graph = _run(graph, signals)
    without_graph = _run(None, signals)
    assert "obsidia:native_graph:" + rid in with_graph["context_packet_v2"]["source_refs"]
    assert "obsidia:native_graph:" + rid not in without_graph["context_packet_v2"]["source_refs"]
    assert (with_graph["deep_cognitive_signal_snapshot"]
            == without_graph["deep_cognitive_signal_snapshot"])


def test_21d_and_memzum_variation_changes_context_with_same_graph(tmp_path):
    graph, rid = _graph_snapshot(tmp_path)
    memory_on = _run(graph, _signals(True, 0.82))
    memory_off = _run(graph, _signals(False, 0.2))
    assert memory_on["deep_cognitive_signal_snapshot"] != memory_off["deep_cognitive_signal_snapshot"]
    assert memory_on["context_packet_v2"]["context_items"] != memory_off["context_packet_v2"]["context_items"]
    for result in (memory_on, memory_off):
        assert "obsidia:native_graph:" + rid in result["context_packet_v2"]["source_refs"]
        assert result["memory_write"] is False
        assert result["emits_act"] is False
        assert result["decision_authority"] == "KX108_ONLY"
