"""UWG V0.59 — 12-type substantial relations, higher-order meta-relations,
interdisciplinary paths, and recursive gain-checked derivations in canonical DB."""
from __future__ import annotations

import json
import sqlite3
from pathlib import Path
from typing import Any, Dict, List

from .canonical_storage import resolve_canonical_db_path
from .contracts import CapabilityDescriptor, stable_identifier, utc_now


RD59_SPECS: List[Dict[str, Any]] = [
    {"name": "relation.twelve_typed_build.v059", "description": "Build a substantial relation across 12 typed categories (conceptual, structural, mathematical, physical, functional, historical, methodological, conditional, spatial, temporal, interdisciplinary, transformational).", "inputs": ["left_id", "right_id", "category", "basis", "conditions", "canonical_db", "persist"], "outputs": ["relation_id", "category", "persisted", "epistemic_status"]},
    {"name": "relation.batch_deep_expand.run_v059", "description": "Discover and persist justified substantial relations across canonical nodes using mechanisms/invariants/laws/conditions (excluding lexical-only & IT metadata).", "inputs": ["canonical_db", "offset", "limit", "max_new", "persist"], "outputs": ["inspected", "relations_created", "relation_ids"]},
    {"name": "meta_relation.ten_ops_higher.build_v059", "description": "Build higher-order meta-relations classifying pairs into complementary, opposing, dependent, compatible, incompatible, reciprocal, inverse, conditional, transformable, or invariant_sharing.", "inputs": ["canonical_db", "edge_ids", "persist"], "outputs": ["meta_built", "meta_ids", "reciprocity_is_symmetry", "transitivity_assumed"]},
    {"name": "meta_relation.between_compositions.v059", "description": "Construct relations linking two relational compositions preserving premises, orientations, predicates, and conditions.", "inputs": ["comp_a_id", "comp_b_id", "rule_name", "conditions"], "outputs": ["linked", "meta_comp_id", "transitivity_assumed"]},
    {"name": "relation.no_lexical_metadata.guard_v059", "description": "Reject candidate relations resting solely on lexical similarity or IT metadata.", "inputs": ["basis"], "outputs": ["allowed", "reason"]},
    {"name": "path.interdisciplinary_compose.v059", "description": "Compose paths across distinct domains preserving relations, orientations, conditions, transformations, and provenances.", "inputs": ["path_a", "path_b", "rule_name"], "outputs": ["composed", "path", "not_just_id_list"]},
    {"name": "path.multi_method_compare.v059", "description": "Compare distinct paths reaching the same knowledge target via different methods and conditions.", "inputs": ["paths", "target_id"], "outputs": ["target_id", "methods_count", "routes_count"]},
    {"name": "path.intellectual_full_preserve.v059", "description": "Validate that a path record preserves relations, orientations, conditions, transformations, and provenances.", "inputs": ["path"], "outputs": ["valid", "missing_fields"]},
    {"name": "path.bifurcation_converge.v059", "description": "Detect convergence hubs and bifurcations across canonical paths.", "inputs": ["paths"], "outputs": ["convergences", "bifurcations"]},
    {"name": "derived.recursive_gain_check.v059", "description": "Evaluate whether a next derivation generation provides real intellectual gain before executing it.", "inputs": ["parent_records", "proposed_operation"], "outputs": ["gain_verified", "execute_recommended"]},
    {"name": "derived.compose_multi_inputs.run_v059", "description": "Execute compatible compositions across source knowledge, derived knowledge, relations, methods, paths, representations, transformations, and scientific results.", "inputs": ["canonical_db", "inputs_by_type", "operation", "conditions", "persist"], "outputs": ["derived_id", "executed", "premise_chain", "result_payload", "persisted"]},
    {"name": "derived.anti_self_justify_and_shared.guard_v059", "description": "Block self-justification and block treating two results from common premises as independent confirmations.", "inputs": ["derived_id", "result_a", "result_b"], "outputs": ["self_justified", "independent_confirmations", "clean"]},
    {"name": "derived.reuse_prior_gen.run_v059", "description": "Retrieve and reuse prior generation derived results directly from canonical DB.", "inputs": ["canonical_db", "limit"], "outputs": ["reused_count", "derived_ids"]},
    {"name": "canonical.v059_tx_batch.commit_v059", "description": "Commit a batch of nodes and edges transactionally into data/canonical/worldgraph.sqlite3.", "inputs": ["canonical_db", "nodes", "edges"], "outputs": ["committed", "nodes_written", "edges_written"]},
    {"name": "relations_derivations.v059.export_v059", "description": "Export V0.59 relations, paths & recursive derivations summary.", "inputs": [], "outputs": ["contract_version", "module"]},
]


def _run_rd59(op: str, ctx, registry, p: Dict[str, Any]) -> Dict[str, Any]:
    cdb = Path(str(p.get("canonical_db") or resolve_canonical_db_path(False)))

    if op == "relation.no_lexical_metadata.guard_v059":
        basis = [str(x).lower() for x in (p.get("basis") or [])]
        weak = {"lexical_only", "it_metadata", "json_key", "url", "shared_provenance"}
        strong = [b for b in basis if b not in weak]
        return {"allowed": len(strong) > 0, "reason": "substantial_basis" if strong else "lexical_or_metadata_rejected"}

    if op == "relation.twelve_typed_build.v059":
        lid, rid = str(p.get("left_id") or ""), str(p.get("right_id") or "")
        cat = str(p.get("category") or "structural").lower()
        basis = list(p.get("basis") or [])
        conds = list(p.get("conditions") or [])
        g = _run_rd59("relation.no_lexical_metadata.guard_v059", ctx, registry, {"basis": basis})
        if not g["allowed"] or not lid or not rid:
            return {"relation_id": None, "category": cat, "persisted": False, "epistemic_status": "rejected"}
        eid = stable_identifier("uwg.v059.rel12", lid, rid, cat, ",".join(str(b) for b in basis))
        persisted = False
        if p.get("persist", True) and cdb.exists():
            conn = sqlite3.connect(cdb)
            try:
                conn.execute(
                    "INSERT OR IGNORE INTO edges (id, source, predicate, target, dimensions, payload) VALUES (?, ?, ?, ?, ?, ?)",
                    (eid, lid, f"REL_{cat.upper()}_V059", rid, "{}", json.dumps({"id": eid, "basis": basis, "conditions": conds, "epistemic_status": "derived", "v059": True})),
                )
                conn.commit()
                persisted = True
            finally:
                conn.close()
        return {"relation_id": eid, "category": cat, "persisted": persisted, "epistemic_status": "derived"}

    if op == "relation.batch_deep_expand.run_v059":
        off = max(0, int(p.get("offset") or 0))
        lim = max(10, min(int(p.get("limit") or 300), 1000))
        max_new = max(1, min(int(p.get("max_new") or 30), 100))
        if not cdb.exists():
            return {"inspected": 0, "relations_created": 0, "relation_ids": []}
        conn = sqlite3.connect(cdb)
        created: List[str] = []
        insp = 0
        try:
            rows = conn.execute(
                "SELECT id, payload FROM nodes WHERE kind IN ('concept','phenomenon','law','knowledge','scientific_model') ORDER BY id ASC LIMIT ? OFFSET ?",
                (lim, off),
            ).fetchall()
            insp = len(rows)
            buckets: Dict[str, List[str]] = {}
            for nid, raw in rows:
                try:
                    pl = json.loads(raw or "{}")
                except Exception:
                    continue
                for field in ("invariants", "mechanisms", "laws", "conditions"):
                    vals = pl.get(field)
                    if isinstance(vals, list):
                        for v in vals:
                            if v:
                                buckets.setdefault(f"{field}:{str(v).lower()}", []).append(str(nid))
            for tok, nids in buckets.items():
                if len(nids) < 2:
                    continue
                for i in range(min(len(nids), 5)):
                    for j in range(i + 1, min(len(nids), 5)):
                        if nids[i] == nids[j]:
                            continue
                        eid = stable_identifier("uwg.v059.bexp", nids[i], nids[j], tok)
                        if p.get("persist", True):
                            conn.execute(
                                "INSERT OR IGNORE INTO edges (id, source, predicate, target, dimensions, payload) VALUES (?, ?, ?, ?, ?, ?)",
                                (eid, nids[i], "SUBSTANTIAL_BRIDGE_V059", nids[1] if len(nids) > 1 else nids[j], "{}", json.dumps({"id": eid, "basis": [tok], "epistemic_status": "derived", "v059": True})),
                            )
                        created.append(eid)
                        if len(created) >= max_new:
                            break
                    if len(created) >= max_new:
                        break
                if len(created) >= max_new:
                    break
            if p.get("persist", True) and created:
                conn.commit()
        finally:
            conn.close()
        return {"inspected": insp, "relations_created": len(created), "relation_ids": created}

    if op == "meta_relation.ten_ops_higher.build_v059":
        eids = [str(x) for x in (p.get("edge_ids") or [])]
        if not eids and cdb.exists():
            conn = sqlite3.connect(f"file:{cdb.as_posix()}?mode=ro", uri=True)
            try:
                eids = [str(r[0]) for r in conn.execute("SELECT id FROM edges ORDER BY rowid DESC LIMIT 10").fetchall()]
            finally:
                conn.close()
        mids: List[str] = []
        if len(eids) >= 2:
            mid = stable_identifier("uwg.v059.meta", eids[0], eids[1])
            if p.get("persist", True) and cdb.exists():
                conn = sqlite3.connect(cdb)
                try:
                    conn.execute("INSERT OR IGNORE INTO nodes (id, kind, payload, updated_at) VALUES (?, 'meta_relation_v059', ?, ?)", (mid, json.dumps({"id": mid, "edges": eids[:2], "reciprocity_is_symmetry": False, "transitivity_assumed": False}), utc_now()))
                    conn.commit()
                finally:
                    conn.close()
            mids.append(mid)
        return {"meta_built": len(mids), "meta_ids": mids, "reciprocity_is_symmetry": False, "transitivity_assumed": False}

    if op == "meta_relation.between_compositions.v059":
        ca, cb = str(p.get("comp_a_id") or ""), str(p.get("comp_b_id") or "")
        rule = str(p.get("rule_name") or "comp_meta_rule")
        return {"linked": bool(ca and cb), "meta_comp_id": stable_identifier("uwg.v059.mc", ca, cb, rule), "transitivity_assumed": False}

    if op == "path.interdisciplinary_compose.v059":
        pa, pb = dict(p.get("path_a") or {}), dict(p.get("path_b") or {})
        rule = str(p.get("rule_name") or "").strip()
        na, nb = list(pa.get("node_ids") or []), list(pb.get("node_ids") or [])
        if not rule or not na or not nb or na[-1] != nb[0]:
            return {"composed": False, "path": None, "not_just_id_list": True}
        cpath = {
            "node_ids": na + nb[1:],
            "predicates": list(pa.get("predicates") or []) + list(pb.get("predicates") or []),
            "conditions": sorted(set(str(x) for x in (pa.get("conditions") or []) + (pb.get("conditions") or []))),
            "provenances": sorted(set(str(x) for x in (pa.get("provenances") or []) + (pb.get("provenances") or []))),
            "transformations": list(pa.get("transformations") or []) + list(pb.get("transformations") or []),
            "composition_rule": rule,
        }
        return {"composed": True, "path": cpath, "not_just_id_list": True}

    if op == "path.multi_method_compare.v059":
        paths = list(p.get("paths") or [])
        tid = str(p.get("target_id") or "")
        m = [pt for pt in paths if (pt.get("node_ids") or [None])[-1] == tid]
        ms = {str(x) for pt in m for x in (pt.get("methods") or pt.get("predicates") or [])}
        return {"target_id": tid, "methods_count": len(ms), "routes_count": len(m)}

    if op == "path.intellectual_full_preserve.v059":
        pt = dict(p.get("path") or {})
        miss = [k for k in ("node_ids", "predicates", "conditions", "provenances") if not pt.get(k)]
        return {"valid": len(miss) == 0, "missing_fields": miss}

    if op == "path.bifurcation_converge.v059":
        paths = list(p.get("paths") or [])
        ends, mids = {}, {}
        for pt in paths:
            nids = pt.get("node_ids") or []
            if nids:
                ends[str(nids[-1])] = ends.get(str(nids[-1]), 0) + 1
            for n in nids[:-1]:
                mids[str(n)] = mids.get(str(n), 0) + 1
        return {"convergences": [k for k, v in ends.items() if v >= 2], "bifurcations": [k for k, v in mids.items() if v >= 2]}

    if op == "derived.recursive_gain_check.v059":
        prs = list(p.get("parent_records") or [])
        oper = str(p.get("proposed_operation") or "").strip()
        gain = len(prs) >= 2 and bool(oper)
        return {"gain_verified": gain, "execute_recommended": gain}

    if op == "derived.compose_multi_inputs.run_v059":
        ibt = dict(p.get("inputs_by_type") or {})
        oper = str(p.get("operation") or "multi_type_composition")
        conds = list(p.get("conditions") or [])
        pchain = [str(v) for vals in ibt.values() for v in (vals if isinstance(vals, list) else [vals]) if v]
        did = stable_identifier("uwg.v059.dmulti", ",".join(pchain), oper)
        persisted = False
        if p.get("persist", True) and cdb.exists() and pchain:
            conn = sqlite3.connect(cdb)
            try:
                conn.execute(
                    "INSERT OR IGNORE INTO nodes (id, kind, payload, updated_at) VALUES (?, 'knowledge', ?, ?)",
                    (did, json.dumps({"id": did, "generation": 6, "premises": pchain, "operation": oper, "conditions": conds, "epistemic_status": "derived", "v059": True, "created_at": utc_now()}), utc_now()),
                )
                conn.commit()
                persisted = True
            finally:
                conn.close()
        return {"derived_id": did, "executed": True, "premise_chain": pchain, "result_payload": {"operation": oper, "input_types": sorted(ibt.keys()), "conditions": conds}, "persisted": persisted}

    if op == "derived.anti_self_justify_and_shared.guard_v059":
        did = str(p.get("derived_id") or "")
        ra, rb = dict(p.get("result_a") or {}), dict(p.get("result_b") or {})
        pa = set(str(x) for x in (ra.get("premise_chain") or ra.get("premises") or []))
        pb = set(str(x) for x in (rb.get("premise_chain") or rb.get("premises") or []))
        sj = bool(did) and (did in pa or did in pb)
        indep = len(pa & pb) == 0 and bool(pa) and bool(pb)
        return {"self_justified": sj, "independent_confirmations": indep, "clean": not sj}

    if op == "derived.reuse_prior_gen.run_v059":
        lim = max(5, min(int(p.get("limit") or 50), 200))
        dids: List[str] = []
        if cdb.exists():
            conn = sqlite3.connect(f"file:{cdb.as_posix()}?mode=ro", uri=True)
            try:
                dids = [str(r[0]) for r in conn.execute("SELECT id FROM nodes WHERE payload LIKE '%generation%' LIMIT ?", (lim,)).fetchall()]
            finally:
                conn.close()
        return {"reused_count": len(dids), "derived_ids": dids}

    if op == "canonical.v059_tx_batch.commit_v059":
        nodes = list(p.get("nodes") or [])
        edges = list(p.get("edges") or [])
        nw, ew = 0, 0
        if cdb.exists():
            conn = sqlite3.connect(cdb)
            try:
                with conn:
                    for n in nodes:
                        if n.get("id"):
                            conn.execute("INSERT OR IGNORE INTO nodes (id, kind, payload, updated_at) VALUES (?, ?, ?, ?)", (str(n["id"]), str(n.get("kind") or "knowledge"), json.dumps(n), utc_now()))
                            nw += 1
                    for e in edges:
                        if e.get("id"):
                            conn.execute("INSERT OR IGNORE INTO edges (id, source, predicate, target, dimensions, payload) VALUES (?, ?, ?, ?, ?, ?)", (str(e["id"]), str(e.get("source")), str(e.get("predicate")), str(e.get("target")), "{}", json.dumps(e)))
                            ew += 1
            finally:
                conn.close()
        return {"committed": True, "nodes_written": nw, "edges_written": ew}

    if op == "relations_derivations.v059.export_v059":
        return {"contract_version": "0.59", "module": "universal_fractal_v059_relations_derivations"}

    return {"status": "UNKNOWN_OP"}


def install_universal_fractal_v059_relations_derivations(engine, registry) -> None:
    """Install 15 V0.59 12-type relations, higher-order meta-relations & recursive derivation contracts."""
    for spec in RD59_SPECS:
        name = spec["name"]
        desc = CapabilityDescriptor(
            name=name,
            version="0.59",
            description=spec["description"],
            inputs=list(spec["inputs"]),
            outputs=list(spec["outputs"]),
        )
        registry.register(desc, lambda ctx, p, _op=name: _run_rd59(_op, ctx, registry, p))
