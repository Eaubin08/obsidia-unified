"""P2-I: persisted graph evidence reaches real cognitive ContextPacketV2."""
from __future__ import annotations

from copy import deepcopy
from pathlib import Path

import pytest

from obsidia_native_relation_graph_p2a import (
    NativeRelationGraphP2A, RelationGrant, SemanticContext,
)
from obsidia_native_graph_context_p2g import project_authorized_graph_context
from apps.obsidia_api.brody_real_cognitive_join import run_real_cognitive_join


class AuthorizedMemorySurface:
    """Deterministic authorization surface; P2-E already tests real native store."""

    def __init__(self, root: Path):
        self.workspace = root
        self.database = root / "memory.sqlite"
        self.records = {
            "fr": {"native_id": "fr", "content_hash": "source-fr-digest"},
            "hanzi": {"native_id": "hanzi", "content_hash": "target-hanzi-digest"},
        }

    def _local(self, path):
        result = (self.workspace / path).resolve()
        if not result.is_relative_to(self.workspace.resolve()):
            raise PermissionError("PATH_OUTSIDE_WORKSPACE")
        return result

    def _records(self, grants, principal):
        if principal != "operator":
            raise PermissionError("SOURCE_PERMISSION_REQUIRED")
        return [self.records[x] for x in grants]


def _create_persisted_graph(root: Path):
    store = AuthorizedMemorySurface(root)
    graph = NativeRelationGraphP2A(store, "relation_graph.sqlite")
    saved = graph.add_relation(
        source_id="fr", target_id="hanzi", relation_type="TRANSLATES_TO",
        principal="operator", grants=("fr", "hanzi"),
        authority=RelationGrant("operator", "P2-I explicit observation grant", True),
        evidence_source_id="fr",
        semantic_context=SemanticContext(
            source_representation="memoire_fractale:fr",
            target_representation="memoire_fractale:hanzi",
            source_language="fr", target_language="hanzi", domain="memory",
            method="P2D_CANON_ALIAS_CANDIDATE",
            provenance="REVERSE_OS_INTERLANGUAGE_CANON_V1:local_source",
        ),
    )
    assert saved["persisted"] is True
    return store, saved["relation_id"]


def _join(snapshot=None):
    return run_real_cognitive_join(
        message="Analyser la memoire fractale",
        language="fr", session_id="p2i-persisted-graph",
        precomputed_native_graph_context=snapshot,
    )


def test_real_cognitive_join_consumes_reopened_persisted_relation(tmp_path):
    store, rid = _create_persisted_graph(tmp_path)
    reopened = NativeRelationGraphP2A(store, "relation_graph.sqlite")
    snapshot = project_authorized_graph_context(
        reopened, principal="operator", grants=("fr", "hanzi")
    )
    assert snapshot["relation_count"] == 1
    assert snapshot["relation_evidence"][0]["fidelity_status"] == "UNVERIFIED"
    result = _join(snapshot)
    packet = result["context_packet_v2"]
    assert "obsidia:native_graph:" + rid in packet["source_refs"]
    assert "NATIVE_GRAPH_RELATION:TRANSLATES_TO:" + rid in packet["context_items"]
    assert result["decision_authority"] == "KX108_ONLY"
    assert result["memory_write"] is False
    assert result["emits_act"] is False


def test_partial_permission_does_not_leak_relation(tmp_path):
    store, rid = _create_persisted_graph(tmp_path)
    graph = NativeRelationGraphP2A(store, "relation_graph.sqlite")
    partial = project_authorized_graph_context(graph, principal="operator", grants=("fr",))
    assert partial["relation_count"] == 0
    packet = _join(partial)["context_packet_v2"]
    assert "obsidia:native_graph:" + rid not in packet["source_refs"]


def test_forged_authority_rejected_before_context(tmp_path):
    store, _ = _create_persisted_graph(tmp_path)
    snapshot = project_authorized_graph_context(
        NativeRelationGraphP2A(store, "relation_graph.sqlite"),
        principal="operator", grants=("fr", "hanzi"),
    )
    forged = deepcopy(snapshot)
    forged["decision_authority"] = "BRODY"
    with pytest.raises(ValueError, match="P2H_GRAPH_AUTHORITY_CONTRACT_INVALID"):
        _join(forged)


def test_forged_reference_rejected_before_context(tmp_path):
    store, _ = _create_persisted_graph(tmp_path)
    snapshot = project_authorized_graph_context(
        NativeRelationGraphP2A(store, "relation_graph.sqlite"),
        principal="operator", grants=("fr", "hanzi"),
    )
    forged = deepcopy(snapshot)
    forged["source_refs"][0] = "obsidia:native_graph:forged"
    with pytest.raises(ValueError, match="P2H_GRAPH_REFERENCE_MISMATCH"):
        _join(forged)
