"""Tests for UWG V0.94 Integral Patrimony Exploitation, Reconciliation & Dynamical Coupling."""
from __future__ import annotations

import json
import sqlite3
from pathlib import Path

from worldgraph.runtime import RuntimeContext, RuntimeEngine


def _create_temp_db_v094(tmp_path: Path) -> str:
    db_file = tmp_path / "test_v094.sqlite3"
    conn = sqlite3.connect(str(db_file))
    try:
        conn.execute(
            "CREATE TABLE nodes (id TEXT PRIMARY KEY, kind TEXT NOT NULL, payload TEXT NOT NULL, updated_at TEXT)"
        )
        conn.execute(
            "CREATE TABLE edges (id TEXT PRIMARY KEY, source TEXT NOT NULL, predicate TEXT NOT NULL, target TEXT NOT NULL, dimensions TEXT NOT NULL, payload TEXT NOT NULL, semantic_domain TEXT)"
        )
        sample_nodes = [
            ("v093-derived-operational-thermal-model", "derived_knowledge", json.dumps({"label": "Thermal Model", "domain": "physics"}), "2026-12-14T14:10:00Z"),
            ("v093-derived-operational-bio-model", "derived_knowledge", json.dumps({"label": "Bio Model", "domain": "biology"}), "2026-12-14T14:10:00Z"),
            ("rec-1", "property", json.dumps({"label": "Thermal Conductivity", "domain": "physics"}), "2026-01-01T00:00:00Z"),
            ("rec-2", "mechanism", json.dumps({"label": "Convective Transport", "domain": "physics"}), "2026-01-01T00:00:00Z"),
            ("synth-1", "MemoryRepresentation", json.dumps({"label": "cli record", "synthetic": True}), "2026-12-11 12:55:28"),
        ]
        conn.executemany("INSERT INTO nodes VALUES (?, ?, ?, ?)", sample_nodes)
        sample_edges = [
            ("v093-b1", "rec-1", "FIRST_PASS_COMPLETION_BRIDGE_V093", "v093-derived-operational-thermal-model", "[]", json.dumps({}), "physics"),
            ("v093-b2", "rec-2", "PROPERTY_TO_MECHANISM_V093", "v093-derived-operational-bio-model", "[]", json.dumps({}), "physics"),
            ("e-synth", "synth-1", "TEST_SYNTHETIC_LINK", "rec-1", "[]", json.dumps({"synthetic": True}), "system"),
        ]
        conn.executemany("INSERT INTO edges VALUES (?, ?, ?, ?, ?, ?, ?)", sample_edges)
        conn.commit()
    finally:
        conn.close()
    return str(db_file)


def test_v094_integral_patrimony_and_governance(tmp_path: Path):
    db_path = _create_temp_db_v094(tmp_path)
    eng = RuntimeEngine(":memory:")
    try:
        ctx = RuntimeContext(eng.store, "test-v094-pat")
        descs = eng.registry.descriptors()
        assert len(descs) >= 3072

        rec = eng.registry.invoke(
            "patrimony.reconcile_and_specialize_v094.exec_v094",
            ctx,
            {"db_path": db_path, "specialize_limit": 500, "persist": True},
        )
        assert rec["status"] == "OK"
        assert rec["reconciliation"]["distinct_source_ids_activated"] == 1
        assert rec["specialized_relations_created"] == 2
        assert rec["generic_activation_majority"] is False

        dyn = eng.registry.invoke(
            "model.dynamical_coupling_v094.exec_v094",
            ctx,
            {"db_path": db_path, "persist": True},
        )
        assert dyn["status"] == "OK"
        assert dyn["v093_models_reused"] == 2
        assert dyn["new_v094_model_nodes_created"] == 2
        assert dyn["global_equivalence_claimed"] is False
        assert dyn["empirical_validation_claimed"] is False
        assert dyn["linearization_residual_at_2d"] > 0.0
        assert dyn["distinct_operators_executed"] >= 4
        assert dyn["brody_world_physics_rebuilt"] is False
        assert dyn["brody_selector_rebuilt"] is False

        gov = eng.registry.invoke(
            "governance.v094_epistemic_revision.exec_v094",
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
