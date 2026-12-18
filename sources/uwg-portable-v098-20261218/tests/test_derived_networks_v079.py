"""Tests for UWG V0.79 Recursive Derived Knowledge Networks and Universal Construction."""
from __future__ import annotations

import json
import sqlite3
from pathlib import Path

from worldgraph.runtime import RuntimeContext, RuntimeEngine


def _create_temp_db(tmp_path: Path) -> str:
    db_file = tmp_path / "test_v079.sqlite3"
    conn = sqlite3.connect(str(db_file))
    try:
        conn.execute(
            "CREATE TABLE nodes (id TEXT PRIMARY KEY, kind TEXT NOT NULL, payload TEXT NOT NULL, updated_at TEXT)"
        )
        conn.execute(
            "CREATE TABLE edges (id TEXT PRIMARY KEY, source TEXT NOT NULL, predicate TEXT NOT NULL, target TEXT NOT NULL, dimensions TEXT NOT NULL, payload TEXT NOT NULL, semantic_domain TEXT)"
        )
        sample_nodes = [
            ("v078-derived-law-model-synthesis", "derived_knowledge", json.dumps({"label": "Acoustic-Thermodynamic Coupled Dispersion Synthesis V0.78", "domain": "physics", "premises": ["mp-1"]}), "2026-01-01T00:00:00Z"),
            ("n-phys-1", "law", json.dumps({"label": "Acoustic Wave Equation", "domain": "acoustics"}), "2026-01-01T00:00:00Z"),
            ("n-math-1", "concept", json.dumps({"label": "Spectral Graph Invariant", "domain": "mathematics"}), "2026-01-01T00:00:00Z"),
            ("n-bio-1", "biological_system", json.dumps({"label": "Cellular Feedback Mechanism", "domain": "biology"}), "2026-01-01T00:00:00Z"),
            ("n-log-1", "log_entry", json.dumps({"label": "Trace Entry", "domain": "system"}), "2026-01-01T00:00:00Z"),
            ("afcb6bb3-e172-5194-aefc-43f4174de82d", "scientific_result", json.dumps({"label": "Acoustic Wavenumber V0.75", "wavenumber_rad_m": 2.828428}), "2026-01-01T00:00:00Z"),
            ("41efb373-0ba3-542d-9fb0-1bc7e19a9707", "scientific_result", json.dumps({"label": "Ideal Gas Pressure V0.75", "pressure_pa": 100002.300599}), "2026-01-01T00:00:00Z"),
            ("81ff301d-0f40-599f-bdda-ea39cb994bd7", "scientific_result", json.dumps({"label": "Helmholtz Resonance V0.73", "helmholtz_frequency_hz": 154.404248}), "2026-01-01T00:00:00Z"),
        ]
        conn.executemany("INSERT INTO nodes VALUES (?, ?, ?, ?)", sample_nodes)
        sample_edges = [
            ("mp-1", "n-phys-1", "LAW_MODEL_ALIGNMENT", "n-math-1", "[]", json.dumps({"provenance": "v078"}), "physics"),
            ("mp-2", "n-math-1", "METHOD_EXTENDS_CONCEPT", "n-bio-1", "[]", json.dumps({"provenance": "v078"}), "methodology"),
            ("ma-1", "n-phys-1", "MULTI_ANGLE_CO_RELATION", "n-math-1", "[]", json.dumps({"provenance": "v078"}), "physics"),
            ("ho-1", "n-phys-1", "HIGHER_ORDER_COMPOSITION", "n-bio-1", "[]", json.dumps({"provenance": "v078"}), "multidisciplinary"),
            ("sp-1", "n-phys-1", "PHYSICALLY_GOVERNS", "n-math-1", "[]", json.dumps({"provenance": "v077"}), "physics"),
            ("sp-2", "n-math-1", "MATHEMATICALLY_MODELS", "n-bio-1", "[]", json.dumps({"provenance": "v077"}), "mathematics"),
        ]
        conn.executemany("INSERT INTO edges VALUES (?, ?, ?, ?, ?, ?, ?)", sample_edges)
        conn.commit()
    finally:
        conn.close()
    return str(db_file)


def test_v079_derive_and_recursive_networks(tmp_path: Path):
    db_path = _create_temp_db(tmp_path)
    eng = RuntimeEngine(":memory:")
    try:
        ctx = RuntimeContext(eng.store, "test-v079-derive")
        descs = eng.registry.descriptors()
        assert len(descs) >= 2952

        der = eng.registry.invoke("derived.v078_exploit_construct.exec_v079", ctx, {"db_path": db_path, "persist": True})
        assert der["status"] == "OK"
        assert der["new_derived_nodes_created"] == 4
        assert der["v078_multi_premise_retrieved"] >= 2

        rec = eng.registry.invoke("derived.recursive_networks.exec_v079", ctx, {"db_path": db_path, "budget": 50, "persist": True})
        assert rec["status"] == "OK"
        assert rec["generations_executed"] == 4
        assert rec["ouroboros_anti_self_justification"] is True
        assert rec["shared_premises_independent_confirmation_claimed"] is False
        assert rec["reused_derived_chain"]["output_node_id"] == "v079-reused-meta-synthesis"
    finally:
        eng.close()


def test_v079_large_scale_confrontation_and_governance(tmp_path: Path):
    db_path = _create_temp_db(tmp_path)
    eng = RuntimeEngine(":memory:")
    try:
        ctx = RuntimeContext(eng.store, "test-v079-sci")
        ls = eng.registry.invoke("combinatorial.large_scale_interop.exec_v079", ctx, {"db_path": db_path, "target_compositions": 10, "persist": True})
        assert ls["status"] == "OK"
        assert ls["cross_version_pipelines_executed"] == 1
        assert ls["universal_transitivity_assumed"] is False

        sci = eng.registry.invoke("science.model_confrontation.exec_v079", ctx, {"db_path": db_path})
        assert sci["status"] == "OK"
        assert sci["same_physical_configuration"] is False
        assert sci["empirical_validation_claimed"] is False
        assert abs(sci["observed_discrepancy_hz"] - 2.221217) < 1e-4

        ev = eng.registry.invoke("evaluation.unprepared_v079.exec_v079", ctx, {"db_path": db_path})
        assert ev["development_cases_count"] == 4
        assert ev["frozen_held_out_cases_count"] == 4
        assert ev["criteria_frozen_retroactively_modified"] is False

        gov = eng.registry.invoke("governance.v079_invariants.check_v079", ctx, {"db_path": db_path})
        assert gov["kx108_authority_preserved"] is True
        assert gov["freeze"] == "HOLD"
        assert gov["release"] == "HOLD"
        assert gov["fixed_contract_quota"] == "NONE"
    finally:
        eng.close()
