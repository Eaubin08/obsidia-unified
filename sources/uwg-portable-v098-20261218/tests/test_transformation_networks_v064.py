"""Unit tests for UWG V0.64 — Multidisciplinary Knowledge Transformation Networks."""
from __future__ import annotations

import json
import sqlite3
from pathlib import Path

from worldgraph.runtime import RuntimeContext, RuntimeEngine


def _init_temp_db(db_path: Path) -> None:
    conn = sqlite3.connect(db_path)
    try:
        conn.execute("CREATE TABLE IF NOT EXISTS nodes (id TEXT PRIMARY KEY, kind TEXT, payload TEXT, updated_at TEXT)")
        conn.execute("CREATE TABLE IF NOT EXISTS edges (id TEXT PRIMARY KEY, source TEXT, predicate TEXT, target TEXT, dimensions TEXT, payload TEXT)")
        rows = [
            ("c_1", "crystallized_concept_v060", json.dumps({"definition": "turbulent dissipation"}), "2026-01-01T00:00:00Z"),
            ("tr_1", "execution_trace", json.dumps({"step": 1}), "2026-01-01T00:00:00Z"),
            ("re_v061", "derived_scientific_v061", json.dumps({"result_value": 74715.5689, "variables": {"U": {"value": 1.5}, "L": {"value": 0.05}, "rho": {"value": 998.2}}}), "2026-01-01T00:00:00Z"),
            ("bl_v062", "derived_scientific_v062", json.dumps({"result_value": 0.019137}), "2026-01-01T00:00:00Z"),
            ("dw_v063", "derived_scientific_v063", json.dumps({"dp_per_L_pa_m": 429.807452, "variables": {"D_m": 0.05, "U_m_s": 1.5}}), "2026-01-01T00:00:00Z"),
            ("carnot_v063", "derived_scientific_v063", json.dumps({"result_value": 0.625}), "2026-01-01T00:00:00Z"),
            ("sb_v063", "derived_scientific_v063", json.dumps({"result_value": 63200699.73479}), "2026-01-01T00:00:00Z"),
            ("pnt_v063", "derived_scientific_v063", json.dumps({"result_value": 72382.413651, "params": {"x": 1000000.0}}), "2026-01-01T00:00:00Z"),
        ]
        conn.executemany("INSERT INTO nodes (id, kind, payload, updated_at) VALUES (?, ?, ?, ?)", rows)
        conn.commit()
    finally:
        conn.close()


def test_v064_contracts_registered() -> None:
    eng = RuntimeEngine(":memory:")
    try:
        descs = eng.registry.descriptors()
        v064 = [d for d in descs if d.get("version") == "0.64"]
        assert len(descs) >= 2645
        assert len(v064) == 28
    finally:
        eng.close()


def test_v064_intellectual_index_and_capability_network(tmp_path: Path) -> None:
    db_path = tmp_path / "test_idx.sqlite3"
    _init_temp_db(db_path)
    eng = RuntimeEngine(":memory:")
    try:
        ctx = RuntimeContext(eng.store, "v064-test")
        idx = eng.registry.invoke("intellectual.index.build_v064", ctx, {"canonical_db": str(db_path), "offset": 0, "batch_size": 50})
        assert idx["scanned_count"] == 8
        assert idx["technical_filtered_count"] == 1
        q = eng.registry.invoke("intellectual.index.query_v064", ctx, {"canonical_db": str(db_path), "categories": ["derived_knowledge"], "limit": 10})
        assert q["matched_count"] == 6
        assert q["traces_skipped"] is True

        cg = eng.registry.invoke("capability.compatibility_graph.build_v064", ctx, {"domain_hint": "fluid", "max_edges": 15})
        assert cg["compatible_pairs"] >= 1
        assert cg["brody_reconstructed"] is False
    finally:
        eng.close()


def test_v064_scientific_networks_and_condition_propagation(tmp_path: Path) -> None:
    db_path = tmp_path / "test_sci.sqlite3"
    _init_temp_db(db_path)
    eng = RuntimeEngine(":memory:")
    try:
        ctx = RuntimeContext(eng.store, "v064-test")
        fl = eng.registry.invoke("science.fluid_network.extend_v064", ctx, {"canonical_db": str(db_path), "reynolds_id": "re_v061", "blasius_id": "bl_v062", "darcy_id": "dw_v063", "persist": True})
        assert fl["executed"] is True
        assert fl["empirical_validation_claimed"] is False
        assert fl["flow_rate_m3_s"] > 0.0029
        assert fl["power_loss_W_m"] > 1.2

        tr = eng.registry.invoke("science.thermo_radiation_network.exec_v064", ctx, {"canonical_db": str(db_path), "carnot_id": "carnot_v063", "stefan_boltzmann_id": "sb_v063", "heat_input_J": 1000.0, "area_m2": 2.0, "persist": True})
        assert tr["executed"] is True
        assert tr["work_output_J"] == 625.0
        assert tr["heat_rejected_J"] == 375.0

        nt = eng.registry.invoke("science.number_theory_network.exec_v064", ctx, {"canonical_db": str(db_path), "prime_derived_id": "pnt_v063", "x_exact_limit": 1000000, "persist": True})
        assert nt["executed"] is True
        assert nt["exact_pi_x"] == 78498

        em = eng.registry.invoke("science.electromagnetism_optics.exec_v064", ctx, {"canonical_db": str(db_path), "model_kind": "ohm_joule_power", "params": {"current_A": 3.0, "resistance_Ohm": 10.0}, "persist": True})
        assert em["executed"] is True
        assert em["result_value"] == 90.0

        prop = eng.registry.invoke("validity.condition_network.propagate_v064", ctx, {"upstream_records": [{"id": "dw_v063", "hypotheses": ["smooth_pipe"], "limits": ["blasius_bounds"], "units": {"dp_per_L": "Pa/m"}}], "downstream_limits": ["analytic_only"]})
        assert prop["propagated_ok"] is True
        assert prop["upstream_limits_preserved"] is True
    finally:
        eng.close()


def test_v064_inverse_problems_networks_and_governance(tmp_path: Path) -> None:
    db_path = tmp_path / "test_inv.sqlite3"
    _init_temp_db(db_path)
    eng = RuntimeEngine(":memory:")
    try:
        ctx = RuntimeContext(eng.store, "v064-test")
        inv_ok = eng.registry.invoke("transform.inverse_problem.analyze_v064", ctx, {"canonical_db": str(db_path), "problem_kind": "flow_rate_to_velocity", "target_outputs": {"flow_rate_m3_s": 0.00294524}, "known_params": {"diameter_m": 0.05}})
        assert inv_ok["solved"] is True
        assert inv_ok["underdetermined"] is False
        assert 1.49 < inv_ok["solution"]["velocity_m_s"] < 1.51

        inv_under = eng.registry.invoke("transform.inverse_problem.analyze_v064", ctx, {"canonical_db": str(db_path), "problem_kind": "reynolds_underdetermined_inversion"})
        assert inv_under["solved"] is False
        assert inv_under["underdetermined"] is True
        assert inv_under["inversion_is_symmetry"] is False

        dag = eng.registry.invoke("network.transformation_dag.build_v064", ctx, {"canonical_db": str(db_path), "network_name": "fluid_bifurcation", "branches": [{"name": "hydraulic_power"}, {"name": "inverse_velocity"}], "convergence_target": "energy_audit", "persist": True})
        assert dag["persisted"] is True
        assert dag["convergence_is_confirmation"] is False

        (tmp_path / "v064_artifacts").mkdir(exist_ok=True)
        gov = eng.registry.invoke("governance.v064_invariants.verify_v064", ctx, {"canonical_db": str(db_path), "v064_dir": str(tmp_path / "v064_artifacts")})
        assert gov["checks"]["zero_v064_sqlite_copies"] is True
        assert gov["total_contracts"] >= 2645
    finally:
        eng.close()
