"""P2-U: native graph-authorized, non-destructive consolidation projection.

The graph verifies reader access, persisted relation integrity and source
versions. Traces are caller supplied and remain provenance-bearing candidates.
"""
from __future__ import annotations

from typing import Any

from obsidia_memory_consolidation_p2t import MemoryTrace, project_consolidation_candidates


def project_authorized_graph_consolidation(
    graph: Any, *, principal: str, grants: tuple,
    traces: list[MemoryTrace], window_end: int, stale_after: int,
) -> dict:
    if not isinstance(principal, str) or not principal.strip() or not isinstance(grants, tuple):
        raise ValueError("P2U_READER_CONTEXT_INVALID")
    relations = graph.relations(principal=principal, grants=grants)
    if not isinstance(relations, list):
        raise ValueError("P2U_VERIFIED_RELATIONS_REQUIRED")
    by_id: dict[str, dict] = {}
    for relation in relations:
        if (not isinstance(relation, dict)
                or relation.get("decision_authority") != "KX108_ONLY"
                or relation.get("advisory_only") is not True
                or relation.get("validation_status") != "NOT_VALIDATED"):
            raise ValueError("P2U_RELATION_CONTRACT_INVALID")
        rid = relation.get("relation_id")
        if not isinstance(rid, str) or rid in by_id:
            raise ValueError("P2U_RELATION_REFERENCE_INVALID")
        by_id[rid] = relation

    # A trace must be associated with a native observation belonging to the
    # verified relation, not just any otherwise authorized native observation.
    for trace in traces:
        if not isinstance(trace, MemoryTrace):
            raise ValueError("P2U_TRACE_TYPE_INVALID")
        edge = by_id.get(trace.relation_id)
        if edge is None:
            raise PermissionError("P2U_RELATION_NOT_AUTHORIZED")
        if trace.source_id not in (
            edge["source_id"], edge["target_id"], edge["evidence_source_id"]
        ):
            raise PermissionError("P2U_TRACE_SOURCE_NOT_BOUND_TO_RELATION")

    projection = project_consolidation_candidates(
        authorized_relation_ids=sorted(by_id), traces=traces,
        window_end=window_end, stale_after=stale_after,
    )
    return {
        "schema_version": "OBSIDIA_GRAPH_CONSOLIDATION_P2U_V1",
        "authorized_relation_count": len(by_id),
        "consolidation_snapshot": projection,
        "source_refs": [
            "obsidia:native_graph:" + c["relation_id"]
            for c in projection["candidates"]
        ],
        "history_deleted": False,
        "canonical_memory_write": False,
        "emits_act": False,
        "advisory_only": True,
        "decision_authority": "KX108_ONLY",
    }
