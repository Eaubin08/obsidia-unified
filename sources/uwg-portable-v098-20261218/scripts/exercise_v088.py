"""Execute UWG V0.88 campaign directly on data/canonical/worldgraph.sqlite3."""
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
    artifacts_dir = Path("artifacts/v0.88")
    artifacts_dir.mkdir(parents=True, exist_ok=True)
    db_path = str(resolve_canonical_db_path())

    conn = sqlite3.connect(db_path)
    try:
        nodes_before = conn.execute("SELECT COUNT(*) FROM nodes").fetchone()[0]
        rels_before = conn.execute("SELECT COUNT(*) FROM edges").fetchone()[0]
    finally:
        conn.close()

    eng = RuntimeEngine(":memory:")
    try:
        ctx = RuntimeContext(eng.store, "v088-canonical-campaign")

        act = eng.registry.invoke("patrimony.integral_activate_v088.exec_v088", ctx, {"db_path": db_path, "batch_limit": 5000, "persist": True})
        _write_json(artifacts_dir / "UWG_V0.88_INTEGRAL_PATRIMONY_ACTIVATION_REPORT.json", act)
        _write_json(
            artifacts_dir / "UWG_V0.88_RECOVERED_COVERAGE_REPORT.json",
            {"previously_activated_v087": act["previously_activated_v087"], "activated_in_v088": act["activated_in_v088"], "excluded_synthetic_test_rows": act["excluded_synthetic_test_rows"]},
        )
        _write_json(artifacts_dir / "UWG_V0.88_INTELLECTUAL_ENRICHMENT_REPORT.json", {"activated_in_v088": act["activated_in_v088"], "samples": act["samples"]})

        mg = eng.registry.invoke("convergence.nonlinear_multigen_v088.exec_v088", ctx, {"db_path": db_path, "persist": True})
        _write_json(artifacts_dir / "UWG_V0.88_MULTIGENERATIONAL_KNOWLEDGE_REPORT.json", mg)

        he = eng.registry.invoke("interoperability.historical_elementary_15d_v088.exec_v088", ctx, {"db_path": db_path})
        _write_json(artifacts_dir / "UWG_V0.88_HISTORICAL_CAPABILITY_EXECUTION_REPORT.json", he)
        _write_json(artifacts_dir / "UWG_V0.88_CROSS_VERSION_COMPOSITION_REPORT.json", he)
        _write_json(artifacts_dir / "UWG_V0.88_MULTIREPRESENTATIONAL_CONSTRUCTION_REPORT.json", {"representations_15_active": he["representations_15_active"], "dimensions_15_active": he["dimensions_15_active"]})

        sci = eng.registry.invoke("science.multidisciplinary_laws_v088.exec_v088", ctx, {})
        bhp = eng.registry.invoke("patrimony.bio_history_prop_v088.exec_v088", ctx, {"db_path": db_path})
        rec = eng.registry.invoke("reconciliation.counters_and_isolation_v088.exec_v088", ctx, {"db_path": db_path})
        _write_json(artifacts_dir / "UWG_V0.88_COUNTER_RECONCILIATION_REPORT.json", rec)
        _write_json(artifacts_dir / "UWG_V0.88_TEST_ISOLATION_REPORT.json", {"cli_isolated_in_pytest_fixed": rec["cli_isolated_in_pytest_fixed"], "legacy_production_path_exists": rec["legacy_production_path_exists"]})

        rev = eng.registry.invoke("persistence.canonical_revision_v088.update_v088", ctx, {"db_path": db_path})
        gov = eng.registry.invoke("governance.v088_invariants.check_v088", ctx, {"db_path": db_path})

        nodes_delta = rev["canonical_nodes"] - nodes_before
        rels_delta = rev["canonical_relations"] - rels_before

        _write_json(
            artifacts_dir / "UWG_V0.88_CANONICAL_STORAGE_REPORT.json",
            {
                "status": "OK",
                "canonical_db_path": db_path,
                "per_version_sqlite_copies_in_artifacts": 0,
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
            artifacts_dir / "UWG_V0.88_CONSOLIDATION_QUEUE.json",
            {
                "version": "0.88",
                "updated_at": utc_now(),
                "activated_in_v088": act["activated_in_v088"],
                "integral_bridges_created_v088": act["integral_bridges_created"],
                "new_v088_derived_nodes_created": mg["new_v088_derived_nodes_created"],
                "multigen_composition_edges_v088": mg["multigen_composition_edges_created"],
            },
        )

        _write_json(
            artifacts_dir / "UWG_V0.88_EXECUTION_RECEIPTS.json",
            {
                "version": "0.88",
                "timestamp": utc_now(),
                "receipts": {
                    "integral_activate": act["status"],
                    "nonlinear_multigen": mg["status"],
                    "historical_elementary_15d": he["status"],
                    "multidisciplinary_laws": sci["status"],
                    "bio_history_prop": bhp["status"],
                    "counter_reconciliation": rec["status"],
                    "canonical_revision": rev["status"],
                    "governance": gov["status"],
                },
            },
        )

        _write_json(
            artifacts_dir / "UWG_V0.88_FINAL_METRICS.json",
            {
                "version": "0.88",
                "timestamp": utc_now(),
                "total_contracts": len(eng.registry.descriptors()),
                "new_v088_contracts": 8,
                "fixed_contract_quota": "NONE",
                "fixed_enrichment_quota": "NONE",
                "fixed_derived_node_quota": "NONE",
                "canonical_nodes": rev["canonical_nodes"],
                "canonical_relations": rev["canonical_relations"],
                "sqlite_nodes_delta": nodes_delta,
                "sqlite_relations_delta": rels_delta,
                "sqlite_integrity_check": rev["sqlite_integrity_check"],
                "previously_activated_v087": act["previously_activated_v087"],
                "activated_in_v088": act["activated_in_v088"],
                "integral_bridges_created_v088": act["integral_bridges_created"],
                "new_v088_derived_nodes_created": mg["new_v088_derived_nodes_created"],
                "multigen_composition_edges_v088": mg["multigen_composition_edges_created"],
                "synthetic_test_nodes_excluded_v088": rec["synthetic_test_nodes_identified_and_excluded"],
                "cli_isolated_in_pytest_fixed": rec["cli_isolated_in_pytest_fixed"],
                "stefan_boltzmann_flux_w_m2": sci["stefan_boltzmann_flux_w_m2"],
                "empirical_validation_claimed": sci["empirical_validation_claimed"],
                "kx108_authority_preserved": gov["kx108_authority_preserved"],
                "freeze": gov["freeze"],
                "release": gov["release"],
                "disk_free_gb": gov["disk_free_gb"],
                "per_version_sqlite_copies": 0,
            },
        )
        print(
            f"V0.88 campaign completed: contracts={len(eng.registry.descriptors())}, "
            f"nodes={rev['canonical_nodes']} (+{nodes_delta}), "
            f"relations={rev['canonical_relations']} (+{rels_delta}), "
            f"activated_v088={act['activated_in_v088']}, derived={mg['new_v088_derived_nodes_created']}"
        )
    finally:
        eng.close()


if __name__ == "__main__":
    main()
