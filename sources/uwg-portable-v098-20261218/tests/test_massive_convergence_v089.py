"""Tests for UWG V0.89 Massive Knowledge Construction & Recursive Historical Convergence."""
from __future__ import annotations

import json
import sqlite3
from pathlib import Path

from worldgraph.runtime import RuntimeContext, RuntimeEngine


def _create_temp_db_v089(tmp_path: Path) -> str:
    db_file = tmp_path / "test_v089.sqlite3"
    conn = sqlite3.connect(str(db_file))
    try:
        conn.execute(
            "CREATE TABLE nodes (id TEXT PRIMARY KEY, kind TEXT NOT NULL, payload TEXT NOT NULL, updated_at TEXT)"
        )
        conn.execute(
            "CREATE TABLE edges (id TEXT PRIMARY KEY, source TEXT NOT NULL, predicate TEXT NOT NULL, target TEXT NOT NULL, dimensions TEXT NOT NULL, payload TEXT NOT NULL, semantic_domain TEXT)"
        )
        sample_nodes = [
            ("v088-derived-multigen-convergence", "derived_knowledge", json.dumps({"label": "Multigen Convergence V0.88", "domain": "multidisciplinary"}), "2026-12-11T14:00:00Z"),
            ("v087-derived-recovered-convergence", "derived_knowledge", json.dumps({"label": "Recovered Convergence V0.87", "domain": "multidisciplinary"}), "2026-12-11T13:30:00Z"),
            ("rec-1", "MemoryRepresentation", json.dumps({"label": "Historical Memory Rep 1", "domain": "physics"}), "2026-01-01T00:00:00Z"),
            ("rec-2", "exploration_path", json.dumps({"label": "Historical Exploration Path 2", "domain": "biology", "organism": "enzyme"}), "2026-01-01T00:00:00Z"),
            ("rec-3", "concept", json.dumps({"label": "Recovered Concept 3", "domain": "history"}), "2026-01-01T00:00:00Z"),
            ("synth-1", "MemoryRepresentation", json.dumps({"label": "cli record", "synthetic": True}), "2026-12-11 12:55:28"),
            ("n-log", "log_entry", json.dumps({"label": "Trace Entry", "domain": "system"}), "2026-01-01T00:00:00Z"),
        ]
        conn.executemany("INSERT INTO nodes VALUES (?, ?, ?, ?)", sample_nodes)
        sample_edges = [
            ("b-1", "rec-1", "HISTORICAL_RECENT_CONVERGENCE", "v087-derived-recovered-convergence", "[]", json.dumps({"historical": True}), "physics"),
            ("b-2", "rec-2", "INTEGRAL_PATRIMONY_BRIDGE_V088", "v088-derived-multigen-convergence", "[]", json.dumps({"integral": True}), "biology"),
            ("e-synth-dep", "synth-1", "TEST_SYNTHETIC_LINK", "rec-1", "[]", json.dumps({"synthetic": True}), "system"),
        ]
        conn.executemany("INSERT INTO edges VALUES (?, ?, ?, ?, ?, ?, ?)", sample_edges)
        conn.commit()
    finally:
        conn.close()
    return str(db_file)


def test_v089_massive_convergence_contracts_and_invariants(tmp_path: Path):
    db_path = _create_temp_db_v089(tmp_path)
    eng = RuntimeEngine(":memory:")
    try:
        ctx = RuntimeContext(eng.store, "test-v089-conv")
        descs = eng.registry.descriptors()
        assert len(descs) >= 3049

        act = eng.registry.invoke(
            "patrimony.massive_historical_activate_v089.exec_v089",
            ctx,
            {"db_path": db_path, "batch_limit": 50, "persist": True},
        )
        assert act["status"] == "OK"
        assert act["newly_activated_v089"] >= 1
        assert act["excluded_synthetic_test_rows"] >= 1

        rel = eng.registry.invoke(
            "relation.historical_recovered_exploit_v089.exec_v089",
            ctx,
            {"db_path": db_path, "persist": True},
        )
        assert rel["status"] == "OK"
        assert rel["universal_transitivity_assumed"] is False
        assert rel["reciprocity_equals_symmetry"] is False

        interop = eng.registry.invoke(
            "interoperability.elementary_cross_version_v089.exec_v089",
            ctx,
            {"db_path": db_path},
        )
        assert interop["status"] == "OK"
        assert interop["pipelines_executed"] >= 1
        assert interop["brody_rebuilt"] is False

        derived = eng.registry.invoke(
            "knowledge.deep_derived_g123_v089.exec_v089",
            ctx,
            {"db_path": db_path, "persist": True},
        )
        assert derived["status"] == "OK"
        assert derived["new_v089_derived_nodes_created"] == 5
        assert derived["representations_15_active"] == 15
        assert derived["dimensions_15_active"] == 15
        assert derived["invented_coordinates_or_weights"] is False
        assert derived["founder_methods_redefined"] is False
        assert derived["brody_world_physics_rebuilt"] is False

        sci = eng.registry.invoke(
            "science.novel_compositions_v089.exec_v089",
            ctx,
            {},
        )
        assert sci["status"] == "OK"
        assert sci["empirical_validation_claimed"] is False
        assert 250.0 < sci["derived_planetary_t_eq_k"] < 260.0
        assert 0.0 < sci["hill_fractional_saturation"] < 1.0

        bio = eng.registry.invoke(
            "patrimony.bio_history_interfaces_v089.exec_v089",
            ctx,
            {"db_path": db_path},
        )
        assert bio["status"] == "OK"
        assert bio["second_runtime_built"] is False
        assert bio["canonical_runtime_active"] is True

        iso = eng.registry.invoke(
            "isolation.synthetic_and_counters_v089.exec_v089",
            ctx,
            {"db_path": db_path},
        )
        assert iso["status"] == "OK"
        assert iso["synthetic_nodes_identified"] >= 1
        assert iso["quarantine_second_memory_created"] is False

        rev = eng.registry.invoke(
            "persistence.canonical_revision_v089.update_v089",
            ctx,
            {"db_path": db_path, "persist_manifest": False},
        )
        assert rev["status"] == "OK"
        assert rev["sqlite_integrity_check"] == "ok"

        gov = eng.registry.invoke(
            "governance.v089_invariants.check_v089",
            ctx,
            {"db_path": db_path},
        )
        assert gov["status"] == "OK"
        assert gov["kx108_authority_preserved"] is True
        assert gov["freeze"] == "HOLD"
        assert gov["release"] == "HOLD"
        assert gov["fixed_contract_quota"] == "NONE"
        assert gov["fixed_enrichment_quota"] == "NONE"
        assert gov["fixed_derived_node_quota"] == "NONE"
    finally:
        eng.close()
