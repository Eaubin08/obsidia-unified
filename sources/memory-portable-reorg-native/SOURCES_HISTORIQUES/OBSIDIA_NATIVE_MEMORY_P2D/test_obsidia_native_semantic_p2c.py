from pathlib import Path
import pytest

from obsidia_native_relation_graph_p2a import (
    NativeRelationGraphP2A, RelationGrant, SemanticContext,
)


class Store:
    def __init__(self, workspace):
        self.workspace = workspace
        self.database = workspace / "native.sqlite"

    def _local(self, name):
        path = (self.workspace / name).resolve()
        if not path.is_relative_to(self.workspace):
            raise PermissionError("PATH_OUTSIDE_WORKSPACE")
        return path

    def _records(self, grants, principal):
        if principal != "tester":
            raise PermissionError("UNAUTHORIZED")
        return [{"native_id": key, "content_hash": "hash_" + key} for key in grants]


def _relation(graph, kind, context=None):
    return graph.add_relation(
        source_id="eau", target_id="water", relation_type=kind,
        principal="tester", grants=("eau", "water"),
        evidence_source_id="eau",
        authority=RelationGrant("tester", "explicit test", True),
        semantic_context=context,
    )


def _context(**changes):
    base = dict(
        source_representation="eau", target_representation="water",
        source_language="fr", target_language="en", domain="language",
        method="canonical_alias_candidate", provenance="canon:v1:concept:water",
        fidelity_status="UNVERIFIED", information_loss="",
    )
    base.update(changes)
    return SemanticContext(**base)


def test_p2c_requires_semantic_evidence_before_persistence(tmp_path):
    graph = NativeRelationGraphP2A(Store(tmp_path), "graph.sqlite")
    with pytest.raises(ValueError, match="SEMANTIC_CONTEXT_REQUIRED"):
        _relation(graph, "TRANSLATES_TO")
    assert not graph.graph_database.exists()


def test_p2c_preserves_distinct_relation_types_and_provenance(tmp_path):
    graph = NativeRelationGraphP2A(Store(tmp_path), "graph.sqlite")
    for kind in ("TRANSLATES_TO", "EQUIVALENT_TO", "SYMBOLIZES", "ANALOGOUS_TO"):
        assert _relation(graph, kind, _context())["persisted"] is True
    rows = graph.relations(principal="tester", grants=("eau", "water"))
    assert {r["relation_type"] for r in rows} == {
        "TRANSLATES_TO", "EQUIVALENT_TO", "SYMBOLIZES", "ANALOGOUS_TO",
    }
    assert all(r["semantic_context"]["fidelity_status"] == "UNVERIFIED" for r in rows)
    assert all(r["semantic_context"]["semantic_authority"] == "NONE_CANDIDATE_ONLY" for r in rows)


def test_p2c_denies_unproven_verified_status_and_lossy_equivalence(tmp_path):
    graph = NativeRelationGraphP2A(Store(tmp_path), "graph.sqlite")
    with pytest.raises(ValueError, match="SEMANTIC_FIDELITY_UNPROVEN"):
        _relation(graph, "TRANSLATES_TO", _context(fidelity_status="VERIFIED"))
    with pytest.raises(ValueError, match="LOSSY_EQUIVALENCE_DENIED"):
        _relation(graph, "EQUIVALENT_TO", _context(
            fidelity_status="LOSS_RECORDED", information_loss="missing nuance"))
    with pytest.raises(ValueError, match="SEMANTIC_LOSS_DESCRIPTION_REQUIRED"):
        _relation(graph, "TRANSLATES_TO", _context(fidelity_status="LOSS_RECORDED"))


def test_p2c_records_translation_loss_explicitly(tmp_path):
    graph = NativeRelationGraphP2A(Store(tmp_path), "graph.sqlite")
    _relation(graph, "TRANSLATES_TO", _context(
        fidelity_status="LOSS_RECORDED", information_loss="one idiomatic nuance"))
    row = graph.relations(principal="tester", grants=("eau", "water"))[0]
    assert row["semantic_context"]["information_loss"] == "one idiomatic nuance"
