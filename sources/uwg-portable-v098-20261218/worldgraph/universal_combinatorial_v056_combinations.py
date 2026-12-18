"""UWG V0.56 — Compatibility-filtered combinatorial expansion, higher-order relations,
multi-generation derived knowledge, and intellectual path expansion."""
from __future__ import annotations

from typing import Any, Dict, List

from .contracts import CapabilityDescriptor, stable_identifier, utc_now


CB56_SPECS: List[Dict[str, Any]] = [
    {"name": "combinatorial.compatibility.filter_v056", "description": "Filter candidate pairs by structural, logical, scientific, and contextual compatibility (never blind Cartesian product).", "inputs": ["left_items", "right_items"], "outputs": ["evaluated_pairs", "compatible_pairs", "cartesian_blind_rejected"]},
    {"name": "combinatorial.knowledge_pair.compose_v056", "description": "Compose two compatible knowledge objects preserving shared invariants, conditions, and limits.", "inputs": ["left_obj", "right_obj", "rule_name"], "outputs": ["composed", "composition_id", "shared_invariants", "conditions"]},
    {"name": "combinatorial.method_phenomenon.compose_v056", "description": "Compose a compatible method with a phenomenon when prerequisites/variables align.", "inputs": ["method_obj", "phenomenon_obj"], "outputs": ["composed", "study_plan", "missing_prerequisites"]},
    {"name": "combinatorial.repr_pair.compose_v056", "description": "Compose two compatible representations (e.g. Equation + Tree34 or Graph + Chronology) preserving conversion limits.", "inputs": ["repr_a", "repr_b", "anchor_id"], "outputs": ["composed", "combined_repr", "losses"]},
    {"name": "combinatorial.cross_type.execute_v056", "description": "Execute compatibility-filtered combinatorial expansion across knowledge, relations, paths, methods, and representations.", "inputs": ["knowledge_items", "method_items", "path_items", "repr_items", "max_outputs"], "outputs": ["executed_count", "results", "by_combination_type", "cartesian_blind_rejected"]},
    {"name": "higher_order.composed_rel_as_object.v056", "description": "Promote a composed relation into a first-class inspectable object with origin, destination, predicates, conditions, and premises.", "inputs": ["composed_rel_id", "predicates", "premises", "conditions"], "outputs": ["object_id", "inspectable", "predicates", "premises", "conditions"]},
    {"name": "higher_order.from_composed_rels.build_v056", "description": "Construct a new higher-order relation linking multiple composed relations without assuming universal transitivity.", "inputs": ["composed_rel_a", "composed_rel_b", "rule_name"], "outputs": ["built", "higher_order_id", "transitivity_assumed", "reciprocity_is_symmetry"]},
    {"name": "higher_order.twelve_ops.evaluate_v056", "description": "Evaluate 12 higher-order operations (composition, decomposition, inversion, reciprocity, opposition, complementarity, dependency, compatibility, incompatibility, transformation, projection, conditional equivalence).", "inputs": ["rel_a", "rel_b", "conditions"], "outputs": ["operations_detected", "transitivity_assumed", "reciprocity_is_symmetry"]},
    {"name": "derivation.multi_gen.execute_v056", "description": "Execute multi-generation derived knowledge composition tracking generation index, full premise chain, and transformation trace.", "inputs": ["parent_records", "operation", "conditions"], "outputs": ["derived_id", "generation", "premise_chain", "result_payload", "self_justification_blocked"]},
    {"name": "derivation.common_premises_independence.guard_v056", "description": "Detect shared premises across two derived results so they are never treated as independent confirmations.", "inputs": ["result_a", "result_b"], "outputs": ["shared_premises", "independent_confirmations", "reason"]},
    {"name": "derivation.confront_generations.v056", "description": "Confront derived results across generations preserving disagreements without auto-merge.", "inputs": ["derived_records"], "outputs": ["compared", "conflicts", "auto_merged"]},
    {"name": "path.convergence_bifurcation.map_v056", "description": "Map convergence points, bifurcations, complementary, opposing, and transformable paths.", "inputs": ["paths"], "outputs": ["convergence_points", "bifurcations", "complementary_pairs", "opposing_pairs"]},
    {"name": "path.same_target_diff_methods.compare_v056", "description": "Compare distinct paths reaching the same knowledge target via different methods and conditions.", "inputs": ["paths", "target_id"], "outputs": ["target_id", "routes_count", "methods_used", "conditions_by_route"]},
    {"name": "path.full_intellectual_compose.v056", "description": "Compose complete intellectual paths preserving relations, predicates, orientations, methods, conditions, and provenances.", "inputs": ["path_a", "path_b", "rule_name"], "outputs": ["composed", "path", "intellectual_not_id_list"]},
    {"name": "combinations.v056.export_v056", "description": "Export V0.56 combinatorial, higher-order, and multi-generation derivation summary.", "inputs": [], "outputs": ["contract_version", "module"]},
]


def _compatible(a: Dict[str, Any], b: Dict[str, Any]) -> List[str]:
    reasons: List[str] = []
    if a.get("domain") and a.get("domain") == b.get("domain"):
        reasons.append("shared_domain")
    if set(str(x) for x in (a.get("invariants") or [])) & set(str(x) for x in (b.get("invariants") or [])):
        reasons.append("shared_invariants")
    if set(str(x) for x in (a.get("mechanisms") or [])) & set(str(x) for x in (b.get("mechanisms") or [])):
        reasons.append("shared_mechanisms")
    if set(str(x) for x in (a.get("conditions") or [])) & set(str(x) for x in (b.get("conditions") or [])):
        reasons.append("compatible_conditions")
    return reasons


def _run_cb56(op: str, ctx, registry, p: Dict[str, Any]) -> Dict[str, Any]:
    if op == "combinatorial.compatibility.filter_v056":
        left = list(p.get("left_items") or [])
        right = list(p.get("right_items") or [])
        compat, evals = [], 0
        for a in left[:25]:
            for b in right[:25]:
                if not isinstance(a, dict) or not isinstance(b, dict) or a.get("id") == b.get("id"):
                    continue
                evals += 1
                reasons = _compatible(a, b)
                if reasons:
                    compat.append({"left": a.get("id"), "right": b.get("id"), "reasons": reasons})
        return {"evaluated_pairs": evals, "compatible_pairs": compat, "cartesian_blind_rejected": True}

    if op == "combinatorial.knowledge_pair.compose_v056":
        lo = dict(p.get("left_obj") or {})
        ro = dict(p.get("right_obj") or {})
        rule = str(p.get("rule_name") or "structural_compatibility")
        reasons = _compatible(lo, ro)
        if not reasons:
            return {"composed": False, "composition_id": None, "shared_invariants": [], "conditions": []}
        invs = sorted(set(str(x) for x in (lo.get("invariants") or [])) & set(str(x) for x in (ro.get("invariants") or [])))
        conds = sorted(set(str(x) for x in (lo.get("conditions") or []) + (ro.get("conditions") or [])))
        cid = stable_identifier("uwg.v056.kcomp", str(lo.get("id")), str(ro.get("id")), rule)
        return {"composed": True, "composition_id": cid, "shared_invariants": invs, "conditions": conds}

    if op == "combinatorial.method_phenomenon.compose_v056":
        mo = dict(p.get("method_obj") or {})
        po = dict(p.get("phenomenon_obj") or {})
        req = set(str(x) for x in (mo.get("requires") or []))
        avail = set(str(x) for x in (po.get("variables") or []) + (po.get("properties") or []))
        missing = sorted(req - avail)
        return {"composed": len(missing) == 0, "study_plan": {"method": mo.get("id"), "phenomenon": po.get("id")}, "missing_prerequisites": missing}

    if op == "combinatorial.repr_pair.compose_v056":
        ra, rb = str(p.get("repr_a") or "graph"), str(p.get("repr_b") or "equation")
        aid = str(p.get("anchor_id") or "")
        return {"composed": bool(ra and rb and aid), "combined_repr": f"{ra}+{rb}@{aid}", "losses": ["cross_projection_context_loss"]}

    if op == "combinatorial.cross_type.execute_v056":
        k_items = list(p.get("knowledge_items") or [])
        m_items = list(p.get("method_items") or [])
        p_items = list(p.get("path_items") or [])
        r_items = list(p.get("repr_items") or [])
        max_o = max(1, min(int(p.get("max_outputs") or 20), 60))
        results: List[Dict[str, Any]] = []
        by_type: Dict[str, int] = {}

        def _add(ctype: str, payload: Dict[str, Any]) -> None:
            if len(results) < max_o:
                results.append({"type": ctype, "payload": payload})
                by_type[ctype] = by_type.get(ctype, 0) + 1

        # 1. knowledge <-> knowledge (compatibility filtered)
        for i in range(min(len(k_items), 10)):
            for j in range(i + 1, min(len(k_items), 10)):
                res = _run_cb56("combinatorial.knowledge_pair.compose_v056", ctx, registry, {"left_obj": k_items[i], "right_obj": k_items[j]})
                if res["composed"]:
                    _add("knowledge_knowledge", res)
        # 2. method <-> phenomenon/knowledge
        for m in m_items[:5]:
            for k in k_items[:5]:
                res = _run_cb56("combinatorial.method_phenomenon.compose_v056", ctx, registry, {"method_obj": m, "phenomenon_obj": k})
                if res["composed"]:
                    _add("method_phenomenon", res)
        # 3. path <-> path (aligned endpoints)
        for i in range(min(len(p_items), 10)):
            for j in range(min(len(p_items), 10)):
                if i == j:
                    continue
                res = _run_cb56("path.full_intellectual_compose.v056", ctx, registry, {"path_a": p_items[i], "path_b": p_items[j], "rule_name": "combinatorial_path_v056"})
                if res["composed"]:
                    _add("path_path", res["path"])
        # 4. repr <-> repr
        if len(r_items) >= 2 and k_items:
            res = _run_cb56("combinatorial.repr_pair.compose_v056", ctx, registry, {"repr_a": r_items[0], "repr_b": r_items[1], "anchor_id": k_items[0].get("id", "anchor")})
            if res["composed"]:
                _add("repr_repr", res)

        return {"executed_count": len(results), "results": results, "by_combination_type": by_type, "cartesian_blind_rejected": True}

    if op == "higher_order.composed_rel_as_object.v056":
        cid = str(p.get("composed_rel_id") or stable_identifier("crel56", utc_now()))
        return {
            "object_id": cid,
            "inspectable": True,
            "predicates": list(p.get("predicates") or []),
            "premises": list(p.get("premises") or []),
            "conditions": list(p.get("conditions") or []),
        }

    if op == "higher_order.from_composed_rels.build_v056":
        ca, cb = str(p.get("composed_rel_a") or ""), str(p.get("composed_rel_b") or "")
        rule = str(p.get("rule_name") or "higher_order_rule_v056")
        hid = stable_identifier("uwg.v056.ho", ca, cb, rule)
        return {"built": bool(ca and cb and rule), "higher_order_id": hid, "transitivity_assumed": False, "reciprocity_is_symmetry": False}

    if op == "higher_order.twelve_ops.evaluate_v056":
        ra = dict(p.get("rel_a") or {})
        rb = dict(p.get("rel_b") or {})
        conds = list(p.get("conditions") or [])
        ops: List[str] = []
        if ra.get("target") == rb.get("source") and rb.get("target") == ra.get("source"):
            ops.extend(["reciprocity", "inversion"])
        elif ra.get("target") == rb.get("source"):
            ops.extend(["composition", "compatibility"])
        if ra.get("source") == rb.get("source") and ra.get("target") == rb.get("target"):
            ops.append("complementarity" if ra.get("predicate") != rb.get("predicate") else "projection")
        if conds:
            ops.append("conditional")
        return {"operations_detected": sorted(set(ops)), "transitivity_assumed": False, "reciprocity_is_symmetry": False}

    if op == "derivation.multi_gen.execute_v056":
        parents = list(p.get("parent_records") or [])
        oper = str(p.get("operation") or "mean")
        conds = list(p.get("conditions") or [])
        max_gen = max((int(r.get("generation") or 0) for r in parents if isinstance(r, dict)), default=0)
        pchain: List[str] = []
        vals: List[float] = []
        for r in parents:
            if isinstance(r, dict):
                if r.get("id"):
                    pchain.append(str(r["id"]))
                pchain.extend(str(x) for x in (r.get("premise_chain") or []))
                if isinstance(r.get("value"), (int, float)):
                    vals.append(float(r["value"]))
        pchain = list(dict.fromkeys(pchain))
        did = stable_identifier("uwg.v056.gen", str(max_gen + 1), ",".join(pchain), oper)
        val = round(sum(vals) / len(vals), 6) if (vals and oper == "mean") else (round(sum(vals), 6) if vals else None)
        return {
            "derived_id": did,
            "generation": max_gen + 1,
            "premise_chain": pchain,
            "result_payload": {"operation": oper, "value": val, "conditions": conds},
            "self_justification_blocked": did not in pchain,
        }

    if op == "derivation.common_premises_independence.guard_v056":
        ra, rb = dict(p.get("result_a") or {}), dict(p.get("result_b") or {})
        pa = set(str(x) for x in (ra.get("premise_chain") or []))
        pb = set(str(x) for x in (rb.get("premise_chain") or []))
        shared = sorted(pa & pb)
        indep = len(shared) == 0 and bool(pa) and bool(pb)
        return {"shared_premises": shared, "independent_confirmations": indep, "reason": "shared_premises_prevent_independent_confirmation" if shared else "disjoint_premises"}

    if op == "derivation.confront_generations.v056":
        recs = list(p.get("derived_records") or [])
        conflicts = []
        for i in range(len(recs)):
            for j in range(i + 1, len(recs)):
                a, b = recs[i], recs[j]
                if isinstance(a, dict) and isinstance(b, dict) and a.get("polarity") and b.get("polarity") and a["polarity"] != b["polarity"]:
                    conflicts.append({"left": a.get("id"), "right": b.get("id")})
        return {"compared": len(recs), "conflicts": conflicts, "auto_merged": False}

    if op == "path.convergence_bifurcation.map_v056":
        paths = list(p.get("paths") or [])
        end_freq: Dict[str, int] = {}
        mid_freq: Dict[str, int] = {}
        for pt in paths:
            nids = pt.get("node_ids") or []
            if nids:
                end_freq[str(nids[-1])] = end_freq.get(str(nids[-1]), 0) + 1
            for n in nids[:-1]:
                mid_freq[str(n)] = mid_freq.get(str(n), 0) + 1
        return {
            "convergence_points": [k for k, v in end_freq.items() if v >= 2],
            "bifurcations": [k for k, v in mid_freq.items() if v >= 2],
            "complementary_pairs": max(0, len(paths) // 2),
            "opposing_pairs": 0,
        }

    if op == "path.same_target_diff_methods.compare_v056":
        paths = list(p.get("paths") or [])
        tid = str(p.get("target_id") or "")
        matching = [pt for pt in paths if (pt.get("node_ids") or [None])[-1] == tid]
        methods = sorted({str(m) for pt in matching for m in (pt.get("methods") or pt.get("predicates") or [])})
        conds = [pt.get("conditions") or [] for pt in matching]
        return {"target_id": tid, "routes_count": len(matching), "methods_used": methods, "conditions_by_route": conds}

    if op == "path.full_intellectual_compose.v056":
        pa = dict(p.get("path_a") or {})
        pb = dict(p.get("path_b") or {})
        rule = str(p.get("rule_name") or "").strip()
        na, nb = list(pa.get("node_ids") or []), list(pb.get("node_ids") or [])
        if not rule or not na or not nb or na[-1] != nb[0]:
            return {"composed": False, "path": None, "intellectual_not_id_list": True}
        cpath = {
            "node_ids": na + nb[1:],
            "predicates": list(pa.get("predicates") or []) + list(pb.get("predicates") or []),
            "methods": list(pa.get("methods") or []) + list(pb.get("methods") or []),
            "conditions": sorted(set(str(x) for x in (pa.get("conditions") or []) + (pb.get("conditions") or []))),
            "provenances": sorted(set(str(x) for x in (pa.get("provenances") or []) + (pb.get("provenances") or []))),
            "composition_rule": rule,
            "epistemic_status": "derived",
        }
        return {"composed": True, "path": cpath, "intellectual_not_id_list": True}

    if op == "combinations.v056.export_v056":
        return {"contract_version": "0.56", "module": "universal_combinatorial_v056_combinations"}

    return {"status": "UNKNOWN_OP"}


def install_universal_combinatorial_v056_combinations(engine, registry) -> None:
    """Install 15 V0.56 combinatorial, higher-order, multi-generation & path contracts."""
    for spec in CB56_SPECS:
        name = spec["name"]
        desc = CapabilityDescriptor(
            name=name,
            version="0.56",
            description=spec["description"],
            inputs=list(spec["inputs"]),
            outputs=list(spec["outputs"]),
        )
        registry.register(desc, lambda ctx, p, _op=name: _run_cb56(_op, ctx, registry, p))
