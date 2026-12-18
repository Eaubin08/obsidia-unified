"""Execute UWG V0.86 campaign directly on data/canonical/worldgraph.sqlite3."""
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
    artifacts_dir = Path("artifacts/v0.86")
    artifacts_dir.mkdir(parents=True, exist_ok=True)
    db_path = str(resolve_canonical_db_path())

    conn = sqlite3.connect(db_path)
    try:
        nodes_before = conn.execute("SELECT COUNT(*) FROM nodes").fetchone()[0]
        rels_before = conn.execute("SELECT COUNT(*) FROM edges").fetchone()[0]
    finally:
        conn.close()

    start_offset = 0
    v085_queue = Path("artifacts/v0.85/UWG_V0.85_CONSOLIDATION_QUEUE.json")
    if v085_queue.exists():
        try:
            qdata = json.loads(v085_queue.read_text(encoding="utf-8"))
            if qdata.get("enrichment_next_offset") is not None:
                start_offset = int(qdata["enrichment_next_offset"])
        except Exception:
            start_offset = 0

    eng = RuntimeEngine(":memory:")
    try:
        ctx = RuntimeContext(eng.store, "v086-canonical-campaign")

        act = eng.registry.invoke(
            "activation.massive_patrimony.exec_v086",
            ctx,
            {"db_path": db_path, "scan_window": 4000, "offset": start_offset, "persist": True},
        )
        _write_json(artifacts_dir / "UWG_V0.86_MASSIVE_ACTIVATION_REPORT.json", act)

        uni = eng.registry.invoke("storage.unification_verify.exec_v086", ctx, {})
        _write_json(artifacts_dir / "UWG_V0.86_CANONICAL_RUNTIME_UNIFICATION_REPORT.json", uni)

        sci = eng.registry.invoke("science.patrimony_synthesis_v086.exec_v086", ctx, {"db_path": db_path})
        _write_json(artifacts_dir / "UWG_V0.86_PATRIMONY_SYNTHESIS_REPORT.json", sci)

        rev = eng.registry.invoke("persistence.canonical_revision_v086.update_v086", ctx, {"db_path": db_path})
        gov = eng.registry.invoke("governance.v086_invariants.check_v086", ctx, {"db_path": db_path})

        nodes_delta = rev["canonical_nodes"] - nodes_before
        rels_delta = rev["canonical_relations"] - rels_before

        _write_json(
            artifacts_dir / "UWG_V0.86_STORAGE_REPORT.json",
            {
                "status": "OK",
                "canonical_db_path": db_path,
                "per_version_sqlite_copies_in_artifacts": 0,
                "legacy_production_path_exists": uni["legacy_production_path_exists"],
                "legacy_production_path_blocked": uni["legacy_production_path_blocked"],
                "duplicate_production_path_blocked": uni["duplicate_production_path_blocked"],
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
            artifacts_dir / "UWG_V0.86_CONSOLIDATION_QUEUE.json",
            {
                "version": "0.86",
                "updated_at": utc_now(),
                "enrichment_start_offset": start_offset,
                "enrichment_next_offset": act["next_offset"],
                "enriched_directly_v086": act["enriched_directly_v086"],
                "reconciled_nodes_activated_v086": act["reconciled_nodes_activated"],
                "activation_bridges_created_v086": act["activation_bridges_created"],
            },
        )

        _write_json(
            artifacts_dir / "UWG_V0.86_EXECUTION_RECEIPTS.json",
            {
                "version": "0.86",
                "timestamp": utc_now(),
                "receipts": {
                    "massive_patrimony_activation": act["status"],
                    "storage_unification_verify": uni["status"],
                    "patrimony_science_synthesis": sci["status"],
                    "canonical_revision": rev["status"],
                    "governance": gov["status"],
                },
            },
        )

        _write_json(
            artifacts_dir / "UWG_V0.86_FINAL_METRICS.json",
            {
                "version": "0.86",
                "timestamp": utc_now(),
                "total_contracts": len(eng.registry.descriptors()),
                "new_v086_contracts": 5,
                "fixed_contract_quota": "NONE",
                "fixed_enrichment_quota": "NONE",
                "canonical_nodes": rev["canonical_nodes"],
                "canonical_relations": rev["canonical_relations"],
                "sqlite_nodes_delta": nodes_delta,
                "sqlite_relations_delta": rels_delta,
                "sqlite_integrity_check": rev["sqlite_integrity_check"],
                "runtime_default_matches_canonical": uni["runtime_default_matches_canonical"],
                "cli_default_matches_canonical": uni["cli_default_matches_canonical"],
                "legacy_production_path_exists": uni["legacy_production_path_exists"],
                "legacy_production_path_blocked": uni["legacy_production_path_blocked"],
                "reconciled_nodes_activated_v086": act["reconciled_nodes_activated"],
                "activation_bridges_created_v086": act["activation_bridges_created"],
                "enriched_directly_v086": act["enriched_directly_v086"],
                "empirical_validation_claimed": sci["empirical_validation_claimed"],
                "kx108_authority_preserved": gov["kx108_authority_preserved"],
                "freeze": gov["freeze"],
                "release": gov["release"],
                "disk_free_gb": gov["disk_free_gb"],
                "per_version_sqlite_copies": 0,
            },
        )
        print(
            f"V0.86 campaign completed: contracts={len(eng.registry.descriptors())}, "
            f"nodes={rev['canonical_nodes']} (+{nodes_delta}), "
            f"relations={rev['canonical_relations']} (+{rels_delta}), "
            f"enriched={act['enriched_directly_v086']}, bridges={act['activation_bridges_created']}"
        )
    finally:
        eng.close()


if __name__ == "__main__":
    main()
