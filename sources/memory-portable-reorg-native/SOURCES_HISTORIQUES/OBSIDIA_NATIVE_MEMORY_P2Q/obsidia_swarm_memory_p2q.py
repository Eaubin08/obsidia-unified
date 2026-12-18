"""P2-Q: bounded, deterministic swarm-memory candidate propagation.

Ants: local trail reinforcement by independently evidenced observations.
Bees: role-specific feedback on candidate areas. Neither votes for ACT.
"""
from __future__ import annotations

from collections import defaultdict
from dataclasses import dataclass
from typing import Literal


@dataclass(frozen=True)
class SwarmObservation:
    actor_id: str
    role: Literal["ANT_EXPLORER", "BEE_FORAGER", "BEE_OBSERVER"]
    target_relation_id: str
    evidence_id: str
    provenance: str
    signal: Literal["TRAIL_USED", "AREA_INTEREST", "AREA_NOT_CONFIRMED"]


def propose_swarm_memory_signals(
    allowed_relation_ids: list[str], observations: list[SwarmObservation],
    *, max_events: int = 128,
) -> dict:
    if (type(max_events) is not int or not 1 <= max_events <= 128
            or not isinstance(allowed_relation_ids, list)
            or not isinstance(observations, list)
            or len(observations) > max_events):
        raise ValueError("P2Q_BOUNDS_INVALID")
    permitted = set(allowed_relation_ids)
    if any(not isinstance(v, str) or len(v) != 64 for v in permitted):
        raise ValueError("P2Q_RELATION_ID_INVALID")
    seen_evidence = set()
    ant_trails: dict[str, set[str]] = defaultdict(set)
    bee_interest: dict[str, set[str]] = defaultdict(set)
    bee_not_confirmed: dict[str, set[str]] = defaultdict(set)
    for event in observations:
        if not isinstance(event, SwarmObservation):
            raise ValueError("P2Q_EVENT_INVALID")
        if (not event.actor_id.strip() or not event.evidence_id.strip()
                or not event.provenance.strip()):
            raise ValueError("P2Q_EVIDENCE_INCOMPLETE")
        if event.target_relation_id not in permitted:
            raise PermissionError("P2Q_RELATION_NOT_AUTHORIZED")
        key = (event.actor_id, event.evidence_id)
        if key in seen_evidence:
            raise ValueError("P2Q_REPLAY_DENIED")
        seen_evidence.add(key)
        if event.role == "ANT_EXPLORER" and event.signal == "TRAIL_USED":
            ant_trails[event.target_relation_id].add(event.actor_id)
        elif event.role == "BEE_FORAGER" and event.signal == "AREA_INTEREST":
            bee_interest[event.target_relation_id].add(event.actor_id)
        elif event.role == "BEE_OBSERVER" and event.signal == "AREA_NOT_CONFIRMED":
            bee_not_confirmed[event.target_relation_id].add(event.actor_id)
        else:
            raise ValueError("P2Q_ROLE_SIGNAL_MISMATCH")
    all_targets = sorted(set(ant_trails) | set(bee_interest) | set(bee_not_confirmed))
    candidates = [
        {
            "relation_id": rid,
            "ant_distinct_explorers": len(ant_trails[rid]),
            "bee_distinct_foragers": len(bee_interest[rid]),
            "bee_distinct_observers_not_confirmed": len(bee_not_confirmed[rid]),
            "candidate_status": "OBSERVED_NOT_PROMOTED",
        }
        for rid in all_targets
    ]
    return {
        "schema_version": "OBSIDIA_SWARM_MEMORY_P2Q_V1",
        "candidates": candidates,
        "evidence_events": len(observations),
        "algorithm": "DISTINCT_ACTOR_COUNTS_NO_AVERAGING",
        "consensus_claimed": False,
        "learning_claimed": False,
        "memory_write": False,
        "emits_act": False,
        "advisory_only": True,
        "decision_authority": "KX108_ONLY",
    }
