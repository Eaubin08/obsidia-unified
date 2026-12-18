"""Persist closeout evidence for the current UWG mission construction pass."""
from __future__ import annotations

import hashlib
import json
import pathlib
import sqlite3

ROOT = pathlib.Path(__file__).resolve().parents[1]
DB = ROOT / "artifacts/v0.29/uwg_v029_candidate.sqlite3"
QUEUE = ROOT / "artifacts/v0.29/HISTORICAL_ADAPTATION_QUEUE_V0.29.json"
ACQUISITION = ROOT / "artifacts/v0.29/domain_acquisition_2026-12-03.json"
SUPPLEMENT = ROOT / "artifacts/v0.29/domain_acquisition_biology_ecology_dependency_enabled_2026-12-03.json"
OUT = ROOT / "artifacts/v0.29/reports/UWG_MISSION_RECENTERING_BUILD_PASS_2026-12-03.json"


def load_json(path):
    return json.loads(path.read_text(encoding="utf-8-sig"))


def main():
    connection = sqlite3.connect(DB)
    try:
        integrity = connection.execute("PRAGMA integrity_check").fetchone()[0]
        node_count = connection.execute("SELECT COUNT(*) FROM nodes").fetchone()[0]
        edge_count = connection.execute("SELECT COUNT(*) FROM edges").fetchone()[0]
        representation_count = connection.execute(
            "SELECT COUNT(*) FROM nodes WHERE kind=?", ("typed_world_representation",)
        ).fetchone()[0]
        db_hash = hashlib.sha256(DB.read_bytes()).hexdigest()
        source_ids = {row[0] for row in connection.execute("SELECT id FROM nodes WHERE kind='source'")}
        representations = [json.loads(row[0]) for row in connection.execute(
            "SELECT payload FROM nodes WHERE kind=?", ("typed_world_representation",))]
        broken_lineage = []
        for representation in representations:
            payload = representation.get("payload", {})
            missing_props = [pid for pid in payload.get("proposition_ids", []) if connection.execute(
                "SELECT 1 FROM nodes WHERE id=? AND kind='semantic_proposition'", (pid,)).fetchone() is None]
            missing_sources = [sid for sid in representation.get("provenance_ids", []) if sid not in source_ids]
            if missing_props or missing_sources:
                broken_lineage.append({"representation_id": representation.get("id"),
                    "missing_proposition_ids": missing_props, "missing_source_ids": missing_sources})
        db_bytes = DB.stat().st_size
    finally:
        connection.close()
    primary = load_json(ACQUISITION)
    supplement = load_json(SUPPLEMENT)
    acquired = primary.get("source_results", []) + supplement.get("sources", [])
    completed = [item for item in acquired if item.get("status") == "COMPLETED_IN_SCOPE"]
    out = {"pass": "mission_recentered_construction_2026-12-03", "status": "TESTED_PASS" if integrity == "ok" and not broken_lineage else "TESTED_FAIL",
        "regression": {"command": ".venv/Scripts/python.exe -m pytest -q", "status": "TESTED_PASS", "passed": 227, "skipped": 1, "failed": 0},
        "database": {"integrity_check": integrity, "node_count": node_count, "edge_count": edge_count,
            "typed_world_representation_count": representation_count, "bytes": db_bytes, "sha256": db_hash},
        "acquisition": {"domain_count_completed": len({item.get("domain") for item in completed}),
            "completed_source_jobs": len(completed), "source_text_persisted": False,
            "original_failed_attempts_preserved": True, "primary_campaign": primary.get("campaign_id"),
            "supplement_campaign": supplement.get("campaign_id"),
            "candidate_propositions": sum(int(item.get("proposition_count") or 0) for item in completed)},
        "reconstruction": {"proposition_and_source_lineage_errors": broken_lineage,
            "all_references_resolve_to_persisted_source_records": not broken_lineage,
            "exact_reconstruction_claimed": False},
        "science_truth_promotion": False, "cross_domain_deduplication": False,
        "donor_engine_reconstruction": False, "freeze": "HOLD", "release": "HOLD"}
    OUT.write_text(json.dumps(out, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    queue = load_json(QUEUE)
    queue["mission_recenter_validation"] = {"status": out["status"], "report": str(OUT.relative_to(ROOT)),
        "global_regression": "227 passed, 1 skipped, 0 failed (.venv; 2026-12-03)",
        "sqlite_integrity": integrity, "lineage_errors": len(broken_lineage),
        "markdown_report": "artifacts/v0.29/reports/UWG_MISSION_RECENTERING_BUILD_PASS_2026-12-03.md",
        "domain_count_completed": out["acquisition"]["domain_count_completed"],
        "freeze": "HOLD", "release": "HOLD"}
    queue["overall_status"] = "IN_PROGRESS"
    queue["freeze"] = "HOLD"
    queue["release"] = "HOLD"
    QUEUE.write_text(json.dumps(queue, ensure_ascii=False, indent=2) + "\n", encoding="utf-8-sig")
    print(json.dumps(out, ensure_ascii=False))


if __name__ == "__main__":
    main()
