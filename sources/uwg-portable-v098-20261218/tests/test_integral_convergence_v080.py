"""Tests for UWG V0.80 Integral Knowledge Convergence and Structural Expansion."""
from __future__ import annotations

import json
import sqlite3
from pathlib import Path

from worldgraph.runtime import RuntimeContext, RuntimeEngine


def _create_temp_db(tmp_path: Path) -> str:
    db_file = tmp_path / "test_v080.sqlite3"
    conn = sqlite3.connect(str(db_file))
    try:
        conn.execute(
            "CREATE TABLE nodes (id TEXT PRIMARY KEY, kind TEXT NOT NULL, payload TEXT NOT NULL, updated_at TEXT)"
        )
        conn.execute(
            "CREATE TABLE edges (id TEXT PRIMARY KEY, source TEXT NOT NULL, predicate TEXT NOT NULL, target TEXT NOT NULL, dimensions TEXT NOT NULL, payload TEXT NOT NULL, semantic_domain TEXT)"
        )
        sample_nodes = [
            ("v078-derived-law-model-synthesis", "derived_knowledge", json.dumps({"label": "Law Model Synthesis V0.78", "domain": "physics", "premises": ["e-1"]}), "2026-01-01T00:00:00Z"),
            ("v079-reused-meta-synthesis", "derived_knowledge", json.dumps({"label": "Reused Meta-Synthesis V0.79", "domain": "multidisciplinary", "premises": ["e-1"]}), "2026-01-01T00:00:00Z"),
            ("n-early-1", "concept", json.dumps({"label": "Thermodynamics Entropy", "domain": "thermodynamics"}), "2026-01-01T00:00:00Z"),
            ("n-bio-1", "biological_system", json.dumps({"label": "Mycelium Signaling Network", "domain": "biology"}), "2026-01-01T00:00:00Z"),
            ("n-hist-1", "symbol", json.dumps({"label": "Cuneiform Tablet Sign", "domain": "history"}), "2026-01-01T00:00:00Z"),
            ("n-log-1", "log_entry", json.dumps({"label": "Trace Entry", "domain": "system"}), "2026-01-01T00:00:00Z"),
            ("bee61c51-38b2-53e7-9440-ee958f59827d", "scientific_result", json.dumps({"label": "Darcy Head Loss V0.74", "pipe_head_loss_m": 10.9768}), "2026-01-01T00:00:00Z"),
        ]
        conn.executemany("INSERT INTO nodes VALUES (?, ?, ?, ?)", sample_nodes)
        sample_edges = [
            ("c-1", "n-early-1", "CROSS_DOMAIN_COMPOSITION", "n-bio-1", "[]", json.dumps({"provenance": "v079"}), "thermodynamics"),
            ("c-2", "n-bio-1", "HIGHER_ORDER_COMPOSITION", "n-hist-1", "[]", json.dumps({"provenance": "v078"}), "biology"),
        ]
        conn.executemany("INSERT INTO edges VALUES (?, ?, ?, ?, ?, ?, ?)", sample_edges)
        conn.commit()
    finally:
        conn.close()
    return str(db_file)


def test_v080_integral_derived_and_adaptive_enrichment(tmp_path: Path):
    db_path = _create_temp_db(tmp_path)
    eng = RuntimeEngine(":memory:")
    try:
        ctx = RuntimeContext(eng.store, "test-v080-int")
        descs = eng.registry.descriptors()
        assert len(descs) >= 2965

        ih = eng.registry.invoke("convergence.integral_historical.exec_v080", ctx, {"db_path": db_path})
        assert ih["status"] == "OK"
        assert ih["early_historical_nodes_mobilized"] >= 5
        assert ih["single_fixed_sequence"] is False

        der = eng.registry.invoke("derived.reuse_and_expand.exec_v080", ctx, {"db_path": db_path, "persist": True})
        assert der["status"] == "OK"
        assert der["historical_derived_nodes_reused"] >= 2
        assert der["new_derived_nodes_created"] == 2

        enr = eng.registry.invoke("enrichment.adaptive_dynamic.exec_v080", ctx, {"db_path": db_path, "scan_window": 100, "offset": 0, "persist": True})
        assert enr["status"] == "OK"
        assert enr["fixed_enrichment_quota"] == "NONE"
        assert enr["filtered_technical_count"] == 1
        assert enr["enriched_directly_count"] >= 6
    finally:
        eng.close()


def test_v080_diversified_science_eval_and_governance(tmp_path: Path):
    db_path = _create_temp_db(tmp_path)
    eng = RuntimeEngine(":memory:")
    try:
        ctx = RuntimeContext(eng.store, "test-v080-sci")
        sci = eng.registry.invoke("science.diversified_multiphysics.exec_v080", ctx, {"db_path": db_path})
        assert sci["status"] == "OK"
        assert sci["repeated_152_vs_154_hz"] is False
        assert sci["empirical_validation_claimed"] is False
        assert sci["hydraulics"]["flow_regime"] == "turbulent"
        assert sci["dynamical_spectral"]["stability"] == "stable_spiral"

        ev = eng.registry.invoke("exploitation.capitalize_eval_v080.exec_v080", ctx, {"db_path": db_path})
        assert ev["recreated_4_plus_4_cases"] is False
        assert ev["hardcoded_uuid_or_operator"] is False

        gov = eng.registry.invoke("governance.v080_invariants.check_v080", ctx, {"db_path": db_path})
        assert gov["kx108_authority_preserved"] is True
        assert gov["freeze"] == "HOLD"
        assert gov["release"] == "HOLD"
        assert gov["fixed_contract_quota"] == "NONE"
        assert gov["fixed_enrichment_quota"] == "NONE"
    finally:
        eng.close()
