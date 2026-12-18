from __future__ import annotations

import json
import sqlite3
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "artifacts" / "v0.30" / "uwg_v030_candidate.sqlite3"
BASE = ROOT / "artifacts" / "v0.31"
DST = BASE / "uwg_v031_candidate.sqlite3"

V030_FINAL_COUNTS = {
    "nodes": 151074,
    "relations": 110064,
    "integrity": "ok",
    "tests_passed": 233,
    "tests_skipped": 1,
    "tests_failed": 0,
}
INHERITED_V029 = {
    "nodes": 137781,
    "relations": 93459,
    "concepts": 7287,
    "entities": 11062,
    "knowledge": 1061,
    "assertions": 5048,
    "semantic_propositions": 3798,
    "methods": 478,
    "summaries": 135,
    "world_events": 58,
    "world_periods": 255,
    "trees": 34,
    "tests_reported_passed": 233,
}


def open_ro(path: Path) -> sqlite3.Connection:
    con = sqlite3.connect(path.resolve().as_uri() + "?mode=ro", uri=True, timeout=120)
    con.execute("PRAGMA query_only=ON")
    return con


def main() -> None:
    if not SRC.is_file():
        raise FileNotFoundError(SRC)
    from worldgraph.canonical_storage import guard_no_legacy_or_duplicate_production_db
    guard_no_legacy_or_duplicate_production_db(DST)
    BASE.mkdir(parents=True, exist_ok=True)
    if DST.exists():
        raise FileExistsError(f"Refusing to overwrite an existing V0.31 candidate: {DST}")
    source = open_ro(SRC)
    target = sqlite3.connect(DST, timeout=120)
    try:
        source.backup(target, pages=4096, sleep=0.1)
    finally:
        target.close()
        source.close()

    candidate = open_ro(DST)
    try:
        node_count = int(candidate.execute("SELECT COUNT(*) FROM nodes").fetchone()[0])
        edge_count = int(candidate.execute("SELECT COUNT(*) FROM edges").fetchone()[0])
        integrity = str(candidate.execute("PRAGMA integrity_check").fetchone()[0])
        kinds = {str(kind): int(n) for kind, n in candidate.execute("SELECT kind, COUNT(*) FROM nodes GROUP BY kind ORDER BY kind")}
    finally:
        candidate.close()
    if (node_count, edge_count, integrity) != (151074, 110064, "ok"):
        raise RuntimeError(f"V0.31 backup verification mismatch: {node_count}, {edge_count}, {integrity}")

    now = datetime.now(timezone.utc).isoformat()
    closure = {
        "record_type": "administrative_partial_checkpoint_closure",
        "version": "V0.30",
        "closed_at": now,
        "status": "CLOSED_AS_PARTIAL_CONSTRUCTION_CHECKPOINT",
        "completion_claim": False,
        "remaining_lots": "LOT A-R responsibilities remain open and continue in V0.31.",
        "candidate_preserved_at": "artifacts/v0.30/uwg_v030_candidate.sqlite3",
        "v031_candidate_is_logical_sqlite_backup": str(DST.relative_to(ROOT)),
        "preserved_v030_metrics": V030_FINAL_COUNTS,
        "inherited_v029_metrics": INHERITED_V029,
        "v030_reports_archive": "UWG_V0.30_REPORTS_METRICS.zip",
        "freeze": "HOLD",
        "release": "HOLD",
    }
    opening = {
        "record_type": "version_opening_manifest",
        "version": "V0.31",
        "opened_at": now,
        "mission": "SUBSTANTIVE ENRICHMENT AND SCIENTIFIC GENERALIZATION",
        "priority_order": [
            "massive scientific and historical acquisition from diverse authorized sources",
            "scientific generalization across domains, retaining Shomate and extending equation extraction",
            "substantive definitions and relations among concepts, properties, laws, conditions, phenomena and transformations",
            "universal history from cosmology and geology through biological, human, scientific and technological history",
            "native knowledge consumers, operational repetition census and exact reconstruction before storage reduction",
            "continue canonical UWG architecture; Obsidia engines evolve independently and are not rebuilt",
        ],
        "parent_version": "V0.30",
        "parent_candidate": "artifacts/v0.30/uwg_v030_candidate.sqlite3",
        "parent_counts": {"nodes": node_count, "relations": edge_count, "integrity": integrity},
        "baseline_node_kind_counts": kinds,
        "v030_candidate_preserved": True,
        "candidate_copy_method": "SQLite backup API from read-only source into a new database; backup integrity and row counts verified",
        "no_claim_of_scientific_validation": True,
        "freeze": "HOLD",
        "release": "HOLD",
    }
    (BASE / "V0.30_PARTIAL_CHECKPOINT_CLOSURE.json").write_text(json.dumps(closure, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    (BASE / "V0.31_OPENING_MANIFEST.json").write_text(json.dumps(opening, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({
        "v030_closed_as_partial": True,
        "v031_candidate": str(DST.relative_to(ROOT)),
        "nodes": node_count,
        "relations": edge_count,
        "integrity": integrity,
        "kinds": len(kinds),
        "db_bytes": DST.stat().st_size,
    }, ensure_ascii=False))


if __name__ == "__main__":
    main()
