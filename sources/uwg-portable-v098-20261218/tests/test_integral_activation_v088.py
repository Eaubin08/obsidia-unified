"""Tests for UWG V0.88 Integral Patrimony Activation, Counter Reconciliation & Isolation."""
from __future__ import annotations

import json
import sqlite3
from pathlib import Path

from worldgraph.canonical_storage import resolve_cli_db_path
from worldgraph.runtime import RuntimeContext, RuntimeEngine


def _create_temp_db(tmp_path: Path) -> str:
    db_file = tmp_path / "test_v088.sqlite3"
    conn = sqlite3.connect(str(db_file))
    try:
        conn.execute(
            "CREATE TABLE nodes (id TEXT PRIMARY KEY, kind TEXT NOT NULL, payload TEXT NOT NULL, updated_at TEXT)"
        )
        conn.execute(
            "CREATE TABLE edges (id TEXT PRIMARY KEY, source TEXT NOT NULL, predicate TEXT NOT NULL, target TEXT NOT NULL, dimensions TEXT NOT NULL, payload TEXT NOT NULL, semantic_domain TEXT)"
        )
        sample_nodes = [
            ("v087-derived-recovered-convergence", "derived_knowledge", json.dumps({"label": "Recovered Convergence V0.87", "domain": "multidisciplinary"}), "2026-01-01T00:00:00Z"),
            ("rec-1", "MemoryRepresentation", json.dumps({"label": "Historical Memory Rep", "domain": "physics"}), "2026-01-01T00:00:00Z"),
            ("rec-2", "exploration_path", json.dumps({"label": "Historical Exploration Path", "domain": "biology"}), "2026-01-01T00:00:00Z"),
            ("synth-1", "MemoryRepresentation", json.dumps({"label": "cli record", "synthetic": True}), "2026-12-11 12:55:28"),
            ("n-log", "log_entry", json.dumps({"label": "Trace Entry", "domain": "system"}), "2026-01-01T00:00:00Z"),
        ]
        conn.executemany("INSERT INTO nodes VALUES (?, ?, ?, ?)", sample_nodes)
        conn.execute(
            "INSERT INTO edges VALUES (?, ?, ?, ?, ?, ?, ?)",
            ("b-1", "rec-1", "HISTORICAL_RECENT_CONVERGENCE", "v087-derived-recovered-convergence", "[]", json.dumps({}), "physics"),
        )
        conn.commit()
    finally:
        conn.close()
    return str(db_file)


def test_v088_cli_isolation_without_worldgraph_db(monkeypatch):
    monkeypatch.delenv("WORLDGRAPH_DB", raising=False)
    # Inside pytest, CLI without WORLDGRAPH_DB must isolate to ':memory:' and never touch CANONICAL_DB_PATH
    assert resolve_cli_db_path() == ":memory:"


def test_v088_integral_activation_reconciliation_and_governance(tmp_path: Path):
    db_path = _create_temp_db(tmp_path)
    eng = RuntimeEngine(":memory:")
    try:
        ctx = RuntimeContext(eng.store, "test-v088-int")
        descs = eng.registry.descriptors()
        assert len(descs) >= 3040

        act = eng.registry.invoke("patrimony.integral_activate_v088.exec_v088", ctx, {"db_path": db_path, "batch_limit": 50, "persist": True})
        assert act["activated_in_v088"] == 2
        assert act["excluded_synthetic_test_rows"] == 1
        assert act["integral_bridges_created"] == 1

        mg = eng.registry.invoke("convergence.nonlinear_multigen_v088.exec_v088", ctx, {"db_path": db_path, "persist": True})
        assert mg["new_v088_derived_nodes_created"] == 3
        assert mg["ouroboros_anti_self_justification"] is True

        sci = eng.registry.invoke("science.multidisciplinary_laws_v088.exec_v088", ctx, {})
        assert sci["empirical_validation_claimed"] is False
        assert sci["stefan_boltzmann_flux_w_m2"] > 6.0e7

        rec = eng.registry.invoke("reconciliation.counters_and_isolation_v088.exec_v088", ctx, {"db_path": db_path})
        assert rec["synthetic_test_nodes_identified_and_excluded"] == 1
        assert rec["arbitrary_deletion_performed"] is False
        assert rec["cli_isolated_in_pytest_fixed"] is True

        gov = eng.registry.invoke("governance.v088_invariants.check_v088", ctx, {"db_path": db_path})
        assert gov["kx108_authority_preserved"] is True
        assert gov["freeze"] == "HOLD"
        assert gov["release"] == "HOLD"
    finally:
        eng.close()
