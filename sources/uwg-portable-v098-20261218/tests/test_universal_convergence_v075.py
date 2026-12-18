"""Unit tests for UWG V0.75 — Universal Knowledge Convergence & Generic Intellectual Exploitation."""
from __future__ import annotations

import json
import sqlite3
from pathlib import Path

from worldgraph.runtime import RuntimeContext, RuntimeEngine


def _init_temp_db(db_path: Path) -> None:
    conn = sqlite3.connect(db_path)
    try:
        conn.execute("CREATE TABLE IF NOT EXISTS nodes (id TEXT PRIMARY KEY, kind TEXT, payload TEXT, updated_at TEXT)")
        conn.execute("CREATE TABLE IF NOT EXISTS edges (id TEXT PRIMARY KEY, source TEXT, predicate TEXT, target TEXT, dimensions TEXT, payload TEXT)")
        rows = [
            ("c_1", "crystallized_concept_v060", json.dumps({"definition": "acoustic wavenumber"}), "2026-01-01T00:00:00Z"),
            ("c_2", "crystallized_concept_v060", json.dumps({"definition": "ideal gas state"}), "2026-01-01T00:00:00Z"),
            ("tr_1", "execution_trace", json.dumps({"step": 1}), "2026-01-01T00:00:00Z"),
        ]
        conn.executemany("INSERT INTO nodes (id, kind, payload, updated_at) VALUES (?, ?, ?, ?)", rows)
        conn.commit()
    finally:
        conn.close()


def test_v075_contracts_registered() -> None:
    eng = RuntimeEngine(":memory:")
    try:
        descs = eng.registry.descriptors()
        v075 = [d for d in descs if d.get("version") == "0.75"]
        assert len(descs) >= 2900
        assert len(v075) == 22
    finally:
        eng.close()


def test_v075_lifecycle_retrieval_and_unprepared_suite(tmp_path: Path) -> None:
    db_path = tmp_path / "test_v075.sqlite3"
    _init_temp_db(db_path)
    eng = RuntimeEngine(":memory:")
    try:
        ctx = RuntimeContext(eng.store, "v075-test")
        lc = eng.registry.invoke("capability.lifecycle_audit.exec_v075", ctx, {"canonical_db": str(db_path), "compose_steps": [{"capability": "representation.fifteen_native.converge_v075"}, {"capability": "history.tree34_world_knowledge.consolidate_v075"}]})
        assert lc["registered_count"] >= 2900
        assert lc["executed_in_run"] == 2
        assert lc["composed_in_run"] == 1
        assert lc["brody_reconstructed"] is False

        ret = eng.registry.invoke("retrieval.native_structural.query_v075", ctx, {"canonical_db": str(db_path), "query_text": "acoustic wavenumber", "max_results": 5})
        assert ret["retrieved_count"] == 1
        assert ret["hardcoded_uuid_map_used"] is False

        suite = eng.registry.invoke("exploitability.unprepared_suite.run_v075", ctx, {"canonical_db": str(db_path), "cases": [{"id": "q1", "requires_patrimony": True}, {"id": "q2", "missing_required": True}, {"id": "q3", "incompatible_regime": True}]})
        assert suite["total_cases"] == 3
        assert suite["solved_via_patrimony"] == 1
        assert suite["blocked_incomplete"] == 1
        assert suite["blocked_incompatible"] == 1
    finally:
        eng.close()


def test_v075_enrichment_science_and_governance(tmp_path: Path) -> None:
    db_path = tmp_path / "test_enr.sqlite3"
    _init_temp_db(db_path)
    eng = RuntimeEngine(":memory:")
    try:
        ctx = RuntimeContext(eng.store, "v075-test")
        enr = eng.registry.invoke("enrichment.massive_adaptive.exec_v075", ctx, {"canonical_db": str(db_path), "last_rowid": 0, "batch_size": 20, "enrich_limit": 5, "persist": True})
        assert enr["enriched_count"] == 2
        assert enr["preexisting_links_created"] == 1
        assert len(enr["initial_vs_gain_samples"]) == 2

        sci = eng.registry.invoke("science.multidisciplinary_extend.exec_v075", ctx, {"canonical_db": str(db_path), "model_kind": "acoustic_wavenumber", "params": {"wavelength_m": 2.0}, "persist": True})
        assert sci["executed"] is True
        assert abs(sci["result_value"] - 3.141593) < 1e-4
        assert sci["empirical_validation_claimed"] is False

        (tmp_path / "v075_artifacts").mkdir(exist_ok=True)
        gov = eng.registry.invoke("governance.v075_invariants.verify_v075", ctx, {"canonical_db": str(db_path), "v075_dir": str(tmp_path / "v075_artifacts")})
        assert gov["checks"]["zero_v075_sqlite_copies"] is True
        assert gov["total_contracts"] >= 2900
    finally:
        eng.close()
