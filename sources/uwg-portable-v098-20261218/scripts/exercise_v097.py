"""Execute UWG V0.97 Generic Exploitation, Targeted Unblocking & Release Readiness Review on canonical DB."""
from __future__ import annotations

import json
import sqlite3
from pathlib import Path

from worldgraph.canonical_storage import (
    guard_no_legacy_or_duplicate_production_db,
    resolve_canonical_db_path,
)
from worldgraph.contracts import utc_now
from worldgraph.generic_exploitation_v097 import evaluate_release_readiness_v097

ARTIFACTS_DIR = Path("artifacts/v0.97")


def _db_counts(db_path: Path) -> tuple[int, int]:
    conn = sqlite3.connect(str(db_path))
    try:
        nodes = conn.execute("SELECT COUNT(*) FROM nodes").fetchone()[0]
        edges = conn.execute("SELECT COUNT(*) FROM edges").fetchone()[0]
        return nodes, edges
    finally:
        conn.close()


def _write_json(name: str, data: dict) -> None:
    ARTIFACTS_DIR.mkdir(parents=True, exist_ok=True)
    (ARTIFACTS_DIR / name).write_text(json.dumps(data, indent=2, ensure_ascii=False), encoding="utf-8")


def main() -> None:
    db_path = resolve_canonical_db_path()
    guard_no_legacy_or_duplicate_production_db(db_path)
    before_nodes, before_edges = _db_counts(db_path)

    res = evaluate_release_readiness_v097(db_path, persist_manifest=True)
    after_nodes = res["canonical_nodes"]
    after_edges = res["canonical_relations"]
    ts = utc_now()

    _write_json(
        "UWG_V0.97_GENERIC_EXPLOITATION_REPORT.json",
        {
            "version": "0.97",
            "timestamp": ts,
            "generic_queries": res["generic_queries"],
            "restart_persistence_verified": res["restart_persistence_verified"],
        },
    )
    _write_json(
        "UWG_V0.97_TARGETED_UNBLOCKING_REPORT.json",
        {"version": "0.97", "timestamp": ts, **res["unblocking"]},
    )
    _write_json(
        "UWG_V0.97_RELEASE_READINESS_REVIEW.json",
        {
            "version": "0.97",
            "timestamp": ts,
            "canonical_runtime": "UNIFIED",
            "canonical_db_path": str(db_path),
            "sqlite_integrity_check": res["sqlite_integrity_check"],
            "synthetic_nodes_qualified": res["synthetic_nodes_qualified"],
            "synthetic_dependent_edges_qualified": res["synthetic_dependent_edges_qualified"],
            "quarantine_second_memory_created": res["quarantine_second_memory_created"],
            "kx108_authority_preserved": res["kx108_authority_preserved"],
            "freeze": res["freeze"],
            "release": res["release"],
            "recommendation": res["release_readiness_recommendation"],
        },
    )
    _write_json(
        "UWG_V0.97_CANONICAL_STORAGE_REPORT.json",
        {
            "version": "0.97",
            "timestamp": ts,
            "canonical_nodes": after_nodes,
            "canonical_relations": after_edges,
            "before_db_size_mb": res["before_db_size_mb"],
            "after_db_size_mb": res["after_db_size_mb"],
            "before_disk_free_gb": res["before_disk_free_gb"],
            "after_disk_free_gb": res["after_disk_free_gb"],
            "sqlite_integrity_check": res["sqlite_integrity_check"],
        },
    )
    _write_json(
        "UWG_V0.97_EXECUTION_RECEIPTS.json",
        {"version": "0.97", "timestamp": ts, "receipt": res},
    )
    _write_json(
        "UWG_V0.97_CONSOLIDATION_QUEUE.json",
        {
            "version": "0.97",
            "timestamp": ts,
            "canonical_db_path": str(db_path),
            "nodes_unblocked_v097": res["unblocking"]["nodes_unblocked_v097"],
            "blocked_candidates_observed": res["unblocking"]["blocked_candidates_observed"],
            "next_priority": "Founder review of RELEASE=HOLD and continued generic E2E exploitation in V0.98",
        },
    )
    _write_json(
        "UWG_V0.97_FINAL_METRICS.json",
        {
            "version": "0.97",
            "timestamp": ts,
            "status": "IMPLEMENTED",
            "total_contracts": res["total_contracts"],
            "new_contracts_added_v097": res["new_contracts_added_v097"],
            "canonical_nodes": after_nodes,
            "canonical_relations": after_edges,
            "delta_nodes_v097": after_nodes - before_nodes,
            "delta_relations_v097": after_edges - before_edges,
            "before_db_size_mb": res["before_db_size_mb"],
            "after_db_size_mb": res["after_db_size_mb"],
            "before_disk_free_gb": res["before_disk_free_gb"],
            "after_disk_free_gb": res["after_disk_free_gb"],
            "nodes_unblocked_v097": res["unblocking"]["nodes_unblocked_v097"],
            "unblock_edges_created": res["unblocking"]["unblock_edges_created"],
            "restart_persistence_verified": res["restart_persistence_verified"],
            "synthetic_nodes_qualified": res["synthetic_nodes_qualified"],
            "synthetic_dependent_edges_qualified": res["synthetic_dependent_edges_qualified"],
            "kx108_authority_preserved": res["kx108_authority_preserved"],
            "freeze": res["freeze"],
            "release": res["release"],
            "release_readiness_recommendation": res["release_readiness_recommendation"],
        },
    )
    print(
        f"V0.97 campaign complete: contracts={res['total_contracts']} (+0), "
        f"nodes={before_nodes}->{after_nodes} (+{after_nodes - before_nodes}), "
        f"edges={before_edges}->{after_edges} (+{after_edges - before_edges}), "
        f"unblocked={res['unblocking']['nodes_unblocked_v097']}"
    )


if __name__ == "__main__":
    main()
