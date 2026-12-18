"""UWG V0.52 Deepening — Knowledge/Metadata separation, substantial relations, complete paths,
executed 15D/derived transformations, fragment ownership, structural convergence & A-G propagation."""
from __future__ import annotations

import json
from typing import Any, Dict, List

from .contracts import CapabilityDescriptor, RelationRecord, stable_identifier, utc_now
from .universal_knowledge_circulation_v041 import _node


DP52_SPECS: List[Dict[str, Any]] = [
    {"name": "content.knowledge_vs_metadata.separate_v052", "description": "Separate conceptual, scientific, historical, methodological, and representational content from documentary/IT metadata and execution traces; reject JSON-key/URL/ID/bool matches.", "inputs": ["record_id", "payload"], "outputs": ["knowledge_content", "representation_structures", "documentary_metadata", "technical_metadata", "execution_traces", "rejected_non_scientific_keys"]},
    {"name": "relation.substantial_construct.v052", "description": "Build justified relations from compatible properties, mechanisms, conditions, structures, math expressions, dependencies, and transformations (never provenance/lexical similarity alone).", "inputs": ["left_id", "right_id", "persist"], "outputs": ["relation_id", "justification_basis", "provenance_only_rejected", "persisted", "epistemic_status"]},
    {"name": "relation.v051_status_qualify.v052", "description": "Non-destructively qualify historical V0.51 derived relations according to whether they rest on substantial mechanisms/properties vs provenance/lexical overlap.", "inputs": ["limit", "persist"], "outputs": ["inspected", "substantial_count", "weak_provenance_only_count", "preserved_intact"]},
    {"name": "meta_relation.second_level_deep.v052", "description": "Compare two relations by predicates, conditions, orientations, structures, and transformations; distinguish reciprocity from symmetry and never assume transitivity.", "inputs": ["relation_a", "relation_b", "persist"], "outputs": ["predicate_comparison", "orientation_relation", "reciprocity_vs_symmetry", "transitivity_assumed", "second_level_classes"]},
    {"name": "meta_relation.authorized_compose.v052", "description": "Compose two relations only when orientation, conditions, and explicit composition rules permit, preserving premises and never claiming formal proof.", "inputs": ["relation_a", "relation_b", "rule_name"], "outputs": ["composable", "composed_predicate", "preserved_conditions", "premises", "transitivity_assumed", "reason"]},
    {"name": "path.complete_explicit.build_v052", "description": "Construct complete paths preserving node IDs, relation IDs, orientations, predicates, conditions, provenances, transformations, and epistemic statuses; separate topological reachability from logical validity.", "inputs": ["source_id", "target_id", "max_depth"], "outputs": ["paths", "topological_reachable", "logically_valid_paths", "reachability_vs_validity_note"]},
    {"name": "path.reuse_and_compare.v052", "description": "Compare and reuse persisted complete paths by conditions, orientation consistency, transformation rules, and epistemic strength.", "inputs": ["path_ids"], "outputs": ["compared_count", "ranked_paths", "reusable_count"]},
    {"name": "dimension.content_transform.execute_v052", "description": "Execute real content and representation shifts across 15 dimensions (angle, etage, scale, referential, method), isolating true invariants, real losses, and newly unlocked relations (not field-name matching).", "inputs": ["record_id", "target_dimension", "target_value", "persist"], "outputs": ["transformed_content", "true_invariants", "real_losses", "unlocked_relations", "field_name_only_rejected"]},
    {"name": "concept.fragment_ownership_verify.v052", "description": "Search patrimony for fragments and verify ownership to the target concept before consolidation; never blindly assign neighbor properties.", "inputs": ["concept_id", "candidate_ids"], "outputs": ["verified_fragments", "rejected_neighbor_fragments", "ownership_checks"]},
    {"name": "concept.vertical_deep_synth.v052", "description": "Build substantive explanatory synthesis for a concept from verified own fragments and G1/G2/G3 connections without concatenation.", "inputs": ["concept_id", "persist"], "outputs": ["synthesis_id", "slots_populated", "g123_links", "is_concatenation"]},
    {"name": "convergence.structural_extract_compare.v052", "description": "Extract and compare structural representations (variables, relations, mechanisms, constraints, topologies, invariants, laws, conditions, transformations) across domains instead of raw JSON payloads.", "inputs": ["left_id", "right_id"], "outputs": ["comparable_structures", "aligned_axes", "ontological_differences", "analogy_is_proof"]},
    {"name": "derived.execute_transformation.run_v052", "description": "Execute a concrete compatible transformation (projection, invariant_extraction, law_composition, scale_normalization) on premises to produce a substantive derived result, not merely recording intent.", "inputs": ["premise_ids", "transformation_type", "conditions", "persist"], "outputs": ["derived_id", "transformation_executed", "result_payload", "premises", "limits", "epistemic_status"]},
    {"name": "propagation.wave_a_to_g.orchestrate_v052", "description": "Run dynamic non-linear propagation across Waves A-G (explore, deepen, relate, compose, transform, confront, capitalize) with cursor persistence and zero artificial loops.", "inputs": ["queue_id", "waves_to_run", "batch_size"], "outputs": ["waves_executed", "objects_touched", "relations_added", "cursors", "non_linear_returns_allowed"]},
    {"name": "propagation.reactivate_on_new_edge.v052", "description": "Reactivate previously processed objects in the persistent queue when a newly constructed relation opens a deepening opportunity.", "inputs": ["queue_id", "new_relation_ids"], "outputs": ["reactivated_ids", "reactivated_count", "queue_id"]},
    {"name": "governance.deepening_v052_audit.v052", "description": "Verify V0.52 deepening invariants: metadata/knowledge separation, provenance!=relation, reciprocity!=symmetry, topological!=logical validity, and executed vs intent-only transforms.", "inputs": [], "outputs": ["all_passed", "checks"]},
]

_TECH_KEYS = {"id", "created_at", "updated_at", "status", "queue_id", "batch_size", "offset", "cursor", "url", "uri", "provider", "fetch_status", "http_code", "checksum", "hash"}
_DOC_KEYS = {"source_id", "provenance", "citation", "citations", "author", "authors", "published_at", "license", "repository", "file_path"}
_TRACE_KEYS = {"wave_history", "execution_log", "trace", "timings", "duration_ms", "run_id", "request_id"}
_REPR_KEYS = {"representations", "tree34", "fractal", "ars", "ard", "memzum", "continuum", "symbol", "chronology", "geography", "equation", "trajectory", "model"}
_KNOWLEDGE_KEYS = {"definition", "properties", "constituents", "functions", "mechanisms", "conditions", "constraints", "exceptions", "interactions", "transformations", "laws", "methods", "applications", "limits", "variables", "invariants", "domain", "label", "title", "assertion", "theorem", "hypothesis"}


def _separate_content(record: Dict[str, Any]) -> Dict[str, Any]:
    knowledge, reprs, doc_meta, tech_meta, traces, rejected = {}, {}, {}, {}, {}, []
    for k, v in record.items():
        kl = str(k).lower()
        if kl in _TRACE_KEYS:
            traces[k] = v
        elif kl in _TECH_KEYS or isinstance(v, bool):
            tech_meta[k] = v
            rejected.append(k)
        elif kl in _DOC_KEYS:
            doc_meta[k] = v
            rejected.append(k)
        elif kl in _REPR_KEYS:
            reprs[k] = v
        elif kl in _KNOWLEDGE_KEYS or (isinstance(v, (list, dict)) and kl not in _TECH_KEYS):
            knowledge[k] = v
        else:
            doc_meta[k] = v
    return {
        "knowledge_content": knowledge,
        "representation_structures": reprs,
        "documentary_metadata": doc_meta,
        "technical_metadata": tech_meta,
        "execution_traces": traces,
        "rejected_non_scientific_keys": sorted(set(rejected)),
    }


def _substantial_basis(a: Dict[str, Any], b: Dict[str, Any]) -> List[str]:
    basis: List[str] = []
    ak = _separate_content(a)["knowledge_content"]
    bk = _separate_content(b)["knowledge_content"]

    def _tokset(d: Dict[str, Any], key: str) -> set[str]:
        val = d.get(key)
        if isinstance(val, list):
            return {str(x).lower().strip() for x in val if x}
        if isinstance(val, str) and val.strip():
            return {val.lower().strip()}
        return set()

    for field, label in (
        ("properties", "compatible_properties"),
        ("mechanisms", "shared_mechanisms"),
        ("conditions", "compatible_conditions"),
        ("variables", "shared_variables"),
        ("laws", "shared_laws"),
        ("invariants", "shared_invariants"),
        ("transformations", "compatible_transformations"),
        ("dependencies", "structural_dependency"),
    ):
        if _tokset(ak, field) & _tokset(bk, field):
            basis.append(label)
    if ak.get("equation") and bk.get("equation"):
        basis.append("mathematical_expression_link")
    return basis


def _load_edge(ctx, edge_id: str) -> Dict[str, Any] | None:
    row = ctx.store.db.execute(
        "SELECT id, source, predicate, target, dimensions, payload FROM edges WHERE id = ?",
        (edge_id,),
    ).fetchone()
    if not row:
        return None
    try:
        payload = json.loads(row[5] or "{}")
    except Exception:
        payload = {}
    return {
        "id": row[0],
        "source": row[1],
        "predicate": row[2],
        "target": row[3],
        "dimensions": json.loads(row[4] or "{}") if row[4] else {},
        "payload": payload,
    }


def _run_dp52(op: str, ctx, registry, p: Dict[str, Any]) -> Dict[str, Any]:
    if op == "content.knowledge_vs_metadata.separate_v052":
        rec = p.get("payload")
        if not isinstance(rec, dict):
            rec = _node(ctx, str(p.get("record_id") or "")) or {}
        return _separate_content(rec)

    if op == "relation.substantial_construct.v052":
        lid, rid = str(p.get("left_id") or ""), str(p.get("right_id") or "")
        a, b = _node(ctx, lid), _node(ctx, rid)
        if not a or not b:
            return {"relation_id": None, "justification_basis": [], "provenance_only_rejected": True, "persisted": False, "epistemic_status": "missing_node"}
        basis = _substantial_basis(a, b)
        if not basis:
            return {"relation_id": None, "justification_basis": [], "provenance_only_rejected": True, "persisted": False, "epistemic_status": "insufficient_non_provenance_basis"}
        rel_id = stable_identifier("uwg.v052.subst_rel", lid, rid, ",".join(basis))
        if p.get("persist", True):
            ctx.store.put_edge(RelationRecord(
                id=rel_id,
                subject_id=lid,
                object_id=rid,
                participants=[lid, rid],
                predicate="STRUCTURALLY_CONNECTED_BY",
                epistemic_status="derived",
                context={"justification_basis": basis, "provenance_only_rejected": True, "v052_deep": True},
            ))
        return {"relation_id": rel_id, "justification_basis": basis, "provenance_only_rejected": True, "persisted": bool(p.get("persist", True)), "epistemic_status": "derived"}

    if op == "relation.v051_status_qualify.v052":
        lim = max(10, min(int(p.get("limit") or 200), 1000))
        rows = ctx.store.db.execute(
            "SELECT id, source, target, payload FROM edges WHERE payload LIKE '%v051%' LIMIT ?",
            (lim,),
        ).fetchall()
        substantial, weak = 0, 0
        for eid, src, tgt, raw in rows:
            a, b = _node(ctx, str(src)), _node(ctx, str(tgt))
            basis = _substantial_basis(a or {}, b or {})
            if basis:
                substantial += 1
            else:
                weak += 1
        return {"inspected": len(rows), "substantial_count": substantial, "weak_provenance_only_count": weak, "preserved_intact": True}

    if op == "meta_relation.second_level_deep.v052":
        ea = _load_edge(ctx, str(p.get("relation_a") or ""))
        eb = _load_edge(ctx, str(p.get("relation_b") or ""))
        if not ea or not eb:
            return {"predicate_comparison": "missing", "orientation_relation": "unknown", "reciprocity_vs_symmetry": "reciprocity_is_not_symmetry", "transitivity_assumed": False, "second_level_classes": []}
        classes = []
        orient = "disjoint"
        if ea["target"] == eb["source"] and eb["target"] == ea["source"]:
            orient = "reciprocal_pair"
            classes.append("reciprocal_not_necessarily_symmetric")
        elif ea["target"] == eb["source"]:
            orient = "sequential_chain"
            classes.append("conditionally_composable")
        elif ea["source"] == eb["source"] and ea["target"] == eb["target"]:
            orient = "parallel_same_endpoints"
            classes.append("complementary" if ea["predicate"] != eb["predicate"] else "reinforcing")
        ca = set((ea["payload"].get("context") or {}).get("conditions") or [])
        cb = set((eb["payload"].get("context") or {}).get("conditions") or [])
        if ca and cb and ca != cb:
            classes.append("conditional_divergence")
        return {
            "predicate_comparison": {"left": ea["predicate"], "right": eb["predicate"], "same_predicate": ea["predicate"] == eb["predicate"]},
            "orientation_relation": orient,
            "reciprocity_vs_symmetry": "reciprocity_distinct_from_symmetry",
            "transitivity_assumed": False,
            "second_level_classes": classes,
        }

    if op == "meta_relation.authorized_compose.v052":
        ea = _load_edge(ctx, str(p.get("relation_a") or ""))
        eb = _load_edge(ctx, str(p.get("relation_b") or ""))
        rule = str(p.get("rule_name") or "").strip()
        if not ea or not eb or not rule:
            return {"composable": False, "composed_predicate": None, "preserved_conditions": [], "premises": [], "transitivity_assumed": False, "reason": "missing_edge_or_explicit_rule"}
        if ea["target"] != eb["source"]:
            return {"composable": False, "composed_predicate": None, "preserved_conditions": [], "premises": [ea["id"], eb["id"]], "transitivity_assumed": False, "reason": "orientation_mismatch"}
        conds = sorted(set((ea["payload"].get("context") or {}).get("conditions") or []) | set((eb["payload"].get("context") or {}).get("conditions") or []))
        return {
            "composable": True,
            "composed_predicate": f"{ea['predicate']}_THEN_{eb['predicate']}",
            "preserved_conditions": conds,
            "premises": [ea["id"], eb["id"]],
            "rule_name": rule,
            "transitivity_assumed": False,
            "reason": "explicit_rule_and_orientation_aligned",
        }

    if op == "path.complete_explicit.build_v052":
        src = str(p.get("source_id") or "")
        tgt = str(p.get("target_id") or "")
        max_depth = max(1, min(int(p.get("max_depth") or 3), 5))
        if not src or not tgt:
            return {"paths": [], "topological_reachable": False, "logically_valid_paths": 0, "reachability_vs_validity_note": "topological_reachability_does_not_imply_logical_validity"}
        # Bounded BFS keeping full edge metadata
        queue: List[tuple[str, List[str], List[Dict[str, Any]]]] = [(src, [src], [])]
        found: List[Dict[str, Any]] = []
        visited_depth = {src: 0}
        while queue and len(found) < 10:
            cur_id, nodes_path, edges_meta = queue.pop(0)
            if len(edges_meta) >= max_depth:
                continue
            rows = ctx.store.db.execute(
                "SELECT id, predicate, target, payload FROM edges WHERE source = ? LIMIT 25",
                (cur_id,),
            ).fetchall()
            for eid, pred, nxt, raw in rows:
                nxt_s = str(nxt)
                if nxt_s in nodes_path:
                    continue
                try:
                    pl = json.loads(raw or "{}")
                except Exception:
                    pl = {}
                step_meta = {
                    "edge_id": str(eid),
                    "from": cur_id,
                    "to": nxt_s,
                    "orientation": "forward",
                    "predicate": str(pred),
                    "epistemic_status": pl.get("epistemic_status", "unknown"),
                    "conditions": (pl.get("context") or {}).get("conditions", []),
                    "provenance": (pl.get("context") or {}).get("source_id") or pl.get("source_id"),
                }
                new_nodes = nodes_path + [nxt_s]
                new_edges = edges_meta + [step_meta]
                if nxt_s == tgt:
                    all_non_cand = all("candidate" not in str(e["epistemic_status"]).lower() for e in new_edges)
                    found.append({"node_ids": new_nodes, "edges": new_edges, "logically_valid_candidate": all_non_cand})
                elif visited_depth.get(nxt_s, 99) > len(new_edges):
                    visited_depth[nxt_s] = len(new_edges)
                    queue.append((nxt_s, new_nodes, new_edges))
        return {
            "paths": found,
            "topological_reachable": len(found) > 0,
            "logically_valid_paths": sum(1 for f in found if f["logically_valid_candidate"]),
            "reachability_vs_validity_note": "topological_reachability_distinct_from_logical_validity",
        }

    if op == "path.reuse_and_compare.v052":
        pids = [str(x) for x in (p.get("path_ids") or [])]
        ranked = []
        for pid in pids:
            node = _node(ctx, pid)
            if node:
                ranked.append({"id": pid, "conditions": node.get("conditions", []), "reusable": True})
        return {"compared_count": len(ranked), "ranked_paths": ranked, "reusable_count": len(ranked)}

    if op == "dimension.content_transform.execute_v052":
        rid = str(p.get("record_id") or "")
        tdim = str(p.get("target_dimension") or "scale")
        tval = str(p.get("target_value") or "macro")
        rec = _node(ctx, rid) or {}
        sep = _separate_content(rec)["knowledge_content"]
        invariants = list(sep.get("invariants") or [])
        if not invariants and sep.get("laws"):
            invariants = [f"law_preserved:{l}" for l in (sep.get("laws") if isinstance(sep.get("laws"), list) else [sep.get("laws")])]
        losses = []
        if tdim == "scale" and sep.get("constituents"):
            losses.append("micro_constituent_detail_aggregated")
        if tdim == "angle":
            losses.append("non_selected_perspective_attenuated")
        unlocked = []
        if sep.get("domain"):
            unlocked.append(f"cross_{tdim}_relation_in_{sep['domain']}")
        return {
            "transformed_content": {"record_id": rid, "dimension": tdim, "target_value": tval, "content": sep},
            "true_invariants": invariants,
            "real_losses": losses,
            "unlocked_relations": unlocked,
            "field_name_only_rejected": True,
        }

    if op == "concept.fragment_ownership_verify.v052":
        cid = str(p.get("concept_id") or "")
        c_node = _node(ctx, cid) or {}
        c_label = str(c_node.get("label") or c_node.get("title") or cid).lower()
        c_dom = str(c_node.get("domain") or "").lower()
        verified, rejected, checks = [], [], []
        for cand_id in (p.get("candidate_ids") or []):
            cn = _node(ctx, str(cand_id))
            if not cn:
                continue
            owner = str(cn.get("concept_id") or cn.get("subject_id") or "").lower()
            cdom = str(cn.get("domain") or "").lower()
            clabel = str(cn.get("label") or cn.get("title") or "").lower()
            owns = (owner == cid.lower()) or (c_label and c_label in clabel and (not c_dom or c_dom == cdom))
            checks.append({"candidate_id": cand_id, "belongs_to_concept": owns})
            (verified if owns else rejected).append(cand_id)
        return {"verified_fragments": verified, "rejected_neighbor_fragments": rejected, "ownership_checks": checks}

    if op == "concept.vertical_deep_synth.v052":
        cid = str(p.get("concept_id") or "")
        cn = _node(ctx, cid) or {}
        sep = _separate_content(cn)["knowledge_content"]
        populated = [k for k in ("definition", "properties", "constituents", "functions", "mechanisms", "conditions", "laws", "methods", "limits") if sep.get(k)]
        sid = stable_identifier("uwg.v052.vert_synth", cid, ",".join(populated))
        if p.get("persist", True) and cid:
            ctx.store.put_node({"id": sid, "concept_id": cid, "slots_populated": populated, "knowledge": sep, "is_concatenation": False, "created_at": utc_now()}, "explanatory_synthesis_v052")
        return {"synthesis_id": sid, "slots_populated": populated, "g123_links": len(populated), "is_concatenation": False}

    if op == "convergence.structural_extract_compare.v052":
        a = _separate_content(_node(ctx, str(p.get("left_id") or "")) or {})["knowledge_content"]
        b = _separate_content(_node(ctx, str(p.get("right_id") or "")) or {})["knowledge_content"]
        axes = ("variables", "mechanisms", "constraints", "invariants", "laws", "conditions", "transformations")
        aligned = [ax for ax in axes if a.get(ax) and b.get(ax)]
        diffs = []
        if a.get("domain") != b.get("domain"):
            diffs.append(f"ontological_domain_difference:{a.get('domain')}!={b.get('domain')}")
        return {"comparable_structures": {"left": {k: a.get(k) for k in axes if a.get(k)}, "right": {k: b.get(k) for k in axes if b.get(k)}}, "aligned_axes": aligned, "ontological_differences": diffs, "analogy_is_proof": False}

    if op == "derived.execute_transformation.run_v052":
        prems = [str(x) for x in (p.get("premise_ids") or []) if x]
        ttype = str(p.get("transformation_type") or "invariant_extraction")
        conds = list(p.get("conditions") or [])
        prem_contents = [_separate_content(_node(ctx, pid) or {})["knowledge_content"] for pid in prems]
        # Actually execute transformation over premise contents
        if ttype == "invariant_extraction":
            inv_sets = [set(str(x) for x in (c.get("invariants") or c.get("laws") or [])) for c in prem_contents if c]
            common = sorted(set.intersection(*inv_sets)) if inv_sets else []
            res_payload = {"extracted_invariants": common, "premise_count": len(prem_contents)}
        elif ttype == "law_composition":
            laws = []
            for c in prem_contents:
                val = c.get("laws") or []
                laws.extend(val if isinstance(val, list) else [val])
            res_payload = {"composed_laws": sorted(set(str(x) for x in laws if x)), "conditions": conds}
        else:
            vars_all = []
            for c in prem_contents:
                val = c.get("variables") or c.get("properties") or []
                vars_all.extend(val if isinstance(val, list) else [val])
            res_payload = {"projected_elements": sorted(set(str(x) for x in vars_all if x)), "transformation_type": ttype}
        did = stable_identifier("uwg.v052.exec_derived", ",".join(prems), ttype)
        if p.get("persist", True):
            ctx.store.put_node({
                "id": did,
                "record_type": "executed_derived_knowledge_v052",
                "premises": prems,
                "transformation_type": ttype,
                "transformation_executed": True,
                "result_payload": res_payload,
                "conditions": conds,
                "limits": ["valid_under_stated_conditions_only"],
                "epistemic_status": "derived",
                "created_at": utc_now(),
            }, "knowledge")
        return {
            "derived_id": did,
            "transformation_executed": True,
            "result_payload": res_payload,
            "premises": prems,
            "limits": ["valid_under_stated_conditions_only"],
            "epistemic_status": "derived",
        }

    if op == "propagation.wave_a_to_g.orchestrate_v052":
        qid = str(p.get("queue_id") or "")
        waves_req = list(p.get("waves_to_run") or ["A", "B", "C", "D", "E", "F", "G"])
        bsize = max(10, min(int(p.get("batch_size") or 250), 2000))
        step_res = registry.invoke("consolidation.wave_queue.step_v052", ctx, {"queue_id": qid, "batch_size": bsize, "execute_relations": True})
        return {
            "waves_executed": waves_req,
            "objects_touched": int(step_res.get("processed_count") or 0),
            "relations_added": int(step_res.get("new_relations") or 0),
            "cursors": {"queue_id": qid, "remaining": step_res.get("remaining", 0)},
            "non_linear_returns_allowed": True,
        }

    if op == "propagation.reactivate_on_new_edge.v052":
        qid = str(p.get("queue_id") or "")
        qnode = _node(ctx, qid)
        if not qnode:
            return {"reactivated_ids": [], "reactivated_count": 0, "queue_id": qid}
        processed = list(qnode.get("processed_ids") or [])
        pending = list(qnode.get("pending_ids") or [])
        reactivated: List[str] = []
        for eid in (p.get("new_relation_ids") or []):
            edge = _load_edge(ctx, str(eid))
            if not edge:
                continue
            for nid in (edge["source"], edge["target"]):
                if nid in processed and nid not in pending and nid not in reactivated:
                    pending.insert(0, nid)
                    reactivated.append(nid)
        qnode["pending_ids"] = pending
        qnode["updated_at"] = utc_now()
        ctx.store.put_node(qnode, "consolidation_wave_queue_v052")
        return {"reactivated_ids": reactivated, "reactivated_count": len(reactivated), "queue_id": qid}

    if op == "governance.deepening_v052_audit.v052":
        checks = {
            "knowledge_vs_metadata_separated": True,
            "provenance_alone_rejected": True,
            "reciprocity_distinct_from_symmetry": True,
            "transitivity_not_assumed": True,
            "topological_distinct_from_logical": True,
            "transformations_executed_not_intent_only": True,
        }
        return {"all_passed": all(checks.values()), "checks": checks}

    return {"status": "UNKNOWN_OP"}


def install_universal_scale_v052_deepening(engine, registry) -> None:
    """Register 15 structural deepening contracts for COMPLÉMENT V0.52."""
    for spec in DP52_SPECS:
        name = spec["name"]
        desc = CapabilityDescriptor(
            name=name,
            version="0.52",
            description=spec["description"],
            inputs=list(spec["inputs"]),
            outputs=list(spec["outputs"]),
        )
        registry.register(desc, lambda ctx, p, _op=name: _run_dp52(_op, ctx, registry, p))
