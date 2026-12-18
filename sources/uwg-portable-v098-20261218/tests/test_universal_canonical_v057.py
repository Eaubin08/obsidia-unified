from __future__ import annotations

import json
import sqlite3
from worldgraph.contracts import RelationRecord, stable_identifier
from worldgraph.runtime import RuntimeContext, RuntimeEngine


def _setup(tmp_path):
    db_path = tmp_path / "uwg_v057_test.sqlite3"
    eng = RuntimeEngine(db_path)
    ctx = RuntimeContext(eng.store, "v057-test")
    return eng, ctx, db_path


def test_v057_registers_60_contracts_total_2391_plus(tmp_path):
    eng, _, _ = _setup(tmp_path)
    try:
        descs = eng.registry.descriptors()
        v057 = [d for d in descs if d.get("version") == "0.57"]
        assert len(descs) >= 2391
        assert len(v057) == 60
    finally:
        eng.close()


def test_v057_no_copy_guard_and_doctrine_files(tmp_path):
    eng, ctx, _ = _setup(tmp_path)
    try:
        g = eng.registry.invoke("storage.no_copy_guard.check_v057", ctx, {
            "proposed_path": "artifacts/v0.58/uwg_v058_candidate.sqlite3",
        })
        assert g["blocked"] is True

        g2 = eng.registry.invoke("storage.no_copy_guard.check_v057", ctx, {
            "proposed_path": "data/canonical/worldgraph.sqlite3",
        })
        assert g2["blocked"] is False
    finally:
        eng.close()


def test_v057_unification_journals_tx_backup_and_safe_cleanup(tmp_path):
    eng, ctx, ref_db = _setup(tmp_path)
    try:
        eng.store.put_node({"id": "c-ref-1", "domain": "physics", "label": "Ref Node"}, "concept")
        eng.store.put_node({"id": "c-ref-2", "domain": "physics", "label": "Ref Node 2"}, "concept")
        eng.store.put_edge(RelationRecord(id=stable_identifier("e57", "c-ref-1", "c-ref-2"), subject_id="c-ref-1", object_id="c-ref-2", participants=["c-ref-1", "c-ref-2"], predicate="LINKS_TO", epistemic_status="derived"))
    finally:
        eng.close()

    # Historical DB with 1 unique node + 1 conflicting node
    hist_db = tmp_path / "hist_v030.sqlite3"
    h_eng = RuntimeEngine(hist_db)
    try:
        h_eng.store.put_node({"id": "h-uniq-1", "domain": "history", "label": "Unique Historical"}, "world_event")
        h_eng.store.put_node({"id": "c-ref-1", "domain": "physics", "label": "Conflicting Label"}, "concept")
    finally:
        h_eng.close()

    canon_db = tmp_path / "canonical" / "worldgraph.sqlite3"
    eng2 = RuntimeEngine(":memory:")
    try:
        ctx2 = RuntimeContext(eng2.store, "v057-unify")
        mig = eng2.registry.invoke("canonical.initial_migrate.run_v057", ctx2, {
            "source_db": str(ref_db),
            "canonical_db": str(canon_db),
        })
        assert mig["migrated"] is True

        rec = eng2.registry.invoke("historical.unique_nodes.recover_v057", ctx2, {
            "historical_db": str(hist_db),
            "canonical_db": str(canon_db),
        })
        assert rec["recovered_unique"] >= 1
        assert len(rec["identity_conflicts"]) >= 1

        j56 = tmp_path / "j56.jsonl"
        j56.write_text(json.dumps({"id": "diff-56-node", "type": "derived_gen3_v056", "value": 12}) + "\n", encoding="utf-8")
        reu = eng2.registry.invoke("differential.journals_reunify.run_v057", ctx2, {
            "journals": [str(j56)],
            "canonical_db": str(canon_db),
        })
        assert reu["reunified_count"] == 1

        cons = eng2.registry.invoke("differential.reunified_consume.verify_v057", ctx2, {
            "canonical_db": str(canon_db),
            "expected_ids": ["diff-56-node", "h-uniq-1", "c-ref-1"],
        })
        assert cons["consumable"] is True

        rb = eng2.registry.invoke("canonical.tx_rollback.verify_v057", ctx2, {"canonical_db": str(canon_db)})
        assert rb["rollback_verified"] is True

        bak_path = tmp_path / "canonical" / "backups" / "bak.sqlite3"
        bak = eng2.registry.invoke("canonical.independent_backup.create_v057", ctx2, {
            "canonical_db": str(canon_db),
            "backup_path": str(bak_path),
        })
        assert bak["integrity_ok"] is True

        # Safe cleanup of ref_db (100% conserved in canon_db) vs hist_db (has conflict)
        chk_ref = eng2.registry.invoke("storage.conservation_check.verify_v057", ctx2, {
            "historical_db": str(ref_db),
            "canonical_db": str(canon_db),
        })
        assert chk_ref["strictly_redundant"] is True

        cln = eng2.registry.invoke("storage.redundant_cleanup.execute_v057", ctx2, {
            "plan_items": [{"path": str(ref_db), "size_bytes": ref_db.stat().st_size, "strictly_redundant": True}],
            "backup_verified": True,
            "dry_run": False,
        })
        assert len(cln["deleted_files"]) == 1
        assert not ref_db.exists()
    finally:
        eng2.close()
