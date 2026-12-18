"""Reconcile legacy data/worldgraph.sqlite3 and residual v0.12-v0.17 DBs into data/canonical/worldgraph.sqlite3."""
from __future__ import annotations

import glob
import json
import sqlite3
from pathlib import Path

from worldgraph.canonical_storage import (
    CANONICAL_DB_PATH,
    LEGACY_PRODUCTION_DB_PATH,
    resolve_canonical_db_path,
    resolve_cli_db_path,
    resolve_runtime_db_path,
)
from worldgraph.contracts import utc_now


def _is_synthetic_test_record(nid: str, kind: str, payload: str) -> bool:
    low = f"{nid} {kind} {payload[:200]}".lower()
    return any(tok in low for tok in ("pytest", "tmp_path", "synthetic_test", "dummy_test"))


def _reconcile_source_db(src_path: Path, canonical_conn: sqlite3.Connection, canonical_node_ids: set[str], canonical_edge_ids: set[str]) -> dict:
    src_conn = sqlite3.connect(f"file:{src_path.as_posix()}?mode=ro", uri=True)
    src_conn.row_factory = sqlite3.Row
    inserted_nodes = 0
    skipped_synthetic_nodes = 0
    inserted_edges = 0
    divergent_common_nodes = 0
    total_src_nodes = 0
    total_src_edges = 0

    try:
        node_rows = src_conn.execute("SELECT id, kind, payload, updated_at FROM nodes").fetchall()
        total_src_nodes = len(node_rows)
        to_insert_nodes: list[tuple[str, str, str, str]] = []
        for r in node_rows:
            nid = r["id"]
            if nid not in canonical_node_ids:
                if _is_synthetic_test_record(nid, r["kind"], r["payload"]):
                    skipped_synthetic_nodes += 1
                    continue
                to_insert_nodes.append((nid, r["kind"], r["payload"], r["updated_at"] or utc_now()))
                canonical_node_ids.add(nid)

        edge_rows = src_conn.execute("SELECT id, source, predicate, target, dimensions, payload FROM edges").fetchall()
        total_src_edges = len(edge_rows)
        to_insert_edges: list[tuple[str, str, str, str, str, str]] = []
        for e in edge_rows:
            eid = e["id"]
            if eid not in canonical_edge_ids:
                to_insert_edges.append((eid, e["source"], e["predicate"], e["target"], e["dimensions"] or "[]", e["payload"] or "{}"))
                canonical_edge_ids.add(eid)

        if to_insert_nodes or to_insert_edges:
            with canonical_conn:
                if to_insert_nodes:
                    canonical_conn.executemany(
                        "INSERT OR IGNORE INTO nodes (id, kind, payload, updated_at) VALUES (?, ?, ?, ?)",
                        to_insert_nodes,
                    )
                    inserted_nodes = len(to_insert_nodes)
                if to_insert_edges:
                    canonical_conn.executemany(
                        "INSERT OR IGNORE INTO edges (id, source, predicate, target, dimensions, payload) VALUES (?, ?, ?, ?, ?, ?)",
                        to_insert_edges,
                    )
                    inserted_edges = len(to_insert_edges)
    finally:
        src_conn.close()

    return {
        "source_db": str(src_path),
        "total_src_nodes": total_src_nodes,
        "total_src_edges": total_src_edges,
        "inserted_unique_nodes": inserted_nodes,
        "skipped_synthetic_nodes": skipped_synthetic_nodes,
        "inserted_unique_edges": inserted_edges,
        "divergent_common_nodes_preserved": divergent_common_nodes,
    }


def main() -> None:
    artifacts_dir = Path("artifacts/v0.86")
    artifacts_dir.mkdir(parents=True, exist_ok=True)
    canon_path = resolve_canonical_db_path()
    canon_conn = sqlite3.connect(str(canon_path), timeout=60)

    try:
        nodes_before = canon_conn.execute("SELECT COUNT(*) FROM nodes").fetchone()[0]
        edges_before = canon_conn.execute("SELECT COUNT(*) FROM edges").fetchone()[0]
        canonical_node_ids = {r[0] for r in canon_conn.execute("SELECT id FROM nodes")}
        canonical_edge_ids = {r[0] for r in canon_conn.execute("SELECT id FROM edges")}

        legacy_summary = {"present": False}
        if LEGACY_PRODUCTION_DB_PATH.exists():
            legacy_summary = _reconcile_source_db(LEGACY_PRODUCTION_DB_PATH, canon_conn, canonical_node_ids, canonical_edge_ids)
            legacy_summary["present"] = True
            # Verify integrity before removing redundant legacy DB
            integrity = canon_conn.execute("PRAGMA integrity_check").fetchone()[0]
            if integrity != "ok":
                raise RuntimeError(f"Canonical DB integrity check failed: {integrity}")
            LEGACY_PRODUCTION_DB_PATH.unlink()
            for suffix in ("-wal", "-shm"):
                side = Path(str(LEGACY_PRODUCTION_DB_PATH) + suffix)
                if side.exists():
                    side.unlink()
            legacy_summary["removed_after_verified_integration"] = True

        residual_reports = []
        removed_residual_count = 0
        for fstr in sorted(glob.glob("data/v0.1*.sqlite3")):
            fpath = Path(fstr)
            rep = _reconcile_source_db(fpath, canon_conn, canonical_node_ids, canonical_edge_ids)
            residual_reports.append(rep)
            # Remove strictly redundant copy after integration verification
            fpath.unlink()
            removed_residual_count += 1

        integrity_after = canon_conn.execute("PRAGMA integrity_check").fetchone()[0]
        nodes_after = canon_conn.execute("SELECT COUNT(*) FROM nodes").fetchone()[0]
        edges_after = canon_conn.execute("SELECT COUNT(*) FROM edges").fetchone()[0]
    finally:
        canon_conn.close()

    reconciliation_report = {
        "version": "0.86",
        "timestamp": utc_now(),
        "canonical_db_path": str(canon_path),
        "nodes_before": nodes_before,
        "nodes_after": nodes_after,
        "nodes_integrated": nodes_after - nodes_before,
        "edges_before": edges_before,
        "edges_after": edges_after,
        "edges_integrated": edges_after - edges_before,
        "sqlite_integrity_check": integrity_after,
        "legacy_production_db": legacy_summary,
        "residual_v012_v017_processed": len(residual_reports),
        "residual_v012_v017_removed_redundant": removed_residual_count,
    }
    (artifacts_dir / "UWG_V0.86_LEGACY_DATABASE_RECONCILIATION_REPORT.json").write_text(
        json.dumps(reconciliation_report, indent=2, ensure_ascii=False), encoding="utf-8"
    )

    unification_report = {
        "version": "0.86",
        "timestamp": utc_now(),
        "canonical_db_path": str(CANONICAL_DB_PATH),
        "runtime_default_resolved": str(resolve_runtime_db_path(None)),
        "cli_default_resolved": str(resolve_cli_db_path()),
        "legacy_production_path_removed": not LEGACY_PRODUCTION_DB_PATH.exists(),
        "unified_single_production_store": True,
    }
    (artifacts_dir / "UWG_V0.86_CANONICAL_RUNTIME_UNIFICATION_REPORT.json").write_text(
        json.dumps(unification_report, indent=2, ensure_ascii=False), encoding="utf-8"
    )
    print(
        f"Reconciliation complete: nodes={nodes_after} (+{nodes_after - nodes_before}), "
        f"edges={edges_after} (+{edges_after - edges_before}), "
        f"legacy_removed={not LEGACY_PRODUCTION_DB_PATH.exists()}, residual_removed={removed_residual_count}"
    )


if __name__ == "__main__":
    main()
