"""Ordered meaning-flow records adapted from the historical Brody lattice.

This module preserves descriptive sequence and epistemic status. It is not a
causal inference engine: a linguistic causal claim remains a claim unless
separate evidence and a governed verification operation support a stronger
status. Records are persisted by the existing UWG graph/runtime.
"""
from __future__ import annotations

from dataclasses import dataclass
from enum import Enum
from typing import Any, Iterable


class FlowFamily(str, Enum):
    TEMPORAL_ORDER = "TEMPORAL_ORDER"
    CAUSAL_CLAIM = "CAUSAL_CLAIM"
    EPISTEMIC_STATE = "EPISTEMIC_STATE"
    MEMORY_LIFECYCLE = "MEMORY_LIFECYCLE"


class CausalClaimLevel(str, Enum):
    LINGUISTIC_CAUSAL_CLAIM = "LINGUISTIC_CAUSAL_CLAIM"
    REPORTED_CAUSAL_CLAIM = "REPORTED_CAUSAL_CLAIM"
    INFERRED_CAUSAL_RELATION = "INFERRED_CAUSAL_RELATION"
    OBSERVED_DEPENDENCY = "OBSERVED_DEPENDENCY"
    PHYSICAL_CAUSAL_EVIDENCE = "PHYSICAL_CAUSAL_EVIDENCE"
    VALIDATED_CAUSAL_PROOF = "VALIDATED_CAUSAL_PROOF"


@dataclass(frozen=True)
class OrderedMeaningFlow:
    id: str
    family: FlowFamily
    source_object: str
    target_object: str | None
    relation_type: str
    state: str
    conditions: tuple[Any, ...]
    provenance_ids: tuple[str, ...]
    source_record_id: str
    epistemic_status: str
    evidence_refs: tuple[str, ...] = ()

    def to_record(self) -> dict[str, Any]:
        return {
            "id": self.id,
            "record_type": "ordered_meaning_flow",
            "family": self.family.value,
            "source_object": self.source_object,
            "target_object": self.target_object,
            "relation_type": self.relation_type,
            "state": self.state,
            "conditions": list(self.conditions),
            "provenance_ids": list(self.provenance_ids),
            "source_record_id": self.source_record_id,
            "epistemic_status": self.epistemic_status,
            "evidence_refs": list(self.evidence_refs),
        }


@dataclass(frozen=True)
class FlowPath:
    status: str
    family: FlowFamily
    source: str
    target: str
    flow_ids: tuple[str, ...]
    epistemic_status: str


_FAMILY_BY_RELATION = {
    "temporal": FlowFamily.TEMPORAL_ORDER,
    "causal": FlowFamily.CAUSAL_CLAIM,
    "transformation": FlowFamily.EPISTEMIC_STATE,
}


def flow_from_relation(record: dict[str, Any], *, flow_id: str) -> OrderedMeaningFlow:
    """Adapt one source-linked G2 candidate to a typed flow record."""
    interpretation = record.get("relation_interpretation") or {}
    family_name = str(interpretation.get("selected_family") or "").casefold()
    family = _FAMILY_BY_RELATION.get(family_name, FlowFamily.EPISTEMIC_STATE)
    source = str(record.get("subject_id") or record.get("subject_concept_id") or "")
    target = str(record.get("object_id") or record.get("object_concept_id") or "") or None
    if not source:
        raise ValueError("a meaning flow requires a grounded source identity")
    epistemic = str(record.get("epistemic_status") or "candidate")
    relation = str(record.get("predicate") or record.get("relation_type") or "unspecified")
    # Never promote a causal edge based on lexical relation family alone.
    if family is FlowFamily.CAUSAL_CLAIM:
        relation = CausalClaimLevel.LINGUISTIC_CAUSAL_CLAIM.value
        epistemic = "candidate_causal_claim"
    return OrderedMeaningFlow(
        id=flow_id,
        family=family,
        source_object=source,
        target_object=target,
        relation_type=relation,
        state=epistemic,
        conditions=tuple(record.get("conditions") or ()),
        provenance_ids=tuple(dict.fromkeys(str(x) for x in (record.get("provenance_ids") or []) if x)),
        source_record_id=str(record.get("id") or ""),
        epistemic_status=epistemic,
        evidence_refs=tuple(dict.fromkeys(str(x) for x in (record.get("evidence_refs") or []) if x)),
    )


def validate_causal_promotion(level: str, *, evidence_refs: Iterable[str] = ()) -> dict[str, Any]:
    """Validate evidence prerequisites without asserting scientific truth."""
    chosen = CausalClaimLevel(level)
    refs = tuple(dict.fromkeys(str(x) for x in evidence_refs if str(x)))
    requires = chosen in {CausalClaimLevel.PHYSICAL_CAUSAL_EVIDENCE, CausalClaimLevel.VALIDATED_CAUSAL_PROOF}
    if requires and not refs:
        return {"valid": False, "level": chosen.value, "reason": "independent_evidence_references_required", "evidence_refs": []}
    return {"valid": True, "level": chosen.value, "evidence_refs": list(refs),
            "truth_established": False, "verification_required": chosen in {CausalClaimLevel.PHYSICAL_CAUSAL_EVIDENCE, CausalClaimLevel.VALIDATED_CAUSAL_PROOF}}


def find_temporal_path(flows: Iterable[dict[str, Any]], source: str, target: str, *, max_depth: int = 12) -> FlowPath:
    """Find a directed temporal path; never traverses or reverses causal claims."""
    if max_depth < 1:
        raise ValueError("max_depth must be positive")
    adjacency: dict[str, list[dict[str, Any]]] = {}
    for flow in flows:
        if flow.get("family") != FlowFamily.TEMPORAL_ORDER.value:
            continue
        if str(flow.get("relation_type", "")).upper() not in {"BEFORE", "PRECEDES", "TEMPORAL_BEFORE"}:
            continue
        left, right = str(flow.get("source_object") or ""), str(flow.get("target_object") or "")
        if left and right:
            adjacency.setdefault(left, []).append(flow)
    queue: list[tuple[str, tuple[str, ...]]] = [(source, ())]
    visited = {source}
    while queue:
        current, path = queue.pop(0)
        if len(path) >= max_depth:
            continue
        for flow in adjacency.get(current, []):
            nxt = str(flow["target_object"])
            next_path = (*path, str(flow.get("id") or flow.get("source_record_id") or ""))
            if nxt == target:
                return FlowPath("DIRECT_OR_COMPOSED_TEMPORAL_ORDER", FlowFamily.TEMPORAL_ORDER,
                                source, target, next_path, "source_attributed_candidate")
            if nxt not in visited:
                visited.add(nxt)
                queue.append((nxt, next_path))
    return FlowPath("NO_SUPPORTED_TEMPORAL_PATH", FlowFamily.TEMPORAL_ORDER, source, target, (), "unresolved")


def check_path_closure(records: Iterable[dict[str, Any]], *, goal_satisfied: bool,
                       missing_dependencies: Iterable[str], has_identity: Any) -> dict[str, Any]:
    """Check whether an answer path is semantically closed in its stated scope.

    Closure is a structural completeness check, not scientific validation.
    """
    rows = list(records)
    gaps = [str(x) for x in missing_dependencies if str(x)]
    unresolved = []
    ungrounded = []
    blockers = []
    for row in rows:
        rid = str(row.get("id") or "")
        context = row.get("context") if isinstance(row.get("context"), dict) else {}
        if context.get("reference_status") in {"unresolved_pronoun", "unresolved_discourse_reference"}:
            unresolved.append(rid)
        closure_blockers = context.get("closure_blockers", [])
        if isinstance(closure_blockers, list):
            blockers.extend({"record_id": rid, "reason": str(item)} for item in closure_blockers)
        if context.get("structural_ambiguity") is True:
            blockers.append({"record_id": rid, "reason": "structural_ambiguity"})
        if context.get("unanalysed_content") is True:
            blockers.append({"record_id": rid, "reason": "unanalysed_content"})
        contradictions = context.get("active_contradictions", [])
        if contradictions:
            blockers.append({"record_id": rid, "reason": "active_contradictions", "references": contradictions})
        if str(row.get("epistemic_status", "")).casefold() in {"contradiction", "contradictory", "active_conflict"}:
            blockers.append({"record_id": rid, "reason": "epistemic_conflict_status"})
        for field in ("subject_id", "object_id"):
            ident = str(row.get(field) or "")
            if not ident or not has_identity(ident):
                ungrounded.append({"relation_id": rid, "endpoint": field, "identity_id": ident or None})
    checks = {
        "goal_satisfied_in_candidate_graph": bool(goal_satisfied),
        "selected_relations_have_grounded_endpoints": not ungrounded,
        "selected_relations_have_resolved_references": not unresolved,
        "no_recorded_semantic_blockers": not blockers,
        "no_recorded_open_dependencies": not gaps,
        "recorded_conditions_preserved": all(isinstance(row.get("conditions", []), list) for row in rows),
    }
    closed = bool(rows) and all(checks.values())
    return {"status": "RESOLVED_IN_SCOPE" if closed else "PARTIAL",
            "checks": checks, "unresolved_reference_relation_ids": unresolved,
            "semantic_blockers": blockers,
            "ungrounded_endpoints": ungrounded, "open_dependencies": gaps,
            "scientific_truth_established": False,
            "scope": "structural candidate closure; not independent scientific validation"}
