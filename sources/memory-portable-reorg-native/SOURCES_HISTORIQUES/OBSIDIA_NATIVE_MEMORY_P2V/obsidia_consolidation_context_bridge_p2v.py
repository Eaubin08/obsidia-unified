"""P2-V advisory context projection for caller-verified P2-U consolidation.

This consumer cannot certify the origin of a precomputed snapshot. Trusted
callers must obtain it through the authorized P2-U graph reader.
"""
from __future__ import annotations


def validate_and_project_consolidation(snapshot: dict) -> tuple[list[str], list[str]]:
    if (not isinstance(snapshot, dict)
            or snapshot.get("schema_version") != "OBSIDIA_GRAPH_CONSOLIDATION_P2U_V1"
            or snapshot.get("decision_authority") != "KX108_ONLY"
            or snapshot.get("advisory_only") is not True
            or snapshot.get("history_deleted") is not False
            or snapshot.get("canonical_memory_write") is not False
            or snapshot.get("emits_act") is not False):
        raise ValueError("P2V_AUTHORITY_CONTRACT_INVALID")
    projected = snapshot.get("consolidation_snapshot")
    if (not isinstance(projected, dict)
            or projected.get("schema_version") != "OBSIDIA_MEMORY_CONSOLIDATION_P2T_V1"
            or projected.get("decision_authority") != "KX108_ONLY"
            or projected.get("advisory_only") is not True
            or projected.get("history_deleted") is not False
            or projected.get("canonical_memory_write") is not False
            or projected.get("emits_act") is not False
            or projected.get("learning_claimed") is not False
            or projected.get("numeric_averaging") is not False):
        raise ValueError("P2V_CONSOLIDATION_CONTRACT_INVALID")
    candidates = projected.get("candidates")
    relation_count = snapshot.get("authorized_relation_count")
    trace_count = projected.get("trace_count_preserved")
    if (not isinstance(candidates, list) or len(candidates) > 128
            or type(relation_count) is not int or relation_count < len(candidates)
            or type(trace_count) is not int or not 0 <= trace_count <= 128):
        raise ValueError("P2V_BOUNDS_INVALID")
    refs = []
    items = []
    all_traces = set()
    for candidate in candidates:
        if not isinstance(candidate, dict):
            raise ValueError("P2V_CANDIDATE_INVALID")
        rid = candidate.get("relation_id")
        if (not isinstance(rid, str) or len(rid) != 64
                or any(c not in "0123456789abcdef" for c in rid)
                or candidate.get("consolidation_status") != "CANDIDATE_NOT_PROMOTED"):
            raise ValueError("P2V_RELATION_REFERENCE_INVALID")
        traces = candidate.get("source_trace_ids")
        support = candidate.get("active_support_trace_ids")
        negative = candidate.get("active_negative_memory_trace_ids")
        contradictions = candidate.get("active_contradiction_trace_ids")
        retracted = candidate.get("retracted_trace_ids")
        if not all(isinstance(v, list) for v in (traces, support, negative, contradictions, retracted)):
            raise ValueError("P2V_TRACE_STRUCTURE_INVALID")
        if (any(not isinstance(t, str) or not t.strip() for t in traces)
                or len(set(traces)) != len(traces)
                or not all(set(xs).issubset(set(traces)) for xs in (support, negative, contradictions, retracted))):
            raise ValueError("P2V_TRACE_PROVENANCE_INVALID")
        if set(traces).intersection(all_traces):
            raise ValueError("P2V_DUPLICATE_TRACE_ACROSS_RELATIONS")
        all_traces.update(traces)
        forgetting = candidate.get("forgetting_proposal")
        if forgetting not in {"KEEP_VISIBLE", "DEPRIORITIZE_VIEW_ONLY"}:
            raise ValueError("P2V_FORGETTING_STATUS_INVALID")
        if forgetting == "DEPRIORITIZE_VIEW_ONLY" and (negative or contradictions):
            raise ValueError("P2V_NEGATIVE_MEMORY_SUPPRESSION_DENIED")
        refs.append("obsidia:consolidation_observation:" + rid)
        items.append(f"MEMORY_CONSOLIDATION:{rid}:{forgetting}:"
                     f"SUPPORT={len(support)}:NEGATIVE={len(negative)}:"
                     f"CONTRADICTION={len(contradictions)}:RETRACTED={len(retracted)}")
    if (len(set(refs)) != len(refs) or len(all_traces) != trace_count
            or snapshot.get("source_refs") != [
                "obsidia:native_graph:" + c["relation_id"] for c in candidates
            ]):
        raise ValueError("P2V_SOURCE_REFS_INVALID")
    return items, refs
