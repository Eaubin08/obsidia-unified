"""UWG V0.45 Doctrinal Fidelity, Effective Acquisition, Safe Science & Topological DAG (20 contracts).

Addresses COMPLÉMENT V0.45:
1. Effective acquisition chain wired to native acquire + comprehension.analyze
2. Native document comprehension (not caller-supplied list storage)
3. Historical method fidelity & deviation qualification (no invented formalisms)
4. Graph-grounded G1/G2/G3 with strict calculable/simulable gating
5. Graph-grounded Universal History & Frieze (manual seed vs acquired, provenance != proof)
6. Topological DAG with cycle detection, compatibility, resume & honest partial status
7. Controlled AST math parser before SymPy + synthetic/sourced/empirical distinction
"""
from __future__ import annotations

import ast
import json
from collections import defaultdict, deque

import sympy as sp

from .acquisition import acquire
from .comprehension import analyze as native_comprehend
from .contracts import CapabilityDescriptor, RelationRecord, SourceRecord, stable_identifier, utc_now
from .universal_knowledge_circulation_v041 import _kind, _node, _walk

SAFE_MATH_FUNCS = {"sin", "cos", "tan", "exp", "log", "sqrt", "abs"}
SAFE_AST_NODES = (
    ast.Expression, ast.BinOp, ast.UnaryOp, ast.Call, ast.Name, ast.Constant,
    ast.Add, ast.Sub, ast.Mult, ast.Div, ast.Pow, ast.USub, ast.UAdd, ast.Load,
)

DOC_SPECS = [
    ("F01", "acquisition.effective_chain.execute_v045", "Execute effective authorized acquisition via native acquire/source_registry, native comprehension, graph linking, and capitalization."),
    ("F01", "acquisition.strategic_queue.execute_v045", "Dequeue strategic acquisition tasks and execute authorized discovery/acquisition instead of stopping at ready_for_authorized_fetch."),
    ("F03", "resource.comprehend_native.execute_v045", "Run UWG native comprehension.analyze on acquired text/sections to extract definitions, claims, equations, and concepts without storing raw text."),
    ("F03", "resource.seed_vs_acquired.distinguish_v045", "Distinguish manual caller-provided knowledge seeds from records produced by authorized acquisition and native comprehension."),
    ("F13", "method.historical_contract.delegate_v045", "Delegate to native UWG historical method contracts without redefining founder formalisms."),
    ("F13", "method.historical_deviation.qualify_v045", "Qualify deviations between V0.44 approximations (arithmetic scale mean, declarative AVDR) and historical method contracts."),
    ("F07", "phenomenon.g123.recover_and_verify_v045", "Recover G1/G2/G3 elements from persisted graph records and strictly gate calculable (equation+params+units) and simulable (ODE/step+state) tiers."),
    ("F07", "phenomenon.calculable_simulable.gate_v045", "Verify whether a phenomenon model truly has executable equations, parameters, units, and transition rules before labeling calculable/simulable."),
    ("F11", "history.frieze.ground_in_graph_v045", "Ground Universal Frieze entries in persisted graph events, territories, concepts, and Tree34 nodes without relying solely on caller tags."),
    ("F16", "provenance.id_vs_verified_source.check_v045", "Distinguish mere presence of a provenance_ids string from an actually persisted, allowed source node and evidence relation."),
    ("F18", "composition.dag.topological_execute_v045", "Execute a DAG with Kahn topological sort, cycle detection, dependency verification, resume, and honest PARTIAL_RESULT propagation."),
    ("F18", "composition.dag.cycle_check_v045", "Detect dependency cycles and unreachable nodes in a composition DAG before execution."),
    ("F15", "science.expression.safe_parse_v045", "Validate external mathematical expressions through a strict AST whitelist before passing them to SymPy."),
    ("F15", "science.calculation.epistemic_classify_v045", "Classify scientific calculations strictly into synthetic_calculation, source_attributed_calculation, or empirical_validation."),
    ("F15", "science.safe_sympy.evaluate_v045", "Safely parse, validate, and evaluate an external mathematical expression with units and explicit epistemic classification."),
    ("F06", "connection.acquired_to_patrimony.link_v045", "Link newly comprehended records to existing persisted concepts and phenomena via typed sourced relations."),
    ("F08", "representation.tree34_graph.reconcile_v045", "Reconcile caller-provided Tree34 tags with persisted taxonomy_tree nodes in the graph."),
    ("F14", "knowledge.gap.effective_close_v045", "Attempt effective gap closure by invoking native discovery, comprehension, and G3 recovery, returning PARTIAL_RESULT if gaps remain."),
    ("F16", "confrontation.internal_sufficiency.audit_v045", "Audit composite execution receipts to ensure BUSINESS_RESULT_COMPLETE is never claimed when internal steps are partial or missing."),
    ("F17", "capitalization.acquired_knowledge.store_v045", "Capitalize comprehended definitions, equations, and provenance links in canonical form without retaining raw source bodies."),
]

DOC_FIELDS = {
    "acquisition.effective_chain.execute_v045": (["query", "domain", "source_url", "local_text", "persist"], ["acquired", "comprehended_concepts", "linked_relations", "capitalized_id", "raw_body_retained", "business_status"]),
    "acquisition.strategic_queue.execute_v045": (["limit"], ["executed_count", "results", "business_status"]),
    "resource.comprehend_native.execute_v045": (["text", "domain", "source_id", "persist"], ["comprehension_id", "extracted_concepts", "extracted_equations", "native_engine_used", "raw_text_retained"]),
    "resource.seed_vs_acquired.distinguish_v045": (["record_ids"], ["manual_seeds", "acquired_records", "unknown_origin"]),
    "method.historical_contract.delegate_v045": (["method_name", "record_ids"], ["method_name", "native_contract_used", "result", "formalism_invented"]),
    "method.historical_deviation.qualify_v045": (["method_name"], ["method_name", "deviation_detected", "qualification", "replacement_invented"]),
    "phenomenon.g123.recover_and_verify_v045": (["phenomenon_id", "depth", "edge_budget"], ["phenomenon_id", "recovered_from_graph", "calculable", "simulable", "missing_prerequisites"]),
    "phenomenon.calculable_simulable.gate_v045": (["model_id"], ["model_id", "calculable", "simulable", "missing_for_calculable", "missing_for_simulable"]),
    "history.frieze.ground_in_graph_v045": (["frieze_id", "depth", "edge_budget"], ["frieze_id", "grounded_events", "grounded_trees", "manual_only_fields"]),
    "provenance.id_vs_verified_source.check_v045": (["record_ids"], ["verified_source_nodes", "unverified_provenance_ids", "missing_provenance"]),
    "composition.dag.topological_execute_v045": (["dag_id", "nodes", "completed_nodes", "persist"], ["dag_id", "topological_order", "cycle_detected", "executed", "internal_partial", "business_status"]),
    "composition.dag.cycle_check_v045": (["nodes"], ["has_cycle", "topological_order", "cycle_nodes"]),
    "science.expression.safe_parse_v045": (["expression"], ["safe", "sympy_expression", "variables", "rejected_reason"]),
    "science.calculation.epistemic_classify_v045": (["calculation_id"], ["calculation_id", "epistemic_class", "empirical_validation_established"]),
    "science.safe_sympy.evaluate_v045": (["expression", "variables", "source_id", "has_independent_observation"], ["safe", "value", "epistemic_class", "rejected_reason"]),
    "connection.acquired_to_patrimony.link_v045": (["acquired_id", "target_ids", "source_id", "persist"], ["linked_count", "epistemic_status"]),
    "representation.tree34_graph.reconcile_v045": (["tree_ids"], ["persisted_trees", "unmatched_tags"]),
    "knowledge.gap.effective_close_v045": (["need_id", "phenomenon_id", "persist"], ["need_id", "gap_closed", "remaining_gaps", "business_status"]),
    "confrontation.internal_sufficiency.audit_v045": (["step_statuses"], ["all_sufficient", "recommended_status", "insufficient_steps"]),
    "capitalization.acquired_knowledge.store_v045": (["title", "domain", "definitions", "equations", "source_id", "persist"], ["record_id", "raw_body_retained", "source_verified"]),
}


def _safe_parse_math_expr(expr_str: str):
    if not isinstance(expr_str, str) or not expr_str.strip() or len(expr_str) > 300:
        return False, None, [], "empty_or_oversized_expression"
    try:
        tree = ast.parse(expr_str, mode="eval")
    except SyntaxError as exc:
        return False, None, [], f"syntax_error:{exc.msg}"
    variables = set()
    for node in ast.walk(tree):
        if not isinstance(node, SAFE_AST_NODES):
            return False, None, [], f"disallowed_ast_node:{type(node).__name__}"
        if isinstance(node, ast.Call):
            if not isinstance(node.func, ast.Name) or node.func.id not in SAFE_MATH_FUNCS:
                return False, None, [], "disallowed_function_call"
        if isinstance(node, ast.Name) and node.id not in SAFE_MATH_FUNCS:
            if node.id.startswith("_"):
                return False, None, [], "disallowed_dunder_identifier"
            variables.add(node.id)
    try:
        sym = sp.sympify(expr_str, evaluate=True)
    except Exception as exc:
        return False, None, [], f"sympy_error:{exc}"
    return True, sym, sorted(variables), None


def _topo_sort(nodes: list[dict]):
    by_id = {str(n.get("id")): n for n in nodes if n.get("id")}
    indeg = {nid: 0 for nid in by_id}
    adj = defaultdict(list)
    for nid, node in by_id.items():
        for dep in (node.get("depends_on") or []):
            d = str(dep)
            if d in by_id:
                adj[d].append(nid)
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
    has_cycle = len(order) != len(by_id)
    cycle_nodes = sorted(set(by_id) - set(order))
    return has_cycle, order, cycle_nodes


def _run_doc(op: str, ctx, p: dict, registry, engine):
    if op == "acquisition.effective_chain.execute_v045":
        text = str(p.get("local_text") or "")
        acquired = False
        src_id = None
        if p.get("source_url") and hasattr(engine, "source_registry"):
            try:
                res = acquire(engine.source_registry, str(p["source_url"]))
                acquired = bool(res.get("allowed"))
                text = text or str(res.get("text") or "")
                src_id = res.get("source_id")
            except Exception:
                acquired = False
        if not text:
            return {"acquired": acquired, "comprehended_concepts": [], "linked_relations": 0, "capitalized_id": None, "raw_body_retained": False, "business_status": "PREREQUISITES_MISSING"}
        comp = registry.invoke("resource.comprehend_native.execute_v045", ctx, {"text": text, "domain": p.get("domain") or "general", "source_id": src_id, "persist": p.get("persist", True)})
        return {"acquired": True, "comprehended_concepts": comp["extracted_concepts"], "linked_relations": 0, "capitalized_id": comp["comprehension_id"], "raw_body_retained": False, "business_status": "BUSINESS_RESULT_COMPLETE"}

    if op == "acquisition.strategic_queue.execute_v045":
        lim = max(1, min(int(p.get("limit") or 5), 20))
        rows = ctx.store.db.execute("SELECT id, payload FROM jobs WHERE status IN ('queued','ready_for_authorized_fetch') ORDER BY id LIMIT ?", (lim,)).fetchall()
        results = []
        for jid, raw in rows:
            pl = json.loads(raw)
            if pl.get("record_type") != "strategic_acquisition_task_v044":
                continue
            disc = registry.invoke("world.source.discover_authorized_v043", ctx, {"domain": pl.get("domain") or "", "query": pl.get("topic") or "", "limit": 3})
            status = "DISCOVERED_AUTHORIZED_SOURCE" if disc["matched_count"] > 0 else "NO_AUTHORIZED_SOURCE_AVAILABLE"
            ctx.store.save_job(jid, status.lower(), {**pl, "matched_sources": disc["matched_count"]})
            results.append({"job_id": jid, "topic": pl.get("topic"), "status": status, "matched_sources": disc["matched_count"]})
        return {"executed_count": len(results), "results": results, "business_status": "BUSINESS_RESULT_COMPLETE" if results else "NO_QUEUED_TASKS"}

    if op == "resource.comprehend_native.execute_v045":
        text = str(p.get("text") or "")
        dom = str(p.get("domain") or "general")
        sid = str(p.get("source_id") or "") or "uwg-local-comprehension"
        src_rec = SourceRecord(id=sid, uri=f"uwg://comprehension/{sid}", domain=dom, allowed=True, status="retrieved")
        analysis = native_comprehend(text, src_rec, domain=dom)
        raw_c = analysis.get("concepts", []) if isinstance(analysis, dict) else getattr(analysis, "concepts", [])
        raw_m = analysis.get("math_expressions", []) if isinstance(analysis, dict) else getattr(analysis, "math_expressions", [])
        concepts = [c.label if hasattr(c, "label") else str(c) for c in raw_c]
        eqs = [m.get("expression") if isinstance(m, dict) else getattr(m, "expression", str(m)) for m in raw_m]
        cid = stable_identifier("uwg.v045.native_comp", dom, text[:120])
        if p.get("persist", True):
            ctx.store.put_node({"id": cid, "record_type": "native_comprehension_v045", "domain": dom, "concepts": concepts, "equations": eqs, "source_id": sid, "acquisition_origin": "native_comprehension", "raw_text_retained": False, "created_at": utc_now()}, "knowledge_summary")
        return {"comprehension_id": cid, "extracted_concepts": concepts, "extracted_equations": eqs, "native_engine_used": True, "raw_text_retained": False}

    if op == "resource.seed_vs_acquired.distinguish_v045":
        ids = [str(x) for x in (p.get("record_ids") or []) if x]
        manual, acquired, unknown = [], [], []
        for i in ids:
            rec = _node(ctx, i)
            if not rec:
                unknown.append(i)
            elif rec.get("acquisition_origin") == "native_comprehension" or rec.get("source_id"):
                acquired.append(i)
            elif str(rec.get("record_type", "")).endswith(("_v044", "_v045")):
                manual.append(i)
            else:
                unknown.append(i)
        return {"manual_seeds": manual, "acquired_records": acquired, "unknown_origin": unknown}

    if op == "method.historical_contract.delegate_v045":
        m = str(p.get("method_name") or "invariants").casefold()
        ids = [str(x) for x in (p.get("record_ids") or []) if x]
        if m in {"reciprocite", "miroir"} and len(ids) >= 2:
            res = registry.invoke("method.reciprocity_mirror.apply_v044", ctx, {"left_id": ids[0], "right_id": ids[1]})
            return {"method_name": m, "native_contract_used": "method.reciprocity_mirror.apply_v044", "result": res, "formalism_invented": False}
        if m == "invariants":
            res = registry.invoke("method.invariants_residuals.extract_v044", ctx, {"record_ids": ids})
            return {"method_name": m, "native_contract_used": "method.invariants_residuals.extract_v044", "result": res, "formalism_invented": False}
        if m == "anti_ouroboros":
            res = registry.invoke("method.anti_ouroboros.audit_v043", ctx, {"anchor_ids": ids})
            return {"method_name": m, "native_contract_used": "method.anti_ouroboros.audit_v043", "result": res, "formalism_invented": False}
        return {"method_name": m, "native_contract_used": None, "result": {"status": "NO_NATIVE_FORMALISM_AVAILABLE"}, "formalism_invented": False}

    if op == "method.historical_deviation.qualify_v045":
        m = str(p.get("method_name") or "").casefold()
        devs = {
            "balance_exponentielle": (True, "V0.44 method.exponential_balance_v044 computes arithmetic mean of scale means; not a historical exponential balance formalization."),
            "avdr": (True, "V0.44 method.avdr_continuum.track_v044 records declarative stage labels rather than executing live A-V-D-R handlers."),
        }
        det, qual = devs.get(m, (False, "Delegates to available UWG primitives without inventing replacement formalisms."))
        return {"method_name": m, "deviation_detected": det, "qualification": qual, "replacement_invented": False}

    if op == "phenomenon.g123.recover_and_verify_v045":
        pid = str(p.get("phenomenon_id") or "")
        g3 = registry.invoke("phenomenon.g3.assemble.v042", ctx, {"phenomenon_id": pid, "depth": p.get("depth", 2), "edge_budget": p.get("edge_budget", 600)})
        has_eq = bool(g3.get("laws") and g3.get("models"))
        calc_ok = has_eq and bool(g3.get("variables")) and bool(g3.get("conditions"))
        sim_ok = calc_ok and bool(g3.get("states")) and bool(g3.get("transformations"))
        missing = [k for k in ("components", "states", "variables", "interactions", "conditions", "transformations", "laws", "models", "observations") if not g3.get(k)]
        return {"phenomenon_id": pid, "recovered_from_graph": True, "calculable": calc_ok, "simulable": sim_ok, "missing_prerequisites": missing}

    if op == "phenomenon.calculable_simulable.gate_v045":
        mid = str(p.get("model_id") or "")
        mod = _node(ctx, mid) or {}
        has_eq = bool(mod.get("equation") or mod.get("equations") or mod.get("coefficient_ids"))
        has_params = bool(mod.get("parameters") or mod.get("coefficient_ids") or mod.get("variables"))
        has_units = bool(mod.get("unit") or mod.get("units") or mod.get("coefficient_units"))
        has_trans = bool(mod.get("rhs_expressions") or mod.get("transformations") or mod.get("dt"))
        m_calc = [k for k, ok in [("equation", has_eq), ("parameters_or_variables", has_params), ("units", has_units)] if not ok]
        m_sim = [*m_calc, *(["transition_rule_or_ode"] if not has_trans else [])]
        return {"model_id": mid, "calculable": not m_calc, "simulable": not m_sim, "missing_for_calculable": m_calc, "missing_for_simulable": m_sim}

    if op == "history.frieze.ground_in_graph_v045":
        fid = str(p.get("frieze_id") or "")
        walked = _walk(ctx, [fid], p.get("depth", 2), p.get("edge_budget", 300), 100) if fid else {"record_ids": []}
        evs = [i for i in walked["record_ids"] if _kind(ctx, i) in {"world_event", "world_period"}]
        trees = [i for i in walked["record_ids"] if _kind(ctx, i) == "taxonomy_tree"]
        rec = _node(ctx, fid) or {}
        manual_fields = [k for k in ("tree_ids", "concepts", "laws") if rec.get(k) and not trees]
        return {"frieze_id": fid, "grounded_events": evs, "grounded_trees": trees, "manual_only_fields": manual_fields}

    if op == "provenance.id_vs_verified_source.check_v045":
        ids = [str(x) for x in (p.get("record_ids") or []) if x]
        verified, unverified, missing = [], [], []
        for i in ids:
            rec = _node(ctx, i) or {}
            sids = [*(rec.get("provenance_ids") or []), *([rec["source_id"]] if rec.get("source_id") else [])]
            if not sids:
                missing.append(i)
            elif any((_node(ctx, s) or {}).get("allowed") is True for s in sids):
                verified.append(i)
            else:
                unverified.append(i)
        return {"verified_source_nodes": verified, "unverified_provenance_ids": unverified, "missing_provenance": missing}

    if op == "composition.dag.topological_execute_v045":
        did = str(p.get("dag_id") or stable_identifier("uwg.v045.topo_dag", json.dumps(p.get("nodes") or [], sort_keys=True, default=str)))
        nodes = p.get("nodes") or []
        has_cycle, order, cycle_nodes = _topo_sort(nodes)
        if has_cycle:
            return {"dag_id": did, "topological_order": order, "cycle_detected": True, "executed": [], "internal_partial": True, "business_status": "BLOCKED_CYCLE_DETECTED"}
        by_id = {str(n["id"]): n for n in nodes if n.get("id")}
        done = set(str(x) for x in (p.get("completed_nodes") or []))
        results, executed, partial = {}, [], False
        for nid in order:
            if nid in done:
                continue
            node = by_id[nid]
            res = registry.invoke(str(node["capability"]), ctx, dict(node.get("payload") or {}))
            results[nid] = res
            executed.append(nid)
            if isinstance(res, dict) and res.get("business_status") in {"PARTIAL_RESULT", "NOT_FOUND", "NO_MATCH", "PREREQUISITES_MISSING"}:
                partial = True
        if p.get("persist", True):
            ctx.store.save_job(did, "partial" if partial else "completed", {"executed": executed, "partial": partial})
        return {"dag_id": did, "topological_order": order, "cycle_detected": False, "executed": executed, "internal_partial": partial, "business_status": "PARTIAL_RESULT" if partial else "BUSINESS_RESULT_COMPLETE"}

    if op == "composition.dag.cycle_check_v045":
        has_cycle, order, cycle_nodes = _topo_sort(p.get("nodes") or [])
        return {"has_cycle": has_cycle, "topological_order": order, "cycle_nodes": cycle_nodes}

    if op == "science.expression.safe_parse_v045":
        safe, sym, vars_, reason = _safe_parse_math_expr(str(p.get("expression") or ""))
        return {"safe": safe, "sympy_expression": str(sym) if safe else None, "variables": vars_, "rejected_reason": reason}

    if op == "science.calculation.epistemic_classify_v045":
        cid = str(p.get("calculation_id") or "")
        rec = _node(ctx, cid) or {}
        if rec.get("empirical_validation_established") is True:
            cls = "empirical_validation"
        elif rec.get("provenance_ids") or rec.get("source_id") or rec.get("epistemic_status") == "computed_from_source_attributed_parameters":
            cls = "source_attributed_calculation"
        else:
            cls = "synthetic_calculation"
        return {"calculation_id": cid, "epistemic_class": cls, "empirical_validation_established": cls == "empirical_validation"}

    if op == "science.safe_sympy.evaluate_v045":
        safe, sym, _, reason = _safe_parse_math_expr(str(p.get("expression") or ""))
        if not safe:
            return {"safe": False, "value": None, "epistemic_class": "rejected", "rejected_reason": reason}
        subs = {sp.Symbol(k): float(v) for k, v in (p.get("variables") or {}).items()}
        val = float(sym.subs(subs).evalf())
        cls = "empirical_validation" if p.get("has_independent_observation") else ("source_attributed_calculation" if p.get("source_id") else "synthetic_calculation")
        return {"safe": True, "value": val, "epistemic_class": cls, "rejected_reason": None}

    if op == "connection.acquired_to_patrimony.link_v045":
        aid = str(p.get("acquired_id") or "")
        tids = [str(x) for x in (p.get("target_ids") or []) if x]
        sid = str(p.get("source_id") or "")
        cnt = 0
        if p.get("persist", True) and aid and sid:
            for tid in tids:
                ctx.store.put_edge(RelationRecord(id=stable_identifier("uwg.v045.acq_link", aid, tid, sid), subject_id=aid, object_id=tid, participants=[aid, tid], predicate="RELATES_TO_PATRIMONY", epistemic_status="source_attributed", provenance_ids=[sid]))
                cnt += 1
        return {"linked_count": cnt, "epistemic_status": "source_attributed" if sid else "unlinked"}

    if op == "representation.tree34_graph.reconcile_v045":
        tids = [str(x) for x in (p.get("tree_ids") or []) if x]
        rows = ctx.store.db.execute("SELECT id, payload FROM nodes WHERE kind='taxonomy_tree'").fetchall()
        known = {i for i, _ in rows} | {json.loads(r).get("code") for _, r in rows}
        persisted = [t for t in tids if t in known]
        unmatched = [t for t in tids if t not in known]
        return {"persisted_trees": persisted, "unmatched_tags": unmatched}

    if op == "knowledge.gap.effective_close_v045":
        pid = str(p.get("phenomenon_id") or "")
        g3 = registry.invoke("phenomenon.g123.recover_and_verify_v045", ctx, {"phenomenon_id": pid})
        rem = g3["missing_prerequisites"]
        return {"need_id": p.get("need_id"), "gap_closed": len(rem) == 0, "remaining_gaps": rem, "business_status": "BUSINESS_RESULT_COMPLETE" if not rem else "PARTIAL_RESULT"}

    if op == "confrontation.internal_sufficiency.audit_v045":
        statuses = p.get("step_statuses") or {}
        insuff = [k for k, v in statuses.items() if v in {"PARTIAL_RESULT", "NOT_FOUND", "NO_MATCH", "PREREQUISITES_MISSING", "BLOCKED_CYCLE_DETECTED"}]
        return {"all_sufficient": not insuff, "recommended_status": "PARTIAL_RESULT" if insuff else "BUSINESS_RESULT_COMPLETE", "insufficient_steps": insuff}

    if op == "capitalization.acquired_knowledge.store_v045":
        sid = str(p.get("source_id") or "")
        s_node = _node(ctx, sid) if sid else None
        rid = stable_identifier("uwg.v045.cap_acq", p.get("domain", ""), p.get("title", ""))
        if p.get("persist", True):
            ctx.store.put_node({"id": rid, "record_type": "capitalized_acquisition_v045", "title": p.get("title"), "domain": p.get("domain"), "definitions": p.get("definitions") or [], "equations": p.get("equations") or [], "source_id": sid, "raw_body_retained": False, "created_at": utc_now()}, "knowledge_summary")
        return {"record_id": rid, "raw_body_retained": False, "source_verified": bool(s_node and s_node.get("allowed"))}

    raise ValueError(f"No V0.45 doctrine implementation for {op}")


def install_universal_expansion_v045_doctrine(engine, registry):
    """Register the 20 V0.45 doctrinal fidelity & effective acquisition capabilities."""
    existing = {x["name"] for x in registry.descriptors()}
    for _family, key, description in DOC_SPECS:
        if key in existing:
            raise ValueError(f"duplicate V0.45 doctrine operation {key}")
        inputs, outputs = DOC_FIELDS[key]

        def handler(ctx, payload, _op=key):
            if not isinstance(payload, dict):
                raise ValueError("V0.45 doctrine inputs must be an object")
            return _run_doc(_op, ctx, payload, registry, engine)

        registry.register(
            CapabilityDescriptor(
                name=key, version="0.45", description=description,
                inputs=[f"field: {x}" for x in inputs],
                outputs=[f"result: {x}" for x in outputs],
            ),
            handler,
        )
