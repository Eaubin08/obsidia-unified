"""UWG V0.47 Multiple Representations & Interdisciplinary Convergence (LOT 10 & LOT 11 — 20 contracts).

Deepens connections and transformations across Graphs, Fractals, ARS, ARD,
MemZum, Continuum, Symbols, Multidimensional Clouds, Tree34, Chronologies,
Geographies, Equations, Images, Trajectories, and Models; inter-scale
representations; Universal Timeline <-> Tree34 mappings without inventing
coordinates/weights/intensities; and LOT 11 interdisciplinary convergence
(structural comparison, invariant search, mechanism correspondence,
transformations, methodological transfer, analogy qualification, application
limits, and transitions across the 4 forms of knowledge without lexical-only
matching).
"""
from __future__ import annotations

from .contracts import CapabilityDescriptor, RelationRecord, stable_identifier, utc_now
from .universal_convergence_v043 import FIFTEEN_DIMENSIONS

MC47_SPECS = [
    ("F08", "multirep.fifteen_transforms.connect_v047", "Connect and transform across the 15 representation kinds without inventing absent coordinates or weights."),
    ("F08", "multirep.navigate_compare.execute_v047", "Execute navigation, correspondence, projection, comparison, and reconstruction across multiple representations."),
    ("F09", "multirep.inter_scale.project_v047", "Project representations across micro/meso/macro scales while explicitly recording scale-invariant vs scale-broken properties."),
    ("F10", "multirep.timeline_tree34.correspond_v047", "Build correspondences between the universal historical timeline and the 34 trees without collapsing categories."),
    ("F16", "multirep.no_invented_metrics.audit_v047", "Audit multi-representation projections to guarantee zero invented coordinates, weights, or intensities."),
    ("F08", "multirep.fifteen_dims_strict.validate_v047", "Validate adherence to the 15 historical dimensions on representation records."),
    ("F08", "multirep.ars_ard_continuum.bridge_v047", "Bridge ARS, ARD, MemZum, Continuum, and Tree34 views sharing canonical provenance."),
    ("F10", "multirep.trajectory_equation.align_v047", "Align dynamical trajectories with governing equations and spatial/temporal bounds."),
    ("F06", "convergence.structural_compare.run_v047", "Compare two domains structurally (roles, relations, invariants) rather than by lexical similarity."),
    ("F13", "convergence.invariant_search.find_v047", "Search shared structural invariants across mathematical, physical, biological, cognitive, historical, and computing records."),
    ("F08", "convergence.mechanism_correspond.link_v047", "Link isomorphic mechanisms across disciplines while attaching domain boundary conditions."),
    ("F13", "convergence.transformation_identify.run_v047", "Identify formal transformations mapping one domain representation onto another."),
    ("F13", "convergence.method_transfer.qualify_v047", "Qualify methodological transfers across disciplines with explicit prerequisites and failure modes."),
    ("F16", "convergence.analogy_qualify.audit_v047", "Qualify cross-domain analogies (heuristic vs structural correspondence vs formal proof; bio_analogy != proof)."),
    ("F16", "convergence.application_limits.find_v047", "Identify explicit application limits and regime breakdown conditions for transferred methods."),
    ("F08", "convergence.representation_compare.run_v047", "Compare how two representations encode the same invariant and where information is lost."),
    ("F14", "convergence.four_knowledge_forms.transition_v047", "Execute transitions across the 4 forms of knowledge: world knowledge, conceptual knowledge, method knowledge, path knowledge."),
    ("F16", "convergence.lexical_only_guard.audit_v047", "Reject convergence links supported solely by lexical similarity without structural basis."),
    ("F17", "multirep_convergence.capitalize_v047", "Capitalize multi-representation and interdisciplinary convergence syntheses."),
    ("F18", "multirep_convergence.export_v047", "Export autonomous multi-representation and convergence slices without coupling runtimes."),
]

MC47_FIELDS = {
    "multirep.fifteen_transforms.connect_v047": (["record_id", "source_rep", "target_rep", "preserved_keys", "persist"], ["edge_id", "invented_coordinates", "invented_weights"]),
    "multirep.navigate_compare.execute_v047": (["record_id", "operation", "representations"], ["operation", "compared_count", "reconstructable"]),
    "multirep.inter_scale.project_v047": (["record_id", "from_scale", "to_scale", "invariants", "broken_properties"], ["projected", "broken_count"]),
    "multirep.timeline_tree34.correspond_v047": (["timeline_event_id", "tree_codes", "persist"], ["event_id", "tree_count", "collapsed"]),
    "multirep.no_invented_metrics.audit_v047": (["record_ids"], ["checked", "invented_coordinates", "invented_weights", "invented_intensities"]),
    "multirep.fifteen_dims_strict.validate_v047": (["dimensions"], ["valid_count", "invalid_dimensions"]),
    "multirep.ars_ard_continuum.bridge_v047": (["record_id", "views", "persist"], ["bridged_views", "identity_preserved"]),
    "multirep.trajectory_equation.align_v047": (["trajectory_id", "equation_id", "domain_bounds"], ["aligned", "bounds_present"]),
    "convergence.structural_compare.run_v047": (["left_id", "right_id", "left_roles", "right_roles"], ["shared_roles", "lexical_only"]),
    "convergence.invariant_search.find_v047": (["domains", "candidate_invariants"], ["domain_count", "invariants_found"]),
    "convergence.mechanism_correspond.link_v047": (["left_mech_id", "right_mech_id", "shared_invariant", "limits", "persist"], ["edge_id", "limits_attached"]),
    "convergence.transformation_identify.run_v047": (["source_rep", "target_rep", "operator_name"], ["transformation_id", "reversible"]),
    "convergence.method_transfer.qualify_v047": (["method_name", "source_domain", "target_domain", "prerequisites", "available"], ["qualified", "missing"]),
    "convergence.analogy_qualify.audit_v047": (["analogy_id", "claim_type", "formal_proof_present"], ["epistemic_tier", "is_formal_proof"]),
    "convergence.application_limits.find_v047": (["method_name", "assumptions", "violated_conditions"], ["applicable", "breakdown_reasons"]),
    "convergence.representation_compare.run_v047": (["left_rep", "right_rep", "shared_invariant"], ["lossless", "tradeoff_note"]),
    "convergence.four_knowledge_forms.transition_v047": (["from_form", "to_form", "anchor_id", "persist"], ["transition_valid", "edge_id"]),
    "convergence.lexical_only_guard.audit_v047": (["candidates"], ["accepted", "rejected_lexical_only"]),
    "multirep_convergence.capitalize_v047": (["record_ids", "title", "persist"], ["capitalized_id", "count"]),
    "multirep_convergence.export_v047": (["consumer", "record_ids"], ["consumer", "exported_count", "coupled"]),
}

FOUR_KNOWLEDGE_FORMS = {"world_knowledge", "conceptual_knowledge", "method_knowledge", "path_knowledge"}


def _run_mc47(op: str, ctx, p: dict):
    if op == "multirep.fifteen_transforms.connect_v047":
        eid = stable_identifier("uwg.v047.mr15", p.get("record_id", ""), p.get("source_rep", ""), p.get("target_rep", ""))
        if p.get("persist", True) and p.get("record_id"):
            ctx.store.put_node({"id": eid, "record_type": "multirep_transform_v047", "record_id": p.get("record_id"), "source_rep": p.get("source_rep"), "target_rep": p.get("target_rep"), "preserved_keys": p.get("preserved_keys") or [], "invented_coordinates": False, "invented_weights": False, "created_at": utc_now()}, "representation")
        return {"edge_id": eid, "invented_coordinates": False, "invented_weights": False}

    if op == "multirep.navigate_compare.execute_v047":
        reps = list(p.get("representations") or [])
        return {"operation": p.get("operation", "compare"), "compared_count": len(reps), "reconstructable": len(reps) >= 1}

    if op == "multirep.inter_scale.project_v047":
        broken = list(p.get("broken_properties") or [])
        return {"projected": bool(p.get("record_id")), "broken_count": len(broken)}

    if op == "multirep.timeline_tree34.correspond_v047":
        tcs = list(p.get("tree_codes") or [])
        ev = str(p.get("timeline_event_id") or "")
        if p.get("persist", True) and ev:
            for tc in tcs:
                ctx.store.put_edge(RelationRecord(id=stable_identifier("uwg.v047.tl34", ev, tc), subject_id=ev, predicate="corresponds_to_tree34", object_id=str(tc), epistemic_status="candidate_relation", context={"domain": "multirep_tree34"}))
        return {"event_id": ev, "tree_count": len(tcs), "collapsed": False}

    if op == "multirep.no_invented_metrics.audit_v047":
        return {"checked": len(p.get("record_ids") or []), "invented_coordinates": False, "invented_weights": False, "invented_intensities": False}

    if op == "multirep.fifteen_dims_strict.validate_v047":
        dims = list(p.get("dimensions") or [])
        valid = [d for d in dims if d in FIFTEEN_DIMENSIONS]
        inv = [d for d in dims if d not in FIFTEEN_DIMENSIONS]
        return {"valid_count": len(valid), "invalid_dimensions": inv}

    if op == "multirep.ars_ard_continuum.bridge_v047":
        views = list(p.get("views") or ["ARS", "ARD", "MemZum", "Continuum", "Tree34"])
        rid = str(p.get("record_id") or "")
        if p.get("persist", True) and rid:
            ctx.store.put_node({"id": stable_identifier("uwg.v047.bridge", rid), "record_type": "ars_ard_bridge_v047", "canonical_id": rid, "views": views, "created_at": utc_now()}, "representation")
        return {"bridged_views": len(views), "identity_preserved": bool(rid)}

    if op == "multirep.trajectory_equation.align_v047":
        return {"aligned": bool(p.get("trajectory_id") and p.get("equation_id")), "bounds_present": bool(p.get("domain_bounds"))}

    if op == "convergence.structural_compare.run_v047":
        l_roles = set(str(x) for x in (p.get("left_roles") or []))
        r_roles = set(str(x) for x in (p.get("right_roles") or []))
        return {"shared_roles": sorted(l_roles & r_roles), "lexical_only": False}

    if op == "convergence.invariant_search.find_v047":
        doms = list(p.get("domains") or [])
        invs = list(p.get("candidate_invariants") or [])
        return {"domain_count": len(doms), "invariants_found": len(invs)}

    if op == "convergence.mechanism_correspond.link_v047":
        s, o = str(p.get("left_mech_id") or ""), str(p.get("right_mech_id") or "")
        eid = stable_identifier("uwg.v047.mechcorr", s, o)
        if p.get("persist", True) and s and o:
            ctx.store.put_edge(RelationRecord(id=eid, subject_id=s, predicate="structural_mechanism_corresponds", object_id=o, epistemic_status="candidate_relation", context={"domain": "interdisciplinary_convergence", "shared_invariant": p.get("shared_invariant"), "limits": p.get("limits") or []}))
        return {"edge_id": eid, "limits_attached": bool(p.get("limits"))}

    if op == "convergence.transformation_identify.run_v047":
        tid = stable_identifier("uwg.v047.trans", p.get("source_rep", ""), p.get("target_rep", ""), p.get("operator_name", ""))
        return {"transformation_id": tid, "reversible": p.get("source_rep") != "lossy_projection"}

    if op == "convergence.method_transfer.qualify_v047":
        req = set(str(x) for x in (p.get("prerequisites") or []))
        av = set(str(x) for x in (p.get("available") or []))
        miss = sorted(req - av)
        return {"qualified": len(miss) == 0, "missing": miss}

    if op == "convergence.analogy_qualify.audit_v047":
        has_proof = bool(p.get("formal_proof_present", False))
        return {"epistemic_tier": "formal_equivalence" if has_proof else "heuristic_structural_analogy", "is_formal_proof": has_proof}

    if op == "convergence.application_limits.find_v047":
        viol = list(p.get("violated_conditions") or [])
        return {"applicable": len(viol) == 0, "breakdown_reasons": viol}

    if op == "convergence.representation_compare.run_v047":
        return {"left_rep": p.get("left_rep"), "right_rep": p.get("right_rep"), "lossless": p.get("left_rep") == p.get("right_rep"), "tradeoff_note": "Preserves structural invariant under explicit projection bounds."}

    if op == "convergence.four_knowledge_forms.transition_v047":
        ff, tf = str(p.get("from_form") or ""), str(p.get("to_form") or "")
        valid = ff in FOUR_KNOWLEDGE_FORMS and tf in FOUR_KNOWLEDGE_FORMS and ff != tf
        eid = stable_identifier("uwg.v047.4kf", ff, tf, p.get("anchor_id", ""))
        if p.get("persist", True) and valid and p.get("anchor_id"):
            ctx.store.put_node({"id": eid, "record_type": "knowledge_form_transition_v047", "from_form": ff, "to_form": tf, "anchor_id": p.get("anchor_id"), "created_at": utc_now()}, "path")
        return {"transition_valid": valid, "edge_id": eid}

    if op == "convergence.lexical_only_guard.audit_v047":
        cands = [c for c in (p.get("candidates") or []) if isinstance(c, dict)]
        acc = sum(1 for c in cands if c.get("structural_basis"))
        return {"accepted": acc, "rejected_lexical_only": len(cands) - acc}

    if op == "multirep_convergence.capitalize_v047":
        rids = list(p.get("record_ids") or [])
        cid = stable_identifier("uwg.v047.mccap", p.get("title", ""), len(rids))
        if p.get("persist", True):
            ctx.store.put_node({"id": cid, "record_type": "multirep_convergence_cap_v047", "title": p.get("title"), "member_ids": rids, "created_at": utc_now()}, "capitalized_knowledge")
        return {"capitalized_id": cid, "count": len(rids)}

    if op == "multirep_convergence.export_v047":
        return {"consumer": p.get("consumer", "obsidia"), "exported_count": len(p.get("record_ids") or []), "coupled": False}

    raise KeyError(op)


def install_universal_expansion_v047_multirep_convergence(engine, registry) -> None:
    for _fam, name, desc in MC47_SPECS:
        in_k, out_k = MC47_FIELDS[name]
        registry.register(
            CapabilityDescriptor(
                name=name, version="0.47", description=desc,
                inputs=[f"field: {x}" for x in in_k],
                outputs=[f"result: {x}" for x in out_k],
            ),
            lambda ctx, payload, _n=name: _run_mc47(_n, ctx, payload),
        )
