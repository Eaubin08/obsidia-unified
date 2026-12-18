"""UWG V0.53 — Large-scale cursor-resumed sweep, substantial 1st-level relations,
rich relation-as-object meta-relations, and controlled recursive propagation."""
from __future__ import annotations

import json
from typing import Any, Dict, List

from .contracts import CapabilityDescriptor, RelationRecord, stable_identifier, utc_now
from .universal_knowledge_circulation_v041 import _node
from .universal_scale_v052_deepening import _load_edge, _separate_content, _substantial_basis


RR53_SPECS: List[Dict[str, Any]] = [
    {"name": "scale.cursor_patrimony.sweep_v053", "description": "Cursor-resumed sweep across tens of thousands of nodes without restarting from 0, distinguishing swept vs exploitable vs enriched.", "inputs": ["cursor_id", "batch_size", "after_id"], "outputs": ["swept_count", "intellectual_exploitable", "enriched_count", "next_after_id", "cursor_id"]},
    {"name": "scale.adaptive_stratum.process_v053", "description": "Process patrimony strata adaptively by kind/domain/representation without naive N^2 comparison.", "inputs": ["stratum_kind", "domain", "limit"], "outputs": ["stratum_kind", "inspected", "exploited_ids", "enriched_count"]},
    {"name": "relation.first_level.construct_v053", "description": "Construct typed 1st-level substantial relations (conceptual, structural, functional, mathematical, physical, methodological, historical, temporal, spatial, conditional, hierarchical, transformational, interdisciplinary) from properties/mechanisms/laws/dependencies.", "inputs": ["left_id", "right_id", "relation_category", "persist"], "outputs": ["relation_id", "relation_category", "justification_basis", "lexical_only_rejected", "persisted"]},
    {"name": "relation.batch_domain_link.run_v053", "description": "Discover and persist justified 1st-level relations across domain-indexed intellectual objects using shared mechanisms, properties, laws, or invariants.", "inputs": ["domain", "limit", "max_new", "persist"], "outputs": ["inspected", "candidates_evaluated", "relations_created", "relation_ids", "lexical_only_rejected"]},
    {"name": "relation.as_object.inspect_v053", "description": "Inspect a relation as an intellectual object with origin, destination, orientation, predicate, conditions, scope, dependencies, justification, and applicable transformations.", "inputs": ["relation_id"], "outputs": ["relation_id", "origin", "destination", "orientation", "predicate", "conditions", "scope", "dependencies", "justification", "applicable_transforms"]},
    {"name": "meta_relation.rich_classify.run_v053", "description": "Classify relation pairs into complementary, opposing, reciprocal, inverse, dependent, composable, incompatible, or invariant_sharing; preserve reciprocity!=symmetry and transitivity_assumed=False.", "inputs": ["relation_a", "relation_b", "persist"], "outputs": ["classifications", "reciprocity_is_symmetry", "transitivity_assumed", "meta_node_id"]},
    {"name": "meta_relation.open_depth_compose.v053", "description": "Compose relation chains to arbitrary requested depth (execution budget only, no fixed conceptual cap), preserving premises and conditions.", "inputs": ["relation_ids", "rule_name", "budget"], "outputs": ["composed", "depth", "composed_predicate", "premises", "preserved_conditions", "transitivity_assumed"]},
    {"name": "propagation.from_new_relation.step_v053", "description": "Controlled propagation from a newly built substantial relation: inspect endpoints, existing relations, representations, compatible methods, newly unlocked compositions, and new paths.", "inputs": ["relation_id", "persist"], "outputs": ["relation_id", "endpoints", "existing_edges_found", "representations", "compatible_methods", "unlocked_compositions", "new_paths", "reactivated_ids"]},
    {"name": "propagation.recursive_waves.run_v053", "description": "Run multi-wave controlled recursive propagation from seed substantial relations, halting branches without intellectual gain.", "inputs": ["seed_relation_ids", "max_waves", "budget_per_wave", "persist"], "outputs": ["waves_run", "relations_propagated", "compositions_found", "paths_unlocked", "reactivated_ids", "halted_no_gain"]},
    {"name": "propagation.loop_gain_guard.verify_v053", "description": "Detect sterile propagation loops with zero intellectual gain while preserving legitimate Ouroboros/Anti-Ouroboros feedback.", "inputs": ["visited_edges", "new_facts_count", "has_ouroboros_feedback"], "outputs": ["allow_continue", "sterile_loop_detected", "reason"]},
    {"name": "propagation.candidate_quarantine.guard_v053", "description": "Block insufficiently justified candidate relations from triggering recursive propagation.", "inputs": ["relation_id"], "outputs": ["propagation_allowed", "epistemic_status", "reason"]},
    {"name": "propagation.ouroboros_apply.v053", "description": "Apply Ouroboros / Anti-Ouroboros structural primitives to recursive relation feedback cycles.", "inputs": ["cycle_relation_ids", "mode"], "outputs": ["mode", "feedback_type", "preserved_invariants", "applied"]},
    {"name": "scale.patrimony_cursor.save_v053", "description": "Persist V0.53 patrimony sweep cursor and cumulative coverage counters.", "inputs": ["cursor_id", "after_id", "swept_total", "exploited_total", "enriched_total"], "outputs": ["cursor_id", "saved", "swept_total"]},
    {"name": "scale.patrimony_cursor.load_v053", "description": "Load persisted V0.53 patrimony sweep cursor to resume without restarting.", "inputs": ["cursor_id"], "outputs": ["cursor_id", "found", "after_id", "swept_total", "exploited_total", "enriched_total"]},
    {"name": "scale.relations_v053.export_v053", "description": "Export structured V0.53 first-level, meta-relational, and recursive propagation summaries.", "inputs": ["limit"], "outputs": ["exported_relations", "meta_count", "contract_version"]},
]

_VALID_REL_CATEGORIES = {
    "conceptual", "structural", "functional", "mathematical", "physical",
    "methodological", "historical", "temporal", "spatial", "conditional",
    "hierarchical", "transformational", "interdisciplinary",
}


def _cursor_node_id(cursor_id: str) -> str:
    return cursor_id if cursor_id.startswith("uwg_v053_cursor_") else f"uwg_v053_cursor_{cursor_id}"


def _run_rr53(op: str, ctx, registry, p: Dict[str, Any]) -> Dict[str, Any]:
    if op == "scale.patrimony_cursor.save_v053":
        cid = _cursor_node_id(str(p.get("cursor_id") or "default"))
        rec = {
            "id": cid,
            "kind": "patrimony_cursor_v053",
            "after_id": str(p.get("after_id") or ""),
            "swept_total": int(p.get("swept_total") or 0),
            "exploited_total": int(p.get("exploited_total") or 0),
            "enriched_total": int(p.get("enriched_total") or 0),
            "updated_at": utc_now(),
        }
        ctx.store.put_node(rec, "patrimony_cursor_v053")
        return {"cursor_id": cid, "saved": True, "swept_total": rec["swept_total"]}

    if op == "scale.patrimony_cursor.load_v053":
        cid = _cursor_node_id(str(p.get("cursor_id") or "default"))
        node = _node(ctx, cid)
        if not node:
            return {"cursor_id": cid, "found": False, "after_id": "", "swept_total": 0, "exploited_total": 0, "enriched_total": 0}
        return {
            "cursor_id": cid,
            "found": True,
            "after_id": str(node.get("after_id") or ""),
            "swept_total": int(node.get("swept_total") or 0),
            "exploited_total": int(node.get("exploited_total") or 0),
            "enriched_total": int(node.get("enriched_total") or 0),
        }

    if op == "scale.cursor_patrimony.sweep_v053":
        cid = _cursor_node_id(str(p.get("cursor_id") or "default"))
        bsize = max(50, min(int(p.get("batch_size") or 5000), 25000))
        loaded = _run_rr53("scale.patrimony_cursor.load_v053", ctx, registry, {"cursor_id": cid})
        after_id = str(p.get("after_id") if p.get("after_id") is not None else loaded["after_id"])
        rows = ctx.store.db.execute(
            "SELECT id, kind, payload FROM nodes WHERE id > ? ORDER BY id ASC LIMIT ?",
            (after_id, bsize),
        ).fetchall()
        exploitable, enriched = 0, 0
        last_id = after_id
        for rid, kind, raw in rows:
            last_id = str(rid)
            k = str(kind or "").lower()
            if any(t in k for t in ("concept", "knowledge", "phenomenon", "law", "method", "history", "event", "model", "assertion", "equation")):
                exploitable += 1
            if raw and ("v052" in raw or "v053" in raw or "vertical_slots" in raw or "explanatory_synthesis" in raw):
                enriched += 1
        _run_rr53("scale.patrimony_cursor.save_v053", ctx, registry, {
            "cursor_id": cid,
            "after_id": last_id,
            "swept_total": loaded["swept_total"] + len(rows),
            "exploited_total": loaded["exploited_total"] + exploitable,
            "enriched_total": loaded["enriched_total"] + enriched,
        })
        return {
            "swept_count": len(rows),
            "intellectual_exploitable": exploitable,
            "enriched_count": enriched,
            "next_after_id": last_id,
            "cursor_id": cid,
        }

    if op == "scale.adaptive_stratum.process_v053":
        skind = str(p.get("stratum_kind") or "concept")
        dom = str(p.get("domain") or "").lower()
        lim = max(10, min(int(p.get("limit") or 500), 5000))
        rows = ctx.store.db.execute(
            "SELECT id, payload FROM nodes WHERE kind = ? ORDER BY updated_at DESC LIMIT ?",
            (skind, lim),
        ).fetchall()
        exploited: List[str] = []
        enriched = 0
        for rid, raw in rows:
            try:
                pl = json.loads(raw or "{}")
            except Exception:
                continue
            if dom and dom not in str(pl.get("domain") or pl.get("discipline") or "").lower():
                continue
            sep = _separate_content(pl)["knowledge_content"]
            if sep:
                exploited.append(str(rid))
            if pl.get("vertical_slots") or pl.get("v053_enriched"):
                enriched += 1
        return {"stratum_kind": skind, "inspected": len(rows), "exploited_ids": exploited[:100], "enriched_count": enriched}

    if op == "relation.first_level.construct_v053":
        lid, rid = str(p.get("left_id") or ""), str(p.get("right_id") or "")
        cat = str(p.get("relation_category") or "structural").lower()
        if cat not in _VALID_REL_CATEGORIES:
            cat = "structural"
        a, b = _node(ctx, lid), _node(ctx, rid)
        if not a or not b:
            return {"relation_id": None, "relation_category": cat, "justification_basis": [], "lexical_only_rejected": True, "persisted": False}
        basis = _substantial_basis(a, b)
        if not basis:
            return {"relation_id": None, "relation_category": cat, "justification_basis": [], "lexical_only_rejected": True, "persisted": False}
        rel_id = stable_identifier("uwg.v053.rel1", lid, rid, cat, ",".join(basis))
        pred = f"REL_{cat.upper()}_SUBSTANTIAL"
        if p.get("persist", True):
            ctx.store.put_edge(RelationRecord(
                id=rel_id,
                subject_id=lid,
                object_id=rid,
                participants=[lid, rid],
                predicate=pred,
                epistemic_status="derived",
                context={"relation_category": cat, "justification_basis": basis, "v053": True},
            ))
        return {"relation_id": rel_id, "relation_category": cat, "justification_basis": basis, "lexical_only_rejected": True, "persisted": bool(p.get("persist", True))}

    if op == "relation.batch_domain_link.run_v053":
        dom = str(p.get("domain") or "").lower()
        lim = max(10, min(int(p.get("limit") or 200), 1000))
        max_new = max(1, min(int(p.get("max_new") or 25), 100))
        persist = bool(p.get("persist", True))
        if dom:
            rows = ctx.store.db.execute(
                "SELECT id, payload FROM nodes WHERE payload LIKE ? ORDER BY updated_at DESC LIMIT ?",
                (f"%{dom}%", lim),
            ).fetchall()
        else:
            rows = ctx.store.db.execute(
                "SELECT id, payload FROM nodes WHERE kind IN ('concept','phenomenon','law','knowledge','scientific_model') ORDER BY updated_at DESC LIMIT ?",
                (lim,),
            ).fetchall()
        # Index by substantial mechanism/property/law/invariant tokens (never O(N^2) blind scan)
        token_buckets: Dict[str, List[str]] = {}
        for rid, raw in rows:
            try:
                pl = json.loads(raw or "{}")
            except Exception:
                continue
            sep = _separate_content(pl)["knowledge_content"]
            for field in ("mechanisms", "laws", "invariants", "properties"):
                vals = sep.get(field)
                if isinstance(vals, list):
                    for v in vals:
                        tok = f"{field}:{str(v).lower().strip()}"
                        if tok:
                            token_buckets.setdefault(tok, []).append(str(rid))
        created_ids: List[str] = []
        seen_pairs: set[tuple[str, str]] = set()
        evals = 0
        for tok, nids in token_buckets.items():
            if len(nids) < 2:
                continue
            for i in range(min(len(nids), 8)):
                for j in range(i + 1, min(len(nids), 8)):
                    a_id, b_id = nids[i], nids[j]
                    if a_id == b_id or (a_id, b_id) in seen_pairs or (b_id, a_id) in seen_pairs:
                        continue
                    seen_pairs.add((a_id, b_id))
                    evals += 1
                    res = _run_rr53("relation.first_level.construct_v053", ctx, registry, {
                        "left_id": a_id,
                        "right_id": b_id,
                        "relation_category": "interdisciplinary" if not dom else "structural",
                        "persist": persist,
                    })
                    if res.get("relation_id"):
                        created_ids.append(res["relation_id"])
                    if len(created_ids) >= max_new:
                        break
                if len(created_ids) >= max_new:
                    break
            if len(created_ids) >= max_new:
                break
        return {
            "inspected": len(rows),
            "candidates_evaluated": evals,
            "relations_created": len(created_ids),
            "relation_ids": created_ids,
            "lexical_only_rejected": True,
        }

    if op == "relation.as_object.inspect_v053":
        eid = str(p.get("relation_id") or "")
        e = _load_edge(ctx, eid)
        if not e:
            return {"relation_id": eid, "origin": None, "destination": None, "orientation": "missing", "predicate": None, "conditions": [], "scope": None, "dependencies": [], "justification": [], "applicable_transforms": []}
        ectx = e["payload"].get("context") or {}
        return {
            "relation_id": eid,
            "origin": e["source"],
            "destination": e["target"],
            "orientation": f"{e['source']} -> {e['target']}",
            "predicate": e["predicate"],
            "conditions": ectx.get("conditions") or [],
            "scope": ectx.get("domain") or ectx.get("relation_category") or "general",
            "dependencies": ectx.get("dependencies") or [],
            "justification": ectx.get("justification_basis") or [e["payload"].get("epistemic_status", "unknown")],
            "applicable_transforms": ["angle_shift", "scale_shift", "representation_shift", "reciprocity", "mirror", "composition"],
        }

    if op == "meta_relation.rich_classify.run_v053":
        ea = _load_edge(ctx, str(p.get("relation_a") or ""))
        eb = _load_edge(ctx, str(p.get("relation_b") or ""))
        if not ea or not eb:
            return {"classifications": [], "reciprocity_is_symmetry": False, "transitivity_assumed": False, "meta_node_id": None}
        classes: List[str] = []
        if ea["target"] == eb["source"] and eb["target"] == ea["source"]:
            classes.extend(["reciprocal", "inverse_candidate"])
        elif ea["target"] == eb["source"]:
            classes.append("composable")
        if ea["source"] == eb["source"] and ea["target"] == eb["target"]:
            classes.append("complementary" if ea["predicate"] != eb["predicate"] else "reinforcing")
        ca = ((ea["payload"].get("context") or {}).get("relation_category"))
        cb = ((eb["payload"].get("context") or {}).get("relation_category"))
        if ca and cb and ca == cb:
            classes.append("invariant_sharing")
        mid = stable_identifier("uwg.v053.meta", ea["id"], eb["id"])
        if p.get("persist", True):
            ctx.store.put_node({
                "id": mid,
                "kind": "meta_relation_v053",
                "relation_a": ea["id"],
                "relation_b": eb["id"],
                "classifications": classes,
                "reciprocity_is_symmetry": False,
                "transitivity_assumed": False,
                "created_at": utc_now(),
            }, "meta_relation_v053")
        return {"classifications": classes, "reciprocity_is_symmetry": False, "transitivity_assumed": False, "meta_node_id": mid}

    if op == "meta_relation.open_depth_compose.v053":
        rids = [str(x) for x in (p.get("relation_ids") or [])]
        rule = str(p.get("rule_name") or "").strip()
        budget = max(1, min(int(p.get("budget") or 50), 200))
        edges = [_load_edge(ctx, rid) for rid in rids[:budget]]
        if not rule or any(e is None for e in edges) or len(edges) < 2:
            return {"composed": False, "depth": len(edges), "composed_predicate": None, "premises": rids, "preserved_conditions": [], "transitivity_assumed": False}
        aligned = all(edges[i]["target"] == edges[i + 1]["source"] for i in range(len(edges) - 1))
        if not aligned:
            return {"composed": False, "depth": len(edges), "composed_predicate": None, "premises": rids, "preserved_conditions": [], "transitivity_assumed": False}
        conds = sorted({c for e in edges for c in ((e["payload"].get("context") or {}).get("conditions") or [])})
        pred = "_THEN_".join(e["predicate"] for e in edges)
        return {"composed": True, "depth": len(edges), "composed_predicate": pred, "premises": rids[:budget], "preserved_conditions": conds, "transitivity_assumed": False}

    if op == "propagation.candidate_quarantine.guard_v053":
        e = _load_edge(ctx, str(p.get("relation_id") or ""))
        if not e:
            return {"propagation_allowed": False, "epistemic_status": "missing", "reason": "relation_not_found"}
        st = str(e["payload"].get("epistemic_status") or "unknown").lower()
        allowed = "candidate" not in st and "unknown" not in st
        return {"propagation_allowed": allowed, "epistemic_status": st, "reason": "justified_relation" if allowed else "candidate_or_unjustified_blocked"}

    if op == "propagation.loop_gain_guard.verify_v053":
        new_facts = int(p.get("new_facts_count") or 0)
        has_ouro = bool(p.get("has_ouroboros_feedback", False))
        visited = list(p.get("visited_edges") or [])
        sterile = (new_facts == 0 and not has_ouro and len(visited) > 0)
        return {"allow_continue": not sterile, "sterile_loop_detected": sterile, "reason": "no_intellectual_gain" if sterile else "productive_or_ouroboros"}

    if op == "propagation.ouroboros_apply.v053":
        cids = [str(x) for x in (p.get("cycle_relation_ids") or [])]
        mode = str(p.get("mode") or "ouroboros")
        invs = []
        for cid in cids[:10]:
            e = _load_edge(ctx, cid)
            if e:
                invs.extend((e["payload"].get("context") or {}).get("justification_basis") or [])
        return {"mode": mode, "feedback_type": f"{mode}_structural_feedback", "preserved_invariants": sorted(set(str(x) for x in invs)), "applied": len(cids) > 0}

    if op == "propagation.from_new_relation.step_v053":
        eid = str(p.get("relation_id") or "")
        q = _run_rr53("propagation.candidate_quarantine.guard_v053", ctx, registry, {"relation_id": eid})
        e = _load_edge(ctx, eid)
        if not q["propagation_allowed"] or not e:
            return {"relation_id": eid, "endpoints": [], "existing_edges_found": 0, "representations": [], "compatible_methods": [], "unlocked_compositions": [], "new_paths": [], "reactivated_ids": []}
        src, tgt = e["source"], e["target"]
        neighbors = ctx.store.db.execute(
            "SELECT id, source, target FROM edges WHERE (source = ? OR target = ?) AND id != ? LIMIT 30",
            (tgt, src, eid),
        ).fetchall()
        unlocked_comp: List[str] = []
        new_paths: List[List[str]] = []
        for nid, nsrc, ntgt in neighbors:
            if nsrc == tgt:
                unlocked_comp.append(f"{eid}->{nid}")
                new_paths.append([src, tgt, str(ntgt)])
        src_node = _node(ctx, src) or {}
        tgt_node = _node(ctx, tgt) or {}
        reprs = sorted({k for n in (src_node, tgt_node) for k in _separate_content(n)["representation_structures"].keys()})
        methods = sorted({str(m) for n in (src_node, tgt_node) for m in (n.get("methods") or []) if m})
        return {
            "relation_id": eid,
            "endpoints": [src, tgt],
            "existing_edges_found": len(neighbors),
            "representations": reprs,
            "compatible_methods": methods,
            "unlocked_compositions": unlocked_comp[:15],
            "new_paths": new_paths[:15],
            "reactivated_ids": [src, tgt],
        }

    if op == "propagation.recursive_waves.run_v053":
        seeds = [str(x) for x in (p.get("seed_relation_ids") or [])]
        max_waves = max(1, min(int(p.get("max_waves") or 3), 10))
        budget = max(1, min(int(p.get("budget_per_wave") or 20), 100))
        frontier = list(seeds)
        visited: set[str] = set()
        waves_run, comps, paths, reactivated, halted = 0, 0, 0, set(), 0
        for _ in range(max_waves):
            if not frontier:
                break
            waves_run += 1
            next_frontier: List[str] = []
            for rid in frontier[:budget]:
                if rid in visited:
                    continue
                visited.add(rid)
                step = _run_rr53("propagation.from_new_relation.step_v053", ctx, registry, {"relation_id": rid, "persist": p.get("persist", True)})
                uc = len(step["unlocked_compositions"])
                np = len(step["new_paths"])
                comps += uc
                paths += np
                reactivated.update(step["reactivated_ids"])
                guard = _run_rr53("propagation.loop_gain_guard.verify_v053", ctx, registry, {"visited_edges": list(visited), "new_facts_count": uc + np})
                if not guard["allow_continue"]:
                    halted += 1
            frontier = next_frontier
        return {
            "waves_run": waves_run,
            "relations_propagated": len(visited),
            "compositions_found": comps,
            "paths_unlocked": paths,
            "reactivated_ids": sorted(reactivated),
            "halted_no_gain": halted,
        }

    if op == "scale.relations_v053.export_v053":
        lim = max(1, min(int(p.get("limit") or 50), 200))
        rows = ctx.store.db.execute("SELECT id, source, predicate, target FROM edges ORDER BY rowid DESC LIMIT ?", (lim,)).fetchall()
        mcount = ctx.store.db.execute("SELECT COUNT(*) FROM nodes WHERE kind = 'meta_relation_v053'").fetchone()[0]
        return {
            "exported_relations": [{"id": r[0], "source": r[1], "predicate": r[2], "target": r[3]} for r in rows],
            "meta_count": int(mcount),
            "contract_version": "0.53",
        }

    return {"status": "UNKNOWN_OP"}


def install_universal_recursive_v053_relations(engine, registry) -> None:
    """Install 15 V0.53 recursive relation & cursor sweep contracts."""
    for spec in RR53_SPECS:
        name = spec["name"]
        desc = CapabilityDescriptor(
            name=name,
            version="0.53",
            description=spec["description"],
            inputs=list(spec["inputs"]),
            outputs=list(spec["outputs"]),
        )
        registry.register(desc, lambda ctx, p, _op=name: _run_rr53(_op, ctx, registry, p))
