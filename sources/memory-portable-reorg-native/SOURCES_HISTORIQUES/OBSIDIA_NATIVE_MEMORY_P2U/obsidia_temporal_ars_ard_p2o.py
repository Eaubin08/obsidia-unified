"""P2-O: deterministic advisory temporal/ARS/ARD projection over authorized graph.

ARS here means Arborescence Reflexive Symbolique, ARD means Arborescence
Resonante Dynamique. This module never claims operational activation or learning.
"""
from __future__ import annotations

from collections import defaultdict
import heapq
from typing import Any


SYMBOLIC_KINDS = frozenset({"SYMBOLIZES", "ANALOGOUS_TO", "TRANSLATES_TO"})


def project_temporal_ars_ard(
    graph: Any, *, principal: str, grants: tuple, max_relations: int = 128,
) -> dict:
    if type(max_relations) is not int or not 1 <= max_relations <= 128:
        raise ValueError("P2O_LIMIT_INVALID")
    relations = graph.relations(principal=principal, grants=grants)
    if not isinstance(relations, list) or len(relations) > max_relations:
        raise ValueError("P2O_GRAPH_BOUND_EXCEEDED")
    temporal = []
    symbolic = []
    dynamic = []
    ids = set()
    for relation in relations:
        if (not isinstance(relation, dict)
                or relation.get("decision_authority") != "KX108_ONLY"
                or relation.get("advisory_only") is not True
                or relation.get("validation_status") != "NOT_VALIDATED"):
            raise ValueError("P2O_RELATION_AUTHORITY_INVALID")
        rid = relation.get("relation_id")
        source, target = relation.get("source_id"), relation.get("target_id")
        if (not isinstance(rid, str) or len(rid) != 64
                or not isinstance(source, str) or not isinstance(target, str)
                or not source or not target or source == target or rid in ids):
            raise ValueError("P2O_RELATION_INVALID")
        ids.add(rid)
        kind = relation.get("relation_type")
        edge = {"relation_id": rid, "from": source, "to": target, "kind": kind}
        if kind == "PRECEDES":
            temporal.append(edge)
            dynamic.append(edge)
        elif kind in SYMBOLIC_KINDS:
            context = relation.get("semantic_context")
            if (not isinstance(context, dict)
                    or context.get("semantic_authority") != "NONE_CANDIDATE_ONLY"
                    or context.get("fidelity_status") not in {"UNVERIFIED", "LOSS_RECORDED"}):
                raise ValueError("P2O_SYMBOLIC_CONTRACT_INVALID")
            symbolic.append({**edge, "fidelity_status": context["fidelity_status"],
                             "provenance": context.get("provenance")})
    adjacency: dict[str, set[str]] = defaultdict(set)
    indegree: dict[str, int] = defaultdict(int)
    nodes = set()
    for edge in temporal:
        src, dst = edge["from"], edge["to"]
        nodes.update((src, dst))
        if dst not in adjacency[src]:
            adjacency[src].add(dst)
            indegree[dst] += 1
        indegree.setdefault(src, 0)
    ready = [node for node in nodes if indegree[node] == 0]
    heapq.heapify(ready)
    ordering = []
    while ready:
        current = heapq.heappop(ready)
        ordering.append(current)
        for following in sorted(adjacency[current]):
            indegree[following] -= 1
            if indegree[following] == 0:
                heapq.heappush(ready, following)
    if len(ordering) != len(nodes):
        raise ValueError("P2O_TEMPORAL_CYCLE_DENIED")
    return {
        "schema_version": "OBSIDIA_TEMPORAL_ARS_ARD_P2O_V1",
        "temporal_order": ordering,
        "temporal_edges": sorted(temporal, key=lambda e: e["relation_id"]),
        "ars_symbolic_candidates": sorted(symbolic, key=lambda e: e["relation_id"]),
        "ard_dynamic_path_candidates": sorted(dynamic, key=lambda e: e["relation_id"]),
        "ars_status": "CANDIDATE_NOT_ACTIVATED",
        "ard_status": "CANDIDATE_NOT_ACTIVATED",
        "numeric_scoring": False,
        "memory_write": False,
        "emits_act": False,
        "advisory_only": True,
        "decision_authority": "KX108_ONLY",
    }
