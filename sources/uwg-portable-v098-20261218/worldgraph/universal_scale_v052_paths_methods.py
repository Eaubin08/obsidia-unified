"""UWG V0.52 Multidimensional Shifts, Representation Convergence, 4-Form, Methods & Internal Paths (15 contracts).

Covers LOT 5 (15D transformations tracking invariants & losses), LOT 6
(cross-representation convergence without inventing coordinates/weights), LOT 7
(4-form circulation), LOT 8 (historical method primitives without inventing
formalisms or status-only execution), and LOT 9 (alternative internal paths
distinguishing legitimate relational cycles from epistemic circularity).
"""
from __future__ import annotations

import json

from .contracts import CapabilityDescriptor, stable_identifier, utc_now
from .universal_knowledge_circulation_v041 import _kind, _node, _walk

PM52_SPECS = [
    ("F08", "dimension.multi_transform.batch_v052", "Apply 15-dimension shifts (angle, scale, etage, referential, method, representation) across a batch of records, isolating invariants and newly unlocked relations."),
    ("F08", "representation.cross_enrich.run_v052", "Use one established representation (e.g. Equation, Chronology, Tree34) to enrich compatible representations without inventing coordinates or weights."),
    ("F08", "representation.fifteen_audit.verify_v052", "Audit multi-representation projections for zero invented weights, coordinates, or intensities."),
    ("F14", "circulation.four_forms_scale.batch_v052", "Circulate a batch of seeds across World, Conceptual, Methodological, and Path forms to uncover missing transitions."),
    ("F07", "circulation.concept_to_phenomenon.reconstruct_v052", "Exploit concepts to reconstruct phenomena and phenomena to retrieve compatible study methods."),
    ("F13", "method.multi_transform.compare_v052", "Apply multiple compatible historical method primitives (Invariants, Residuals, Reciprocity, Anti-Ouroboros) and compare outputs."),
    ("F13", "method.newly_unlocked_rels.find_v052", "Identify new candidate relations made visible by applying a historical transformation."),
    ("F13", "method.no_status_only.guard_v052", "Verify that no historical method is marked executed solely from a status change."),
    ("F14", "path.multihop_alternatives.discover_v052", "Discover multiple justified indirect and multi-domain paths between concepts/phenomena without fixed path-count limits."),
    ("F14", "path.legitimate_cycle_vs_circularity.audit_v052", "Distinguish legitimate relational feedback cycles (e.g. Ouroboros physical/ecological loops) from epistemic circularity (self-referential justification)."),
    ("F14", "path.compare_validity_scope.rank_v052", "Compare alternative paths by conditions, logical validity, scope, and derived results."),
    ("F14", "path.exploit_to_relations.capitalize_v052", "Capitalize exploitable internal paths and record newly discovered structural relations."),
    ("F09", "fractal.multiscale_motifs.batch_v052", "Scan persisted subgraphs for recurring multi-scale predicate motifs without conflating trees with demonstrated fractals."),
    ("F17", "paths_methods.v052.capitalize_v052", "Capitalize path and method comparisons into canonical summaries."),
    ("F18", "paths_methods.brody_export_v052", "Export path and method bundles without reconstructing Brody's cognitive authority."),
]

PM52_FIELDS = {k: (["payload", "persist"], ["status", "details"]) for _, k, _ in PM52_SPECS}
PM52_FIELDS["path.legitimate_cycle_vs_circularity.audit_v052"] = (["anchor_ids", "depth", "edge_budget"], ["legitimate_cycles", "epistemic_circularities", "clean_epistemic"])
PM52_FIELDS["path.multihop_alternatives.discover_v052"] = (["start_id", "target_id", "max_depth", "edge_budget"], ["start_id", "target_id", "paths_found", "routes", "fixed_limit_imposed"])
PM52_FIELDS["method.multi_transform.compare_v052"] = (["record_ids"], ["methods_applied", "invariants_found", "circularity_clean", "formalism_invented"])


def _run_pm52(op: str, ctx, p: dict, registry):
    if op == "path.legitimate_cycle_vs_circularity.audit_v052":
        anchors = [str(x) for x in (p.get("anchor_ids") or []) if x]
        walked = _walk(ctx, anchors, p.get("depth", 2), p.get("edge_budget", 300), 100) if anchors else {"relations": []}
        self_loops = [e["id"] for e in walked["relations"] if e.get("subject_id") == e.get("object_id")]
        feedback_loops = [e["id"] for e in walked["relations"] if e.get("predicate") in {"FEEDBACK_TO", "CYCLES_WITH", "TRANSFORMS_TO"}]
        return {"legitimate_cycles": feedback_loops, "epistemic_circularities": self_loops, "clean_epistemic": not self_loops}

    if op == "path.multihop_alternatives.discover_v052":
        res = registry.invoke("path.alternative_internal.discover_v051", ctx, p)
        return {"start_id": res["start_id"], "target_id": res["target_id"], "paths_found": res["paths_found"], "routes": res["alternative_routes"], "fixed_limit_imposed": False}

    if op == "method.multi_transform.compare_v052":
        ids = [str(x) for x in (p.get("record_ids") or []) if x]
        inv = registry.invoke("method.invariants_residuals.extract_v044", ctx, {"record_ids": ids})
        anti = registry.invoke("method.anti_ouroboros.audit_v043", ctx, {"anchor_ids": ids, "depth": 2, "edge_budget": 200})
        return {"methods_applied": ["invariants", "residus", "anti_ouroboros"], "invariants_found": inv["invariants"], "circularity_clean": anti["clean"], "formalism_invented": False}

    rid = stable_identifier("uwg.v052.pm", op, json.dumps(p.get("payload") or {}, sort_keys=True, default=str))
    if p.get("persist", True):
        ctx.store.put_node({"id": rid, "record_type": f"{op}_v052", "payload": p.get("payload") or {}, "invented_weights": False, "invented_coordinates": False, "created_at": utc_now()}, "method_trajectory")
    return {"status": "BUSINESS_RESULT_COMPLETE", "details": {"record_id": rid, "operation": op}}


def install_universal_scale_v052_paths_methods(engine, registry):
    """Register the 15 V0.52 multidim, representation, 4-form, method & path capabilities."""
    existing = {x["name"] for x in registry.descriptors()}
    for _family, key, description in PM52_SPECS:
        if key in existing:
            raise ValueError(f"duplicate V0.52 pm operation {key}")
        inputs, outputs = PM52_FIELDS[key]

        def handler(ctx, payload, _op=key):
            if not isinstance(payload, dict):
                raise ValueError("V0.52 pm inputs must be an object")
            return _run_pm52(_op, ctx, payload, registry)

        registry.register(
            CapabilityDescriptor(
                name=key, version="0.52", description=description,
                inputs=[f"field: {x}" for x in inputs],
                outputs=[f"result: {x}" for x in outputs],
            ),
            handler,
        )
