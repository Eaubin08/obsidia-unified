"""Tests for UWG V0.87 Recovered Historical Patrimony Convergence and Storage Lock."""
from __future__ import annotations

import json
import sqlite3
from pathlib import Path

import pytest

from worldgraph.runtime import RuntimeContext, RuntimeEngine


def _create_temp_db(tmp_path: Path) -> str:
    db_file = tmp_path / "test_v087.sqlite3"
    conn = sqlite3.connect(str(db_file))
    try:
        conn.execute(
            "CREATE TABLE nodes (id TEXT PRIMARY KEY, kind TEXT NOT NULL, payload TEXT NOT NULL, updated_at TEXT)"
        )
        conn.execute(
            "CREATE TABLE edges (id TEXT PRIMARY KEY, source TEXT NOT NULL, predicate TEXT NOT NULL, target TEXT NOT NULL, dimensions TEXT NOT NULL, payload TEXT NOT NULL, semantic_domain TEXT)"
        )
        sample_nodes = [
            ("v086-recent-1", "derived_knowledge", json.dumps({"label": "Recent Synthesis V0.86", "domain": "physics"}), "2026-01-01T00:00:00Z"),
            ("rec-1", "MemoryRepresentation", json.dumps({"label": "Historical Memory Rep", "domain": "physics"}), "2026-01-01T00:00:00Z"),
            ("rec-2", "exploration_path", json.dumps({"label": "Historical Exploration Path", "domain": "biology"}), "2026-01-01T00:00:00Z"),
            ("rec-3", "knowledge_gap", json.dumps({"label": "Historical Knowledge Gap", "domain": "chemistry"}), "2026-01-01T00:00:00Z"),
            ("n-log", "log_entry", json.dumps({"label": "Trace Entry", "domain": "system"}), "2026-01-01T00:00:00Z"),
        ]
        conn.executemany("INSERT INTO nodes VALUES (?, ?, ?, ?)", sample_nodes)
        conn.commit()
    finally:
        conn.close()
    return str(db_file)


def test_v087_implicit_canonical_access_blocked_in_pytest():
    with pytest.raises(ValueError):
        RuntimeEngine(None)


def test_v087_recovered_activation_convergence_and_science(tmp_path: Path):
    db_path = _create_temp_db(tmp_path)
    eng = RuntimeEngine(":memory:")
    try:
        ctx = RuntimeContext(eng.store, "test-v087-rec")
        descs = eng.registry.descriptors()
        assert len(descs) >= 3032

        act = eng.registry.invoke("recovered.classify_and_activate.exec_v087", ctx, {"db_path": db_path, "batch_limit": 50, "persist": True})
        assert act["recovered_nodes_activated_v087"] == 3
        assert act["all_recovered_assumed_new_knowledge"] is False

        conv = eng.registry.invoke("recovered.historical_recent_converge.exec_v087", ctx, {"db_path": db_path, "limit": 50, "persist": True})
        assert conv["convergence_bridges_created"] == 3
        assert conv["auto_merged_by_label"] is False

        sci = eng.registry.invoke("science.interdisciplinary_v087.exec_v087", ctx, {})
        assert sci["arrhenius_rate_ratio_298_to_310K"] > 2.0
        assert sci["empirical_validation_claimed"] is False

        bhm = eng.registry.invoke("patrimony.bio_history_massive_v087.exec_v087", ctx, {"db_path": db_path, "scan_window": 50, "offset": 0, "persist": True})
        assert bhm["enriched_directly_v087"] >= 4
        assert bhm["new_v087_derived_nodes_created"] == 2
        assert bhm["full_rescan_by_default"] is False
        assert bhm["ouroboros_anti_self_justification"] is True

        lock = eng.registry.invoke("storage.lock_and_backup_check_v087.exec_v087", ctx, {})
        assert lock["legacy_production_path_blocked"] is True
        assert lock["backup_replaced_without_validation"] is False

        gov = eng.registry.invoke("governance.v087_invariants.check_v087", ctx, {"db_path": db_path})
        assert gov["kx108_authority_preserved"] is True
        assert gov["freeze"] == "HOLD"
        assert gov["release"] == "HOLD"
    finally:
        eng.close()
