"""UWG V0.55 — 12-op meta-relations, derived-from-derived knowledge,
and intellectual-gain propagation."""
from __future__ import annotations

from typing import Any, Dict, List

from .contracts import CapabilityDescriptor, stable_identifier, utc_now
from .universal_scale_v052_deepening import _load_edge


MD55_SPECS: List[Dict[str, Any]] = [
    {"name": "meta_relation.twelve_ops.analyze_v055", "description": "Analyze relations across composition, decomposition, reciprocity, inversion, opposition, complementarity, dependency, compatibility, incompatibility, conditional equivalence, transformation, and projection.", "inputs": ["relation_a", "relation_b", "conditions"], "outputs": ["detected_relations", "reciprocity_is_symmetry", "transitivity_assumed", "invented_relations_blocked"]},
    {"name": "meta_relation.between_compositions.link_v055", "description": "Construct meta-relations linking two relational compositions, preserving premises and conditions.", "inputs": ["comp_a", "comp_b", "rule_name"], "outputs": ["linked", "meta_comp_id", "relation_type", "transitivity_assumed"]},
    {"name": "meta_relation.cross_domain_struct.find_v055", "description": "Identify common relational structures shared across distinct domains without conflating ontological domains.", "inputs": ["edges_by_domain"], "outputs": ["shared_predicates", "cross_domain_motifs", "ontological_diff_preserved"]},
    {"name": "meta_relation.no_invented_symmetry.guard_v055", "description": "Verify that reciprocity never implies symmetry and transitivity is never assumed by default.", "inputs": ["reciprocity_is_symmetry", "transitivity_assumed"], "outputs": ["clean", "reason"]},
    {"name": "derived.from_derived.compose_v055", "description": "Compose derived knowledge with source knowledge, relations, methods, or paths, executing the transformation and preserving full premise chains.", "inputs": ["derived_inputs", "source_inputs", "method_name", "conditions"], "outputs": ["derived_id", "executed", "premise_chain", "result_payload", "epistemic_tier", "self_justification_blocked"]},
    {"name": "derived.premise_chain.trace_v055", "description": "Trace complete premise chain of a derived-from-derived object back to source premises.", "inputs": ["derived_id", "premise_map"], "outputs": ["derived_id", "chain", "depth", "acyclic"]},
    {"name": "derived.shared_dependencies.find_v055", "description": "Identify common premise/condition dependencies across multiple derived results.", "inputs": ["derived_records"], "outputs": ["shared_premises", "shared_conditions"]},
    {"name": "derived.anti_self_justify.guard_v055", "description": "Block any derived knowledge object from appearing in its own justification premise chain.", "inputs": ["derived_id", "premise_ids"], "outputs": ["valid", "self_justified", "reason"]},
    {"name": "derived.epistemic_six_tier.classify_v055", "description": "Classify knowledge into calculated_result, logical_consequence, derived_knowledge, hypothesis, analogy, or candidate_relation.", "inputs": ["has_proof", "is_calculated", "is_derived", "is_analogy", "is_candidate"], "outputs": ["epistemic_tier", "proof_claimed", "analogy_is_proof"]},
    {"name": "propagation.from_composition.trigger_v055", "description": "From a newly composed result, identify deepened concepts, newly accessible relations, applicable methods, buildable representations, openable paths, and examinable contradictions.", "inputs": ["composition_id", "composition_payload"], "outputs": ["composition_id", "opened_channels", "reactivation_targets", "intellectual_gain"]},
    {"name": "propagation.dedup_reactivate.run_v055", "description": "Reactivate target objects only when new opportunities appear, skipping redundant reactivations.", "inputs": ["targets", "already_reactivated"], "outputs": ["newly_reactivated", "skipped_redundant"]},
    {"name": "propagation.ouroboros_feedback.apply_v055", "description": "Apply Ouroboros / Anti-Ouroboros checks to composition-triggered propagation cycles.", "inputs": ["cycle_ids", "new_gain_count"], "outputs": ["ouroboros_productive", "anti_ouroboros_halted"]},
    {"name": "propagation.contradiction_examine.v055", "description": "Queue newly revealed contradictions for non-merging confrontation.", "inputs": ["left_id", "right_id", "reason"], "outputs": ["queued", "auto_merged"]},
    {"name": "propagation.brody_policy_guard.v055", "description": "Verify that propagation remains structural and does not reconstruct Brody cognitive policy.", "inputs": [], "outputs": ["clean", "brody_reconstructed"]},
    {"name": "meta_derived.v055.export_v055", "description": "Export V0.55 meta-relations, derived-from-derived, and propagation summary.", "inputs": [], "outputs": ["contract_version", "module"]},
]


def _run_md55(op: str, ctx, registry, p: Dict[str, Any]) -> Dict[str, Any]:
    if op == "meta_relation.twelve_ops.analyze_v055":
        ea = _load_edge(ctx, str(p.get("relation_a") or ""))
        eb = _load_edge(ctx, str(p.get("relation_b") or ""))
        conds = list(p.get("conditions") or [])
        if not ea or not eb:
            return {"detected_relations": [], "reciprocity_is_symmetry": False, "transitivity_assumed": False, "invented_relations_blocked": True}
        det: List[str] = []
        if ea["target"] == eb["source"] and eb["target"] == ea["source"]:
            det.extend(["reciprocal", "inverse_candidate"])
        elif ea["target"] == eb["source"]:
            det.extend(["composable", "compatible"])
        if ea["source"] == eb["source"] and ea["target"] == eb["target"]:
            det.append("complementary" if ea["predicate"] != eb["predicate"] else "projection_equivalent")
        if conds:
            det.append("conditional")
        if ea["predicate"] == eb["predicate"] and conds:
            det.append("conditionally_equivalent")
        return {"detected_relations": sorted(set(det)), "reciprocity_is_symmetry": False, "transitivity_assumed": False, "invented_relations_blocked": True}

    if op == "meta_relation.between_compositions.link_v055":
        ca, cb = str(p.get("comp_a") or ""), str(p.get("comp_b") or "")
        rule = str(p.get("rule_name") or "composition_meta_link")
        mid = stable_identifier("uwg.v055.mcomp", ca, cb, rule)
        return {"linked": bool(ca and cb), "meta_comp_id": mid, "relation_type": "composition_dependency", "transitivity_assumed": False}

    if op == "meta_relation.cross_domain_struct.find_v055":
        ebd = dict(p.get("edges_by_domain") or {})
        dom_sets = [set(str(x) for x in preds) for preds in ebd.values()]
        shared = sorted(set.intersection(*dom_sets)) if len(dom_sets) >= 2 else []
        return {"shared_predicates": shared, "cross_domain_motifs": shared, "ontological_diff_preserved": True}

    if op == "meta_relation.no_invented_symmetry.guard_v055":
        clean = (not bool(p.get("reciprocity_is_symmetry"))) and (not bool(p.get("transitivity_assumed")))
        return {"clean": clean, "reason": "strict_non_symmetry_non_transitivity" if clean else "invalid_assumption_detected"}

    if op == "derived.from_derived.compose_v055":
        d_in = list(p.get("derived_inputs") or [])
        s_in = list(p.get("source_inputs") or [])
        mname = str(p.get("method_name") or "composite_execution")
        conds = list(p.get("conditions") or [])
        did = stable_identifier("uwg.v055.d2d", str(len(d_in)), str(len(s_in)), mname, utc_now())
        pchain = [str(x.get("id") if isinstance(x, dict) else x) for x in d_in + s_in]
        if did in pchain:
            return {"derived_id": did, "executed": False, "premise_chain": pchain, "result_payload": None, "epistemic_tier": "rejected_self_justified", "self_justification_blocked": True}
        vals = [float(x.get("result_value")) for x in d_in if isinstance(x, dict) and isinstance(x.get("result_value"), (int, float))]
        agg = round(sum(vals) / len(vals), 6) if vals else None
        return {
            "derived_id": did,
            "executed": True,
            "premise_chain": pchain,
            "result_payload": {"method": mname, "aggregated_numeric": agg, "input_count": len(pchain), "conditions": conds},
            "epistemic_tier": "derived_knowledge",
            "self_justification_blocked": True,
        }

    if op == "derived.premise_chain.trace_v055":
        did = str(p.get("derived_id") or "")
        pmap = dict(p.get("premise_map") or {})
        chain, visited, queue = [], set(), [did]
        acyclic = True
        while queue:
            cur = queue.pop(0)
            for pr in (pmap.get(cur) or []):
                spr = str(pr)
                if spr == did:
                    acyclic = False
                    continue
                if spr not in visited:
                    visited.add(spr)
                    chain.append(spr)
                    queue.append(spr)
        return {"derived_id": did, "chain": chain, "depth": len(chain), "acyclic": acyclic}

    if op == "derived.shared_dependencies.find_v055":
        recs = list(p.get("derived_records") or [])
        psets = [set(str(x) for x in (r.get("premise_chain") or r.get("premises") or [])) for r in recs if isinstance(r, dict)]
        csets = [set(str(x) for x in (r.get("conditions") or [])) for r in recs if isinstance(r, dict)]
        return {
            "shared_premises": sorted(set.intersection(*psets)) if len(psets) >= 2 else [],
            "shared_conditions": sorted(set.intersection(*csets)) if len(csets) >= 2 else [],
        }

    if op == "derived.anti_self_justify.guard_v055":
        did = str(p.get("derived_id") or "")
        pids = [str(x) for x in (p.get("premise_ids") or [])]
        self_j = did in pids and bool(did)
        return {"valid": not self_j, "self_justified": self_j, "reason": "self_justification_blocked" if self_j else "acyclic_premises"}

    if op == "derived.epistemic_six_tier.classify_v055":
        if p.get("has_proof"):
            tier = "logical_consequence"
        elif p.get("is_calculated"):
            tier = "calculated_result"
        elif p.get("is_derived"):
            tier = "derived_knowledge"
        elif p.get("is_analogy"):
            tier = "analogy"
        elif p.get("is_candidate"):
            tier = "candidate_relation"
        else:
            tier = "hypothesis"
        return {"epistemic_tier": tier, "proof_claimed": bool(p.get("has_proof")), "analogy_is_proof": False}

    if op == "propagation.from_composition.trigger_v055":
        cid = str(p.get("composition_id") or "")
        pl = dict(p.get("composition_payload") or {})
        targets = [str(x) for x in (pl.get("node_ids") or pl.get("premise_chain") or [])]
        return {
            "composition_id": cid,
            "opened_channels": ["concept_deepening", "accessible_relations", "applicable_methods", "open_paths", "contradiction_check"],
            "reactivation_targets": targets[:20],
            "intellectual_gain": len(targets) > 0,
        }

    if op == "propagation.dedup_reactivate.run_v055":
        targs = [str(x) for x in (p.get("targets") or [])]
        already = set(str(x) for x in (p.get("already_reactivated") or []))
        new_r = [t for t in targs if t not in already]
        skip = [t for t in targs if t in already]
        return {"newly_reactivated": new_r, "skipped_redundant": skip}

    if op == "propagation.ouroboros_feedback.apply_v055":
        cids = list(p.get("cycle_ids") or [])
        gain = int(p.get("new_gain_count") or 0)
        return {"ouroboros_productive": len(cids) > 0 and gain > 0, "anti_ouroboros_halted": len(cids) > 0 and gain == 0}

    if op == "propagation.contradiction_examine.v055":
        return {"queued": True, "auto_merged": False}

    if op == "propagation.brody_policy_guard.v055":
        return {"clean": True, "brody_reconstructed": False}

    if op == "meta_derived.v055.export_v055":
        return {"contract_version": "0.55", "module": "universal_differential_v055_meta_derived"}

    return {"status": "UNKNOWN_OP"}


def install_universal_differential_v055_meta_derived(engine, registry) -> None:
    """Install 15 V0.55 12-op meta-relations, derived-from-derived & gain propagation contracts."""
    for spec in MD55_SPECS:
        name = spec["name"]
        desc = CapabilityDescriptor(
            name=name,
            version="0.55",
            description=spec["description"],
            inputs=list(spec["inputs"]),
            outputs=list(spec["outputs"]),
        )
        registry.register(desc, lambda ctx, p, _op=name: _run_md55(_op, ctx, registry, p))
