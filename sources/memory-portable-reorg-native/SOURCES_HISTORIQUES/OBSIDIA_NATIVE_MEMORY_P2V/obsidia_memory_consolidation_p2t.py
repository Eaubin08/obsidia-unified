"""P2-T: trace-preserving consolidation and active-forgetting *proposals*.

No record deletion, confidence averaging, autonomous learning, or promotion.
All temporal order is explicit; ingestion timestamps are not inferred.
"""
from __future__ import annotations

from dataclasses import dataclass
from typing import Literal


@dataclass(frozen=True)
class MemoryTrace:
    trace_id: str
    relation_id: str
    source_id: str
    evidence_id: str
    observed_at: int
    kind: Literal["SUPPORT", "CONTRADICTION", "NEGATIVE_MEMORY", "RETRACTION"]
    provenance: str
    retracts_trace_id: str = ""


def project_consolidation_candidates(
    *, authorized_relation_ids: list[str], traces: list[MemoryTrace],
    window_end: int, stale_after: int, max_traces: int = 128,
) -> dict:
    if (not isinstance(authorized_relation_ids, list)
            or not isinstance(traces, list) or type(window_end) is not int
            or type(stale_after) is not int or stale_after < 1
            or type(max_traces) is not int or not 1 <= max_traces <= 128
            or len(traces) > max_traces):
        raise ValueError("P2T_BOUNDS_INVALID")
    authorized = set(authorized_relation_ids)
    if any(not isinstance(rid, str) or len(rid) != 64
           or any(c not in "0123456789abcdef" for c in rid)
           for rid in authorized):
        raise ValueError("P2T_RELATION_ID_INVALID")
    seen: dict[str, MemoryTrace] = {}
    retracted: set[str] = set()
    for trace in traces:
        if not isinstance(trace, MemoryTrace):
            raise ValueError("P2T_TRACE_INVALID")
        if trace.relation_id not in authorized:
            raise PermissionError("P2T_RELATION_NOT_AUTHORIZED")
        if (not all(isinstance(v, str) and v.strip() for v in (
                trace.trace_id, trace.source_id, trace.evidence_id, trace.provenance))
                or type(trace.observed_at) is not int
                or trace.observed_at > window_end
                or trace.trace_id in seen):
            raise ValueError("P2T_TRACE_PROVENANCE_OR_REPLAY_INVALID")
        if trace.kind not in {"SUPPORT", "CONTRADICTION", "NEGATIVE_MEMORY", "RETRACTION"}:
            raise ValueError("P2T_TRACE_KIND_INVALID")
        if trace.kind == "RETRACTION":
            previous = seen.get(trace.retracts_trace_id)
            if (previous is None or previous.relation_id != trace.relation_id
                    or previous.kind == "RETRACTION"
                    or trace.retracts_trace_id in retracted
                    or previous.observed_at > trace.observed_at):
                raise ValueError("P2T_RETRACTION_TARGET_INVALID")
            retracted.add(trace.retracts_trace_id)
        elif trace.retracts_trace_id:
            raise ValueError("P2T_RETRACTION_FIELD_UNEXPECTED")
        seen[trace.trace_id] = trace

    groups: dict[str, list[MemoryTrace]] = {}
    for trace in seen.values():
        groups.setdefault(trace.relation_id, []).append(trace)
    candidates = []
    for rid in sorted(groups):
        group = sorted(groups[rid], key=lambda t: (t.observed_at, t.trace_id))
        active = [t for t in group if t.kind != "RETRACTION" and t.trace_id not in retracted]
        negative = [t.trace_id for t in active if t.kind == "NEGATIVE_MEMORY"]
        contradictory = [t.trace_id for t in active if t.kind == "CONTRADICTION"]
        support = [t.trace_id for t in active if t.kind == "SUPPORT"]
        last_active = max((t.observed_at for t in active), default=None)
        stale = last_active is not None and window_end - last_active >= stale_after
        # A negative or contradictory trace is never silently hidden, even if stale.
        eligible = stale and not negative and not contradictory
        candidates.append({
            "relation_id": rid,
            "source_trace_ids": [t.trace_id for t in group],
            "active_support_trace_ids": support,
            "active_contradiction_trace_ids": contradictory,
            "active_negative_memory_trace_ids": negative,
            "retracted_trace_ids": sorted(retracted.intersection({t.trace_id for t in group})),
            "last_active_at": last_active,
            "forgetting_proposal": "DEPRIORITIZE_VIEW_ONLY" if eligible else "KEEP_VISIBLE",
            "consolidation_status": "CANDIDATE_NOT_PROMOTED",
        })
    return {
        "schema_version": "OBSIDIA_MEMORY_CONSOLIDATION_P2T_V1",
        "window_end": window_end,
        "stale_after": stale_after,
        "candidates": candidates,
        "trace_count_preserved": len(seen),
        "history_deleted": False,
        "canonical_memory_write": False,
        "learning_claimed": False,
        "numeric_averaging": False,
        "emits_act": False,
        "advisory_only": True,
        "decision_authority": "KX108_ONLY",
    }
