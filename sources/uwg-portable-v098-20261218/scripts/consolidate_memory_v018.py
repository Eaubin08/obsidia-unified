"""Build a non-destructive candidate consolidation from selected UWG SQLite histories."""
from __future__ import annotations

import hashlib
import json
import sqlite3
from collections import Counter, defaultdict
from pathlib import Path
from urllib.parse import quote

from worldgraph.storage import GraphStore

ROOT = Path(__file__).resolve().parents[1]
SOURCES = [
    ROOT / "data/v0.12_real_corpus.sqlite3",
    ROOT / "data/v0.13_live_corpus6.sqlite3",
    ROOT / "data/v0.13_real_corpus.sqlite3",
    ROOT / "data/v0.14_real_comprehension_v7.sqlite3",
    ROOT / "data/v0.15_real_semantic_composition_v9.sqlite3",
    ROOT / "data/v0.16_semantic_learning.sqlite3",
    ROOT / "data/v0.17_build_final2.sqlite3",
    ROOT / "data/worldgraph.sqlite3",
]
OUT = ROOT / "artifacts/v0.18/historical_memory_candidate.sqlite3"
REPORT = ROOT / "artifacts/v0.18/HISTORICAL_MEMORY_CONSOLIDATION_V0.18.json"
REF_KEYS = {"source_id", "target_id", "subject_id", "object_id", "record_id", "proposition_id", "concept_id", "method_id", "parent_id", "previous_id", "next_id", "from_id", "to_id", "referenced_ids", "provenance_ids", "participants", "member_ids", "point_ids"}


def canonical(value):
    return json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":"))


def read_db(path):
    uri = "file:" + quote(str(path.resolve()).replace("\\", "/"), safe="/:.") + "?mode=ro"
    con = sqlite3.connect(uri, uri=True)
    con.row_factory = sqlite3.Row
    tables = {x[0] for x in con.execute("SELECT name FROM sqlite_master WHERE type='table'")}
    nodes = con.execute("SELECT id,kind,payload FROM nodes").fetchall() if "nodes" in tables else []
    edges = con.execute("SELECT * FROM edges").fetchall() if "edges" in tables else []
    return con, nodes, edges, tables


def main():
    OUT.parent.mkdir(parents=True, exist_ok=True)
    if OUT.exists():
        raise SystemExit(f"Refusing to overwrite existing candidate: {OUT}")
    available = [p for p in SOURCES if p.is_file()]
    entries, source_data = [], []
    for path in available:
        con, nodes, edges, tables = read_db(path)
        rows = []
        for row in nodes:
            payload = json.loads(row["payload"])
            rows.append({"id": row["id"], "kind": row["kind"], "payload": payload, "canonical": canonical(payload)})
        source_data.append((path, rows, edges, tables))
        entries.append({"path": str(path.relative_to(ROOT)), "sha256": hashlib.sha256(path.read_bytes()).hexdigest(), "nodes": len(nodes), "edges": len(edges), "tables": sorted(tables)})
        con.close()

    # Identical ID+kind+payload records are shared. Conflicting identities get
    # namespaced IDs, and all known references in their source database follow.
    known, maps, collision_rows = {}, {}, []
    for path, rows, _, _ in source_data:
        remap = {}
        for item in rows:
            old = item["id"]
            fingerprint = (item["kind"], item["canonical"])
            if old not in known:
                known[old] = fingerprint
                remap[old] = old
            elif known[old] == fingerprint:
                remap[old] = old
            else:
                remap[old] = f"{path.stem}::{old}"
                collision_rows.append({"source": str(path.relative_to(ROOT)), "original_id": old, "candidate_id": remap[old], "kind": item["kind"], "status": "conflict_preserved"})
        maps[str(path)] = remap

    def remap_refs(value, mapping, key=""):
        if isinstance(value, dict):
            return {k: remap_refs(v, mapping, k) for k, v in value.items()}
        if isinstance(value, list):
            if key in REF_KEYS:
                return [mapping.get(x, x) if isinstance(x, str) else remap_refs(x, mapping, key) for x in value]
            return [remap_refs(x, mapping, key) for x in value]
        if isinstance(value, str) and key in REF_KEYS:
            return mapping.get(value, value)
        return value

    store = GraphStore(OUT)
    node_counts, exact_duplicates, inserted = Counter(), 0, 0
    edge_seen, edge_fingerprints, edge_inserted = set(), {}, 0
    labels = defaultdict(list)
    try:
        for path, rows, edges, _ in source_data:
            mapping = maps[str(path)]
            for item in rows:
                new_id = mapping[item["id"]]
                if store.node_kind(new_id):
                    exact_duplicates += 1
                    continue
                payload = remap_refs(item["payload"], mapping)
                payload["id"] = new_id
                payload.setdefault("context", {})
                payload["context"].setdefault("historical_consolidation", {})
                payload["context"]["historical_consolidation"] = {"source_database": str(path.relative_to(ROOT)), "source_node_id": item["id"], "candidate_only": True}
                store.put_node(payload, item["kind"])
                node_counts[item["kind"]] += 1
                inserted += 1
                label = str(payload.get("label") or payload.get("name") or "").casefold().strip()
                domain = str(payload.get("domain") or payload.get("context", {}).get("domain") or "").casefold().strip()
                if label:
                    labels[(item["kind"], domain, " ".join(label.split()))].append(new_id)
            for edge in edges:
                raw = json.loads(edge["payload"])
                edge_id = str(raw.get("id") or edge["id"])
                new_edge_id = mapping.get(edge_id, edge_id)
                edge_fingerprint = canonical(raw)
                if new_edge_id in edge_fingerprints:
                    if edge_fingerprints[new_edge_id] == edge_fingerprint:
                        continue
                    new_edge_id = f"{path.stem}::{new_edge_id}"
                edge_fingerprints[new_edge_id] = edge_fingerprint
                edge_seen.add(new_edge_id)
                source = mapping.get(edge["source"], edge["source"])
                target = mapping.get(edge["target"], edge["target"])
                raw = remap_refs(raw, mapping)
                raw["id"] = new_edge_id
                raw.setdefault("subject_id", source)
                raw.setdefault("object_id", target)
                raw.setdefault("predicate", edge["predicate"])
                raw.setdefault("participants", [source, target])
                store.put_edge(raw)
                edge_inserted += 1
        duplicate_candidates = [{"kind": k[0], "domain": k[1], "normalized_label": k[2], "record_ids": sorted(set(v)), "merge_performed": False} for k, v in labels.items() if len(set(v)) > 1]
        report = {"status": "CANDIDATE_BUILT_NON_DESTRUCTIVE", "candidate_database": str(OUT.relative_to(ROOT)), "source_databases": entries, "nodes_inserted": inserted, "nodes_by_kind": dict(sorted(node_counts.items())), "exact_duplicates_skipped": exact_duplicates, "identity_conflicts_preserved": collision_rows, "edges_inserted": edge_inserted, "duplicate_candidates_not_merged": duplicate_candidates, "historical_sources_mutated": False, "canonical_memory_replaced": False, "notes": ["Only the selected representative database from each version family was included.", "Duplicate labels identify review candidates only; no semantic identity merge was performed.", "Historical statuses and source IDs are preserved with candidate consolidation metadata.", "Raw source contents are not imported as a separate document library; only graph records in selected SQLite databases are consolidated."]}
        REPORT.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    finally:
        store.close()
    print(json.dumps({"report": str(REPORT), "candidate": str(OUT), "nodes": inserted, "edges": edge_inserted, "exact_duplicates_skipped": exact_duplicates, "conflict_records": len(collision_rows), "duplicate_label_groups": len(duplicate_candidates)}, ensure_ascii=False))


if __name__ == "__main__":
    main()
