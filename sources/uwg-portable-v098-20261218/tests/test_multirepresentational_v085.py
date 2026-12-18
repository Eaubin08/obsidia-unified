"""Tests for UWG V0.85 Multirepresentational Knowledge Construction and Resilient Resumption."""
from __future__ import annotations

import json
import sqlite3
from pathlib import Path

from worldgraph.runtime import RuntimeContext, RuntimeEngine


def _create_temp_db(tmp_path: Path) -> str:
    db_file = tmp_path / "test_v085.sqlite3"
    conn = sqlite3.connect(str(db_file))
    try:
        conn.execute(
            "CREATE TABLE nodes (id TEXT PRIMARY KEY, kind TEXT NOT NULL, payload TEXT NOT NULL, updated_at TEXT)"
        )
        conn.execute(
            "CREATE TABLE edges (id TEXT PRIMARY KEY, source TEXT NOT NULL, predicate TEXT NOT NULL, target TEXT NOT NULL, dimensions TEXT NOT NULL, payload TEXT NOT NULL, semantic_domain TEXT)"
        )
        sample_nodes = [
            ("v084-derived-multiscale-quotient", "derived_knowledge", json.dumps({"label": "Multiscale Quotient V0.84", "domain": "mathematics"}), "2026-01-01T00:00:00Z"),
            ("n-1", "concept", json.dumps({"label": "Kleiber Scaling", "domain": "biology", "v084_enriched": True}), "2026-01-01T00:00:00Z"),
            ("n-2", "concept", json.dumps({"label": "Jeans Instability", "domain": "cosmology", "v084_enriched": True}), "2026-01-01T00:00:00Z"),
            ("n-3", "concept", json.dumps({"label": "Spectral Graph", "domain": "mathematics"}), "2026-01-01T00:00:00Z"),
            ("n-log", "log_entry", json.dumps({"label": "Trace Entry", "domain": "system"}), "2026-01-01T00:00:00Z"),
        ]
        conn.executemany("INSERT INTO nodes VALUES (?, ?, ?, ?)", sample_nodes)
        sample_edges = [
            ("e-1", "n-1", "CROSS_COMPONENT_KNOWLEDGE_BRIDGE", "n-2", "[]", json.dumps({}), "biology"),
            ("e-2", "n-2", "STRUCTURALLY_RELATES", "n-3", "[]", json.dumps({}), "cosmology"),
            ("e-3", "n-3", "MATHEMATICALLY_MODELS", "n-1", "[]", json.dumps({}), "mathematics"),
        ]
        conn.executemany("INSERT INTO edges VALUES (?, ?, ?, ?, ?, ?, ?)", sample_edges)
        conn.commit()
    finally:
        conn.close()
    return str(db_file)


def test_v085_multirep_quotient_and_enrichment(tmp_path: Path):
    db_path = _create_temp_db(tmp_path)
    eng = RuntimeEngine(":memory:")
    try:
        ctx = RuntimeContext(eng.store, "test-v085-rep")
        descs = eng.registry.descriptors()
        assert len(descs) >= 3019

        rep = eng.registry.invoke("representation.mutual_transform.exec_v085", ctx, {})
        assert rep["composed_transformations_executed"] == 3
        assert rep["obsidia_native_memory_rebuilt"] is False

        qd = eng.registry.invoke("quotient.exploit_14_domains_cloud.exec_v085", ctx, {"db_path": db_path, "persist": True})
        assert qd["quotient_domains_observed"] == 3
        assert qd["cross_domain_subnetwork_bridges_created"] == 2
        assert qd["domains_closed_classification"] is False

        enr = eng.registry.invoke("enrichment.audit_20500_and_derive.exec_v085", ctx, {"db_path": db_path, "scan_window": 50, "offset": 0, "persist": True})
        assert enr["distinct_enriched_v080_to_v084"] == 2
        assert enr["enriched_directly_v085"] >= 4
        assert enr["new_v085_derived_nodes_created"] == 2
    finally:
        eng.close()


def test_v085_science_resumption_and_governance(tmp_path: Path):
    db_path = _create_temp_db(tmp_path)
    ckpt = tmp_path / "resumption.json"
    eng = RuntimeEngine(":memory:")
    try:
        ctx = RuntimeContext(eng.store, "test-v085-gov")
        sci = eng.registry.invoke("science.scale_regime_sensitivity.exec_v085", ctx, {})
        assert abs(sci["kleiber_inverse_recovered_mass_kg"] - 1000.0) < 0.05
        assert sci["empirical_validation_claimed"] is False

        res = eng.registry.invoke(
            "resumption.checkpoint_state_v085.exec_v085",
            ctx,
            {"checkpoint_path": str(ckpt), "completed_steps": ["step1"], "enrichment_cursor": 42},
        )
        assert res["idempotent_guard"] is True
        assert res["system_settings_modified"] is False
        assert res["automatic_agent_switch"] is False

        gov = eng.registry.invoke("governance.v085_invariants.check_v085", ctx, {"db_path": db_path})
        assert gov["kx108_authority_preserved"] is True
        assert gov["freeze"] == "HOLD"
        assert gov["release"] == "HOLD"
        assert gov["system_modification"] == "FORBIDDEN"
        assert gov["automatic_agent_switch"] == "FORBIDDEN"
    finally:
        eng.close()
