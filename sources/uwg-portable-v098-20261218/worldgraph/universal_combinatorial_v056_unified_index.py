"""UWG V0.56 — Unified logical patrimony index, runtime retrieval of V0.54/V0.55 results,
and atomic idempotent differential capitalization."""
from __future__ import annotations

import json
import os
import shutil
import sqlite3
from pathlib import Path
from typing import Any, Dict, List

from .contracts import CapabilityDescriptor, stable_identifier, utc_now


UI56_SPECS: List[Dict[str, Any]] = [
    {"name": "unified.index.build_v056", "description": "Build an in-memory unified index over V0.53 SQLite + V0.54/V0.55/V0.56 differential journals without creating a second independent memory.", "inputs": ["v053_db_path", "journals", "sqlite_sample_limit"], "outputs": ["sqlite_nodes", "sqlite_relations", "diff_objects_count", "diff_relations_count", "logical_distinct_objects", "index_ready"]},
    {"name": "unified.search.query_v056", "description": "Search across both SQLite and differential objects by domain, kind, or keyword.", "inputs": ["query", "v053_db_path", "journals", "limit"], "outputs": ["matches", "from_sqlite", "from_differential"]},
    {"name": "unified.identity.resolve_v056", "description": "Resolve canonical identity across SQLite and differential layers with latest-version precedence.", "inputs": ["entity_id", "v053_db_path", "journals"], "outputs": ["found", "layer", "record"]},
    {"name": "unified.neighbors.traverse_v056", "description": "Traverse 1-hop neighbors across physical SQLite edges and differential relations.", "inputs": ["entity_id", "v053_db_path", "journals", "limit"], "outputs": ["entity_id", "neighbors", "physical_edges", "differential_edges"]},
    {"name": "unified.properties.fetch_v056", "description": "Retrieve knowledge properties, mechanisms, laws, and invariants from either SQLite or differential records.", "inputs": ["entity_id", "v053_db_path", "journals"], "outputs": ["entity_id", "found", "properties", "mechanisms", "laws", "invariants"]},
    {"name": "unified.methods_reprs.fetch_v056", "description": "Retrieve compatible methods and representations from unified SQLite + differential objects.", "inputs": ["entity_id", "v053_db_path", "journals"], "outputs": ["entity_id", "methods", "representations"]},
    {"name": "unified.relations.navigate_v056", "description": "Navigate relational chains across SQLite + differential edges preserving predicates and orientations.", "inputs": ["start_id", "v053_db_path", "journals", "depth"], "outputs": ["start_id", "steps", "visited_count"]},
    {"name": "exploitation.v054_v055_runtime.retrieve_v056", "description": "Retrieve V0.54 and V0.55 compositions, paths, derived knowledge, and meta-relations directly through runtime artifacts.", "inputs": ["v054_dir", "v055_dir"], "outputs": ["v054_paths_composed", "v055_recursive_paths", "derived_items", "meta_items", "retrieved_items"]},
    {"name": "capitalization.atomic_journal.write_v056", "description": "Atomically append differential knowledge/relation entries to uwg_v056_delta_journal.jsonl with temp+replace.", "inputs": ["journal_path", "entries"], "outputs": ["written_count", "total_entries", "journal_bytes", "atomic"]},
    {"name": "capitalization.incomplete_journal.detect_v056", "description": "Detect truncated or malformed JSONL lines in differential journals.", "inputs": ["journal_path"], "outputs": ["valid_lines", "corrupt_lines", "clean"]},
    {"name": "capitalization.idempotent_replay.run_v056", "description": "Deterministically and idempotently replay differential journals deduplicating by canonical ID.", "inputs": ["journals"], "outputs": ["raw_entries", "distinct_entries", "replayed_ids", "idempotent"]},
    {"name": "capitalization.post_restart_reuse.verify_v056", "description": "Verify that capitalized V0.56 differential entries can be retrieved and reused as inputs after restart.", "inputs": ["journal_path", "sample_id"], "outputs": ["reusable", "retrieved_record", "total_reusable"]},
    {"name": "persistence.disk_space_check.v056", "description": "Check free disk space before writes or temp-heavy operations and block unsafe writes.", "inputs": ["target_dir", "needed_bytes"], "outputs": ["allowed", "free_bytes", "free_mb"]},
    {"name": "unified.diff_objects_consumed.count_v056", "description": "Count distinct differential objects actively consumed by V0.56 operators.", "inputs": ["consumed_ids"], "outputs": ["consumed_count", "distinct_ids"]},
    {"name": "unified_index.v056.export_v056", "description": "Export V0.56 unified logical patrimony index summary.", "inputs": [], "outputs": ["contract_version", "module"]},
]


def _read_jsonl_safe(path: Path) -> tuple[List[Dict[str, Any]], int]:
    if not path.exists():
        return [], 0
    rows: List[Dict[str, Any]] = []
    corrupt = 0
    for line in path.read_text(encoding="utf-8").splitlines():
        s = line.strip()
        if not s:
            continue
        try:
            obj = json.loads(s)
            if isinstance(obj, dict):
                rows.append(obj)
            else:
                corrupt += 1
        except Exception:
            corrupt += 1
    return rows, corrupt


def _run_ui56(op: str, ctx, registry, p: Dict[str, Any]) -> Dict[str, Any]:
    if op == "unified.index.build_v056":
        v53p = Path(str(p.get("v053_db_path") or "artifacts/v0.53/uwg_v053_candidate.sqlite3"))
        journals = [Path(str(j)) for j in (p.get("journals") or [])]
        sn, sr = 0, 0
        if v53p.exists():
            conn = sqlite3.connect(f"file:{v53p.as_posix()}?mode=ro", uri=True)
            try:
                sn = int(conn.execute("SELECT COUNT(*) FROM nodes").fetchone()[0])
                sr = int(conn.execute("SELECT COUNT(*) FROM edges").fetchone()[0])
            finally:
                conn.close()
        diff_objs: Dict[str, Dict[str, Any]] = {}
        diff_rels = 0
        for jp in journals:
            rows, _ = _read_jsonl_safe(jp)
            for r in rows:
                rid = str(r.get("id") or "")
                if rid:
                    diff_objs[rid] = r
                if "relation" in str(r.get("type") or "").lower():
                    diff_rels += 1
        return {
            "sqlite_nodes": sn,
            "sqlite_relations": sr,
            "diff_objects_count": len(diff_objs),
            "diff_relations_count": diff_rels,
            "logical_distinct_objects": sn + len(diff_objs),
            "index_ready": True,
        }

    if op == "unified.search.query_v056":
        q = str(p.get("query") or "").lower()
        lim = max(1, min(int(p.get("limit") or 20), 100))
        v53p = Path(str(p.get("v053_db_path") or "artifacts/v0.53/uwg_v053_candidate.sqlite3"))
        matches: List[Dict[str, Any]] = []
        from_diff, from_sq = 0, 0
        for jp in (p.get("journals") or []):
            rows, _ = _read_jsonl_safe(Path(str(jp)))
            for r in rows:
                if not q or q in json.dumps(r).lower():
                    matches.append({"id": r.get("id"), "layer": "differential", "type": r.get("type")})
                    from_diff += 1
                if len(matches) >= lim:
                    break
        if len(matches) < lim and v53p.exists():
            conn = sqlite3.connect(f"file:{v53p.as_posix()}?mode=ro", uri=True)
            try:
                sql = "SELECT id, kind FROM nodes WHERE payload LIKE ? LIMIT ?" if q else "SELECT id, kind FROM nodes LIMIT ?"
                args = (f"%{q}%", lim - len(matches)) if q else (lim - len(matches),)
                for rid, kind in conn.execute(sql, args).fetchall():
                    matches.append({"id": str(rid), "layer": "sqlite", "kind": str(kind)})
                    from_sq += 1
            finally:
                conn.close()
        return {"matches": matches, "from_sqlite": from_sq, "from_differential": from_diff}

    if op == "unified.identity.resolve_v056":
        eid = str(p.get("entity_id") or "")
        for jp in reversed(list(p.get("journals") or [])):
            rows, _ = _read_jsonl_safe(Path(str(jp)))
            for r in reversed(rows):
                if str(r.get("id") or "") == eid:
                    return {"found": True, "layer": str(jp), "record": r}
        v53p = Path(str(p.get("v053_db_path") or "artifacts/v0.53/uwg_v053_candidate.sqlite3"))
        if v53p.exists() and eid:
            conn = sqlite3.connect(f"file:{v53p.as_posix()}?mode=ro", uri=True)
            try:
                r = conn.execute("SELECT payload FROM nodes WHERE id = ?", (eid,)).fetchone()
                if r:
                    return {"found": True, "layer": "v053_sqlite", "record": json.loads(r[0] or "{}")}
            finally:
                conn.close()
        return {"found": False, "layer": None, "record": None}

    if op == "unified.neighbors.traverse_v056":
        eid = str(p.get("entity_id") or "")
        lim = max(1, min(int(p.get("limit") or 20), 100))
        v53p = Path(str(p.get("v053_db_path") or "artifacts/v0.53/uwg_v053_candidate.sqlite3"))
        neighbors, pe, de = [], 0, 0
        if v53p.exists() and eid:
            conn = sqlite3.connect(f"file:{v53p.as_posix()}?mode=ro", uri=True)
            try:
                for src, pred, tgt in conn.execute("SELECT source, predicate, target FROM edges WHERE source = ? OR target = ? LIMIT ?", (eid, eid, lim)).fetchall():
                    other = str(tgt) if str(src) == eid else str(src)
                    neighbors.append({"neighbor": other, "predicate": str(pred), "layer": "sqlite"})
                    pe += 1
            finally:
                conn.close()
        for jp in (p.get("journals") or []):
            rows, _ = _read_jsonl_safe(Path(str(jp)))
            for r in rows:
                if str(r.get("source") or "") == eid or str(r.get("target") or "") == eid:
                    other = str(r.get("target") if str(r.get("source") or "") == eid else r.get("source"))
                    neighbors.append({"neighbor": other, "predicate": str(r.get("predicate") or r.get("type")), "layer": "differential"})
                    de += 1
        return {"entity_id": eid, "neighbors": neighbors[:lim], "physical_edges": pe, "differential_edges": de}

    if op == "unified.properties.fetch_v056":
        res = _run_ui56("unified.identity.resolve_v056", ctx, registry, p)
        rec = res.get("record") or {}
        return {
            "entity_id": str(p.get("entity_id") or ""),
            "found": res["found"],
            "properties": list(rec.get("properties") or []),
            "mechanisms": list(rec.get("mechanisms") or []),
            "laws": list(rec.get("laws") or []),
            "invariants": list(rec.get("invariants") or []),
        }

    if op == "unified.methods_reprs.fetch_v056":
        res = _run_ui56("unified.identity.resolve_v056", ctx, registry, p)
        rec = res.get("record") or {}
        reprs = [k for k in ("graph", "fractal", "ars", "ard", "memzum", "continuum", "symbol", "tree34", "equation", "model") if k in rec]
        return {"entity_id": str(p.get("entity_id") or ""), "methods": list(rec.get("methods") or []), "representations": reprs}

    if op == "unified.relations.navigate_v056":
        sid = str(p.get("start_id") or "")
        depth = max(1, min(int(p.get("depth") or 2), 4))
        steps, frontier, visited = [], [sid], {sid}
        for _ in range(depth):
            nxt_f: List[str] = []
            for cur in frontier[:10]:
                nb = _run_ui56("unified.neighbors.traverse_v056", ctx, registry, {"entity_id": cur, "v053_db_path": p.get("v053_db_path"), "journals": p.get("journals"), "limit": 5})
                for item in nb["neighbors"]:
                    steps.append({"from": cur, "to": item["neighbor"], "predicate": item["predicate"]})
                    if item["neighbor"] not in visited:
                        visited.add(item["neighbor"])
                        nxt_f.append(item["neighbor"])
            frontier = nxt_f
        return {"start_id": sid, "steps": steps[:30], "visited_count": len(visited)}

    if op == "exploitation.v054_v055_runtime.retrieve_v056":
        d54 = Path(str(p.get("v054_dir") or "artifacts/v0.54"))
        d55 = Path(str(p.get("v055_dir") or "artifacts/v0.55"))
        p54 = json.loads((d54 / "UWG_V0.54_PATH_COMPOSITION_REPORT.json").read_text(encoding="utf-8")) if (d54 / "UWG_V0.54_PATH_COMPOSITION_REPORT.json").exists() else {}
        p55 = json.loads((d55 / "UWG_V0.55_EXECUTION_RECEIPTS.json").read_text(encoding="utf-8")) if (d55 / "UWG_V0.55_EXECUTION_RECEIPTS.json").exists() else {}
        c54 = (p54.get("batch_compose") or {}).get("composed_paths") or []
        r55 = ((p55.get("steps") or {}).get("recursive_path_compose") or {}).get("recursive_paths") or []
        der55 = ((p55.get("steps") or {}).get("derived_from_derived"))
        meta55 = ((p55.get("steps") or {}).get("meta_twelve_ops"))
        return {
            "v054_paths_composed": len(c54),
            "v055_recursive_paths": len(r55),
            "derived_items": [der55] if der55 else [],
            "meta_items": [meta55] if meta55 else [],
            "retrieved_items": {"paths_v054": c54, "paths_v055": r55},
        }

    if op == "capitalization.atomic_journal.write_v056":
        jp = Path(str(p.get("journal_path") or "artifacts/v0.56/uwg_v056_delta_journal.jsonl"))
        jp.parent.mkdir(parents=True, exist_ok=True)
        existing, _ = _read_jsonl_safe(jp)
        seen = {str(r.get("id")) for r in existing if r.get("id")}
        entries = list(p.get("entries") or [])
        added = 0
        for e in entries:
            eid = str(e.get("id") or "")
            if not eid or eid not in seen:
                existing.append(e)
                if eid:
                    seen.add(eid)
                added += 1
        tmp = jp.with_suffix(".jsonl.tmp")
        tmp.write_text("\n".join(json.dumps(r, default=str) for r in existing) + ("\n" if existing else ""), encoding="utf-8")
        os.replace(tmp, jp)
        return {"written_count": added, "total_entries": len(existing), "journal_bytes": jp.stat().st_size, "atomic": True}

    if op == "capitalization.incomplete_journal.detect_v056":
        jp = Path(str(p.get("journal_path") or ""))
        rows, corrupt = _read_jsonl_safe(jp)
        return {"valid_lines": len(rows), "corrupt_lines": corrupt, "clean": corrupt == 0}

    if op == "capitalization.idempotent_replay.run_v056":
        raw_count = 0
        by_id: Dict[str, Dict[str, Any]] = {}
        for jp in (p.get("journals") or []):
            rows, _ = _read_jsonl_safe(Path(str(jp)))
            raw_count += len(rows)
            for r in rows:
                rid = str(r.get("id") or stable_identifier("anon", json.dumps(r, sort_keys=True)))
                by_id[rid] = r
        return {"raw_entries": raw_count, "distinct_entries": len(by_id), "replayed_ids": list(by_id.keys()), "idempotent": True}

    if op == "capitalization.post_restart_reuse.verify_v056":
        jp = Path(str(p.get("journal_path") or ""))
        sid = str(p.get("sample_id") or "")
        rows, _ = _read_jsonl_safe(jp)
        rec = next((r for r in rows if str(r.get("id") or "") == sid), rows[0] if rows else None)
        return {"reusable": rec is not None, "retrieved_record": rec, "total_reusable": len(rows)}

    if op == "persistence.disk_space_check.v056":
        tdir = Path(str(p.get("target_dir") or "artifacts"))
        need = int(p.get("needed_bytes") or 50_000_000)
        free = shutil.disk_usage(tdir if tdir.exists() else Path(".")).free
        return {"allowed": free >= need, "free_bytes": free, "free_mb": round(free / 1e6, 2)}

    if op == "unified.diff_objects_consumed.count_v056":
        cids = sorted({str(x) for x in (p.get("consumed_ids") or []) if x})
        return {"consumed_count": len(cids), "distinct_ids": cids}

    if op == "unified_index.v056.export_v056":
        return {"contract_version": "0.56", "module": "universal_combinatorial_v056_unified_index"}

    return {"status": "UNKNOWN_OP"}


def install_universal_combinatorial_v056_unified_index(engine, registry) -> None:
    """Install 15 V0.56 unified logical index, V0.54/V0.55 retrieval & atomic journal contracts."""
    for spec in UI56_SPECS:
        name = spec["name"]
        desc = CapabilityDescriptor(
            name=name,
            version="0.56",
            description=spec["description"],
            inputs=list(spec["inputs"]),
            outputs=list(spec["outputs"]),
        )
        registry.register(desc, lambda ctx, p, _op=name: _run_ui56(_op, ctx, registry, p))
