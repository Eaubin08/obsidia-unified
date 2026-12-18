from pathlib import Path

import pytest

from obsidia_native_relation_graph_p2a import (
    NativeRelationGraphP2A, RelationGrant, SemanticContext,
)
from obsidia_temporal_ars_ard_p2o import project_temporal_ars_ard


class MemoryPermissions:
    def __init__(self, path: Path):
        self.path = path
        self.database = path / "memory.sqlite"
        self.data = {k: {"native_id": k, "content_hash": "hash-" + k}
                     for k in ("a", "b", "c")}

    def _local(self, path):
        result = (self.path / path).resolve()
        if not result.is_relative_to(self.path.resolve()):
            raise PermissionError("OUTSIDE_WORKSPACE")
        return result

    def _records(self, grants, principal):
        if principal != "reader":
            raise PermissionError("READER_DENIED")
        return [self.data[k] for k in grants]


def _graph(tmp_path):
    return NativeRelationGraphP2A(MemoryPermissions(tmp_path), "graph.sqlite")


def _add(graph, source, target, kind, semantic=None):
    return graph.add_relation(
        source_id=source, target_id=target, relation_type=kind,
        principal="reader", grants=("a", "b", "c"),
        authority=RelationGrant("reader", "P2O explicit grant", True),
        evidence_source_id=source, semantic_context=semantic,
    )


def test_transitive_temporal_order_is_deterministic(tmp_path):
    graph = _graph(tmp_path)
    _add(graph, "a", "b", "PRECEDES")
    _add(graph, "b", "c", "PRECEDES")
    reopened = _graph(tmp_path)
    result = project_temporal_ars_ard(reopened, principal="reader", grants=("a", "b", "c"))
    assert result["temporal_order"] == ["a", "b", "c"]
    assert len(result["ard_dynamic_path_candidates"]) == 2
    assert result["ars_symbolic_candidates"] == []
    assert result["numeric_scoring"] is False
    assert result["memory_write"] is result["emits_act"] is False
    assert result["decision_authority"] == "KX108_ONLY"


def test_ars_symbolism_distinct_from_ard_temporal_route(tmp_path):
    graph = _graph(tmp_path)
    _add(graph, "a", "b", "PRECEDES")
    _add(graph, "a", "c", "SYMBOLIZES", SemanticContext(
        "glyph-a", "glyph-c", "symbol", "hanzi", "symbolism",
        "canonical_alignment_candidate", "source:canonical", "UNVERIFIED",
    ))
    result = project_temporal_ars_ard(graph, principal="reader", grants=("a", "b", "c"))
    assert len(result["ars_symbolic_candidates"]) == 1
    assert result["ars_symbolic_candidates"][0]["fidelity_status"] == "UNVERIFIED"
    assert len(result["ard_dynamic_path_candidates"]) == 1
    assert result["temporal_order"] == ["a", "b"]
    assert result["ars_status"] == result["ard_status"] == "CANDIDATE_NOT_ACTIVATED"


def test_partial_permission_hides_relations(tmp_path):
    graph = _graph(tmp_path)
    _add(graph, "a", "b", "PRECEDES")
    result = project_temporal_ars_ard(graph, principal="reader", grants=("a",))
    assert result["temporal_order"] == []
    assert result["ard_dynamic_path_candidates"] == []
    with pytest.raises(PermissionError):
        project_temporal_ars_ard(graph, principal="unknown", grants=("a", "b"))


def test_temporal_cycle_denied_at_write_boundary(tmp_path):
    graph = _graph(tmp_path)
    _add(graph, "a", "b", "PRECEDES")
    _add(graph, "b", "c", "PRECEDES")
    with pytest.raises(ValueError, match="TEMPORAL_CYCLE_DENIED"):
        _add(graph, "c", "a", "PRECEDES")
