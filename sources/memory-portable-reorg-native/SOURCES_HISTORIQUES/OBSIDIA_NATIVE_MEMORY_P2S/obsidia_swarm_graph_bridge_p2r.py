"""P2-R: read-only, permission-scoped graph -> local swarm observations.

The graph's verified reader is the sole authority for eligible relation IDs.
Nothing here executes agents, writes memory, or changes decision authority.
"""
from __future__ import annotations

from typing import Any

from obsidia_swarm_memory_p2q import SwarmObservation, propose_swarm_memory_signals


def project_authorized_swarm_graph(
    graph: Any, *, principal: str, grants: tuple,
    observations: list[SwarmObservation], max_events: int = 128,
) -> dict:
    if not isinstance(principal, str) or not principal.strip():
        raise ValueError("P2R_PRINCIPAL_REQUIRED")
    if not isinstance(grants, tuple):
        raise ValueError("P2R_GRANTS_TUPLE_REQUIRED")
    # NativeRelationGraphP2A.relations checks native reader grants, relation
    # digests, source-version digests and semantic contract on every read.
    verified_relations = graph.relations(principal=principal, grants=grants)
    if not isinstance(verified_relations, list):
        raise ValueError("P2R_VERIFIED_RELATIONS_REQUIRED")
    verified_ids: list[str] = []
    for relation in verified_relations:
        if (not isinstance(relation, dict)
                or relation.get("decision_authority") != "KX108_ONLY"
                or relation.get("advisory_only") is not True
                or relation.get("validation_status") != "NOT_VALIDATED"):
            raise ValueError("P2R_RELATION_CONTRACT_INVALID")
        verified_ids.append(relation["relation_id"])

    swarm = propose_swarm_memory_signals(
        verified_ids, observations, max_events=max_events,
    )
    return {
        "schema_version": "OBSIDIA_SWARM_GRAPH_P2R_V1",
        "authorized_relation_count": len(verified_ids),
        "swarm_signal_snapshot": swarm,
        "source_refs": [
            "obsidia:native_graph:" + candidate["relation_id"]
            for candidate in swarm["candidates"]
        ],
        "swarm_status": "OBSERVED_NOT_PROMOTED",
        "consensus_claimed": False,
        "learning_claimed": False,
        "memory_write": False,
        "emits_act": False,
        "advisory_only": True,
        "decision_authority": "KX108_ONLY",
    }
