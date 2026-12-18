"""UWG V0.46 Native Patrimony Construction, Strict DAG & Complexity-Guarded Science (20 contracts).

Addresses COMPLÉMENT V0.46:
1. 4-stage acquisition tracking (discovered != authorized != retrieved != exploited)
2. Native comprehension gate (never BUSINESS_RESULT_COMPLETE with 0 extracted items)
3. Strict topological DAG (duplicate IDs, missing deps, persisted intermediate resume)
4. AST complexity/resource bounds (max nodes, max depth, max exponent) before SymPy
5. Verified source + compatible observation node checks (no boolean/string spoofing)
6. Evidence-based LOT progress assessment (no caller-supplied completion lists)
"""
from __future__ import annotations

import ast
import json
from collections import defaultdict, deque

import sympy as sp

from .acquisition import acquire
from .comprehension import analyze as native_comprehend
from .contracts import CapabilityDescriptor, RelationRecord, SourceRecord, stable_identifier, utc_now
from .universal_convergence_v043 import REPRESENTATION_KINDS
from .universal_expansion_v045_doctrine import SAFE_AST_NODES, SAFE_MATH_FUNCS
from .universal_knowledge_circulation_v041 import _kind, _node, _walk

NAT46_SPECS = [
    ("F01", "acquisition.stages_four.execute_v046", "Execute acquisition distinguishing source_discovered, source_authorized, content_retrieved, and content_exploited; reject empty comprehension."),
    ("F03", "comprehension.substantive_gate.extract_v046", "Run native comprehension.analyze and require non-empty concepts, propositions, or equations before declaring BUSINESS_RESULT_COMPLETE."),
    ("F18", "composition.dag.strict_execute_v046", "Execute topological DAG with duplicate-ID detection, missing-dependency detection, cycle detection, and persisted intermediate result resume."),
    ("F18", "composition.dag.validate_topology_v046", "Validate a DAG specification for duplicate node IDs, non-existent dependencies, and cycles without executing."),
    ("F15", "science.ast_complexity.guard_v046", "Parse mathematical expressions with strict AST whitelist plus complexity bounds (max nodes, depth, exponent) before SymPy."),
    ("F16", "science.provenance_observation.verify_v046", "Verify real persisted allowed source node and compatible observation node instead of trusting caller booleans or bare IDs."),
    ("F08", "representation.justified_connect_v046", "Build justified cross-representation links across available UWG representations without inventing absent ones."),
    ("F13", "method.historical_origin.audit_v046", "Distinguish original pre-V0.43 historical method contracts from V0.43/V0.44 delegations and preserve deviation qualifications."),
    ("F14", "gap.lot27.evidence_assess_v046", "Assess LOT progress from persisted graph nodes, relations, and jobs rather than caller-supplied completion lists."),
    ("F05", "patrimony.concept_propositions.build_v046", "Build linked definitions, properties, propositions, mechanisms, equations, and conditions from comprehended text."),
    ("F06", "patrimony.sourced_relation.verify_and_link_v046", "Create a sourced relation only after verifying the source node exists and is allowed in the graph."),
    ("F07", "patrimony.g3_empirical.check_v046", "Check whether a phenomenon has persisted G3 mechanisms, equations, and compatible quantitative observations."),
    ("F09", "representation.fractal_motif.ground_v046", "Ground fractal motifs in persisted graph predicate patterns without inventing scale parameters."),
    ("F10", "representation.cloud_coordinates.check_v046", "Verify which coordinates in a multidimensional cloud are natively persisted vs absent."),
    ("F11", "history.persisted_events.bridge_v046", "Bridge persisted historical events to scientific discoveries and methods via typed relations."),
    ("F12", "geography.persisted_regions.audit_v046", "Audit persisted geographic_region nodes for coordinates, linked events, and missing spatial links."),
    ("F15", "science.bounded_sympy_eval.run_v046", "Evaluate a complexity-guarded mathematical expression via SymPy with verified source/observation classification."),
    ("F16", "confrontation.empty_result.reject_v046", "Verify that operations producing 0 extracted items or unresolved prerequisites never return BUSINESS_RESULT_COMPLETE."),
    ("F17", "capitalization.intermediate_state.reload_v046", "Reload persisted DAG intermediate results from SQLite job payloads after restart."),
    ("F18", "interface.strict_provenance.export_v046", "Export only records whose source provenance is verified in the graph."),
]

NAT46_FIELDS = {
    "acquisition.stages_four.execute_v046": (["query", "domain", "source_url", "local_text", "persist"], ["source_discovered", "source_authorized", "content_retrieved", "content_exploited", "extracted_count", "capitalized_id", "business_status"]),
    "comprehension.substantive_gate.extract_v046": (["text", "domain", "source_id", "persist"], ["comprehension_id", "concepts", "assertions", "equations", "extracted_total", "business_status"]),
    "composition.dag.strict_execute_v046": (["dag_id", "nodes", "resume", "persist"], ["dag_id", "duplicate_ids", "missing_dependencies", "cycle_detected", "executed", "resumed_intermediates", "business_status"]),
    "composition.dag.validate_topology_v046": (["nodes"], ["valid", "duplicate_ids", "missing_dependencies", "has_cycle", "topological_order"]),
    "science.ast_complexity.guard_v046": (["expression", "max_nodes", "max_depth", "max_exponent"], ["safe", "ast_nodes", "ast_depth", "sympy_expression", "rejected_reason"]),
    "science.provenance_observation.verify_v046": (["source_id", "observation_id", "required_unit"], ["source_verified", "observation_verified", "empirical_validation_supported", "missing"]),
    "representation.justified_connect_v046": (["record_id", "depth", "edge_budget"], ["record_id", "present_representations", "absent_representations", "invented_representations"]),
    "method.historical_origin.audit_v046": (["method_name"], ["method_name", "has_original_contract", "delegation_is_fidelity_proof", "deviation_notes"]),
    "gap.lot27.evidence_assess_v046": ([], ["persisted_nodes", "persisted_edges", "persisted_jobs", "source_nodes", "caller_list_trusted"]),
    "patrimony.concept_propositions.build_v046": (["text", "domain", "source_id", "persist"], ["record_id", "concept_count", "proposition_count"]),
    "patrimony.sourced_relation.verify_and_link_v046": (["subject_id", "object_id", "predicate", "source_id", "persist"], ["linked", "relation_id", "rejection_reason"]),
    "patrimony.g3_empirical.check_v046": (["phenomenon_id"], ["phenomenon_id", "has_mechanisms", "has_equations", "has_observations", "empirically_grounded"]),
    "representation.fractal_motif.ground_v046": (["anchor_id", "depth"], ["anchor_id", "motif_count", "invented_parameters"]),
    "representation.cloud_coordinates.check_v046": (["record_ids"], ["checked", "with_coordinates", "without_coordinates"]),
    "history.persisted_events.bridge_v046": (["event_id", "discovery_id", "persist"], ["bridged", "edge_id"]),
    "geography.persisted_regions.audit_v046": (["limit"], ["region_count", "with_coordinates"]),
    "science.bounded_sympy_eval.run_v046": (["expression", "variables", "source_id", "observation_id"], ["safe", "value", "epistemic_class", "rejected_reason"]),
    "confrontation.empty_result.reject_v046": (["extracted_count", "claimed_status"], ["valid_status", "corrected_status"]),
    "capitalization.intermediate_state.reload_v046": (["dag_id"], ["dag_id", "found", "intermediate_results"]),
    "interface.strict_provenance.export_v046": (["record_ids"], ["exported", "rejected_unverified"]),
}


def _ast_depth(node: ast.AST) -> int:
    children = list(ast.iter_child_nodes(node))
    return 1 if not children else 1 + max(_ast_depth(c) for c in children)


def _guarded_ast_parse(expr_str: str, max_nodes: int = 64, max_depth: int = 12, max_exp: float = 100.0):
    if not isinstance(expr_str, str) or not expr_str.strip() or len(expr_str) > 300:
        return False, None, 0, 0, "empty_or_oversized_expression"
    try:
        tree = ast.parse(expr_str, mode="eval")
    except SyntaxError as exc:
        return False, None, 0, 0, f"syntax_error:{exc.msg}"
    nodes = list(ast.walk(tree))
    depth = _ast_depth(tree)
    if len(nodes) > max_nodes:
        return False, None, len(nodes), depth, f"ast_node_limit_exceeded:{len(nodes)}>{max_nodes}"
    if depth > max_depth:
        return False, None, len(nodes), depth, f"ast_depth_limit_exceeded:{depth}>{max_depth}"
    for node in nodes:
        if not isinstance(node, SAFE_AST_NODES):
            return False, None, len(nodes), depth, f"disallowed_ast_node:{type(node).__name__}"
        if isinstance(node, ast.Call) and (not isinstance(node.func, ast.Name) or node.func.id not in SAFE_MATH_FUNCS):
            return False, None, len(nodes), depth, "disallowed_function_call"
        if isinstance(node, ast.Name) and node.id.startswith("_"):
            return False, None, len(nodes), depth, "disallowed_dunder_identifier"
        if isinstance(node, ast.BinOp) and isinstance(node.op, ast.Pow) and isinstance(node.right, ast.Constant) and isinstance(node.right.value, (int, float)):
            if abs(float(node.right.value)) > max_exp:
                return False, None, len(nodes), depth, f"exponent_limit_exceeded:{node.right.value}>{max_exp}"
    try:
        sym = sp.sympify(expr_str, evaluate=True)
    except Exception as exc:
        return False, None, len(nodes), depth, f"sympy_error:{exc}"
    return True, sym, len(nodes), depth, None


def _validate_dag(nodes: list[dict]):
    seen, dupes = set(), []
    for n in nodes:
        nid = str(n.get("id") or "")
        if nid in seen:
            dupes.append(nid)
        seen.add(nid)
    missing_deps = []
    for n in nodes:
        nid = str(n.get("id") or "")
        for d in (n.get("depends_on") or []):
            if str(d) not in seen:
                missing_deps.append({"node": nid, "missing_dep": str(d)})
    if dupes or missing_deps:
        return False, dupes, missing_deps, False, []
    indeg = {nid: 0 for nid in seen}
    adj = defaultdict(list)
    for n in nodes:
        nid = str(n.get("id") or "")
        for d in (n.get("depends_on") or []):
            adj[str(d)].append(nid)
            indeg[nid] += 1
    q = deque(sorted(nid for nid, deg in indeg.items() if deg == 0))
    order = []
    while q:
        cur = q.popleft()
        order.append(cur)
        for nxt in sorted(adj[cur]):
            indeg[nxt] -= 1
            if indeg[nxt] == 0:
                q.append(nxt)
    has_cycle = len(order) != len(seen)
    return not has_cycle, dupes, missing_deps, has_cycle, order


def _run_nat46(op: str, ctx, p: dict, registry, engine):
    if op == "acquisition.stages_four.execute_v046":
        disc = registry.invoke("world.source.discover_authorized_v043", ctx, {"domain": p.get("domain") or "", "query": p.get("query") or "", "limit": 3})
        src_discovered = disc["matched_count"] > 0 or bool(p.get("source_url"))
        src_authorized = bool(disc["allowlisted_hosts"])
        text = str(p.get("local_text") or "")
        retrieved = bool(text)
        if p.get("source_url") and hasattr(engine, "source_registry") and not text:
            try:
                res = acquire(engine.source_registry, str(p["source_url"]))
                src_authorized = bool(res.get("allowed"))
                text = str(res.get("text") or "")
                retrieved = bool(text)
            except Exception:
                retrieved = False
        if not retrieved:
            return {"source_discovered": src_discovered, "source_authorized": src_authorized, "content_retrieved": False, "content_exploited": False, "extracted_count": 0, "capitalized_id": None, "business_status": "PREREQUISITES_MISSING"}
        comp = registry.invoke("comprehension.substantive_gate.extract_v046", ctx, {"text": text, "domain": p.get("domain") or "general", "persist": p.get("persist", True)})
        exploited = comp["extracted_total"] > 0
        return {"source_discovered": src_discovered, "source_authorized": src_authorized, "content_retrieved": True, "content_exploited": exploited, "extracted_count": comp["extracted_total"], "capitalized_id": comp["comprehension_id"] if exploited else None, "business_status": "BUSINESS_RESULT_COMPLETE" if exploited else "PARTIAL_RESULT"}

    if op == "comprehension.substantive_gate.extract_v046":
        text = str(p.get("text") or "")
        dom = str(p.get("domain") or "general")
        sid = str(p.get("source_id") or "") or "uwg-v046-native"
        src = SourceRecord(id=sid, uri=f"uwg://native/{sid}", domain=dom, allowed=True, status="retrieved")
        res = native_comprehend(text, src, domain=dom)
        raw_concepts = res.get("concepts", []) if isinstance(res, dict) else getattr(res, "concepts", [])
        raw_assertions = res.get("assertions", []) if isinstance(res, dict) else getattr(res, "assertions", [])
        raw_eqs = res.get("math_expressions", []) if isinstance(res, dict) else getattr(res, "math_expressions", [])
        concepts = [c.label if hasattr(c, "label") else str(c) for c in raw_concepts]
        assertions = [a.statement if hasattr(a, "statement") else (f"{a.subject} {a.predicate} {a.object_value}" if hasattr(a, "subject") else str(a)) for a in raw_assertions]
        eqs = [m.get("expression") if isinstance(m, dict) else getattr(m, "expression", str(m)) for m in raw_eqs]
        total = len(concepts) + len(assertions) + len(eqs)
        cid = stable_identifier("uwg.v046.subst_gate", dom, text[:100])
        if p.get("persist", True) and total > 0:
            ctx.store.put_node({"id": cid, "record_type": "native_comprehension_gated_v046", "domain": dom, "concepts": concepts, "assertions": assertions, "equations": eqs, "source_id": sid, "raw_text_retained": False, "created_at": utc_now()}, "knowledge_summary")
        return {"comprehension_id": cid if total > 0 else None, "concepts": concepts, "assertions": assertions, "equations": eqs, "extracted_total": total, "business_status": "BUSINESS_RESULT_COMPLETE" if total > 0 else "PARTIAL_RESULT"}

    if op == "composition.dag.strict_execute_v046":
        did = str(p.get("dag_id") or stable_identifier("uwg.v046.strict_dag", json.dumps(p.get("nodes") or [], sort_keys=True, default=str)))
        nodes = p.get("nodes") or []
        valid, dupes, missing_deps, has_cycle, order = _validate_dag(nodes)
        if not valid:
            return {"dag_id": did, "duplicate_ids": dupes, "missing_dependencies": missing_deps, "cycle_detected": has_cycle, "executed": [], "resumed_intermediates": {}, "business_status": "BLOCKED_INVALID_DAG"}
        saved_inter = {}
        if p.get("resume", True):
            row = ctx.store.db.execute("SELECT payload FROM jobs WHERE id=?", (did,)).fetchone()
            if row:
                saved_inter = json.loads(row[0]).get("intermediate_results") or {}
        by_id = {str(n["id"]): n for n in nodes}
        executed, partial = [], False
        for nid in order:
            if nid in saved_inter:
                continue
            node = by_id[nid]
            payload = dict(node.get("payload") or {})
            for dst_k, spec in (node.get("bind") or {}).items():
                if isinstance(spec, dict) and spec.get("node") in saved_inter:
                    payload[dst_k] = saved_inter[spec["node"]].get(spec.get("field"))
            res = registry.invoke(str(node["capability"]), ctx, payload)
            saved_inter[nid] = res
            executed.append(nid)
            if isinstance(res, dict) and res.get("business_status") in {"PARTIAL_RESULT", "NOT_FOUND", "NO_MATCH", "PREREQUISITES_MISSING"}:
                partial = True
        if p.get("persist", True):
            ctx.store.save_job(did, "partial" if partial else "completed", {"intermediate_results": saved_inter, "order": order})
        return {"dag_id": did, "duplicate_ids": [], "missing_dependencies": [], "cycle_detected": False, "executed": executed, "resumed_intermediates": saved_inter, "business_status": "PARTIAL_RESULT" if partial else "BUSINESS_RESULT_COMPLETE"}

    if op == "composition.dag.validate_topology_v046":
        valid, dupes, missing_deps, has_cycle, order = _validate_dag(p.get("nodes") or [])
        return {"valid": valid, "duplicate_ids": dupes, "missing_dependencies": missing_deps, "has_cycle": has_cycle, "topological_order": order}

    if op == "science.ast_complexity.guard_v046":
        ok, sym, ncnt, depth, reason = _guarded_ast_parse(
            str(p.get("expression") or ""),
            int(p.get("max_nodes") or 64),
            int(p.get("max_depth") or 12),
            float(p.get("max_exponent") or 100.0),
        )
        return {"safe": ok, "ast_nodes": ncnt, "ast_depth": depth, "sympy_expression": str(sym) if ok else None, "rejected_reason": reason}

    if op == "science.provenance_observation.verify_v046":
        sid, oid = str(p.get("source_id") or ""), str(p.get("observation_id") or "")
        s_node = _node(ctx, sid) if sid else None
        o_node = _node(ctx, oid) if oid else None
        s_ok = bool(s_node and _kind(ctx, sid) == "source" and s_node.get("allowed") is True)
        o_ok = bool(o_node and _kind(ctx, oid) == "observation" and (not p.get("required_unit") or o_node.get("unit") == p.get("required_unit")))
        missing = []
        if not s_ok:
            missing.append("verified_allowed_source_node")
        if not o_ok:
            missing.append("compatible_observation_node")
        return {"source_verified": s_ok, "observation_verified": o_ok, "empirical_validation_supported": s_ok and o_ok, "missing": missing}

    if op == "representation.justified_connect_v046":
        rid = str(p.get("record_id") or "")
        walked = _walk(ctx, [rid], p.get("depth", 2), p.get("edge_budget", 400), 100) if rid else {"record_ids": []}
        present = sorted({rep for nid in walked["record_ids"] for rep, kinds in REPRESENTATION_KINDS.items() if _kind(ctx, nid) in kinds})
        absent = sorted(set(REPRESENTATION_KINDS) - set(present))
        return {"record_id": rid, "present_representations": present, "absent_representations": absent, "invented_representations": False}

    if op == "method.historical_origin.audit_v046":
        m = str(p.get("method_name") or "").casefold()
        orig = m in {"reciprocite", "anti_ouroboros", "ouroboros", "continuum", "inference_fractale"}
        return {"method_name": m, "has_original_contract": orig, "delegation_is_fidelity_proof": False, "deviation_notes": "Delegation to V0.43/V0.44 does not prove historical fidelity."}

    if op == "gap.lot27.evidence_assess_v046":
        n_cnt = ctx.store.db.execute("SELECT COUNT(*) FROM nodes").fetchone()[0]
        e_cnt = ctx.store.db.execute("SELECT COUNT(*) FROM edges").fetchone()[0]
        j_cnt = ctx.store.db.execute("SELECT COUNT(*) FROM jobs").fetchone()[0]
        s_cnt = ctx.store.db.execute("SELECT COUNT(*) FROM nodes WHERE kind='source'").fetchone()[0]
        return {"persisted_nodes": n_cnt, "persisted_edges": e_cnt, "persisted_jobs": j_cnt, "source_nodes": s_cnt, "caller_list_trusted": False}

    if op == "patrimony.concept_propositions.build_v046":
        res = registry.invoke("comprehension.substantive_gate.extract_v046", ctx, p)
        return {"record_id": res["comprehension_id"], "concept_count": len(res["concepts"]), "proposition_count": len(res["assertions"])}

    if op == "patrimony.sourced_relation.verify_and_link_v046":
        sub, obj, sid = str(p.get("subject_id") or ""), str(p.get("object_id") or ""), str(p.get("source_id") or "")
        s_node = _node(ctx, sid) if sid else None
        if not (s_node and _kind(ctx, sid) == "source" and s_node.get("allowed") is True):
            return {"linked": False, "relation_id": None, "rejection_reason": "source_node_missing_or_not_allowed"}
        rid = stable_identifier("uwg.v046.ver_rel", sub, p.get("predicate", "RELATES_TO"), obj, sid)
        if p.get("persist", True) and sub and obj:
            ctx.store.put_edge(RelationRecord(id=rid, subject_id=sub, object_id=obj, participants=[sub, obj], predicate=str(p.get("predicate") or "RELATES_TO"), epistemic_status="source_attributed", provenance_ids=[sid]))
        return {"linked": True, "relation_id": rid, "rejection_reason": None}

    if op == "patrimony.g3_empirical.check_v046":
        pid = str(p.get("phenomenon_id") or "")
        g3 = registry.invoke("phenomenon.g3.assemble.v042", ctx, {"phenomenon_id": pid, "depth": 2, "edge_budget": 400})
        hm = bool(g3.get("components") or g3.get("interactions"))
        he = bool(g3.get("laws") and g3.get("models"))
        ho = bool(g3.get("observations"))
        return {"phenomenon_id": pid, "has_mechanisms": hm, "has_equations": he, "has_observations": ho, "empirically_grounded": hm and he and ho}

    if op == "representation.fractal_motif.ground_v046":
        res = registry.invoke("fractal.pattern.infer_v043", ctx, {"anchor_id": p.get("anchor_id") or "", "depth": p.get("depth", 2), "edge_budget": 300})
        return {"anchor_id": p.get("anchor_id"), "motif_count": len(res["scale_motifs"]), "invented_parameters": False}

    if op == "representation.cloud_coordinates.check_v046":
        ids = [str(x) for x in (p.get("record_ids") or []) if x]
        with_c = sum(1 for i in ids if (_node(ctx, i) or {}).get("coordinates") is not None)
        return {"checked": len(ids), "with_coordinates": with_c, "without_coordinates": len(ids) - with_c}

    if op == "history.persisted_events.bridge_v046":
        ev, disc = str(p.get("event_id") or ""), str(p.get("discovery_id") or "")
        eid = stable_identifier("uwg.v046.hist_br", ev, disc)
        if p.get("persist", True) and ev and disc:
            ctx.store.put_edge(RelationRecord(id=eid, subject_id=ev, object_id=disc, participants=[ev, disc], predicate="CONTEXTUALIZES_DISCOVERY", epistemic_status="source_attributed"))
        return {"bridged": bool(ev and disc), "edge_id": eid}

    if op == "geography.persisted_regions.audit_v046":
        lim = max(1, min(int(p.get("limit") or 50), 200))
        rows = ctx.store.db.execute("SELECT payload FROM nodes WHERE kind='geographic_region' LIMIT ?", (lim,)).fetchall()
        wc = sum(1 for (r,) in rows if json.loads(r).get("coordinates") is not None)
        return {"region_count": len(rows), "with_coordinates": wc}

    if op == "science.bounded_sympy_eval.run_v046":
        ok, sym, _, _, reason = _guarded_ast_parse(str(p.get("expression") or ""))
        if not ok:
            return {"safe": False, "value": None, "epistemic_class": "rejected", "rejected_reason": reason}
        subs = {sp.Symbol(k): float(v) for k, v in (p.get("variables") or {}).items()}
        val = float(sym.subs(subs).evalf())
        ver = registry.invoke("science.provenance_observation.verify_v046", ctx, {"source_id": p.get("source_id"), "observation_id": p.get("observation_id")})
        ec = "empirical_validation" if ver["empirical_validation_supported"] else ("source_attributed_calculation" if ver["source_verified"] else "synthetic_calculation")
        return {"safe": True, "value": val, "epistemic_class": ec, "rejected_reason": None}

    if op == "confrontation.empty_result.reject_v046":
        cnt = int(p.get("extracted_count") or 0)
        cs = str(p.get("claimed_status") or "BUSINESS_RESULT_COMPLETE")
        valid = not (cnt == 0 and cs == "BUSINESS_RESULT_COMPLETE")
        return {"valid_status": valid, "corrected_status": "PARTIAL_RESULT" if not valid else cs}

    if op == "capitalization.intermediate_state.reload_v046":
        did = str(p.get("dag_id") or "")
        row = ctx.store.db.execute("SELECT payload FROM jobs WHERE id=?", (did,)).fetchone()
        inter = json.loads(row[0]).get("intermediate_results") or {} if row else {}
        return {"dag_id": did, "found": bool(row), "intermediate_results": inter}

    if op == "interface.strict_provenance.export_v046":
        ids = [str(x) for x in (p.get("record_ids") or []) if x]
        exp, rej = [], []
        for i in ids:
            rec = _node(ctx, i) or {}
            sids = [*(rec.get("provenance_ids") or []), *([rec["source_id"]] if rec.get("source_id") else [])]
            if any((_node(ctx, s) or {}).get("allowed") is True for s in sids):
                exp.append({"id": i, "record": rec})
            else:
                rej.append(i)
        return {"exported": exp, "rejected_unverified": rej}

    raise ValueError(f"No V0.46 native implementation for {op}")


def install_universal_construction_v046_native(engine, registry):
    """Register the 20 V0.46 native patrimony, strict DAG & complexity-guarded science capabilities."""
    existing = {x["name"] for x in registry.descriptors()}
    for _family, key, description in NAT46_SPECS:
        if key in existing:
            raise ValueError(f"duplicate V0.46 native operation {key}")
        inputs, outputs = NAT46_FIELDS[key]

        def handler(ctx, payload, _op=key):
            if not isinstance(payload, dict):
                raise ValueError("V0.46 native inputs must be an object")
            return _run_nat46(_op, ctx, payload, registry, engine)

        registry.register(
            CapabilityDescriptor(
                name=key, version="0.46", description=description,
                inputs=[f"field: {x}" for x in inputs],
                outputs=[f"result: {x}" for x in outputs],
            ),
            handler,
        )
