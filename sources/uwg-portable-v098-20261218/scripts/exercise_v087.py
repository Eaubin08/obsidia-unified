"""Execute UWG V0.87 campaign directly on data/canonical/worldgraph.sqlite3."""
from __future__ import annotations

import json
import sqlite3
from pathlib import Path

from worldgraph.canonical_storage import resolve_canonical_db_path
from worldgraph.contracts import utc_now
from worldgraph.runtime import RuntimeContext, RuntimeEngine


def _write_json(path: Path, data: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, indent=2, ensure_ascii=False), encoding="utf-8")


def main() -> None:
    artifacts_dir = Path("artifacts/v0.87")
    artifacts_dir.mkdir(parents=True, exist_ok=True)
    db_path = str(resolve_canonical_db_path())

    conn = sqlite3.connect(db_path)
    try:
        nodes_before = conn.execute("SELECT COUNT(*) FROM nodes").fetchone()[0]
        rels_before = conn.execute("SELECT COUNT(*) FROM edges").fetchone()[0]
    finally:
        conn.close()

    start_offset = 0
    v086_queue = Path("artifacts/v0.86/UWG_V0.86_CONSOLIDATION_QUEUE.json")
    if v086_queue.exists():
        try:
            qdata = json.loads(v086_queue.read_text(encoding="utf-8"))
            if qdata.get("enrichment_next_offset") is not None:
                start_offset = int(qdata["enrichment_next_offset"])
        except Exception:
            start_offset = 0

    eng = RuntimeEngine(":memory:")
    try:
        ctx = RuntimeContext(eng.store, "v087-canonical-campaign")

        act = eng.registry.invoke("recovered.classify_and_activate.exec_v087", ctx, {"db_path": db_path, "batch_limit": 2500, "persist": True})
        _write_json(artifacts_dir / "UWG_V0.87_RECOVERED_PATRIMONY_ACTIVATION_REPORT.json", act)
        _write_json(artifacts_dir / "UWG_V0.87_RECOVERED_KNOWLEDGE_CLASSIFICATION_REPORT.json", {"kind_distribution_top": act["kind_distribution_top"], "all_recovered_assumed_new_knowledge": act["all_recovered_assumed_new_knowledge"]})

        conv = eng.registry.invoke("recovered.historical_recent_converge.exec_v087", ctx, {"db_path": db_path, "limit": 200, "persist": True})
        _write_json(artifacts_dir / "UWG_V0.87_HISTORICAL_RECENT_CONVERGENCE_REPORT.json", conv)

        cv = eng.registry.invoke("interoperability.cross_version_15d_v087.exec_v087", ctx, {"db_path": db_path})
        _write_json(artifacts_dir / "UWG_V0.87_CROSS_VERSION_EXECUTION_REPORT.json", cv)

        sci = eng.registry.invoke("science.interdisciplinary_v087.exec_v087", ctx, {})
        bhm = eng.registry.invoke("patrimony.bio_history_massive_v087.exec_v087", ctx, {"db_path": db_path, "scan_window": 4500, "offset": start_offset, "persist": True})
        lock = eng.registry.invoke("storage.lock_and_backup_check_v087.exec_v087", ctx, {})

        rev = eng.registry.invoke("persistence.canonical_revision_v087.update_v087", ctx, {"db_path": db_path})
        gov = eng.registry.invoke("governance.v087_invariants.check_v087", ctx, {"db_path": db_path})

        nodes_delta = rev["canonical_nodes"] - nodes_before
        rels_delta = rev["canonical_relations"] - rels_before

        _write_json(
            artifacts_dir / "UWG_V0.87_CANONICAL_STORAGE_REPORT.json",
            {
                "status": "OK",
                "canonical_db_path": db_path,
                "per_version_sqlite_copies_in_artifacts": 0,
                "legacy_production_path_exists": lock["legacy_production_path_exists"],
                "legacy_production_path_blocked": lock["legacy_production_path_blocked"],
                "backups_present": lock["backups_present"],
                "backup_recency_status": lock["backup_recency_status"],
                "nodes_before": nodes_before,
                "nodes_after": rev["canonical_nodes"],
                "nodes_delta": nodes_delta,
                "relations_before": rels_before,
                "relations_after": rev["canonical_relations"],
                "relations_delta": rels_delta,
                "sqlite_integrity_check": rev["sqlite_integrity_check"],
                "revision_file": rev["revision_file"],
                "manifest_file": rev["manifest_file"],
                "disk_free_gb": gov["disk_free_gb"],
            },
        )

        _write_json(
            artifacts_dir / "UWG_V0.87_CONSOLIDATION_QUEUE.json",
            {
                "version": "0.87",
                "updated_at": utc_now(),
                "enrichment_start_offset": start_offset,
                "enrichment_next_offset": bhm["next_offset"],
                "enriched_directly_v087": bhm["enriched_directly_v087"],
                "recovered_nodes_activated_v087": act["recovered_nodes_activated_v087"],
                "convergence_bridges_created_v087": conv["convergence_bridges_created"],
                "new_v087_derived_nodes_created": bhm["new_v087_derived_nodes_created"],
            },
        )

        _write_json(
            artifacts_dir / "UWG_V0.87_EXECUTION_RECEIPTS.json",
            {
                "version": "0.87",
                "timestamp": utc_now(),
                "receipts": {
                    "recovered_classify_activate": act["status"],
                    "historical_recent_converge": conv["status"],
                    "cross_version_15d": cv["status"],
                    "interdisciplinary_science": sci["status"],
                    "bio_history_massive": bhm["status"],
                    "storage_lock_backup_check": lock["status"],
                    "canonical_revision": rev["status"],
                    "governance": gov["status"],
                },
            },
        )

        _write_json(
            artifacts_dir / "UWG_V0.87_FINAL_METRICS.json",
            {
                "version": "0.87",
                "timestamp": utc_now(),
                "total_contracts": len(eng.registry.descriptors()),
                "new_v087_contracts": 8,
                "fixed_contract_quota": "NONE",
                "fixed_enrichment_quota": "NONE",
                "fixed_derived_node_quota": "NONE",
                "canonical_nodes": rev["canonical_nodes"],
                "canonical_relations": rev["canonical_relations"],
                "sqlite_nodes_delta": nodes_delta,
                "sqlite_relations_delta": rels_delta,
                "sqlite_integrity_check": rev["sqlite_integrity_check"],
                "recovered_nodes_activated_v087": act["recovered_nodes_activated_v087"],
                "convergence_bridges_created_v087": conv["convergence_bridges_created"],
                "enriched_directly_v087": bhm["enriched_directly_v087"],
                "new_v087_derived_nodes_created": bhm["new_v087_derived_nodes_created"],
                "arrhenius_rate_ratio_298_to_310K": sci["arrhenius_rate_ratio_298_to_310K"],
                "empirical_validation_claimed": sci["empirical_validation_claimed"],
                "legacy_production_path_blocked": lock["legacy_production_path_blocked"],
                "kx108_authority_preserved": gov["kx108_authority_preserved"],
                "freeze": gov["freeze"],
                "release": gov["release"],
                "disk_free_gb": gov["disk_free_gb"],
                "per_version_sqlite_copies": 0,
            },
        )
        print(
            f"V0.87 campaign completed: contracts={len(eng.registry.descriptors())}, "
            f"nodes={rev['canonical_nodes']} (+{nodes_delta}), "
            f"relations={rev['canonical_relations']} (+{rels_delta}), "
            f"recovered_activated={act['recovered_nodes_activated_v087']}, enriched={bhm['enriched_directly_v087']}"
        )
    finally:
        eng.close()


if __name__ == "__main__":
    main()
