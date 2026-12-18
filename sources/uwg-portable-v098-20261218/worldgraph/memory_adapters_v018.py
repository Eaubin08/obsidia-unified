"""UWG-owned adapters for historical fractal, symbolic and swarm invariants.

These are not imports of donor runtimes. They preserve provenance and candidate
status in UWG's shared graph and never delete or promote historical records.
"""
from __future__ import annotations

from .contracts import CapabilityDescriptor, RelationRecord, stable_identifier


def install_memory_adapters(engine, registry):
    def fractal_links(ctx, data):
        links = list(data.get("links") or [])
        if len(links) > 128:
            raise ValueError("at most 128 fractal-link candidates may be evaluated")
        accepted, rejected = [], []
        allowed_types = {"DIRECT", "INDIRECT", "HYPOTHETICAL", "CONFLICT", "TEMPORAL", "HIERARCHICAL", "ANALOGICAL"}
        allowed_strengths = {"STRONG", "MEDIUM", "WEAK", "UNCERTAIN"}
        for index, link in enumerate(links):
            if not isinstance(link, dict):
                rejected.append({"index": index, "reason": "not_a_mapping"}); continue
            left, right = str(link.get("source_id", "")), str(link.get("target_id", ""))
            evidence_ids = list(dict.fromkeys(str(x) for x in link.get("evidence_ids", []) if x))
            kind = str(link.get("type", "")).upper()
            strength = str(link.get("strength", "UNCERTAIN")).upper()
            direction = str(link.get("direction", "source_to_target"))
            if not left or not right or not ctx.store.get_node(left) or not ctx.store.get_node(right):
                rejected.append({"index": index, "reason": "endpoint_missing"}); continue
            if kind not in allowed_types or strength not in allowed_strengths or direction not in {"source_to_target", "target_to_source", "bidirectional"}:
                rejected.append({"index": index, "reason": "link_contract_invalid"}); continue
            if not evidence_ids or any(not ctx.store.get_node(eid) for eid in evidence_ids):
                rejected.append({"index": index, "reason": "persisted_evidence_required"}); continue
            rid = stable_identifier("worldgraph.v018.fractal_link_candidate", left, right, kind, evidence_ids, direction)
            edge = RelationRecord(id=rid, subject_id=left, object_id=right, predicate="FRACTAL_LINK_CANDIDATE", participants=[left, right], semantic={"type": kind, "strength": strength, "direction": direction, "evidence_ids": evidence_ids}, epistemic_status="candidate", uncertainty=1.0 if strength == "UNCERTAIN" else 0.6, provenance_ids=evidence_ids, context={"historical_invariant_adapted": "explicit endpoints, typed link and evidence", "candidate_only": True, "deletion_policy": "none"})
            ctx.store.put_edge(edge)
            accepted.append({"relation_id": rid, "source_id": left, "target_id": right, "status": "candidate_persisted"})
        return {"status": "candidate_links_persisted" if accepted else "no_valid_links", "accepted": accepted, "rejected": rejected, "records_deleted": 0, "truth_promotion": False}

    def symbolic_temporal(ctx, data):
        symbolic = list(data.get("symbolic_relations") or [])
        temporal = list(data.get("temporal_relations") or [])
        if len(symbolic) + len(temporal) > 128:
            raise ValueError("at most 128 symbolic/temporal candidates may be projected")
        accepted, rejected = [], []
        allowed_symbolic = {"SYMBOLIZES", "ANALOGOUS_TO", "TRANSLATES_TO"}
        for family, rows in (("symbolic", symbolic), ("temporal", temporal)):
            for index, row in enumerate(rows):
                left, right = str(row.get("source_id", "")), str(row.get("target_id", ""))
                provenance = list(dict.fromkeys(str(x) for x in row.get("provenance_ids", []) if x))
                relation = str(row.get("relation", "")).upper()
                if not ctx.store.get_node(left) or not ctx.store.get_node(right) or not provenance or any(not ctx.store.get_node(x) for x in provenance):
                    rejected.append({"family": family, "index": index, "reason": "endpoints_and_persisted_provenance_required"}); continue
                if family == "symbolic" and relation not in allowed_symbolic:
                    rejected.append({"family": family, "index": index, "reason": "symbolic_relation_not_supported"}); continue
                if family == "temporal" and relation not in {"PRECEDES", "FOLLOWS", "SIMULTANEOUS", "OVERLAPS"}:
                    rejected.append({"family": family, "index": index, "reason": "temporal_relation_not_supported"}); continue
                rid = stable_identifier("worldgraph.v018.symbolic_temporal_candidate", family, left, relation, right, provenance)
                edge = RelationRecord(id=rid, subject_id=left, object_id=right, predicate=f"{family.upper()}_RELATION_CANDIDATE", participants=[left, right], semantic={"relation": relation, "fidelity": row.get("fidelity", "UNVERIFIED") if family == "symbolic" else None}, epistemic_status="candidate", uncertainty=1.0, provenance_ids=provenance, context={"ars_ard_status": "candidate_not_activated", "historical_snapshot_activated": False})
                ctx.store.put_edge(edge)
                accepted.append({"relation_id": rid, "family": family, "status": "candidate_persisted"})
        return {"status": "candidate_relations_persisted" if accepted else "no_valid_relations", "accepted": accepted, "rejected": rejected, "historical_authority_imported": False}

    def swarm_signals(ctx, data):
        signals = list(data.get("signals") or [])
        if len(signals) > 128:
            raise ValueError("at most 128 collective signals may be projected")
        seen_actors, persisted, rejected = set(), [], []
        for index, row in enumerate(signals):
            actor = str(row.get("actor_id", ""))
            refs = list(dict.fromkeys(str(x) for x in row.get("referenced_ids", []) if x))
            if not actor or actor in seen_actors:
                rejected.append({"index": index, "reason": "distinct_actor_id_required"}); continue
            if not refs or any(not ctx.store.get_node(ref) for ref in refs):
                rejected.append({"index": index, "reason": "persisted_referenced_record_required"}); continue
            seen_actors.add(actor)
            item = registry.invoke("native_memory.signal", ctx, {"label": str(row.get("label", "collective route signal")), "referenced_ids": refs, "signal_type": str(row.get("signal_type", "trail_preference")), "outcome": str(row.get("outcome", "preference")), "weight": float(row.get("weight", 1.0)), "context": {**dict(row.get("context") or {}), "actor_id": actor, "distinct_actor_trace": True, "truth_effect": False}})
            persisted.append({"signal_id": item["id"], "actor_id": actor, "status": "preference_trace"})
        return {"status": "signals_recorded" if persisted else "no_valid_signals", "signals": persisted, "distinct_actor_count": len(seen_actors), "rejected": rejected, "consensus_claimed": False, "truth_effect": False}

    for name, handler, description in [
        ("memory.validate_fractal_links", fractal_links, "Validate and persist evidence-linked multiscale relation candidates without pruning knowledge"),
        ("memory.project_ars_ard_candidates", symbolic_temporal, "Project provenance-linked symbolic and temporal candidates into UWG relations without activating donor snapshots"),
        ("memory.project_swarm_signals", swarm_signals, "Persist distinct-actor route preference traces without consensus or truth claims"),
    ]:
        registry.register(CapabilityDescriptor(name=name, version="0.18", description=description), handler)
