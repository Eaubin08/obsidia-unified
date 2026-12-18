"""Tests for UWG V0.78 Multidimensional Combinatorial Expansion and Synthesis."""
from __future__ import annotations

import json
import sqlite3
from pathlib import Path

from worldgraph.runtime import RuntimeContext, RuntimeEngine


def _create_temp_db(tmp_path: Path) -> str:
    db_file = tmp_path / "test_v078.sqlite3"
    conn = sqlite3.connect(str(db_file))
    try:
        conn.execute(
            "CREATE TABLE nodes (id TEXT PRIMARY KEY, kind TEXT NOT NULL, payload TEXT NOT NULL, updated_at TEXT)"
        )
        conn.execute(
            "CREATE TABLE edges (id TEXT PRIMARY KEY, source TEXT NOT NULL, predicate TEXT NOT NULL, target TEXT NOT NULL, dimensions TEXT NOT NULL, payload TEXT NOT NULL, semantic_domain TEXT)"
        )
        sample_nodes = [
            ("n-phys-1", "law", json.dumps({"label": "Acoustic Wave Equation", "domain": "acoustics"}), "2026-01-01T00:00:00Z"),
            ("n-math-1", "concept", json.dumps({"label": "Spectral Graph Invariant", "domain": "mathematics"}), "2026-01-01T00:00:00Z"),
            ("n-method-1", "method", json.dumps({"label": "AVDR Balance Method", "domain": "methodology"}), "2026-01-01T00:00:00Z"),
            ("n-bio-1", "biological_system", json.dumps({"label": "Cellular Feedback Mechanism", "domain": "biology"}), "2026-01-01T00:00:00Z"),
            ("n-log-1", "log_entry", json.dumps({"label": "Trace Entry", "domain": "system"}), "2026-01-01T00:00:00Z"),
            ("afcb6bb3-e172-5194-aefc-43f4174de82d", "scientific_result", json.dumps({"label": "Acoustic Wavenumber V0.75", "wavenumber_rad_m": 2.828428}), "2026-01-01T00:00:00Z"),
            ("41efb373-0ba3-542d-9fb0-1bc7e19a9707", "scientific_result", json.dumps({"label": "Ideal Gas Pressure V0.75", "pressure_pa": 100002.300599}), "2026-01-01T00:00:00Z"),
            ("81ff301d-0f40-599f-bdda-ea39cb994bd7", "scientific_result", json.dumps({"label": "Helmholtz Resonance V0.73", "helmholtz_frequency_hz": 154.404248}), "2026-01-01T00:00:00Z"),
        ]
        conn.executemany("INSERT INTO nodes VALUES (?, ?, ?, ?)", sample_nodes)
        sample_edges = [
            ("s-1", "n-phys-1", "PHYSICALLY_GOVERNS", "n-math-1", "[]", json.dumps({"provenance": "v077"}), "physics"),
            ("s-2", "n-math-1", "MATHEMATICALLY_MODELS", "n-bio-1", "[]", json.dumps({"provenance": "v077"}), "mathematics"),
            ("s-3", "n-method-1", "METHOD_APPLIES_TO", "n-math-1", "[]", json.dumps({"provenance": "v077"}), "methodology"),
            ("s-4", "n-bio-1", "CONCEPTUALLY_COMPLEMENTS", "n-phys-1", "[]", json.dumps({"provenance": "v077"}), "biology"),
        ]
        conn.executemany("INSERT INTO edges VALUES (?, ?, ?, ?, ?, ?, ?)", sample_edges)
        conn.commit()
    finally:
        conn.close()
    return str(db_file)


def test_v078_combinatorial_scale_and_network_of_networks(tmp_path: Path):
    db_path = _create_temp_db(tmp_path)
    eng = RuntimeEngine(":memory:")
    try:
        ctx = RuntimeContext(eng.store, "test-v078-comb")
        descs = eng.registry.descriptors()
        assert len(descs) >= 2942

        comb = eng.registry.invoke(
            "combinatorial.specialized_scale.exec_v078",
            ctx,
            {"db_path": db_path, "target_compositions": 20, "persist": True},
        )
        assert comb["status"] == "OK"
        assert comb["multi_premise_compositions_executed"] >= 4
        assert comb["multi_angle_co_relations_created"] == 4
        assert comb["universal_transitivity_assumed"] is False
        assert comb["reciprocity_equals_symmetry"] is False

        net = eng.registry.invoke("network.of_networks_compose.exec_v078", ctx, {"db_path": db_path, "persist": True})
        assert net["status"] == "OK"
        assert net["second_order_compositions_created"] >= 2
        assert net["arbitrary_depth_limit_imposed"] is False
    finally:
        eng.close()


def test_v078_interop_enrichment_and_multiphysics(tmp_path: Path):
    db_path = _create_temp_db(tmp_path)
    eng = RuntimeEngine(":memory:")
    try:
        ctx = RuntimeContext(eng.store, "test-v078-sci")
        interop = eng.registry.invoke("interoperability.multi_family_exec.v078", ctx, {"db_path": db_path})
        assert interop["status"] == "OK"
        assert interop["pipelines_executed"] == 2
        assert interop["brody_selector_rebuilt"] is False

        enr = eng.registry.invoke(
            "enrichment.direct_and_new_nodes.exec_v078",
            ctx,
            {"db_path": db_path, "target_count": 10, "offset": 0, "persist": True},
        )
        assert enr["status"] == "OK"
        assert enr["enriched_directly_count"] >= 5
        assert enr["new_derived_nodes_created"] == 3

        sci = eng.registry.invoke("science.multiphysics_compose.exec_v078", ctx, {"db_path": db_path})
        assert sci["status"] == "OK"
        assert sci["same_formula_inverse_counted_as_independent"] is False
        assert sci["empirical_validation_claimed"] is False
        assert sci["model_confrontation_diff_hz"] > 1.0
    finally:
        eng.close()


def test_v078_eval_propagation_and_governance(tmp_path: Path):
    db_path = _create_temp_db(tmp_path)
    eng = RuntimeEngine(":memory:")
    try:
        ctx = RuntimeContext(eng.store, "test-v078-gov")
        ev = eng.registry.invoke("evaluation.unprepared_v078.exec_v078", ctx, {"db_path": db_path})
        assert ev["status"] == "OK"
        assert ev["development_cases_count"] == 4
        assert ev["frozen_held_out_cases_count"] == 4
        assert ev["criteria_frozen_retroactively_modified"] is False
        assert ev["all_held_out_patrimony_gain_positive"] is True

        prop = eng.registry.invoke("propagation.multi_gen_budgeted.exec_v078", ctx, {"db_path": db_path, "budget": 50})
        assert prop["full_rescan_by_default"] is False
        assert prop["ouroboros_anti_self_justification"] is True

        gov = eng.registry.invoke("governance.v078_invariants.check_v078", ctx, {"db_path": db_path})
        assert gov["kx108_authority_preserved"] is True
        assert gov["freeze"] == "HOLD"
        assert gov["release"] == "HOLD"
        assert gov["fixed_contract_quota"] == "NONE"
    finally:
        eng.close()
