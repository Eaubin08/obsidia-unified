"""Tests for UWG V0.92 Explanatory Synthesis, Deepening & Cross-Family Pipelines."""
from __future__ import annotations

import json
import sqlite3
from pathlib import Path

from worldgraph.runtime import RuntimeContext, RuntimeEngine


def _create_temp_db_v092(tmp_path: Path) -> str:
    db_file = tmp_path / "test_v092.sqlite3"
    conn = sqlite3.connect(str(db_file))
    try:
        conn.execute(
            "CREATE TABLE nodes (id TEXT PRIMARY KEY, kind TEXT NOT NULL, payload TEXT NOT NULL, updated_at TEXT)"
        )
        conn.execute(
            "CREATE TABLE edges (id TEXT PRIMARY KEY, source TEXT NOT NULL, predicate TEXT NOT NULL, target TEXT NOT NULL, dimensions TEXT NOT NULL, payload TEXT NOT NULL, semantic_domain TEXT)"
        )
        sample_nodes = [
            ("v091-derived-semantic-network-g123", "derived_knowledge", json.dumps({"label": "V0.91 G123", "domain": "physics"}), "2026-12-11T15:27:00Z"),
            ("v091-derived-network-of-networks-invariant", "derived_knowledge", json.dumps({"label": "V0.91 Invariant", "domain": "mathematics"}), "2026-12-11T15:27:00Z"),
            ("rec-1", "concept", json.dumps({"label": "Activated Concept 1", "domain": "physics"}), "2026-01-01T00:00:00Z"),
            ("rec-2", "mechanism", json.dumps({"label": "Unactivated Mechanism 2", "domain": "biology"}), "2026-01-01T00:00:00Z"),
            ("synth-1", "MemoryRepresentation", json.dumps({"label": "cli record", "synthetic": True}), "2026-12-11 12:55:28"),
        ]
        conn.executemany("INSERT INTO nodes VALUES (?, ?, ?, ?)", sample_nodes)
        sample_edges = [
            ("v091-a1", "rec-1", "MASSIVE_ACTIVATION_BRIDGE_V091", "v091-derived-semantic-network-g123", "[]", json.dumps({}), "physics"),
            ("e-synth", "synth-1", "TEST_SYNTHETIC_LINK", "rec-1", "[]", json.dumps({"synthetic": True}), "system"),
        ]
        conn.executemany("INSERT INTO edges VALUES (?, ?, ?, ?, ?, ?, ?)", sample_edges)
        conn.commit()
    finally:
        conn.close()
    return str(db_file)


def test_v092_explanatory_synthesis_and_governance(tmp_path: Path):
    db_path = _create_temp_db_v092(tmp_path)
    eng = RuntimeEngine(":memory:")
    try:
        ctx = RuntimeContext(eng.store, "test-v092-syn")
        descs = eng.registry.descriptors()
        assert len(descs) >= 3065

        act = eng.registry.invoke(
            "patrimony.historical_deepen_activate_v092.exec_v092",
            ctx,
            {"db_path": db_path, "batch_limit": 5000, "deepen_limit": 300, "persist": True},
        )
        assert act["status"] == "OK"
        assert act["newly_activated_v092"] >= 1
        assert act["existing_objects_deepened"] >= 1
        assert act["excluded_synthetic_test_rows"] >= 1

        pipe = eng.registry.invoke(
            "interoperability.cross_family_pipeline_v092.exec_v092",
            ctx,
            {"db_path": db_path},
        )
        assert pipe["status"] == "OK"
        assert pipe["distinct_capabilities_executed"] >= 4
        assert pipe["brody_selector_rebuilt"] is False
        assert pipe["open_problem_proof_claimed"] is False
        assert pipe["empirical_validation_claimed"] is False
        assert 0.6 < pipe["carnot_efficiency"] < 0.7

        syn = eng.registry.invoke(
            "knowledge.explanatory_synthesis_g123_v092.exec_v092",
            ctx,
            {"db_path": db_path, "persist": True},
        )
        assert syn["status"] == "OK"
        assert syn["new_v092_derived_nodes_created"] == 7
        assert syn["components_15_active"] == 15
        assert syn["representations_15_active"] == 15
        assert syn["dimensions_15_active"] == 15
        assert syn["founder_methods_active"] == 15
        assert syn["brody_world_physics_rebuilt"] is False

        gov = eng.registry.invoke(
            "governance.v092_epistemic_revision.exec_v092",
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
