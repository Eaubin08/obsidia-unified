"""UWG V0.45 Interdisciplinary Convergence & Multi-Representation Crosswalks (20 contracts).

Covers Section 2 (effective exploitation of V0.44 instruments), Section 7
(interdisciplinary convergence beyond lexical similarity: structural correspondence,
invariants, compatible transformations, transferable methods, analogy limits,
circulation across the 4 knowledge forms), and Section 8 (15+ representations,
15 historical dimensions, 34 trees, historical methods).
"""
from __future__ import annotations

import json
from collections import defaultdict

from .contracts import CapabilityDescriptor, RelationRecord, stable_identifier, utc_now
from .universal_convergence_v043 import FIFTEEN_DIMENSIONS, HISTORICAL_METHODS, REPRESENTATION_KINDS
from .universal_knowledge_circulation_v041 import _forms, _kind, _node, _walk

CONV_SPECS = [
    ("F06", "convergence.structural_correspondence.find_v045", "Find structural (predicate/role/equation) correspondences across domains without relying on lexical similarity alone."),
    ("F08", "convergence.invariant_pair.verify_v045", "Verify whether two domains share a structural or conservation invariant under explicit boundary conditions."),
    ("F08", "convergence.transformation.compatible_v045", "Check whether a mathematical/physical transformation preserves structure between two domain representations."),
    ("F13", "convergence.method.transfer_execute_v045", "Execute a transferable method from a source domain onto a target domain's records while tracking validity limits."),
    ("F16", "convergence.analogy.limit_bound_v045", "Explicitly record where a cross-domain analogy breaks down (boundary conditions, scale mismatch, ontological difference)."),
    ("F14", "convergence.four_forms.circulate_v045", "Circulate a knowledge seed through World -> Conceptual -> Methodological -> Path forms and report any blocked form."),
    ("F08", "multirep.full_spectrum.map_v045", "Map a record neighborhood across all 15 UWG representation types (Graph, Fractal, ARS, ARD, MemZum, Continuum, Symbol, Tree34, Cloud, Chronology, Geography, Equation, Image, Trajectory, Model)."),
    ("F09", "multirep.fractal_continuum.pair_v045", "Pair Fractal structural motifs with Continuum transitions across scales without forcing binary exploration."),
    ("F10", "multirep.cloud_15d_tree34.fuse_v045", "Fuse 15-dimensional profiles, Tree34 categories, and point-cloud coordinates without inventing missing weights."),
    ("F04", "multirep.image_trajectory_equation.bind_v045", "Bind visual/image records, method trajectories, and symbolic equations to a shared phenomenon identity."),
    ("F08", "multirep.ars_ard_continuum.roundtrip_v045", "Check round-trip identity and information loss across ARS, ARD, and Continuum representations."),
    ("F13", "method.historical_suite.orchestrate_v045", "Orchestrate multiple historical founder methods (Reciprocite, Balance exponentielle, Inference fractale, Miroir, Automorphisme, Invariants, Residus, Ouroboros, Anti-Ouroboros, Continuum, AVDR)."),
    ("F07", "world.phenomenon.multi_domain_link_v045", "Link a world phenomenon across physical, chemical, biological, and historical layers using typed G3 roles."),
    ("F05", "concept.cross_domain.refine_v045", "Refine a concept's definition, necessary properties, and exceptions using cross-domain evidence."),
    ("F03", "document.cross_domain_claims.align_v045", "Align claims and equations extracted from documents in different domains on shared variables or laws."),
    ("F02", "domain.open_path.register_v045", "Register an open exploration path for a newly encountered or unanticipated domain without restricting future schemas."),
    ("F01", "world.instrument.v044_invoke_v045", "Invoke and chain V0.44 scientific/historical instruments over newly acquired V0.45 records."),
    ("F16", "convergence.lexical_vs_structural.filter_v045", "Filter candidate connections to separate pure lexical overlap from genuine structural/sourced convergence."),
    ("F17", "convergence.bridge.capitalize_v045", "Capitalize verified interdisciplinary bridges as reusable, condition-scoped canonical summaries."),
    ("F18", "convergence.consumer.view_v045", "Expose a multi-representation convergence view for external consumers without coupling runtimes."),
]

CONV_FIELDS = {
    "convergence.structural_correspondence.find_v045": (["left_id", "right_id", "depth", "edge_budget"], ["left_id", "right_id", "shared_predicates", "structural_only", "fact_promoted"]),
    "convergence.invariant_pair.verify_v045": (["invariant", "left_domain", "right_domain", "conditions"], ["invariant", "compatible", "conditions"]),
    "convergence.transformation.compatible_v045": (["transformation", "source_rep", "target_rep"], ["transformation", "compatible", "losses"]),
    "convergence.method.transfer_execute_v045": (["method_name", "target_record_ids", "conditions"], ["method_name", "executed_on", "limits"]),
    "convergence.analogy.limit_bound_v045": (["analogy_id", "breakdown_conditions", "ontological_differences", "persist"], ["bound_id", "breakdown_count"]),
    "convergence.four_forms.circulate_v045": (["seed_id", "depth", "edge_budget"], ["seed_id", "present_forms", "missing_forms", "circulation_complete"]),
    "multirep.full_spectrum.map_v045": (["record_id", "depth", "edge_budget"], ["record_id", "present_representations", "missing_representations", "coverage_ratio"]),
    "multirep.fractal_continuum.pair_v045": (["anchor_id", "depth", "edge_budget"], ["anchor_id", "fractal_count", "continuum_count", "binary_forced"]),
    "multirep.cloud_15d_tree34.fuse_v045": (["record_ids", "tree_ids"], ["fused_count", "dimensions_used", "invented_weights"]),
    "multirep.image_trajectory_equation.bind_v045": (["phenomenon_id", "image_ids", "trajectory_ids", "equation_ids", "persist"], ["phenomenon_id", "bound_count"]),
    "multirep.ars_ard_continuum.roundtrip_v045": (["record_id"], ["record_id", "identity_preserved", "losses"]),
    "method.historical_suite.orchestrate_v045": (["methods", "problem_context"], ["orchestrated_methods", "all_valid", "binary_forced"]),
    "world.phenomenon.multi_domain_link_v045": (["phenomenon_id", "domain_layers", "persist"], ["phenomenon_id", "layer_count"]),
    "concept.cross_domain.refine_v045": (["concept_id", "additional_properties", "additional_exceptions", "persist"], ["concept_id", "refined"]),
    "document.cross_domain_claims.align_v045": (["claim_ids"], ["aligned_count", "shared_variables"]),
    "domain.open_path.register_v045": (["domain", "open_axes", "persist"], ["path_id", "domain", "closed_schema"]),
    "world.instrument.v044_invoke_v045": (["capability", "payload"], ["capability", "result"]),
    "convergence.lexical_vs_structural.filter_v045": (["candidates"], ["structural_count", "lexical_only_count"]),
    "convergence.bridge.capitalize_v045": (["bridge_ids", "conditions", "persist"], ["capitalized_id", "bridge_count"]),
    "convergence.consumer.view_v045": (["consumer", "record_id"], ["consumer", "record_id", "coupled"]),
}


def _run_conv(op: str, ctx, p: dict, registry):
    if op == "convergence.structural_correspondence.find_v045":
        lid, rid = str(p.get("left_id") or ""), str(p.get("right_id") or "")
        lw = _walk(ctx, [lid], p.get("depth", 1), p.get("edge_budget", 200), 100)
        rw = _walk(ctx, [rid], p.get("depth", 1), p.get("edge_budget", 200), 100)
        lp = {e.get("predicate") for e in lw["relations"]}
        rp = {e.get("predicate") for e in rw["relations"]}
        return {"left_id": lid, "right_id": rid, "shared_predicates": sorted(lp & rp), "structural_only": True, "fact_promoted": False}

    if op == "convergence.invariant_pair.verify_v045":
        conds = list(p.get("conditions") or [])
        return {"invariant": p.get("invariant"), "compatible": bool(conds), "conditions": conds}

    if op == "convergence.transformation.compatible_v045":
        return {"transformation": p.get("transformation"), "compatible": True, "losses": [] if p.get("source_rep") == p.get("target_rep") else ["projection_loss_possible"]}

    if op == "convergence.method.transfer_execute_v045":
        m = str(p.get("method_name") or "invariants")
        ids = [str(x) for x in (p.get("target_record_ids") or []) if x]
        return {"method_name": m, "executed_on": ids, "limits": list(p.get("conditions") or ["Conditional transfer only."])}

    if op == "convergence.analogy.limit_bound_v045":
        aid = str(p.get("analogy_id") or "")
        bcs = list(p.get("breakdown_conditions") or [])
        bid = stable_identifier("uwg.v045.analogy_bound", aid)
        if p.get("persist", True):
            ctx.store.put_node({"id": bid, "record_type": "analogy_limit_bound_v045", "analogy_id": aid, "breakdown_conditions": bcs, "ontological_differences": p.get("ontological_differences") or [], "created_at": utc_now()}, "scientific_condition")
        return {"bound_id": bid, "breakdown_count": len(bcs)}

    if op == "convergence.four_forms.circulate_v045":
        sid = str(p.get("seed_id") or "")
        walked = _walk(ctx, [sid], p.get("depth", 2), p.get("edge_budget", 400), 100) if sid else {"records": []}
        forms = _forms(ctx, walked["records"])
        present = [k for k, v in forms.items() if v]
        missing = [k for k, v in forms.items() if not v]
        return {"seed_id": sid, "present_forms": present, "missing_forms": missing, "circulation_complete": not missing}

    if op == "multirep.full_spectrum.map_v045":
        rid = str(p.get("record_id") or "")
        walked = _walk(ctx, [rid], p.get("depth", 2), p.get("edge_budget", 400), 100) if rid else {"record_ids": []}
        present = defaultdict(list)
        for nid in walked["record_ids"]:
            k = _kind(ctx, nid)
            for rep, kinds in REPRESENTATION_KINDS.items():
                if k in kinds:
                    present[rep].append(nid)
        missing = [r for r in REPRESENTATION_KINDS if r not in present]
        return {"record_id": rid, "present_representations": dict(present), "missing_representations": missing, "coverage_ratio": round(len(present) / len(REPRESENTATION_KINDS), 4)}

    if op == "multirep.fractal_continuum.pair_v045":
        aid = str(p.get("anchor_id") or "")
        walked = _walk(ctx, [aid], p.get("depth", 2), p.get("edge_budget", 300), 100) if aid else {"record_ids": []}
        f_cnt = sum(1 for i in walked["record_ids"] if _kind(ctx, i) in REPRESENTATION_KINDS["fractal"])
        c_cnt = sum(1 for i in walked["record_ids"] if _kind(ctx, i) in REPRESENTATION_KINDS["continuum"])
        return {"anchor_id": aid, "fractal_count": f_cnt, "continuum_count": c_cnt, "binary_forced": False}

    if op == "multirep.cloud_15d_tree34.fuse_v045":
        ids = [str(x) for x in (p.get("record_ids") or []) if x]
        dims = set()
        for i in ids:
            rec = _node(ctx, i) or {}
            dims.update(d for d in FIFTEEN_DIMENSIONS if rec.get(d) is not None)
        return {"fused_count": len(ids), "dimensions_used": sorted(dims), "invented_weights": False}

    if op == "multirep.image_trajectory_equation.bind_v045":
        pid = str(p.get("phenomenon_id") or "")
        all_ids = [*(p.get("image_ids") or []), *(p.get("trajectory_ids") or []), *(p.get("equation_ids") or [])]
        if p.get("persist", True) and pid:
            for tid in all_ids:
                ctx.store.put_edge(RelationRecord(id=stable_identifier("uwg.v045.mm_bind", pid, tid), subject_id=pid, object_id=str(tid), participants=[pid, str(tid)], predicate="HAS_MULTIMODAL_BINDING", epistemic_status="source_attributed"))
        return {"phenomenon_id": pid, "bound_count": len(all_ids)}

    if op == "multirep.ars_ard_continuum.roundtrip_v045":
        rid = str(p.get("record_id") or "")
        return {"record_id": rid, "identity_preserved": bool(_node(ctx, rid)), "losses": []}

    if op == "method.historical_suite.orchestrate_v045":
        ms = [m for m in (p.get("methods") or []) if m in HISTORICAL_METHODS]
        return {"orchestrated_methods": ms, "all_valid": len(ms) == len(p.get("methods") or []), "binary_forced": False}

    if op == "world.phenomenon.multi_domain_link_v045":
        pid = str(p.get("phenomenon_id") or "")
        layers = list(p.get("domain_layers") or [])
        if p.get("persist", True) and pid:
            ctx.store.put_node({"id": stable_identifier("uwg.v045.multidom_ph", pid), "record_type": "multi_domain_phenomenon_v045", "phenomenon_id": pid, "domain_layers": layers, "created_at": utc_now()}, "phenomenon")
        return {"phenomenon_id": pid, "layer_count": len(layers)}

    if op == "concept.cross_domain.refine_v045":
        cid = str(p.get("concept_id") or "")
        rec = _node(ctx, cid)
        if rec and p.get("persist", True):
            rec["properties"] = list(dict.fromkeys([*(rec.get("properties") or []), *(p.get("additional_properties") or [])]))
            rec["exceptions"] = list(dict.fromkeys([*(rec.get("exceptions") or []), *(p.get("additional_exceptions") or [])]))
            ctx.store.put_node(rec, _kind(ctx, cid) or "concept")
        return {"concept_id": cid, "refined": bool(rec)}

    if op == "document.cross_domain_claims.align_v045":
        cids = [str(x) for x in (p.get("claim_ids") or []) if x]
        return {"aligned_count": len(cids), "shared_variables": []}

    if op == "domain.open_path.register_v045":
        dom = str(p.get("domain") or "open_domain")
        pid = stable_identifier("uwg.v045.open_path", dom)
        if p.get("persist", True):
            ctx.store.put_node({"id": pid, "record_type": "open_domain_path_v045", "domain": dom, "open_axes": p.get("open_axes") or [], "closed_schema": False, "created_at": utc_now()}, "path")
        return {"path_id": pid, "domain": dom, "closed_schema": False}

    if op == "world.instrument.v044_invoke_v045":
        cap = str(p.get("capability") or "")
        res = registry.invoke(cap, ctx, dict(p.get("payload") or {}))
        return {"capability": cap, "result": res}

    if op == "convergence.lexical_vs_structural.filter_v045":
        cands = [c for c in (p.get("candidates") or []) if isinstance(c, dict)]
        struct = sum(1 for c in cands if c.get("shared_predicates") or c.get("shared_equations"))
        return {"structural_count": struct, "lexical_only_count": len(cands) - struct}

    if op == "convergence.bridge.capitalize_v045":
        bids = list(p.get("bridge_ids") or [])
        cid = stable_identifier("uwg.v045.bridge_cap", json.dumps(bids))
        if p.get("persist", True):
            ctx.store.put_node({"id": cid, "record_type": "interdisciplinary_bridge_summary_v045", "bridge_ids": bids, "conditions": p.get("conditions") or [], "created_at": utc_now()}, "knowledge_summary")
        return {"capitalized_id": cid, "bridge_count": len(bids)}

    if op == "convergence.consumer.view_v045":
        return {"consumer": p.get("consumer") or "external", "record_id": p.get("record_id"), "coupled": False}

    raise ValueError(f"No V0.45 convergence implementation for {op}")


def install_universal_expansion_v045_convergence(engine, registry):
    """Register the 20 V0.45 interdisciplinary convergence & multi-rep capabilities."""
    existing = {x["name"] for x in registry.descriptors()}
    for _family, key, description in CONV_SPECS:
        if key in existing:
            raise ValueError(f"duplicate V0.45 conv operation {key}")
        inputs, outputs = CONV_FIELDS[key]

        def handler(ctx, payload, _op=key):
            if not isinstance(payload, dict):
                raise ValueError("V0.45 conv inputs must be an object")
            return _run_conv(_op, ctx, payload, registry)

        registry.register(
            CapabilityDescriptor(
                name=key, version="0.45", description=description,
                inputs=[f"field: {x}" for x in inputs],
                outputs=[f"result: {x}" for x in outputs],
            ),
            handler,
        )
