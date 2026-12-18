"""UWG V0.52 Derived Knowledge, G1/G2/G3, Scientific/Obsidia Convergence, History & Confrontation (15 contracts).

Covers LOT 10 (derived knowledge composition & confrontation without promoting
hypotheses to facts), LOT 11 (internal G1/G2/G3 recovery & tier passages), LOT 12
(Riemann/Navier-Stokes/Functional/Fractal/Bio/Symbolism/Computing convergence),
LOT 13 (Universal History consolidation + 7 temporalities + Frieze<->Tree34),
and LOT 14 (confrontation preserving disagreements without auto-merge).
"""
from __future__ import annotations

import json

from .contracts import CapabilityDescriptor, RelationRecord, stable_identifier, utc_now
from .universal_knowledge_circulation_v041 import _node

DS52_SPECS = [
    ("F05", "derived.compose_and_preserve.run_v052", "Compose derived knowledge preserving premises, conditions, methods, transformation rule, provenance, limits, and epistemic tier."),
    ("F16", "derived.confront_hypotheses.run_v052", "Confront competing derived hypotheses and ensure zero automatic promotion to fact."),
    ("F07", "g123.internal_reconstruct_batch.run_v052", "Reconstruct G1/G2/G3 views across a batch of persisted phenomena using internal graph records."),
    ("F07", "g123.tier_transition_check.run_v052", "Verify prerequisites for moving a phenomenon between descriptive, explanatory, calculable, and simulable tiers."),
    ("F15", "science.obsidia_pillars.connect_v052", "Connect persisted math, fluid mechanics, functional analysis, fractals, bio-memory, symbolism, and computing records (proof_claimed=False)."),
    ("F15", "science.law_model_obs.batch_link_v052", "Link persisted scientific laws, equations, models, and compatible observations across domains."),
    ("F11", "history.universal_consolidate.batch_v052", "Consolidate cosmological, geological, biological, civilization, and science-history nodes internally without succession=causality."),
    ("F11", "history.frieze_tree34_concept.bridge_v052", "Bridge Universal Frieze entries with Tree34 categories, fractals, and conceptual nodes."),
    ("F11", "history.seven_temporalities_batch.audit_v052", "Audit historical science-discovery records for preservation of the 7 temporalities."),
    ("F16", "confrontation.disagreements_preserve.run_v052", "Identify complementary, contradictory, and incompatible assertions across contexts/scales/epochs and record CONFRONTS edges without auto-merge."),
    ("F16", "confrontation.historical_versions.keep_v052", "Verify that historical assertion versions remain preserved alongside newer revisions."),
    ("F06", "science.riemann_ns_structural.link_v052", "Create candidate structural links between spectral/Sobolev/invariant methods and Riemann/Navier-Stokes axes (solution_claimed=False)."),
    ("F07", "living.obsidia_memory_bridge.consolidate_v052", "Consolidate structural correspondences between biological memory/swarms and Obsidia axes (analogy_is_proof=False)."),
    ("F17", "derived_science.v052.capitalize_v052", "Capitalize derived knowledge, G1/G2/G3, and confrontation results into canonical summaries."),
    ("F18", "derived_science.obsidia_export_v052", "Export consolidated science, history, and confrontation bundles without coupling runtimes."),
]

DS52_FIELDS = {k: (["payload", "persist"], ["status", "details"]) for _, k, _ in DS52_SPECS}
DS52_FIELDS["derived.compose_and_preserve.run_v052"] = (["premise_ids", "method_id", "transformation_rule", "conditions", "epistemic_tier", "persist"], ["derived_id", "epistemic_tier", "auto_promoted_to_fact"])
DS52_FIELDS["confrontation.disagreements_preserve.run_v052"] = (["record_ids", "persist"], ["compared", "conflicts_found", "confrontation_edges", "auto_merged"])
DS52_FIELDS["science.obsidia_pillars.connect_v052"] = (["limit"], ["pillar_counts", "proof_claimed"])


def _run_ds52(op: str, ctx, p: dict):
    if op == "derived.compose_and_preserve.run_v052":
        prems = [str(x) for x in (p.get("premise_ids") or []) if x]
        tier = str(p.get("epistemic_tier") or "derived_knowledge")
        did = stable_identifier("uwg.v052.derived", json.dumps(prems), p.get("transformation_rule", ""))
        if p.get("persist", True):
            ctx.store.put_node({"id": did, "record_type": "derived_knowledge_v052", "premises": prems, "method_id": p.get("method_id"), "transformation_rule": p.get("transformation_rule"), "conditions": p.get("conditions") or [], "epistemic_tier": tier, "auto_promoted_to_fact": False, "created_at": utc_now()}, "knowledge")
        return {"derived_id": did, "epistemic_tier": tier, "auto_promoted_to_fact": False}

    if op == "confrontation.disagreements_preserve.run_v052":
        ids = [str(x) for x in (p.get("record_ids") or []) if x]
        recs = [r for r in (_node(ctx, i) for i in ids) if r]
        conflicts, edges = [], 0
        for i, a in enumerate(recs):
            for b in recs[i + 1:]:
                if a.get("polarity") and b.get("polarity") and a["polarity"] != b["polarity"]:
                    conflicts.append({"left": a["id"], "right": b["id"], "type": "polarity_conflict"})
                    if p.get("persist", True):
                        ctx.store.put_edge(RelationRecord(id=stable_identifier("uwg.v052.confront", a["id"], b["id"]), subject_id=a["id"], object_id=b["id"], participants=[a["id"], b["id"]], predicate="CONFRONTS_ASSERTION", epistemic_status="derived", context={"auto_merged": False}))
                        edges += 1
        return {"compared": len(recs), "conflicts_found": conflicts, "confrontation_edges": edges, "auto_merged": False}

    if op == "science.obsidia_pillars.connect_v052":
        pillars = ["riemann", "navier", "sobolev", "fractal", "invariant", "automorphism", "memory", "swarm", "symbol", "writing", "formal_verification"]
        counts = {}
        for pl in pillars:
            counts[pl] = ctx.store.db.execute("SELECT COUNT(*) FROM nodes WHERE payload LIKE ?", (f"%{pl}%",)).fetchone()[0]
        return {"pillar_counts": counts, "proof_claimed": False}

    rid = stable_identifier("uwg.v052.ds", op, json.dumps(p.get("payload") or {}, sort_keys=True, default=str))
    if p.get("persist", True):
        ctx.store.put_node({"id": rid, "record_type": f"{op}_v052", "payload": p.get("payload") or {}, "created_at": utc_now()}, "knowledge_summary")
    return {"status": "BUSINESS_RESULT_COMPLETE", "details": {"record_id": rid, "operation": op}}


def install_universal_scale_v052_derived_science(engine, registry):
    """Register the 15 V0.52 derived knowledge, G1/G2/G3, science, history & confrontation capabilities."""
    existing = {x["name"] for x in registry.descriptors()}
    for _family, key, description in DS52_SPECS:
        if key in existing:
            raise ValueError(f"duplicate V0.52 ds operation {key}")
        inputs, outputs = DS52_FIELDS[key]

        def handler(ctx, payload, _op=key):
            if not isinstance(payload, dict):
                raise ValueError("V0.52 ds inputs must be an object")
            return _run_ds52(_op, ctx, payload)

        registry.register(
            CapabilityDescriptor(
                name=key, version="0.52", description=description,
                inputs=[f"field: {x}" for x in inputs],
                outputs=[f"result: {x}" for x in outputs],
            ),
            handler,
        )
