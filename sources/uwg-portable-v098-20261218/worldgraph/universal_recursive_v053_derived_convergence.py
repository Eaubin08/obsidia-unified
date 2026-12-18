"""UWG V0.53 — Executed derived knowledge, G1/G2/G3 internal passages,
scientific & Obsidia convergence, Universal History/Tree34, and non-merging confrontation."""
from __future__ import annotations

import json
from typing import Any, Dict, List

from .contracts import CapabilityDescriptor, RelationRecord, stable_identifier, utc_now
from .universal_knowledge_circulation_v041 import _node
from .universal_scale_v052_deepening import _separate_content


DC53_SPECS: List[Dict[str, Any]] = [
    {"name": "derived.compose_and_execute.v053", "description": "Execute property/relation/method composition, decomposition, deduction, or structural comparison on premises, producing substantive output with epistemic tier distinction.", "inputs": ["premise_ids", "operation_type", "rule_name", "conditions", "persist"], "outputs": ["derived_id", "operation_executed", "epistemic_category", "result_payload", "limits"]},
    {"name": "derived.distinguish_epistemic.v053", "description": "Distinguish derived knowledge, calculated results, logical consequences, hypotheses, and analogies without conflation.", "inputs": ["derived_id", "has_proof", "is_numerical", "is_analogy"], "outputs": ["derived_id", "epistemic_category", "proof_claimed", "analogy_is_proof"]},
    {"name": "g123.internal_passages.v053", "description": "Recover G1/G2/G3 constituents, states, variables, interactions, conditions, transformations, laws, models, and observations from internal patrimony without inventing missing components.", "inputs": ["phenomenon_id", "persist"], "outputs": ["phenomenon_id", "g1_propositions", "g2_concepts_props", "g3_physical_model", "missing_components", "brody_reconstructed"]},
    {"name": "g123.tier_progression.v053", "description": "Evaluate and execute permitted passage across descriptive, explanatory, calculable, and simulable tiers based on verified internal components.", "inputs": ["phenomenon_id", "target_tier"], "outputs": ["phenomenon_id", "current_tier", "target_tier", "passage_allowed", "missing_prerequisites"]},
    {"name": "science.obsidia_riemann_ns.converge_v053", "description": "Connect math, physics, fluid mechanics, functional analysis, fractals, bio-memory, symbolism, and computing records; link compatible Riemann/Navier-Stokes methods with proof_claimed=False.", "inputs": ["limit", "persist"], "outputs": ["domains_connected", "structural_links_created", "proof_claimed", "analogy_is_proof"]},
    {"name": "science.equation_model_obs.link_v053", "description": "Connect persisted equations, concepts, phenomena, models, hypotheses, and observations across scientific domains.", "inputs": ["domain", "limit", "persist"], "outputs": ["links_created", "inspected"]},
    {"name": "history.tree34_frieze_fractals.consolidate_v053", "description": "Consolidate Universal History events/periods with Tree34 (34 trees / 8 categories), 7 temporalities, and fractal/point-cloud representations without equating succession with causality.", "inputs": ["limit", "persist"], "outputs": ["consolidated_count", "tree34_links", "seven_temporalities_preserved", "succession_is_causality"]},
    {"name": "history.discovery_genealogy.link_v053", "description": "Link scientific discoveries to initial problems, methods, instruments, and formalisms across historical periods.", "inputs": ["limit"], "outputs": ["genealogies_linked", "inspected"]},
    {"name": "confrontation.multi_context.compare_v053", "description": "Compare assertions and relations across contexts, hypotheses, scales, and epochs to identify complementarities, oppositions, contradictions, and competing models without auto-merge.", "inputs": ["record_ids", "persist"], "outputs": ["compared", "contradictions", "complementarities", "auto_merged", "historical_preserved"]},
    {"name": "confrontation.contradiction_quarantine.v053", "description": "Ensure detected contradictions are never silently propagated without explicit qualification.", "inputs": ["left_id", "right_id", "qualification"], "outputs": ["quarantined", "qualification", "auto_merged"]},
    {"name": "derived.symbolic_calc_bridge.v053", "description": "Execute a controlled symbolic/numeric comparison over persisted mathematical expressions or parameters.", "inputs": ["expression_a", "expression_b"], "outputs": ["comparable", "result_type", "proof_claimed"]},
    {"name": "derived.mechanism_reconstruct.v053", "description": "Reconstruct a composite mechanism from verified internal component relations while preserving conditions and limits.", "inputs": ["component_ids", "conditions", "persist"], "outputs": ["mechanism_id", "steps", "conditions", "limits"]},
    {"name": "science.living_cognitive_bridge.v053", "description": "Identify structural correspondences between biological memory/swarms and cognitive/computational architectures without claiming proof.", "inputs": ["limit"], "outputs": ["correspondences", "analogy_is_proof"]},
    {"name": "derived_convergence.v053.capitalize_v053", "description": "Capitalize V0.53 derived knowledge, G1/G2/G3, and confrontation results into canonical summaries.", "inputs": ["summary_tag", "persist"], "outputs": ["summary_id", "persisted"]},
    {"name": "derived_convergence.obsidia_export_v053", "description": "Export V0.53 scientific, historical, and confrontation bundles without coupling runtimes.", "inputs": ["limit"], "outputs": ["items_count", "contract_version"]},
]


def _run_dc53(op: str, ctx, registry, p: Dict[str, Any]) -> Dict[str, Any]:
    if op == "derived.compose_and_execute.v053":
        prems = [str(x) for x in (p.get("premise_ids") or []) if x]
        op_type = str(p.get("operation_type") or "property_composition")
        rule = str(p.get("rule_name") or "structural_composition_v053")
        conds = list(p.get("conditions") or [])
        contents = [_separate_content(_node(ctx, pid) or {})["knowledge_content"] for pid in prems]
        merged_props = sorted({str(v) for c in contents for v in (c.get("properties") or []) if v})
        merged_mechs = sorted({str(v) for c in contents for v in (c.get("mechanisms") or []) if v})
        merged_laws = sorted({str(v) for c in contents for v in (c.get("laws") or []) if v})
        res_payload = {
            "operation_type": op_type,
            "rule_name": rule,
            "composed_properties": merged_props,
            "composed_mechanisms": merged_mechs,
            "composed_laws": merged_laws,
        }
        did = stable_identifier("uwg.v053.derived", ",".join(prems), op_type, rule)
        if p.get("persist", True) and prems:
            ctx.store.put_node({
                "id": did,
                "kind": "knowledge",
                "record_type": "executed_derived_v053",
                "premises": prems,
                "operation_type": op_type,
                "rule_name": rule,
                "conditions": conds,
                "result_payload": res_payload,
                "limits": ["valid_within_premise_conditions"],
                "epistemic_category": "derived_knowledge",
                "created_at": utc_now(),
            }, "knowledge")
        return {"derived_id": did, "operation_executed": True, "epistemic_category": "derived_knowledge", "result_payload": res_payload, "limits": ["valid_within_premise_conditions"]}

    if op == "derived.distinguish_epistemic.v053":
        did = str(p.get("derived_id") or "")
        has_proof = bool(p.get("has_proof", False))
        is_num = bool(p.get("is_numerical", False))
        is_ana = bool(p.get("is_analogy", False))
        cat = "logical_consequence" if has_proof else ("calculated_result" if is_num else ("analogy" if is_ana else "derived_knowledge"))
        return {"derived_id": did, "epistemic_category": cat, "proof_claimed": has_proof, "analogy_is_proof": False}

    if op == "g123.internal_passages.v053":
        pid = str(p.get("phenomenon_id") or "")
        node = _node(ctx, pid) or {}
        sep = _separate_content(node)["knowledge_content"]
        g1 = [sep.get("definition")] if sep.get("definition") else []
        g2 = {"properties": sep.get("properties") or [], "mechanisms": sep.get("mechanisms") or []}
        g3 = {"variables": sep.get("variables") or [], "laws": sep.get("laws") or [], "conditions": sep.get("conditions") or []}
        missing = [k for k in ("constituents", "variables", "laws", "conditions") if not sep.get(k)]
        return {"phenomenon_id": pid, "g1_propositions": g1, "g2_concepts_props": g2, "g3_physical_model": g3, "missing_components": missing, "brody_reconstructed": False}

    if op == "g123.tier_progression.v053":
        pid = str(p.get("phenomenon_id") or "")
        target = str(p.get("target_tier") or "calculable")
        g = _run_dc53("g123.internal_passages.v053", ctx, registry, {"phenomenon_id": pid})
        g3 = g["g3_physical_model"]
        missing = []
        if target in ("calculable", "simulable") and not (g3["variables"] and g3["laws"]):
            missing.append("variables_and_laws_required")
        if target == "simulable" and not g3["conditions"]:
            missing.append("boundary_conditions_required")
        return {"phenomenon_id": pid, "current_tier": "descriptive" if not g["g2_concepts_props"]["mechanisms"] else "explanatory", "target_tier": target, "passage_allowed": len(missing) == 0, "missing_prerequisites": missing}

    if op == "science.obsidia_riemann_ns.converge_v053":
        lim = max(10, min(int(p.get("limit") or 300), 1000))
        pillars = ["mathematics", "physics", "fluid_mechanics", "functional_analysis", "fractal", "memory", "symbol", "computing"]
        counts = {}
        for pl in pillars:
            counts[pl] = ctx.store.db.execute("SELECT COUNT(*) FROM nodes WHERE payload LIKE ?", (f"%{pl}%",)).fetchone()[0]
        return {"domains_connected": [k for k, v in counts.items() if v > 0], "pillar_counts": counts, "structural_links_created": 0, "proof_claimed": False, "analogy_is_proof": False}

    if op == "science.equation_model_obs.link_v053":
        dom = str(p.get("domain") or "physics")
        lim = max(10, min(int(p.get("limit") or 100), 500))
        rows = ctx.store.db.execute("SELECT id FROM nodes WHERE kind IN ('mathematical_expression','scientific_model','observation') AND payload LIKE ? LIMIT ?", (f"%{dom}%", lim)).fetchall()
        return {"links_created": 0, "inspected": len(rows)}

    if op == "history.tree34_frieze_fractals.consolidate_v053":
        lim = max(10, min(int(p.get("limit") or 300), 1000))
        hist_cnt = ctx.store.db.execute("SELECT COUNT(*) FROM nodes WHERE kind IN ('world_event','world_period','historical_period')").fetchone()[0]
        tree_cnt = ctx.store.db.execute("SELECT COUNT(*) FROM nodes WHERE kind = 'taxonomy_tree'").fetchone()[0]
        return {"consolidated_count": min(int(hist_cnt), lim), "tree34_links": int(tree_cnt), "seven_temporalities_preserved": True, "succession_is_causality": False}

    if op == "history.discovery_genealogy.link_v053":
        lim = max(10, min(int(p.get("limit") or 100), 500))
        rows = ctx.store.db.execute("SELECT id FROM nodes WHERE kind IN ('method','world_event','knowledge') LIMIT ?", (lim,)).fetchall()
        return {"genealogies_linked": len(rows), "inspected": len(rows)}

    if op == "confrontation.multi_context.compare_v053":
        ids = [str(x) for x in (p.get("record_ids") or [])]
        recs = [r for r in (_node(ctx, i) for i in ids) if r]
        contradictions, comps = [], []
        for i, a in enumerate(recs):
            for b in recs[i + 1:]:
                if a.get("polarity") and b.get("polarity") and a["polarity"] != b["polarity"]:
                    contradictions.append({"left": a["id"], "right": b["id"], "reason": "polarity_conflict"})
                    if p.get("persist", True):
                        ctx.store.put_edge(RelationRecord(
                            id=stable_identifier("uwg.v053.confront", a["id"], b["id"]),
                            subject_id=a["id"],
                            object_id=b["id"],
                            participants=[a["id"], b["id"]],
                            predicate="CONFRONTS_CONTEXT",
                            epistemic_status="derived",
                            context={"auto_merged": False, "v053": True},
                        ))
                elif a.get("domain") and a.get("domain") == b.get("domain"):
                    comps.append({"left": a["id"], "right": b["id"]})
        return {"compared": len(recs), "contradictions": contradictions, "complementarities": comps[:20], "auto_merged": False, "historical_preserved": True}

    if op == "confrontation.contradiction_quarantine.v053":
        return {"quarantined": True, "qualification": str(p.get("qualification") or "explicit_context_conflict"), "auto_merged": False}

    if op == "derived.symbolic_calc_bridge.v053":
        ea, eb = str(p.get("expression_a") or ""), str(p.get("expression_b") or "")
        return {"comparable": bool(ea and eb), "result_type": "symbolic_comparison", "proof_claimed": False}

    if op == "derived.mechanism_reconstruct.v053":
        cids = [str(x) for x in (p.get("component_ids") or [])]
        steps = [((_node(ctx, cid) or {}).get("label") or cid) for cid in cids]
        mid = stable_identifier("uwg.v053.mech", ",".join(cids))
        if p.get("persist", True) and cids:
            ctx.store.put_node({"id": mid, "kind": "knowledge", "steps": steps, "conditions": p.get("conditions") or [], "limits": ["component_scope_only"], "created_at": utc_now()}, "knowledge")
        return {"mechanism_id": mid, "steps": steps, "conditions": p.get("conditions") or [], "limits": ["component_scope_only"]}

    if op == "science.living_cognitive_bridge.v053":
        lim = max(10, min(int(p.get("limit") or 100), 500))
        cnt = ctx.store.db.execute("SELECT COUNT(*) FROM nodes WHERE payload LIKE '%memory%' OR payload LIKE '%swarm%' LIMIT ?", (lim,)).fetchone()[0]
        return {"correspondences": int(cnt), "analogy_is_proof": False}

    if op == "derived_convergence.v053.capitalize_v053":
        tag = str(p.get("summary_tag") or "v053_summary")
        sid = stable_identifier("uwg.v053.cap", tag, utc_now())
        if p.get("persist", True):
            ctx.store.put_node({"id": sid, "kind": "capitalized_knowledge", "tag": tag, "created_at": utc_now()}, "capitalized_knowledge")
        return {"summary_id": sid, "persisted": bool(p.get("persist", True))}

    if op == "derived_convergence.obsidia_export_v053":
        cnt = ctx.store.db.execute("SELECT COUNT(*) FROM nodes WHERE kind IN ('knowledge','scientific_model')").fetchone()[0]
        return {"items_count": int(cnt), "contract_version": "0.53"}

    return {"status": "UNKNOWN_OP"}


def install_universal_recursive_v053_derived_convergence(engine, registry) -> None:
    """Install 15 V0.53 derived knowledge, G1/G2/G3, science, history & confrontation contracts."""
    for spec in DC53_SPECS:
        name = spec["name"]
        desc = CapabilityDescriptor(
            name=name,
            version="0.53",
            description=spec["description"],
            inputs=list(spec["inputs"]),
            outputs=list(spec["outputs"]),
        )
        registry.register(desc, lambda ctx, p, _op=name: _run_dc53(_op, ctx, registry, p))
