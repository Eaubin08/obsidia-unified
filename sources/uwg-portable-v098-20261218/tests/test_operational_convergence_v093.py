"""Tests for UWG V0.93 Operational Knowledge Convergence & Mutual Intellectual Exploitation."""
from __future__ import annotations

import json
import sqlite3
from pathlib import Path

from worldgraph.runtime import RuntimeContext, RuntimeEngine


def _create_temp_db_v093(tmp_path: Path) -> str:
    db_file = tmp_path / "test_v093.sqlite3"
    conn = sqlite3.connect(str(db_file))
    try:
        conn.execute(
            "CREATE TABLE nodes (id TEXT PRIMARY KEY, kind TEXT NOT NULL, payload TEXT NOT NULL, updated_at TEXT)"
        )
        conn.execute(
            "CREATE TABLE edges (id TEXT PRIMARY KEY, source TEXT NOT NULL, predicate TEXT NOT NULL, target TEXT NOT NULL, dimensions TEXT NOT NULL, payload TEXT NOT NULL, semantic_domain TEXT)"
        )
        sample_nodes = [
            ("v092-derived-explanatory-synthesis", "derived_knowledge", json.dumps({"label": "V0.92 Synthesis", "domain": "physics"}), "2026-12-14T13:50:00Z"),
            ("v092-derived-composed-mechanism", "derived_knowledge", json.dumps({"label": "V0.92 Mechanism", "domain": "physics"}), "2026-12-14T13:50:00Z"),
            ("v092-derived-operational-model", "derived_knowledge", json.dumps({"label": "V0.92 Model", "domain": "biology"}), "2026-12-14T13:50:00Z"),
            ("rec-1", "property", json.dumps({"label": "Thermal Diffusivity", "domain": "physics"}), "2026-01-01T00:00:00Z"),
            ("rec-2", "mechanism", json.dumps({"label": "Convective Cooling", "domain": "physics"}), "2026-01-01T00:00:00Z"),
            ("rec-empty", "concept", json.dumps({}), "2026-01-01T00:00:00Z"),
            ("log-1", "log_entry", json.dumps({"label": "System Trace", "domain": "system"}), "2026-01-01T00:00:00Z"),
            ("synth-1", "MemoryRepresentation", json.dumps({"label": "cli record", "synthetic": True}), "2026-12-11 12:55:28"),
        ]
        conn.executemany("INSERT INTO nodes VALUES (?, ?, ?, ?)", sample_nodes)
        sample_edges = [
            ("v092-a1", "rec-1", "HISTORICAL_ACTIVATION_BRIDGE_V092", "v092-derived-explanatory-synthesis", "[]", json.dumps({}), "physics"),
            ("v092-d1", "rec-1", "DEEPENED_OBJECT_BRIDGE_V092", "v092-derived-composed-mechanism", "[]", json.dumps({}), "physics"),
            ("e-synth", "synth-1", "TEST_SYNTHETIC_LINK", "rec-1", "[]", json.dumps({"synthetic": True}), "system"),
        ]
        conn.executemany("INSERT INTO edges VALUES (?, ?, ?, ?, ?, ?, ?)", sample_edges)
        conn.commit()
    finally:
        conn.close()
    return str(db_file)


def test_v093_operational_convergence_and_governance(tmp_path: Path):
    db_path = _create_temp_db_v093(tmp_path)
    eng = RuntimeEngine(":memory:")
    try:
        ctx = RuntimeContext(eng.store, "test-v093-op")
        descs = eng.registry.descriptors()
        assert len(descs) >= 3069

        cov = eng.registry.invoke(
            "patrimony.complete_coverage_transform_v093.exec_v093",
            ctx,
            {"db_path": db_path, "batch_limit": 12000, "transform_limit": 400, "persist": True},
        )
        assert cov["status"] == "OK"
        assert cov["technical_objects_preserved_unforced"] == 1
        assert cov["blocked_by_missing_info"] == 1
        assert cov["excluded_synthetic_test_rows"] == 1
        assert cov["newly_activated_v093"] >= 1
        assert cov["internal_structure_relations_created"] >= 2

        mut = eng.registry.invoke(
            "knowledge.mutual_seven_operational_v093.exec_v093",
            ctx,
            {"db_path": db_path, "persist": True},
        )
        assert mut["status"] == "OK"
        assert mut["v092_constructions_exploited"] == 3
        assert mut["new_v093_operational_nodes_created"] == 2
        assert len(mut["operational_models_executed"]) == 2
        assert mut["empirical_validation_claimed"] is False
        assert mut["brody_world_physics_rebuilt"] is False

        ops = eng.registry.invoke(
            "interoperability.cross_version_operators_v093.exec_v093",
            ctx,
            {"db_path": db_path},
        )
        assert ops["status"] == "OK"
        assert ops["distinct_operators_executed"] >= 5
        assert ops["brody_selector_rebuilt"] is False
        assert ops["second_runtime_built"] is False

        gov = eng.registry.invoke(
            "governance.v093_epistemic_revision.exec_v093",
            ctx,
            {"db_path": db_path, "persist_manifest": False},
        )
        assert gov["status"] == "OK"
        assert gov["sqlite_integrity_check"] == "ok"
        assert gov["synthetic_nodes_qualified"] >= 1
        assert gov["quarantine_second_memory_created"] is False
        assert gov["kx108_authority_preserved"] is True
        assert gov["freeze"] == "HOLD"
        assert gov["release"] == "HOLD"
        assert gov["fixed_contract_quota"] == "NONE"
    finally:
        eng.close()
