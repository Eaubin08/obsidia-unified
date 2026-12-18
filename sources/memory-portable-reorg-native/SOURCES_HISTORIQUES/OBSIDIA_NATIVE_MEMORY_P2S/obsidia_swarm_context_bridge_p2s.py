"""P2-S: bounded, read-only projection of verified P2-R candidate observations.

Snapshots are supplied by a trusted caller after its graph permission checks;
this adapter is NOT itself a grant verifier or a consensus engine.
"""
from __future__ import annotations


def validate_and_project_swarm(snapshot: dict) -> tuple[list[str], list[str]]:
    if (not isinstance(snapshot, dict)
            or snapshot.get("schema_version") != "OBSIDIA_SWARM_GRAPH_P2R_V1"
            or snapshot.get("decision_authority") != "KX108_ONLY"
            or snapshot.get("advisory_only") is not True
            or snapshot.get("memory_write") is not False
            or snapshot.get("emits_act") is not False
            or snapshot.get("consensus_claimed") is not False
            or snapshot.get("learning_claimed") is not False
            or snapshot.get("swarm_status") != "OBSERVED_NOT_PROMOTED"):
        raise ValueError("P2S_AUTHORITY_CONTRACT_INVALID")
    swarm = snapshot.get("swarm_signal_snapshot")
    if (not isinstance(swarm, dict)
            or swarm.get("schema_version") != "OBSIDIA_SWARM_MEMORY_P2Q_V1"
            or swarm.get("decision_authority") != "KX108_ONLY"
            or swarm.get("advisory_only") is not True
            or swarm.get("consensus_claimed") is not False
            or swarm.get("learning_claimed") is not False
            or swarm.get("memory_write") is not False
            or swarm.get("emits_act") is not False
            or swarm.get("algorithm") != "DISTINCT_ACTOR_COUNTS_NO_AVERAGING"):
        raise ValueError("P2S_SWARM_CONTRACT_INVALID")
    candidates = swarm.get("candidates")
    count = snapshot.get("authorized_relation_count")
    evidence_events = swarm.get("evidence_events")
    if (not isinstance(candidates, list) or len(candidates) > 128
            or type(count) is not int or count < 0
            or type(evidence_events) is not int or not 0 <= evidence_events <= 128
            or len(candidates) > count):
        raise ValueError("P2S_BOUNDS_INVALID")
    items: list[str] = []
    refs: list[str] = []
    total_counts = 0
    for candidate in candidates:
        if not isinstance(candidate, dict):
            raise ValueError("P2S_CANDIDATE_INVALID")
        rid = candidate.get("relation_id")
        if (not isinstance(rid, str) or len(rid) != 64
                or any(x not in "0123456789abcdef" for x in rid)
                or candidate.get("candidate_status") != "OBSERVED_NOT_PROMOTED"):
            raise ValueError("P2S_CANDIDATE_REFERENCE_INVALID")
        counts = [candidate.get(key) for key in (
            "ant_distinct_explorers", "bee_distinct_foragers",
            "bee_distinct_observers_not_confirmed",
        )]
        if any(type(x) is not int or x < 0 or x > 128 for x in counts):
            raise ValueError("P2S_COUNT_INVALID")
        if sum(counts) == 0:
            raise ValueError("P2S_EMPTY_CANDIDATE_INVALID")
        total_counts += sum(counts)
        refs.append("obsidia:swarm_observation:" + rid)
        items.append("SWARM_LOCAL_OBSERVATION:" + rid + ":" + ":".join(map(str, counts)))
    if (len(set(refs)) != len(refs)
            or total_counts > evidence_events
            or snapshot.get("source_refs") != [
                "obsidia:native_graph:" + c["relation_id"] for c in candidates
            ]):
        raise ValueError("P2S_PROVENANCE_CONTRACT_INVALID")
    return items, refs
