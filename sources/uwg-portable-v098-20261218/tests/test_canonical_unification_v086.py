"""Tests for V0.86 Canonical Storage Unification, Duplication Guards, and Massive Activation."""
from __future__ import annotations

import json
import sqlite3
from pathlib import Path

import pytest

from worldgraph.canonical_storage import (
    CANONICAL_DB_PATH,
    LEGACY_PRODUCTION_DB_PATH,
    guard_no_legacy_or_duplicate_production_db,
    resolve_cli_db_path,
    resolve_runtime_db_path,
)
from worldgraph.runtime import RuntimeContext, RuntimeEngine


def test_v086_canonical_unification_and_guards(tmp_path: Path, monkeypatch):
    # 1. RuntimeEngine default resolves to CANONICAL_DB_PATH (never legacy data/worldgraph.sqlite3)
    assert Path(resolve_runtime_db_path(None)).resolve() == CANONICAL_DB_PATH.resolve()

    # 2. Legacy data/worldgraph.sqlite3 is explicitly blocked
    with pytest.raises(ValueError):
        resolve_runtime_db_path(LEGACY_PRODUCTION_DB_PATH)

    # 3. Duplicate production SQLite paths under data/ or artifacts/ are blocked
    with pytest.raises(ValueError):
        guard_no_legacy_or_duplicate_production_db(CANONICAL_DB_PATH.parent.parent / "parallel_prod.sqlite3")
    with pytest.raises(ValueError):
        guard_no_legacy_or_duplicate_production_db(CANONICAL_DB_PATH.parents[2] / "artifacts" / "v0.86" / "uwg_v086_candidate.sqlite3")

    # 4. Isolated test DB under tmp_path works cleanly via WORLDGRAPH_DB inside pytest
    test_db = tmp_path / "isolated_test.sqlite3"
    monkeypatch.setenv("WORLDGRAPH_DB", str(test_db))
    assert Path(resolve_cli_db_path()).resolve() == test_db.resolve()

    # 5. Outside pytest, WORLDGRAPH_DB cannot divert production CLI away from CANONICAL_DB_PATH
    monkeypatch.delenv("PYTEST_CURRENT_TEST", raising=False)
    monkeypatch.setenv("WORLDGRAPH_DB", str(CANONICAL_DB_PATH.parent.parent / "diverted.sqlite3"))
    assert Path(resolve_cli_db_path()).resolve() == CANONICAL_DB_PATH.resolve()


def test_v086_massive_activation_on_isolated_db(tmp_path: Path):
    db_file = tmp_path / "test_v086.sqlite3"
    conn = sqlite3.connect(str(db_file))
    try:
        conn.execute("CREATE TABLE nodes (id TEXT PRIMARY KEY, kind TEXT NOT NULL, payload TEXT NOT NULL, updated_at TEXT)")
        conn.execute("CREATE TABLE edges (id TEXT PRIMARY KEY, source TEXT NOT NULL, predicate TEXT NOT NULL, target TEXT NOT NULL, dimensions TEXT NOT NULL, payload TEXT NOT NULL, semantic_domain TEXT)")
        conn.executemany(
            "INSERT INTO nodes VALUES (?, ?, ?, ?)",
            [
                ("m-1", "MemoryRepresentation", json.dumps({"label": "Rep 1", "domain": "physics"}), "2026-01-01T00:00:00Z"),
                ("g-1", "knowledge_gap", json.dumps({"label": "Gap 1", "domain": "physics"}), "2026-01-01T00:00:00Z"),
                ("n-log", "log_entry", json.dumps({"label": "Trace", "domain": "system"}), "2026-01-01T00:00:00Z"),
            ],
        )
        conn.commit()
    finally:
        conn.close()

    eng = RuntimeEngine(":memory:")
    try:
        ctx = RuntimeContext(eng.store, "test-v086-act")
        res = eng.registry.invoke("activation.massive_patrimony.exec_v086", ctx, {"db_path": str(db_file), "scan_window": 50, "offset": 0, "persist": True})
        assert res["reconciled_nodes_activated"] == 2
        assert res["activation_bridges_created"] == 1
        assert res["enriched_directly_v086"] == 2

        ver = eng.registry.invoke("storage.unification_verify.exec_v086", ctx, {})
        assert ver["runtime_default_matches_canonical"] is True
        assert ver["legacy_production_path_blocked"] is True
        assert ver["duplicate_production_path_blocked"] is True

        gov = eng.registry.invoke("governance.v086_invariants.check_v086", ctx, {"db_path": str(db_file)})
        assert gov["canonical_runtime"] == "UNIFIED"
        assert gov["legacy_production_path"] == "FORBIDDEN"
        assert gov["kx108_authority_preserved"] is True
        assert gov["freeze"] == "HOLD"
        assert gov["release"] == "HOLD"
    finally:
        eng.close()
