"""Exercise UWG V0.57 canonical patrimony unification, journal reunification,
verified redundant cleanup, and continued combinatorial expansion."""
from __future__ import annotations

import json
import sqlite3
from pathlib import Path

from worldgraph.canonical_storage import CANONICAL_BACKUPS_DIR, resolve_canonical_db_path
from worldgraph.contracts import utc_now
from worldgraph.runtime import RuntimeContext, RuntimeEngine


ROOT = Path(__file__).resolve().parents[1]
ART_DIR = ROOT / "artifacts" / "v0.57"
V53_DB = ROOT / "artifacts" / "v0.53" / "uwg_v053_candidate.sqlite3"


def main() -> None:
    ART_DIR.mkdir(parents=True, exist_ok=True)
    canon_db = resolve_canonical_db_path(ensure_dir=True)
    backup_db = CANONICAL_BACKUPS_DIR / "worldgraph_v057_backup.sqlite3"
    receipts: dict = {"version": "0.57", "started_at": utc_now(), "steps": {}}

    eng = RuntimeEngine(":memory:")
    try:
        ctx = RuntimeContext(eng.store, "uwg-v057-exercise")

        # 1. Inventory all historical SQLite files
        inv = eng.registry.invoke("historical.sqlite_inventory.scan_v057", ctx, {"artifacts_dir": str(ROOT / "artifacts")})
        receipts["steps"]["sqlite_inventory"] = {k: v for k, v in inv.items() if k not in ("sqlite_databases", "wal_shm_journals")}
        hist_dbs = [item["path"] for item in inv["sqlite_databases"]]

        # 2. Initial coherent migration from V0.53 candidate -> data/canonical/worldgraph.sqlite3
        mig = eng.registry.invoke("canonical.initial_migrate.run_v057", ctx, {
            "source_db": str(V53_DB),
            "canonical_db": str(canon_db),
        })
        receipts["steps"]["initial_migrate"] = mig

        # 3. Recover any unique nodes/edges from all historical SQLite databases
        other_dbs = [d for d in hist_dbs if Path(d).resolve() != V53_DB.resolve()]
        unify = eng.registry.invoke("historical.batch_unify_all.run_v057", ctx, {
            "historical_dbs": other_dbs,
            "canonical_db": str(canon_db),
        })
        receipts["steps"]["batch_unify_all"] = {k: v for k, v in unify.items() if k != "per_db_results"}

        # 4. Reunify V0.54, V0.55, V0.56 differential journals into canonical DB
        journals = [
            str(ROOT / "artifacts" / "v0.54" / "uwg_v054_delta_journal.jsonl"),
            str(ROOT / "artifacts" / "v0.55" / "uwg_v055_delta_journal.jsonl"),
            str(ROOT / "artifacts" / "v0.56" / "uwg_v056_delta_journal.jsonl"),
        ]
        reu = eng.registry.invoke("differential.journals_reunify.run_v057", ctx, {
            "journals": journals,
            "canonical_db": str(canon_db),
        })
        cons_ver = eng.registry.invoke("differential.reunified_consume.verify_v057", ctx, {
            "canonical_db": str(canon_db),
            "expected_ids": reu.get("consumed_ids") or [],
        })
        eng.registry.invoke("differential.journal_archive_ref.v057", ctx, {"journals": journals})
        receipts["steps"]["journals_reunify"] = reu
        receipts["steps"]["reunified_consume_verify"] = cons_ver

        # 5. Write data/canonical/manifest.json, verify rollback, create & verify independent backup
        man = eng.registry.invoke("canonical.manifest_init.write_v057", ctx, {
            "canonical_db": str(canon_db),
            "manifest_path": str(ROOT / "data" / "canonical" / "manifest.json"),
            "integrated_dbs": hist_dbs,
        })
        rb = eng.registry.invoke("canonical.tx_rollback.verify_v057", ctx, {"canonical_db": str(canon_db)})
        bak = eng.registry.invoke("canonical.independent_backup.create_v057", ctx, {
            "canonical_db": str(canon_db),
            "backup_path": str(backup_db),
        })
        bak_ver = eng.registry.invoke("canonical.backup_restore.verify_v057", ctx, {"backup_path": str(backup_db)})
        receipts["steps"]["canonical_manifest"] = man
        receipts["steps"]["tx_rollback_verify"] = rb
        receipts["steps"]["independent_backup"] = bak
        receipts["steps"]["backup_restore_verify"] = bak_ver

        # 6. Redundancy audit & safe deletion of strictly redundant historical SQLite copies
        audit_plan = eng.registry.invoke("storage.redundancy_audit.plan_v057", ctx, {
            "artifacts_dir": str(ROOT / "artifacts"),
            "canonical_db": str(canon_db),
        })
        cleanup_res = eng.registry.invoke("storage.redundant_cleanup.execute_v057", ctx, {
            "plan_items": audit_plan["plan_items"],
            "backup_verified": bak_ver.get("restorable", False),
            "dry_run": False,
        })
        eng.registry.invoke("storage.cleanup_report.write_v057", ctx, {
            "report_path": str(ART_DIR / "UWG_V0.57_STORAGE_CLEANUP_REPORT.json"),
            "cleanup_result": cleanup_res,
            "canonical_db": str(canon_db),
            "backup_path": str(backup_db),
            "integrated_dbs": hist_dbs,
        })
        receipts["steps"]["storage_cleanup"] = {
            "files_audited": audit_plan["files_audited"],
            "strictly_redundant": audit_plan["strictly_redundant"],
            "deleted_count": len(cleanup_res["deleted_files"]),
            "kept_count": len(cleanup_res["kept_files"]),
            "recovered_bytes": cleanup_res["recovered_bytes"],
        }

        # 7. Continued combinatorial expansion on canonical DB
        c_exp = eng.registry.invoke("canonical.comb_exploit_v056.run_v057", ctx, {"canonical_db": str(canon_db)})
        ho = eng.registry.invoke("canonical.higher_order_rels.build_v057", ctx, {"canonical_db": str(canon_db), "limit": 50})
        gen4 = eng.registry.invoke("canonical.derived_chain.extend_v057", ctx, {
            "canonical_db": str(canon_db),
            "parent_ids": (reu.get("consumed_ids") or ["c-base"])[:3],
            "operation": "canonical_gen4_synthesis",
        })
        re_conn = eng.registry.invoke("canonical.repr_relations.connect_v057", ctx, {"canonical_db": str(canon_db)})
        t34 = eng.registry.invoke("canonical.four_forms_34trees.bridge_v057", ctx, {"canonical_db": str(canon_db)})

        # Unify historical consolidation queues & run wave step
        hq_list = [str(ROOT / "artifacts" / f"v0.{v}" / f"UWG_V0.{v}_CONSOLIDATION_QUEUE.json") for v in range(51, 57)]
        qu = eng.registry.invoke("canonical.campaign_queue.unify_v057", ctx, {
            "historical_queues": hq_list,
            "output_queue_path": str(ART_DIR / "UWG_V0.57_CONSOLIDATION_QUEUE.json"),
        })
        ws = eng.registry.invoke("canonical.campaign_wave.step_v057", ctx, {
            "canonical_db": str(canon_db),
            "queue_path": str(ART_DIR / "UWG_V0.57_CONSOLIDATION_QUEUE.json"),
            "waves": 3,
        })

        # Post-cleanup integrity, all-forms audit, restart verify, metrics & governance
        post_int = eng.registry.invoke("canonical.post_cleanup_integrity.verify_v057", ctx, {"canonical_db": str(canon_db)})
        all_forms = eng.registry.invoke("canonical.all_forms_audit.verify_v057", ctx, {"canonical_db": str(canon_db)})
        r_ver = eng.registry.invoke("canonical.restart_verify.run_v057", ctx, {
            "canonical_db": str(canon_db),
            "probe_id": gen4["derived_id"],
        })
        doc_ver = eng.registry.invoke("governance.doctrine_files.verify_v057", ctx, {})
        gov = eng.registry.invoke("governance.v057_invariants.verify_v057", ctx, {
            "canonical_db": str(canon_db),
            "backup_path": str(backup_db),
        })
        m_res = eng.registry.invoke("metrics.v057_distinct.compute_v057", ctx, {
            "migration_stats": {
                "databases_examined": unify["databases_examined"] + 1,
                "databases_integrated": unify["databases_integrated"] + 1,
                "total_nodes_recovered": unify["total_nodes_recovered"],
                "total_edges_recovered": unify["total_edges_recovered"],
                "differential_objects_integrated": reu["reunified_count"],
                "total_conflicts": unify["total_conflicts"],
            },
            "cleanup_stats": cleanup_res,
            "comb_stats": {"new_knowledge": ws["new_knowledge"], "new_compositions": ws["new_compositions"] + ho["higher_order_built"]},
            "canonical_db": str(canon_db),
        })

        receipts["steps"]["comb_exploit"] = c_exp
        receipts["steps"]["higher_order"] = ho
        receipts["steps"]["gen4_derived"] = gen4
        receipts["steps"]["repr_connect"] = re_conn
        receipts["steps"]["four_forms_34trees"] = t34
        receipts["steps"]["queue_unify"] = qu
        receipts["steps"]["wave_step"] = ws
        receipts["steps"]["post_cleanup_integrity"] = post_int
        receipts["steps"]["restart_verify"] = r_ver
        receipts["steps"]["doctrine_verify"] = doc_ver
        receipts["steps"]["governance"] = gov

        descs = eng.registry.descriptors()
        v057_descs = [d for d in descs if d.get("version") == "0.57"]
    finally:
        eng.close()

    receipts["finished_at"] = utc_now()
    (ART_DIR / "UWG_V0.57_EXECUTION_RECEIPTS.json").write_text(json.dumps(receipts, indent=2, default=str), encoding="utf-8")
    (ART_DIR / "UWG_V0.57_CANONICAL_MIGRATION_REPORT.json").write_text(json.dumps({
        "version": "0.57",
        "canonical_db": str(canon_db),
        "initial_migrate": mig,
        "batch_unify_all": unify,
        "journals_reunify": reu,
        "post_cleanup_integrity": post_int,
    }, indent=2, default=str), encoding="utf-8")
    (ART_DIR / "UWG_V0.57_HISTORICAL_COVERAGE_REPORT.json").write_text(json.dumps({
        "version": "0.57",
        "all_forms_audit": all_forms,
        "four_forms_34trees": t34,
        "repr_connect": re_conn,
    }, indent=2, default=str), encoding="utf-8")
    (ART_DIR / "UWG_V0.57_STORAGE_RECOVERY_PLAN.json").write_text(json.dumps({
        "version": "0.57",
        "files_audited": audit_plan["files_audited"],
        "strictly_redundant": audit_plan["strictly_redundant"],
        "has_unique_data": audit_plan["has_unique_data"],
        "recoverable_bytes": audit_plan["recoverable_bytes"],
        "plan_items": audit_plan["plan_items"],
    }, indent=2, default=str), encoding="utf-8")
    (ART_DIR / "UWG_V0.57_FINAL_METRICS.json").write_text(json.dumps({
        "version": "V0.57",
        "execution_agent": "AGY",
        "generated_at": utc_now(),
        "baseline_contracts": 2331,
        "contracts_total": len(descs),
        "contracts_v057": len(v057_descs),
        "canonical_db": str(canon_db),
        "backup_db": str(backup_db),
        "metrics": m_res.get("metrics"),
        "restart_verified": r_ver.get("passed", False),
        "doctrine_verified": doc_ver.get("all_present", False),
        "governance": gov,
        "freeze": "HOLD",
        "release": "HOLD",
    }, indent=2, default=str), encoding="utf-8")

    m = m_res.get("metrics") or {}
    print(f"V0.57 exercise complete: contracts={len(descs)}, canon_nodes={m.get('canonical_distinct_objects')}, canon_rels={m.get('canonical_distinct_relations')}, recovered_hist_nodes={m.get('historical_unique_objects_recovered')}, deleted_redundant={len(cleanup_res['deleted_files'])}, recovered_gb={round(cleanup_res['recovered_bytes']/1e9, 3)}, integrity={post_int['integrity']}")


if __name__ == "__main__":
    main()
