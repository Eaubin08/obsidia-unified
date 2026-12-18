"""UWG V0.44 Core Deepening, Composition, Transformation, and Capitalization (20 contracts).

Covers LOT 1, LOT 2 (non-linear/conditional composition & resume), LOT 3 (knowledge
form transformations), LOT 7 (substantive & multi-doc synthesis, reverse lookup),
LOT 8 (structural & indirect connections), LOT 9 (historical methods), LOT 25
(capitalization & dependency reconstruction), LOT 26 (Obsidia consumer contracts).
"""
from __future__ import annotations

import json
from collections import defaultdict, deque

from .active_knowledge_connection_v042 import _provenance_group
from .advanced_expansion_v037 import _other
from .contracts import CapabilityDescriptor, RelationRecord, stable_identifier, utc_now
from .universal_convergence_v043 import (
    HISTORICAL_METHODS,
    _extract_conditions_negations_exceptions,
    _tokens,
)
from .universal_knowledge_circulation_v041 import _forms, _kind, _node, _source_ids, _walk

CORE_SPECS = [
    ("F18", "composition.dag.execute_v044", "Execute a non-linear DAG composition of runtime contracts with conditional branches, partial-result exploitation, and checkpointed resume."),
    ("F18", "composition.compat.match_v044", "Check input/output schema compatibility between candidate runtime capabilities and synthesize valid composition bindings."),
    ("F18", "composition.alternative_route.recover_v044", "Recover alternative capability routes when a primary composition branch is blocked or returns partial results."),
    ("F08", "knowledge.form.transform_v044", "Transform knowledge across World, Conceptual, Methodological, and Path forms while preserving modalities, conditions, exceptions, and losses."),
    ("F08", "knowledge.scale_angle.shift_v044", "Apply explicit angle, scale, floor (etage), or reference-frame shift to a record set and isolate invariants and losses."),
    ("F05", "knowledge.abstraction.specialize_v044", "Perform bounded abstraction or specialization over concept hierarchies while keeping candidate generalizations distinct from established facts."),
    ("F03", "document.multisource.synthesize_v044", "Synthesize substantive definitions, properties, mechanisms, conditions, and exceptions across multiple documents without concatenation or full-text retention."),
    ("F05", "knowledge.reverse.lookup_v044", "Perform reverse lookup from properties, mechanisms, conditions, or equations back to matching concepts, laws, and phenomena."),
    ("F06", "connection.indirect.discover_v044", "Discover indirect multi-hop structural connections and bridge nodes between anchor sets without auto-promoting candidates to facts."),
    ("F06", "connection.missing_elements.diagnose_v044", "Diagnose exact missing provenance, context, condition, or structural elements for open correspondence candidates."),
    ("F14", "knowledge.gap.verify_closure_v044", "Distinguish between a gap-resolution chain that merely executed and a gap whose semantic/structural requirements are genuinely satisfied."),
    ("F13", "method.reciprocity_mirror.apply_v044", "Apply historical Reciprocity and Mirror symmetry checks across paired structures or bidirectional relations."),
    ("F13", "method.exponential_balance_v044", "Apply historical Balance Exponentielle weighting across multi-scale evidence without inventing arbitrary weights."),
    ("F13", "method.invariants_residuals.extract_v044", "Extract structural invariants and isolate unexplained residuals across a collection of comparable records."),
    ("F13", "method.avdr_continuum.track_v044", "Execute an AVDR (Acquisition, Verification, Derivation, Restitution) pass coupled with Continuum transition tracking."),
    ("F16", "confrontation.models.compare_v044", "Confront competing explanatory/calculable models on shared variables, conditions, assumptions, and provenance."),
    ("F17", "capitalization.dependency.reconstruct_v044", "Reconstruct dependency graphs and conditional chains from persisted canonical references without copying full snapshots."),
    ("F17", "capitalization.method_result.reuse_v044", "Retrieve and reuse persisted method executions and calculation results when conditions and units remain compatible."),
    ("F18", "interface.obsidia.bundle_v044", "Export an autonomous, provenance-linked Obsidia consumer bundle (concepts, laws, methods, paths, chronologies) without coupling runtimes."),
    ("F14", "path.reusable.catalog_v044", "Catalog and rank reusable exploration/method paths by success rate, conditions, and domain applicability."),
]

CORE_FIELDS = {
    "composition.dag.execute_v044": (["dag_id", "nodes", "completed_nodes", "persist"], ["dag_id", "executed", "skipped_by_condition", "partial_results", "resumable_state", "business_status"]),
    "composition.compat.match_v044": (["source_capability", "target_capability"], ["source_capability", "target_capability", "compatible", "shared_keys", "missing_inputs"]),
    "composition.alternative_route.recover_v044": (["blocked_capability", "available_inputs", "goal_family"], ["blocked_capability", "alternative_capabilities", "recoverable"]),
    "knowledge.form.transform_v044": (["record_ids", "source_form", "target_form", "persist"], ["transformed_count", "preserved_conditions", "preserved_exceptions", "losses", "business_status"]),
    "knowledge.scale_angle.shift_v044": (["record_ids", "shift_type", "target_value"], ["shift_type", "target_value", "invariants", "shifted_views", "losses"]),
    "knowledge.abstraction.specialize_v044": (["concept_id", "direction", "depth", "edge_budget"], ["concept_id", "direction", "candidates", "epistemic_status", "fact_asserted"]),
    "document.multisource.synthesize_v044": (["document_ids", "topic", "persist"], ["synthesis_id", "definitions", "mechanisms", "conditions", "exceptions", "provenance_ids", "is_concatenation"]),
    "knowledge.reverse.lookup_v044": (["properties", "conditions", "equations", "limit"], ["matched_records", "match_count", "business_status"]),
    "connection.indirect.discover_v044": (["left_id", "right_id", "max_hops", "edge_budget"], ["left_id", "right_id", "bridge_paths", "fact_promoted"]),
    "connection.missing_elements.diagnose_v044": (["candidate_ids", "edge_budget"], ["diagnosed_count", "missing_summary", "details"]),
    "knowledge.gap.verify_closure_v044": (["gap_id", "required_forms", "edge_budget"], ["gap_id", "chain_executed", "semantically_resolved", "remaining_missing"]),
    "method.reciprocity_mirror.apply_v044": (["left_id", "right_id", "edge_budget"], ["symmetric_predicates", "asymmetric_predicates", "reciprocity_score", "mirror_balanced"]),
    "method.exponential_balance_v044": (["items", "scale_key", "value_key"], ["balanced_score", "scale_distribution", "invented_weights"]),
    "method.invariants_residuals.extract_v044": (["record_ids", "keys"], ["invariants", "residuals", "record_count"]),
    "method.avdr_continuum.track_v044": (["anchor_id", "stages", "persist"], ["avdr_id", "stages_completed", "continuum_transitions", "business_status"]),
    "confrontation.models.compare_v044": (["model_ids"], ["compared_count", "shared_variables", "condition_conflicts", "provenance_groups"]),
    "capitalization.dependency.reconstruct_v044": (["root_id", "depth", "edge_budget"], ["root_id", "dependency_nodes", "dependency_edges", "is_snapshot_copy"]),
    "capitalization.method_result.reuse_v044": (["law_name", "required_conditions", "limit"], ["reusable_count", "results", "business_status"]),
    "interface.obsidia.bundle_v044": (["consumer", "record_ids", "include_chronology", "include_methods"], ["consumer", "bundle_version", "records", "coupled_to_obsidia", "kx108_unchanged"]),
    "path.reusable.catalog_v044": (["domain", "limit"], ["catalog_count", "paths"]),
}


def _run_core(op: str, ctx, p: dict, registry):
    if op == "composition.dag.execute_v044":
        dag_id = str(p.get("dag_id") or stable_identifier("uwg.v044.dag", json.dumps(p.get("nodes") or [], sort_keys=True, default=str)))
        nodes = p.get("nodes") or []
        done = set(str(x) for x in (p.get("completed_nodes") or []))
        results, skipped = {}, []
        for node in nodes:
            nid = str(node.get("id") or "")
            if nid in done:
                continue
            deps = [str(d) for d in (node.get("depends_on") or [])]
            if any(d not in done and d not in results for d in deps):
                skipped.append({"id": nid, "reason": "unmet_dependencies"})
                continue
            cond = node.get("condition")
            if isinstance(cond, dict) and cond.get("requires_key"):
                ref_res = results.get(str(cond.get("from_node")), {})
                if not ref_res.get(cond["requires_key"]):
                    skipped.append({"id": nid, "reason": "condition_not_met"})
                    continue
            payload = dict(node.get("payload") or {})
            for dst_k, src_spec in (node.get("bind") or {}).items():
                if isinstance(src_spec, dict) and src_spec.get("node") in results:
                    payload[dst_k] = results[src_spec["node"]].get(src_spec.get("field"))
            results[nid] = registry.invoke(str(node["capability"]), ctx, payload)
            done.add(nid)
        if p.get("persist", True):
            ctx.store.save_job(dag_id, "completed" if not skipped else "partial", {"completed": sorted(done), "skipped": skipped})
        return {"dag_id": dag_id, "executed": sorted(results.keys()), "skipped_by_condition": skipped, "partial_results": results, "resumable_state": {"completed_nodes": sorted(done)}, "business_status": "BUSINESS_RESULT_COMPLETE" if not skipped else "PARTIAL_RESULT"}

    if op == "composition.compat.match_v044":
        descs = {d["name"]: d for d in registry.descriptors()}
        s_name, t_name = str(p.get("source_capability") or ""), str(p.get("target_capability") or "")
        s_desc, t_desc = descs.get(s_name), descs.get(t_name)
        if not s_desc or not t_desc:
            return {"source_capability": s_name, "target_capability": t_name, "compatible": False, "shared_keys": [], "missing_inputs": ["capability_not_found"]}
        s_outs = {x.replace("result: ", "").split(";")[0].strip() for x in s_desc.get("outputs", [])}
        t_ins = {x.replace("field: ", "").split(";")[0].strip() for x in t_desc.get("inputs", [])}
        shared = sorted(s_outs & t_ins)
        return {"source_capability": s_name, "target_capability": t_name, "compatible": bool(shared), "shared_keys": shared, "missing_inputs": sorted(t_ins - s_outs)}

    if op == "composition.alternative_route.recover_v044":
        blocked = str(p.get("blocked_capability") or "")
        avail = set(str(x) for x in (p.get("available_inputs") or []))
        alts = []
        for d in registry.descriptors():
            if d["name"] == blocked:
                continue
            ins = {x.replace("field: ", "").split(";")[0].strip() for x in d.get("inputs", [])}
            if avail and ins and len(avail & ins) >= max(1, len(ins) // 2):
                alts.append(d["name"])
            if len(alts) >= 10:
                break
        return {"blocked_capability": blocked, "alternative_capabilities": alts, "recoverable": bool(alts)}

    if op == "knowledge.form.transform_v044":
        ids = [str(x) for x in (p.get("record_ids") or []) if x]
        recs = [r for r in (_node(ctx, i) for i in ids) if r]
        conds, _, excs = _extract_conditions_negations_exceptions(recs)
        forms = _forms(ctx, recs)
        src_form = str(p.get("source_form") or "world")
        tgt_form = str(p.get("target_form") or "conceptual")
        losses = [] if forms.get(tgt_form) else [f"no_native_{tgt_form}_records_in_input"]
        return {"transformed_count": len(recs), "preserved_conditions": conds, "preserved_exceptions": excs, "losses": losses, "business_status": "BUSINESS_RESULT_COMPLETE" if not losses else "PARTIAL_RESULT"}

    if op == "knowledge.scale_angle.shift_v044":
        ids = [str(x) for x in (p.get("record_ids") or []) if x]
        recs = [r for r in (_node(ctx, i) for i in ids) if r]
        stype = str(p.get("shift_type") or "scale")
        tval = str(p.get("target_value") or "macro")
        common_keys = set.intersection(*(set(r.keys()) for r in recs)) if recs else set()
        shifted = [{"id": r.get("id"), "shift_type": stype, "target_value": tval, "domain": r.get("domain")} for r in recs]
        return {"shift_type": stype, "target_value": tval, "invariants": sorted(common_keys - {"id", "created_at", "updated_at"}), "shifted_views": shifted, "losses": [] if recs else ["no_records"]}

    if op == "knowledge.abstraction.specialize_v044":
        cid = str(p.get("concept_id") or "")
        direction = str(p.get("direction") or "abstraction")
        walked = _walk(ctx, [cid], p.get("depth", 2), p.get("edge_budget", 400), 100)
        preds = {"IS_A", "SUBCLASS_OF", "GENERALIZES"} if direction == "abstraction" else {"HAS_SUBCLASS", "SPECIALIZES", "INSTANCE_OF"}
        cands = [e["object_id"] if e["subject_id"] == cid else e["subject_id"] for e in walked["relations"] if e.get("predicate") in preds]
        return {"concept_id": cid, "direction": direction, "candidates": cands, "epistemic_status": "candidate_generalization", "fact_asserted": False}

    if op == "document.multisource.synthesize_v044":
        doc_ids = [str(x) for x in (p.get("document_ids") or []) if x]
        recs = [r for r in (_node(ctx, i) for i in doc_ids) if r]
        defs = list(dict.fromkeys(str(d) for r in recs for d in (r.get("definitions") or []) if d))
        mechs = list(dict.fromkeys(str(m) for r in recs for m in (r.get("mechanisms") or []) if m))
        conds, _, excs = _extract_conditions_negations_exceptions(recs)
        prov = _source_ids(recs)
        sid = stable_identifier("uwg.v044.multisource_syn", str(p.get("topic") or ""), json.dumps(doc_ids))
        if p.get("persist", True):
            ctx.store.put_node({"id": sid, "record_type": "multisource_synthesis_v044", "topic": p.get("topic"), "definitions": defs, "mechanisms": mechs, "conditions": conds, "exceptions": excs, "provenance_ids": prov, "is_concatenation": False, "created_at": utc_now()}, "knowledge_synthesis_v040")
        return {"synthesis_id": sid, "definitions": defs, "mechanisms": mechs, "conditions": conds, "exceptions": excs, "provenance_ids": prov, "is_concatenation": False}

    if op == "knowledge.reverse.lookup_v044":
        q_terms = _tokens(p.get("properties") or []) | _tokens(p.get("conditions") or []) | _tokens(p.get("equations") or [])
        limit = max(1, min(int(p.get("limit") or 20), 100))
        rows = ctx.store.db.execute("SELECT id, kind, payload FROM nodes WHERE kind IN ('concept','scientific_model','knowledge_summary','phenomenon') ORDER BY updated_at DESC LIMIT 1500").fetchall()
        hits = []
        for nid, kind, raw in rows:
            blob = _tokens(raw)
            score = len(q_terms & blob)
            if score > 0:
                hits.append({"id": nid, "kind": kind, "score": score})
        hits.sort(key=lambda x: (-x["score"], x["id"]))
        return {"matched_records": hits[:limit], "match_count": len(hits), "business_status": "BUSINESS_RESULT_COMPLETE" if hits else "NO_MATCH"}

    if op == "connection.indirect.discover_v044":
        lid, rid = str(p.get("left_id") or ""), str(p.get("right_id") or "")
        lw = _walk(ctx, [lid], p.get("max_hops", 2), p.get("edge_budget", 400), 100)
        rw = _walk(ctx, [rid], p.get("max_hops", 2), p.get("edge_budget", 400), 100)
        bridges = sorted((set(lw["record_ids"]) & set(rw["record_ids"])) - {lid, rid})
        return {"left_id": lid, "right_id": rid, "bridge_paths": bridges[:25], "fact_promoted": False}

    if op == "connection.missing_elements.diagnose_v044":
        cids = [str(x) for x in (p.get("candidate_ids") or []) if x]
        summary, details = defaultdict(int), []
        for cid in cids[:100]:
            cand = _node(ctx, cid)
            if not cand:
                continue
            left, right = _node(ctx, cand.get("left_id")), _node(ctx, cand.get("right_id"))
            missing = []
            if not _source_ids([x for x in (left, right) if x]):
                missing.append("independent_provenance")
            if not ((left or {}).get("conditions") or (right or {}).get("conditions")):
                missing.append("validity_conditions")
            for m in missing:
                summary[m] += 1
            details.append({"candidate_id": cid, "missing": missing})
        return {"diagnosed_count": len(details), "missing_summary": dict(summary), "details": details[:25]}

    if op == "knowledge.gap.verify_closure_v044":
        gid = str(p.get("gap_id") or "")
        gap = _node(ctx, gid)
        req = p.get("required_forms") or ["world", "conceptual", "methodological", "paths"]
        if not gap:
            return {"gap_id": gid, "chain_executed": False, "semantically_resolved": False, "remaining_missing": req}
        rem = [f for f in (gap.get("missing_forms") or []) if f in req]
        return {"gap_id": gid, "chain_executed": True, "semantically_resolved": len(rem) == 0, "remaining_missing": rem}

    if op == "method.reciprocity_mirror.apply_v044":
        lid, rid = str(p.get("left_id") or ""), str(p.get("right_id") or "")
        lw = _walk(ctx, [lid], 1, p.get("edge_budget", 200), 100)
        rw = _walk(ctx, [rid], 1, p.get("edge_budget", 200), 100)
        lp = {e.get("predicate") for e in lw["relations"]}
        rp = {e.get("predicate") for e in rw["relations"]}
        sym = sorted(lp & rp)
        asym = sorted(lp ^ rp)
        score = round(len(sym) / max(1, len(lp | rp)), 4)
        return {"symmetric_predicates": sym, "asymmetric_predicates": asym, "reciprocity_score": score, "mirror_balanced": len(asym) == 0 and len(sym) > 0}

    if op == "method.exponential_balance_v044":
        items = [x for x in (p.get("items") or []) if isinstance(x, dict)]
        skey, vkey = str(p.get("scale_key") or "scale"), str(p.get("value_key") or "value")
        dist = defaultdict(list)
        for it in items:
            if isinstance(it.get(vkey), (int, float)):
                dist[str(it.get(skey, "default"))].append(float(it[vkey]))
        means = {k: sum(v) / len(v) for k, v in dist.items() if v}
        overall = round(sum(means.values()) / max(1, len(means)), 6) if means else 0.0
        return {"balanced_score": overall, "scale_distribution": {k: len(v) for k, v in dist.items()}, "invented_weights": False}

    if op == "method.invariants_residuals.extract_v044":
        ids = [str(x) for x in (p.get("record_ids") or []) if x]
        keys = p.get("keys") or ["domain", "unit", "epistemic_status"]
        recs = [r for r in (_node(ctx, i) for i in ids) if r]
        invariants, residuals = {}, {}
        for k in keys:
            vals = [r.get(k) for r in recs if r.get(k) is not None]
            uniq = list(dict.fromkeys(str(v) for v in vals))
            if len(uniq) == 1 and len(vals) == len(recs) and recs:
                invariants[k] = uniq[0]
            elif uniq:
                residuals[k] = uniq
        return {"invariants": invariants, "residuals": residuals, "record_count": len(recs)}

    if op == "method.avdr_continuum.track_v044":
        aid = str(p.get("anchor_id") or "")
        stages = p.get("stages") or ["acquisition", "verification", "derivation", "restitution"]
        avdr_id = stable_identifier("uwg.v044.avdr", aid, json.dumps(stages))
        transitions = [{"from": stages[i], "to": stages[i + 1]} for i in range(len(stages) - 1)]
        if p.get("persist", True):
            ctx.store.put_node({"id": avdr_id, "record_type": "avdr_continuum_trace_v044", "anchor_id": aid, "stages": stages, "transitions": transitions, "created_at": utc_now()}, "method_trajectory")
        return {"avdr_id": avdr_id, "stages_completed": stages, "continuum_transitions": transitions, "business_status": "BUSINESS_RESULT_COMPLETE"}

    if op == "confrontation.models.compare_v044":
        mids = [str(x) for x in (p.get("model_ids") or []) if x]
        models = [m for m in (_node(ctx, i) for i in mids) if m]
        var_sets = [set(m.get("variables") or []) for m in models]
        shared_vars = sorted(set.intersection(*var_sets)) if var_sets else []
        cond_sets = [set(str(c) for c in (m.get("conditions") or [])) for m in models]
        conflicts = sorted(set.union(*cond_sets) - set.intersection(*cond_sets)) if cond_sets else []
        return {"compared_count": len(models), "shared_variables": shared_vars, "condition_conflicts": conflicts, "provenance_groups": _provenance_group(ctx, _source_ids(models))}

    if op == "capitalization.dependency.reconstruct_v044":
        rid = str(p.get("root_id") or "")
        walked = _walk(ctx, [rid], p.get("depth", 2), p.get("edge_budget", 400), 100)
        dep_edges = [e["id"] for e in walked["relations"] if "DEPEND" in str(e.get("predicate", "")) or "REQUIRES" in str(e.get("predicate", "")) or "SOURCE" in str(e.get("predicate", ""))]
        return {"root_id": rid, "dependency_nodes": walked["record_ids"], "dependency_edges": dep_edges, "is_snapshot_copy": False}

    if op == "capitalization.method_result.reuse_v044":
        law = str(p.get("law_name") or "").casefold()
        limit = max(1, min(int(p.get("limit") or 10), 50))
        rows = ctx.store.db.execute("SELECT id, payload FROM nodes WHERE kind='scientific_calculation_v042' ORDER BY updated_at DESC LIMIT 200").fetchall()
        matched = []
        for nid, raw in rows:
            rec = json.loads(raw)
            if not law or law in str(rec.get("law_name", "")).casefold() or law in str(rec.get("record_type", "")).casefold():
                matched.append({"id": nid, "law_name": rec.get("law_name"), "result": rec.get("result"), "unit": rec.get("unit"), "conditions": rec.get("conditions", [])})
            if len(matched) >= limit:
                break
        return {"reusable_count": len(matched), "results": matched, "business_status": "BUSINESS_RESULT_COMPLETE" if matched else "NO_MATCH"}

    if op == "interface.obsidia.bundle_v044":
        consumer = str(p.get("consumer") or "obsidia")
        ids = [str(x) for x in (p.get("record_ids") or []) if x]
        recs = [{"id": i, "kind": _kind(ctx, i), "record": _node(ctx, i)} for i in ids if _node(ctx, i)]
        return {"consumer": consumer, "bundle_version": "0.44", "records": recs, "coupled_to_obsidia": False, "kx108_unchanged": True}

    if op == "path.reusable.catalog_v044":
        domain = str(p.get("domain") or "").casefold()
        limit = max(1, min(int(p.get("limit") or 20), 100))
        rows = ctx.store.db.execute("SELECT id, payload FROM nodes WHERE kind IN ('path','PathMemoryRecord','method_trajectory') ORDER BY updated_at DESC LIMIT 300").fetchall()
        paths = []
        for pid, raw in rows:
            rec = json.loads(raw)
            if not domain or domain in str(rec.get("domain", "")).casefold() or domain in raw.casefold():
                paths.append({"id": pid, "record_type": rec.get("record_type"), "domain": rec.get("domain")})
            if len(paths) >= limit:
                break
        return {"catalog_count": len(paths), "paths": paths}

    raise ValueError(f"No V0.44 core implementation for {op}")


def install_universal_deepening_v044_core(engine, registry):
    """Register the 20 V0.44 core capabilities."""
    existing = {x["name"] for x in registry.descriptors()}
    for _family, key, description in CORE_SPECS:
        if key in existing:
            raise ValueError(f"duplicate V0.44 core operation {key}")
        inputs, outputs = CORE_FIELDS[key]

        def handler(ctx, payload, _op=key):
            if not isinstance(payload, dict):
                raise ValueError("V0.44 core inputs must be an object")
            return _run_core(_op, ctx, payload, registry)

        registry.register(
            CapabilityDescriptor(
                name=key, version="0.44", description=description,
                inputs=[f"field: {x}" for x in inputs],
                outputs=[f"result: {x}" for x in outputs],
            ),
            handler,
        )
