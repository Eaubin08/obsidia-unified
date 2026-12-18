"""P2-G: bounded read-only projection of authorized native graph evidence.

This is a candidate context adapter, not a KX108 decision or a runtime hook.
Only relations returned by NativeRelationGraphP2A.relations are accepted through
the graph instance. No raw free-text memory content is transferred.
"""
from __future__ import annotations

from typing import Any


def project_authorized_graph_context(
    graph: Any, *, principal: str, grants: tuple, limit: int = 32
) -> dict:
    if not isinstance(limit, int) or isinstance(limit, bool) or not 1 <= limit <= 128:
        raise ValueError("GRAPH_CONTEXT_LIMIT_INVALID")
    relations = graph.relations(principal=principal, grants=grants)
    if not isinstance(relations, list):
        raise ValueError("GRAPH_RELATION_SURFACE_INVALID")
    entries = []
    for relation in sorted(relations, key=lambda r: r["relation_id"])[:limit]:
        if (relation.get("decision_authority") != "KX108_ONLY"
                or relation.get("advisory_only") is not True
                or relation.get("validation_status") != "NOT_VALIDATED"
                or relation.get("epistemic_status") != "OBSERVATION"):
            raise ValueError("GRAPH_RELATION_AUTHORITY_CONTRACT_INVALID")
        semantic = relation.get("semantic_context")
        if semantic is not None and (
            not isinstance(semantic, dict)
            or semantic.get("semantic_authority") != "NONE_CANDIDATE_ONLY"
            or semantic.get("fidelity_status") not in {"UNVERIFIED", "LOSS_RECORDED"}
        ):
            raise ValueError("GRAPH_SEMANTIC_FIDELITY_INVALID")
        entries.append({
            "relation_id": relation["relation_id"],
            "relation_type": relation["relation_type"],
            "source_id": relation["source_id"],
            "target_id": relation["target_id"],
            "evidence_source_id": relation["evidence_source_id"],
            "source_digest": relation["source_digest"],
            "target_digest": relation["target_digest"],
            "evidence_digest": relation["evidence_digest"],
            "semantic_domain": semantic.get("domain") if semantic else None,
            "semantic_provenance": semantic.get("provenance") if semantic else None,
            "fidelity_status": semantic.get("fidelity_status") if semantic else None,
            "decision_authority": "KX108_ONLY",
            "advisory_only": True,
        })
    return {
        "schema_version": "OBSIDIA_NATIVE_GRAPH_CONTEXT_P2G_V1",
        "status": "GRAPH_EVIDENCE_AVAILABLE" if entries else "NO_AUTHORIZED_GRAPH_EVIDENCE",
        "relation_count": len(entries),
        "truncated": len(relations) > limit,
        "relation_evidence": entries,
        "source_refs": ["obsidia:native_graph:" + e["relation_id"] for e in entries],
        "context_items": [
            "NATIVE_GRAPH_RELATION:" + e["relation_type"] + ":" + e["relation_id"]
            for e in entries
        ],
        "memory_write": False,
        "graph_write": False,
        "emits_act": False,
        "advisory_only": True,
        "decision_authority": "KX108_ONLY",
    }
