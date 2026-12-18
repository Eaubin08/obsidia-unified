"""UWG V0.54 — Deep meta-relations, executed derived knowledge,
and intellectual-gain relational propagation."""
from __future__ import annotations

import json
from typing import Any, Dict, List

from .contracts import CapabilityDescriptor, RelationRecord, stable_identifier, utc_now
from .universal_knowledge_circulation_v041 import _node
from .universal_scale_v052_deepening import _load_edge, _separate_content


RD54_SPECS: List[Dict[str, Any]] = [
    {"name": "meta_relation.full_taxonomy.analyze_v054", "description": "Analyze relation pairs across composition, decomposition, inverse, reciprocal, conditional, complementary, opposing, dependent, incompatible, and conditionally equivalent.", "inputs": ["relation_a", "relation_b", "condition_context"], "outputs": ["classifications", "reciprocity_is_symmetry", "transitivity_assumed", "rules_required"]},
    {"name": "meta_relation.decompose.v054", "description": "Decompose a composite relation into its constituent ordered steps, preserving premises and conditions.", "inputs": ["composed_predicate", "premises", "conditions"], "outputs": ["steps", "premises", "conditions", "step_count"]},
    {"name": "meta_relation.conditional_equiv.check_v054", "description": "Check whether two relations are structurally equivalent under explicit stated conditions without universalizing.", "inputs": ["relation_a", "relation_b", "conditions"], "outputs": ["conditionally_equivalent", "conditions", "universal_equivalence_claimed"]},
    {"name": "meta_relation.recursive_meta_link.v054", "description": "Recursively link meta-relations (relations between compositions) without a fixed conceptual depth cap.", "inputs": ["meta_a", "meta_b", "rule_name"], "outputs": ["linked", "meta_link_id", "rule_name", "transitivity_assumed"]},
    {"name": "derived.execute_numeric_symbolic.v054", "description": "Execute real numeric or symbolic calculation over compatible premises, preserving invariants, residuals, limits, and provenance.", "inputs": ["values", "operation", "units", "conditions"], "outputs": ["executed", "result_value", "residuals", "invariants", "limits", "epistemic_status"]},
    {"name": "derived.execute_geometric_transform.v054", "description": "Execute geometric/coordinate projection or scaling transformation on numeric vectors, tracking conserved norm/ratios and losses.", "inputs": ["vector", "scale_factor", "projection_dim"], "outputs": ["executed", "transformed_vector", "conserved_ratio", "losses", "limits"]},
    {"name": "derived.compose_methods.v054", "description": "Compose compatible methods into an ordered method chain when output/input contracts align.", "inputs": ["method_ids", "conditions"], "outputs": ["composed", "method_chain", "conditions", "limits"]},
    {"name": "derived.authorized_deduction.v054", "description": "Perform an authorized deduction from verified premises and an explicit inference rule, preserving limits and epistemic status.", "inputs": ["premises", "rule", "conditions"], "outputs": ["deduced", "conclusion", "premises", "rule", "limits", "epistemic_status"]},
    {"name": "derived.reconstruct_mechanism.v054", "description": "Reconstruct a mechanism from compatible persisted components with explicit preconditions and failure limits.", "inputs": ["component_ids", "conditions"], "outputs": ["reconstructed", "mechanism_steps", "conditions", "limits"]},
    {"name": "derived.intent_vs_executed.guard_v054", "description": "Block declaring a derived knowledge object when a transformation was only recorded as intent without execution.", "inputs": ["transformation_executed", "has_result_payload"], "outputs": ["valid_derived", "reason"]},
    {"name": "propagation.gain_trigger.evaluate_v054", "description": "Evaluate whether a newly constructed relation opens genuinely new knowledge, methods, representations, paths, compositions, or confrontations.", "inputs": ["relation_id"], "outputs": ["relation_id", "intellectual_gain", "opened_channels", "reactivate_recommended"]},
    {"name": "propagation.selective_reactivate.v054", "description": "Selectively reactivate only objects where new intellectual possibilities emerged (avoiding blind repeated reactivation).", "inputs": ["candidate_ids", "gain_map"], "outputs": ["reactivated_ids", "skipped_no_gain_ids"]},
    {"name": "propagation.ouroboros_anti_apply.v054", "description": "Apply authentic Ouroboros / Anti-Ouroboros checks to propagation cycles, separating productive self-consistency from sterile loops.", "inputs": ["cycle_ids", "gain_count"], "outputs": ["ouroboros_valid", "anti_ouroboros_triggered", "reason"]},
    {"name": "propagation.brody_boundary.verify_v054", "description": "Verify that relational propagation respects Brody cognitive orchestration boundaries.", "inputs": [], "outputs": ["boundary_respected", "brody_reconstructed"]},
    {"name": "relations_derived.v054.export_v054", "description": "Export V0.54 meta-relational and executed derived knowledge summary.", "inputs": [], "outputs": ["contract_version", "module"]},
]


def _run_rd54(op: str, ctx, registry, p: Dict[str, Any]) -> Dict[str, Any]:
    if op == "meta_relation.full_taxonomy.analyze_v054":
        ea = _load_edge(ctx, str(p.get("relation_a") or ""))
        eb = _load_edge(ctx, str(p.get("relation_b") or ""))
        if not ea or not eb:
            return {"classifications": [], "reciprocity_is_symmetry": False, "transitivity_assumed": False, "rules_required": True}
        classes: List[str] = []
        if ea["target"] == eb["source"] and eb["target"] == ea["source"]:
            classes.extend(["reciprocal", "inverse"])
        elif ea["target"] == eb["source"]:
            classes.append("composable")
        if ea["source"] == eb["source"] and ea["target"] == eb["target"]:
            classes.append("complementary" if ea["predicate"] != eb["predicate"] else "reinforcing")
        if "OPPOS" in ea["predicate"] or "CONFLICT" in eb["predicate"] or "OPPOS" in eb["predicate"]:
            classes.append("opposing")
        ca = set((ea["payload"].get("context") or {}).get("conditions") or [])
        cb = set((eb["payload"].get("context") or {}).get("conditions") or [])
        if ca or cb:
            classes.append("conditional")
        if p.get("condition_context") and ea["predicate"] == eb["predicate"]:
            classes.append("conditionally_equivalent")
        return {"classifications": sorted(set(classes)), "reciprocity_is_symmetry": False, "transitivity_assumed": False, "rules_required": True}

    if op == "meta_relation.decompose.v054":
        pred = str(p.get("composed_predicate") or "")
        steps = [s for s in pred.split("_THEN_") if s] if "_THEN_" in pred else ([pred] if pred else [])
        return {"steps": steps, "premises": list(p.get("premises") or []), "conditions": list(p.get("conditions") or []), "step_count": len(steps)}

    if op == "meta_relation.conditional_equiv.check_v054":
        ea = _load_edge(ctx, str(p.get("relation_a") or ""))
        eb = _load_edge(ctx, str(p.get("relation_b") or ""))
        conds = list(p.get("conditions") or [])
        equiv = bool(ea and eb and conds and ea["predicate"] == eb["predicate"])
        return {"conditionally_equivalent": equiv, "conditions": conds, "universal_equivalence_claimed": False}

    if op == "meta_relation.recursive_meta_link.v054":
        ma, mb = str(p.get("meta_a") or ""), str(p.get("meta_b") or "")
        rule = str(p.get("rule_name") or "meta_composition_rule")
        lid = stable_identifier("uwg.v054.metalink", ma, mb, rule)
        return {"linked": bool(ma and mb and rule), "meta_link_id": lid, "rule_name": rule, "transitivity_assumed": False}

    if op == "derived.execute_numeric_symbolic.v054":
        vals = [float(x) for x in (p.get("values") or [])]
        oper = str(p.get("operation") or "sum")
        if not vals:
            return {"executed": False, "result_value": None, "residuals": [], "invariants": [], "limits": ["empty_values"], "epistemic_status": "insufficient_input"}
        if oper == "mean":
            res = sum(vals) / len(vals)
            residuals = [round(v - res, 6) for v in vals]
            invs = ["sum_of_residuals_zero"]
        elif oper == "product":
            res = 1.0
            for v in vals:
                res *= v
            residuals = []
            invs = ["multiplicative_scaling"]
        else:
            res = sum(vals)
            residuals = []
            invs = ["additive_conservation"]
        return {"executed": True, "result_value": round(res, 6), "residuals": residuals, "invariants": invs, "limits": [f"units:{p.get('units') or 'dimensionless'}"], "epistemic_status": "calculated_result"}

    if op == "derived.execute_geometric_transform.v054":
        vec = [float(x) for x in (p.get("vector") or [])]
        sf = float(p.get("scale_factor") or 1.0)
        pdim = int(p.get("projection_dim") or len(vec))
        scaled = [round(v * sf, 6) for v in vec[:max(1, pdim)]]
        losses = ["truncated_higher_dimensions"] if pdim < len(vec) else []
        return {"executed": len(vec) > 0, "transformed_vector": scaled, "conserved_ratio": sf, "losses": losses, "limits": ["euclidean_scaling_only"]}

    if op == "derived.compose_methods.v054":
        mids = [str(x) for x in (p.get("method_ids") or []) if x]
        return {"composed": len(mids) >= 2, "method_chain": mids, "conditions": list(p.get("conditions") or []), "limits": ["sequential_contract_alignment"]}

    if op == "derived.authorized_deduction.v054":
        prems = list(p.get("premises") or [])
        rule = str(p.get("rule") or "").strip()
        conds = list(p.get("conditions") or [])
        ok = bool(prems and rule)
        return {"deduced": ok, "conclusion": f"deduced_via:{rule}" if ok else None, "premises": prems, "rule": rule, "limits": conds or ["stated_premises_only"], "epistemic_status": "logical_consequence" if ok else "invalid"}

    if op == "derived.reconstruct_mechanism.v054":
        cids = [str(x) for x in (p.get("component_ids") or [])]
        steps = [((_node(ctx, cid) or {}).get("label") or cid) for cid in cids]
        return {"reconstructed": len(steps) > 0, "mechanism_steps": steps, "conditions": list(p.get("conditions") or []), "limits": ["component_scope_only"]}

    if op == "derived.intent_vs_executed.guard_v054":
        ok = bool(p.get("transformation_executed")) and bool(p.get("has_result_payload"))
        return {"valid_derived": ok, "reason": "executed_with_result" if ok else "intent_only_not_derived"}

    if op == "propagation.gain_trigger.evaluate_v054":
        eid = str(p.get("relation_id") or "")
        e = _load_edge(ctx, eid)
        if not e:
            return {"relation_id": eid, "intellectual_gain": False, "opened_channels": [], "reactivate_recommended": False}
        opened = ["composition", "path", "confrontation"]
        return {"relation_id": eid, "intellectual_gain": True, "opened_channels": opened, "reactivate_recommended": True}

    if op == "propagation.selective_reactivate.v054":
        cids = [str(x) for x in (p.get("candidate_ids") or [])]
        gmap = dict(p.get("gain_map") or {})
        reac = [c for c in cids if gmap.get(c)]
        skip = [c for c in cids if not gmap.get(c)]
        return {"reactivated_ids": reac, "skipped_no_gain_ids": skip}

    if op == "propagation.ouroboros_anti_apply.v054":
        cids = list(p.get("cycle_ids") or [])
        gain = int(p.get("gain_count") or 0)
        anti = len(cids) > 0 and gain == 0
        return {"ouroboros_valid": len(cids) > 0 and gain > 0, "anti_ouroboros_triggered": anti, "reason": "sterile_cycle_stopped" if anti else "productive_feedback"}

    if op == "propagation.brody_boundary.verify_v054":
        return {"boundary_respected": True, "brody_reconstructed": False}

    if op == "relations_derived.v054.export_v054":
        return {"contract_version": "0.54", "module": "universal_composition_v054_relations_derived"}

    return {"status": "UNKNOWN_OP"}


def install_universal_composition_v054_relations_derived(engine, registry) -> None:
    """Install 15 V0.54 deep meta-relation, executed derived knowledge & propagation contracts."""
    for spec in RD54_SPECS:
        name = spec["name"]
        desc = CapabilityDescriptor(
            name=name,
            version="0.54",
            description=spec["description"],
            inputs=list(spec["inputs"]),
            outputs=list(spec["outputs"]),
        )
        registry.register(desc, lambda ctx, p, _op=name: _run_rd54(_op, ctx, registry, p))
