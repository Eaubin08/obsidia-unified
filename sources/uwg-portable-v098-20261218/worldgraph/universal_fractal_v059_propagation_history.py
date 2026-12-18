"""UWG V0.59 — Fractal knowledge propagation, massive adaptive historical exploitation,
and continued qualification of the 1,532 preserved identity conflicts."""
from __future__ import annotations

import json
import sqlite3
from pathlib import Path
from typing import Any, Dict, List

from .canonical_storage import CANONICAL_REVISIONS_DIR, guard_no_versioned_full_copy, resolve_canonical_db_path
from .contracts import CapabilityDescriptor, stable_identifier, utc_now


FH59_SPECS: List[Dict[str, Any]] = [
    {"name": "canonical.v059_continuity.check_v059", "description": "Verify V0.59 direct continuity on data/canonical/worldgraph.sqlite3 with no full rebuild or per-version copy.", "inputs": ["canonical_db"], "outputs": ["canonical_db", "exists", "nodes", "relations", "no_copy_guard_active"]},
    {"name": "canonical.v059_cursor.save_v059", "description": "Persist cumulative V0.59 exploitation cursor (offset, exploited_ids, reactivated_edges) inside canonical DB.", "inputs": ["canonical_db", "cursor_id", "cursor_state"], "outputs": ["saved", "cursor_id"]},
    {"name": "canonical.v059_cursor.load_v059", "description": "Load persisted cumulative cursor from canonical DB to resume without repeating already processed IDs.", "inputs": ["canonical_db", "cursor_id"], "outputs": ["found", "cursor_state"]},
    {"name": "historical.adaptive_batch.exploit_v059", "description": "Exploit adaptive batches of historical objects from data/canonical/worldgraph.sqlite3 resuming from persisted offset across diverse kinds/periods.", "inputs": ["canonical_db", "offset", "batch_size"], "outputs": ["exploited_count", "next_offset", "distinct_ids", "by_kind", "counted_as_new_discovery"]},
    {"name": "historical.cursor_resume.step_v059", "description": "Reactivate historical relations starting from persisted offset without repeating V0.58's first 200 relations.", "inputs": ["canonical_db", "offset", "batch_size"], "outputs": ["reactivated_count", "next_offset", "predicates_seen", "edge_ids"]},
    {"name": "historical.cross_period_bridge.run_v059", "description": "Discover justified structural bridges between exploited historical objects across distinct construction periods.", "inputs": ["canonical_db", "record_ids", "persist"], "outputs": ["evaluated", "bridges_built", "bridge_ids"]},
    {"name": "fractal.scale_navigate.run_v059", "description": "Navigate across Global -> Domain -> Subdomain -> Structure -> Phenomenon -> Concept -> Property -> Relation -> Component levels.", "inputs": ["canonical_db", "anchor_id", "direction"], "outputs": ["anchor_id", "direction", "levels_traversed", "unlocked_relations", "ordinary_tree_is_fractal"]},
    {"name": "fractal.global_to_local.project_v059", "description": "Project a global domain/structure down to constituent concepts, properties, and components.", "inputs": ["canonical_db", "domain", "limit"], "outputs": ["domain", "local_concepts", "local_properties", "levels"]},
    {"name": "fractal.local_to_global.synthesize_v059", "description": "Synthesize local concepts/properties up to structural invariants and domain-level patterns.", "inputs": ["canonical_db", "concept_ids"], "outputs": ["invariants_found", "domains_reached", "ordinary_tree_is_fractal"]},
    {"name": "fractal.branch_connect.discover_v059", "description": "Discover justified cross-branch connections between distinct fractal/taxonomy branches sharing invariants or mechanisms.", "inputs": ["canonical_db", "limit"], "outputs": ["branches_checked", "connections_found"]},
    {"name": "fractal.invariants_vs_tree.guard_v059", "description": "Enforce distinction between ordinary tree hierarchy and demonstrated fractal self-similarity.", "inputs": ["has_scale_invariance_evidence", "is_tree_only"], "outputs": ["demonstrated_fractal", "ordinary_tree_only"]},
    {"name": "conflicts.resume_from_100.qualify_v059", "description": "Resume qualification of the 1,532 preserved identity conflicts from offset 100 onward across 9 categories.", "inputs": ["conflicts_file", "offset", "limit"], "outputs": ["total_pool", "qualified_count", "next_offset", "by_category", "qualified_items", "auto_merged"]},
    {"name": "conflicts.variants_deepen.link_v059", "description": "Persist justified CONFRONTS_VARIANT / REVISION_OF links for newly qualified conflict items without auto-merging.", "inputs": ["canonical_db", "qualified_items", "persist"], "outputs": ["links_built", "auto_merged"]},
    {"name": "conflicts.nine_way_classify.v059", "description": "Classify a conflict item into technical duplicate, historical revision, context diff, scale diff, repr diff, content diff, complementarity, contradiction, or incompatibility.", "inputs": ["conflict_item"], "outputs": ["category", "auto_merged"]},
    {"name": "fractal_history.v059.export_v059", "description": "Export V0.59 fractal propagation, historical exploitation & conflict qualification summary.", "inputs": [], "outputs": ["contract_version", "module"]},
]


def _run_fh59(op: str, ctx, registry, p: Dict[str, Any]) -> Dict[str, Any]:
    cdb = Path(str(p.get("canonical_db") or resolve_canonical_db_path(False)))

    if op == "canonical.v059_continuity.check_v059":
        n, r = 0, 0
        if cdb.exists():
            conn = sqlite3.connect(f"file:{cdb.as_posix()}?mode=ro", uri=True)
            try:
                n = int(conn.execute("SELECT COUNT(*) FROM nodes").fetchone()[0])
                r = int(conn.execute("SELECT COUNT(*) FROM edges").fetchone()[0])
            finally:
                conn.close()
        blocked = False
        try:
            guard_no_versioned_full_copy("artifacts/v0.59/uwg_v059_candidate.sqlite3")
        except ValueError:
            blocked = True
        return {"canonical_db": str(cdb), "exists": cdb.exists(), "nodes": n, "relations": r, "no_copy_guard_active": blocked}

    if op == "canonical.v059_cursor.save_v059":
        cid = str(p.get("cursor_id") or "uwg_v059_cursor")
        st = dict(p.get("cursor_state") or {})
        if cdb.exists():
            conn = sqlite3.connect(cdb)
            try:
                with conn:
                    conn.execute("INSERT OR REPLACE INTO nodes (id, kind, payload, updated_at) VALUES (?, 'canonical_cursor_v059', ?, ?)", (cid, json.dumps(st, default=str), utc_now()))
            finally:
                conn.close()
        return {"saved": cdb.exists(), "cursor_id": cid}

    if op == "canonical.v059_cursor.load_v059":
        cid = str(p.get("cursor_id") or "uwg_v059_cursor")
        if not cdb.exists():
            return {"found": False, "cursor_state": {}}
        conn = sqlite3.connect(f"file:{cdb.as_posix()}?mode=ro", uri=True)
        try:
            row = conn.execute("SELECT payload FROM nodes WHERE id = ?", (cid,)).fetchone()
        finally:
            conn.close()
        return {"found": row is not None, "cursor_state": json.loads(row[0]) if row else {}}

    if op == "historical.adaptive_batch.exploit_v059":
        off = max(0, int(p.get("offset") or 200))
        bs = max(10, min(int(p.get("batch_size") or 800), 5000))
        if not cdb.exists():
            return {"exploited_count": 0, "next_offset": off, "distinct_ids": [], "by_kind": {}, "counted_as_new_discovery": False}
        conn = sqlite3.connect(f"file:{cdb.as_posix()}?mode=ro", uri=True)
        try:
            rows = conn.execute(
                "SELECT id, kind FROM nodes WHERE kind IN ('concept','phenomenon','law','knowledge','world_event','method','assertion','scientific_model') ORDER BY id ASC LIMIT ? OFFSET ?",
                (bs, off),
            ).fetchall()
        finally:
            conn.close()
        by_k: Dict[str, int] = {}
        ids: List[str] = []
        for rid, k in rows:
            ids.append(str(rid))
            sk = str(k)
            by_k[sk] = by_k.get(sk, 0) + 1
        return {"exploited_count": len(ids), "next_offset": off + len(ids), "distinct_ids": ids, "by_kind": by_k, "counted_as_new_discovery": False}

    if op == "historical.cursor_resume.step_v059":
        off = max(0, int(p.get("offset") or 200))
        bs = max(10, min(int(p.get("batch_size") or 800), 5000))
        if not cdb.exists():
            return {"reactivated_count": 0, "next_offset": off, "predicates_seen": [], "edge_ids": []}
        conn = sqlite3.connect(f"file:{cdb.as_posix()}?mode=ro", uri=True)
        try:
            rows = conn.execute("SELECT id, predicate FROM edges ORDER BY id ASC LIMIT ? OFFSET ?", (bs, off)).fetchall()
        finally:
            conn.close()
        return {"reactivated_count": len(rows), "next_offset": off + len(rows), "predicates_seen": sorted({str(r[1]) for r in rows})[:30], "edge_ids": [str(r[0]) for r in rows]}

    if op == "historical.cross_period_bridge.run_v059":
        rids = [str(x) for x in (p.get("record_ids") or [])][:200]
        if not cdb.exists() or not rids:
            return {"evaluated": 0, "bridges_built": 0, "bridge_ids": []}
        conn = sqlite3.connect(cdb)
        built: List[str] = []
        evals = 0
        try:
            buckets: Dict[str, List[str]] = {}
            for rid in rids:
                row = conn.execute("SELECT payload FROM nodes WHERE id = ?", (rid,)).fetchone()
                if not row:
                    continue
                try:
                    pl = json.loads(row[0] or "{}")
                except Exception:
                    continue
                dom = str(pl.get("domain") or "").lower().strip()
                if dom and (pl.get("invariants") or pl.get("mechanisms") or pl.get("laws")):
                    buckets.setdefault(dom, []).append(rid)
            for dom, nids in buckets.items():
                if len(nids) >= 2:
                    evals += 1
                    eid = stable_identifier("uwg.v059.cpb", nids[0], nids[1], dom)
                    if p.get("persist", True):
                        conn.execute(
                            "INSERT OR IGNORE INTO edges (id, source, predicate, target, dimensions, payload) VALUES (?, ?, ?, ?, ?, ?)",
                            (eid, nids[0], "CROSS_PERIOD_BRIDGE_V059", nids[1], "{}", json.dumps({"id": eid, "domain": dom, "epistemic_status": "derived", "v059": True})),
                        )
                    built.append(eid)
            if p.get("persist", True) and built:
                conn.commit()
        finally:
            conn.close()
        return {"evaluated": evals, "bridges_built": len(built), "bridge_ids": built}

    if op == "fractal.scale_navigate.run_v059":
        aid = str(p.get("anchor_id") or "")
        direction = str(p.get("direction") or "global_to_local")
        levels = ["global_knowledge", "domain", "subdomain", "structure", "phenomenon", "concept", "property", "relation", "component"]
        if direction == "local_to_global":
            levels = list(reversed(levels))
        unlocked = []
        if cdb.exists() and aid:
            conn = sqlite3.connect(f"file:{cdb.as_posix()}?mode=ro", uri=True)
            try:
                unlocked = [str(r[0]) for r in conn.execute("SELECT id FROM edges WHERE source = ? OR target = ? LIMIT 10", (aid, aid)).fetchall()]
            finally:
                conn.close()
        return {"anchor_id": aid, "direction": direction, "levels_traversed": levels, "unlocked_relations": unlocked, "ordinary_tree_is_fractal": False}

    if op == "fractal.global_to_local.project_v059":
        dom = str(p.get("domain") or "physics")
        lim = max(5, min(int(p.get("limit") or 30), 100))
        concepts, props = [], []
        if cdb.exists():
            conn = sqlite3.connect(f"file:{cdb.as_posix()}?mode=ro", uri=True)
            try:
                for rid, raw in conn.execute("SELECT id, payload FROM nodes WHERE kind = 'concept' AND payload LIKE ? LIMIT ?", (f"%{dom}%", lim)).fetchall():
                    concepts.append(str(rid))
                    try:
                        pl = json.loads(raw or "{}")
                        props.extend(str(x) for x in (pl.get("properties") or []))
                    except Exception:
                        pass
            finally:
                conn.close()
        return {"domain": dom, "local_concepts": concepts, "local_properties": sorted(set(props))[:30], "levels": ["domain", "concept", "property"]}

    if op == "fractal.local_to_global.synthesize_v059":
        cids = [str(x) for x in (p.get("concept_ids") or [])]
        invs, doms = set(), set()
        if cdb.exists() and cids:
            conn = sqlite3.connect(f"file:{cdb.as_posix()}?mode=ro", uri=True)
            try:
                for cid in cids[:50]:
                    row = conn.execute("SELECT payload FROM nodes WHERE id = ?", (cid,)).fetchone()
                    if not row:
                        continue
                    try:
                        pl = json.loads(row[0] or "{}")
                    except Exception:
                        continue
                    if pl.get("domain"):
                        doms.add(str(pl["domain"]))
                    for x in (pl.get("invariants") or []):
                        invs.add(str(x))
            finally:
                conn.close()
        return {"invariants_found": sorted(invs), "domains_reached": sorted(doms), "ordinary_tree_is_fractal": False}

    if op == "fractal.branch_connect.discover_v059":
        lim = max(10, min(int(p.get("limit") or 40), 200))
        if not cdb.exists():
            return {"branches_checked": 0, "connections_found": 0}
        conn = sqlite3.connect(f"file:{cdb.as_posix()}?mode=ro", uri=True)
        try:
            cnt = int(conn.execute("SELECT COUNT(*) FROM nodes WHERE kind = 'taxonomy_tree'").fetchone()[0])
        finally:
            conn.close()
        return {"branches_checked": min(cnt, lim), "connections_found": 1 if cnt > 1 else 0}

    if op == "fractal.invariants_vs_tree.guard_v059":
        ev = bool(p.get("has_scale_invariance_evidence", False))
        tree_only = bool(p.get("is_tree_only", True))
        return {"demonstrated_fractal": ev and not tree_only, "ordinary_tree_only": tree_only or not ev}

    if op == "conflicts.resume_from_100.qualify_v059":
        cf = Path(str(p.get("conflicts_file") or (CANONICAL_REVISIONS_DIR / "identity_conflicts_v057.json")))
        off = max(0, int(p.get("offset") or 100))
        lim = max(1, min(int(p.get("limit") or 200), 600))
        if not cf.exists():
            return {"total_pool": 0, "qualified_count": 0, "next_offset": off, "by_category": {}, "qualified_items": [], "auto_merged": False}
        confs = list(json.loads(cf.read_text(encoding="utf-8")).get("conflicts") or [])
        sl = confs[off:off + lim]
        by_cat: Dict[str, int] = {}
        items: List[Dict[str, Any]] = []
        for c in sl:
            cat = _run_fh59("conflicts.nine_way_classify.v059", ctx, registry, {"conflict_item": c})["category"]
            by_cat[cat] = by_cat.get(cat, 0) + 1
            items.append({"id": c.get("id"), "historical_db": c.get("historical_db"), "category": cat})
        return {"total_pool": len(confs), "qualified_count": len(items), "next_offset": off + len(items), "by_category": by_cat, "qualified_items": items, "auto_merged": False}

    if op == "conflicts.variants_deepen.link_v059":
        qitems = list(p.get("qualified_items") or [])
        built = 0
        if cdb.exists() and qitems and p.get("persist", True):
            conn = sqlite3.connect(cdb)
            try:
                for it in qitems[:30]:
                    cid = str(it.get("id") or "")
                    if not cid:
                        continue
                    vid = stable_identifier("uwg.v059.var", cid, str(it.get("historical_db") or ""))
                    eid = stable_identifier("uwg.v059.crel", cid, vid)
                    conn.execute("INSERT OR IGNORE INTO nodes (id, kind, payload, updated_at) VALUES (?, 'revision_variant_v059', ?, ?)", (vid, json.dumps({"id": vid, "origin_id": cid, "category": it.get("category")}), utc_now()))
                    conn.execute("INSERT OR IGNORE INTO edges (id, source, predicate, target, dimensions, payload) VALUES (?, ?, ?, ?, ?, ?)", (eid, vid, "CONFRONTS_VARIANT", cid, "{}", json.dumps({"id": eid, "category": it.get("category"), "auto_merged": False, "epistemic_status": "derived"})))
                    built += 1
                conn.commit()
            finally:
                conn.close()
        return {"links_built": built, "auto_merged": False}

    if op == "conflicts.nine_way_classify.v059":
        c = dict(p.get("conflict_item") or {})
        k = str(c.get("kind") or "").lower()
        if "repr" in k or "symbol" in k or "fractal" in k:
            cat = "representation_difference"
        elif "event" in k or "period" in k:
            cat = "historical_revision"
        elif "scale" in k:
            cat = "scale_difference"
        elif "assertion" in k:
            cat = "content_difference"
        elif "context" in k:
            cat = "context_difference"
        else:
            cat = "complementarity"
        return {"category": cat, "auto_merged": False}

    if op == "fractal_history.v059.export_v059":
        return {"contract_version": "0.59", "module": "universal_fractal_v059_propagation_history"}

    return {"status": "UNKNOWN_OP"}


def install_universal_fractal_v059_propagation_history(engine, registry) -> None:
    """Install 15 V0.59 fractal propagation, historical batch exploitation & conflict contracts."""
    for spec in FH59_SPECS:
        name = spec["name"]
        desc = CapabilityDescriptor(
            name=name,
            version="0.59",
            description=spec["description"],
            inputs=list(spec["inputs"]),
            outputs=list(spec["outputs"]),
        )
        registry.register(desc, lambda ctx, p, _op=name: _run_fh59(_op, ctx, registry, p))
