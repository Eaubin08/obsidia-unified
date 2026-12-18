import pytest

from obsidia_consolidation_graph_bridge_p2u import project_authorized_graph_consolidation
from obsidia_memory_consolidation_p2t import MemoryTrace
from test_obsidia_temporal_ars_ard_p2o import _add, _graph


def _trace(rid, name, kind="SUPPORT", source="a", at=1):
    return MemoryTrace(name, rid, source, "evidence:" + name,
                       at, kind, "local:p2u")


def _run(graph, traces, *, grants=("a", "b", "c"), principal="reader"):
    return project_authorized_graph_consolidation(
        graph, principal=principal, grants=grants,
        traces=traces, window_end=100, stale_after=20,
    )


def test_real_persisted_graph_consolidation_after_reopen(tmp_path):
    graph = _graph(tmp_path)
    rid = _add(graph, "a", "b", "PRECEDES")["relation_id"]
    result = _run(_graph(tmp_path), [_trace(rid, "support")])
    assert result["authorized_relation_count"] == 1
    assert result["source_refs"] == ["obsidia:native_graph:" + rid]
    assert result["consolidation_snapshot"]["candidates"][0]["forgetting_proposal"] == "DEPRIORITIZE_VIEW_ONLY"
    assert result["history_deleted"] is result["canonical_memory_write"] is False
    assert result["decision_authority"] == "KX108_ONLY"


def test_negative_memory_never_hidden_by_staleness(tmp_path):
    graph = _graph(tmp_path)
    rid = _add(graph, "a", "b", "PRECEDES")["relation_id"]
    result = _run(graph, [_trace(rid, "neg", "NEGATIVE_MEMORY")])
    candidate = result["consolidation_snapshot"]["candidates"][0]
    assert candidate["forgetting_proposal"] == "KEEP_VISIBLE"
    assert candidate["active_negative_memory_trace_ids"] == ["neg"]


def test_partial_permission_blocks_relation_and_traces(tmp_path):
    graph = _graph(tmp_path)
    rid = _add(graph, "a", "b", "PRECEDES")["relation_id"]
    assert _run(graph, [], grants=("a",))["authorized_relation_count"] == 0
    with pytest.raises(PermissionError, match="P2U_RELATION_NOT_AUTHORIZED"):
        _run(graph, [_trace(rid, "hidden")], grants=("a",))


def test_unauthorized_reader_denied(tmp_path):
    graph = _graph(tmp_path)
    _add(graph, "a", "b", "PRECEDES")
    with pytest.raises(PermissionError, match="READER_DENIED"):
        _run(graph, [], principal="other")


def test_trace_must_be_bound_to_actual_edge_sources(tmp_path):
    graph = _graph(tmp_path)
    rid = _add(graph, "a", "b", "PRECEDES")["relation_id"]
    with pytest.raises(PermissionError, match="P2U_TRACE_SOURCE_NOT_BOUND_TO_RELATION"):
        _run(graph, [_trace(rid, "unrelated", source="c")])


def test_source_version_mutation_denied_before_projection(tmp_path):
    graph = _graph(tmp_path)
    rid = _add(graph, "a", "b", "PRECEDES")["relation_id"]
    graph.memory_store.data["a"]["content_hash"] = "tampered"
    with pytest.raises(ValueError, match="RELATION_SOURCE_VERSION_MISMATCH"):
        _run(graph, [_trace(rid, "support")])


def test_empty_graph_is_read_only(tmp_path):
    graph = _graph(tmp_path)
    result = _run(graph, [])
    assert result["consolidation_snapshot"]["candidates"] == []
    assert not graph.graph_database.exists()
