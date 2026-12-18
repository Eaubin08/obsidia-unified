"""Unit tests for UWG V0.63 — Universal Knowledge Activation and Executable Knowledge Chains."""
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
            ("n_conc_1", "crystallized_concept_v060", json.dumps({"definition": "turbulent shear stress"}), "2026-01-01T00:00:00Z"),
            ("n_ling_1", "pronoun", json.dumps({"text": "them", "linguistic_role": "pronoun"}), "2026-01-01T00:00:00Z"),
            ("n_trace_1", "execution_trace", json.dumps({"trace": "step_0"}), "2026-01-01T00:00:00Z"),
            ("n_rep_1", "tree34_node", json.dumps({"tree": 1}), "2026-01-01T00:00:00Z"),
            ("re_v061", "derived_scientific_v061", json.dumps({"value": 74715.5689, "variables": {"U": 1.5, "L": 0.05, "rho": 998.2, "mu": 0.001002}}), "2026-01-01T00:00:00Z"),
            ("bl_v062", "derived_scientific_v062", json.dumps({"friction_factor_blasius": 0.019137, "regime": "turbulent_pipe_flow"}), "2026-01-01T00:00:00Z"),
        ]
        conn.executemany("INSERT INTO nodes (id, kind, payload, updated_at) VALUES (?, ?, ?, ?)", rows)
        conn.commit()
    finally:
        conn.close()


def test_v063_contracts_registered() -> None:
    eng = RuntimeEngine(":memory:")
    try:
        descs = eng.registry.descriptors()
        v063 = [d for d in descs if d.get("version") == "0.63"]
        assert len(descs) >= 2617
        assert len(v063) == 28
    finally:
        eng.close()


def test_v063_universal_activation_and_classification(tmp_path: Path) -> None:
    db_path = tmp_path / "test_v063.sqlite3"
    _init_temp_db(db_path)
    eng = RuntimeEngine(":memory:")
    try:
        ctx = RuntimeContext(eng.store, "v063-test")
        res = eng.registry.invoke("universal.canonical_queue.activate_batch_v063", ctx, {"canonical_db": str(db_path), "batch_size": 100, "offset": 0})
        assert res["scanned_count"] == 6
        assert res["classified_counts"]["intellectual"] == 3
        assert res["classified_counts"]["linguistic"] == 1
        assert res["classified_counts"]["trace"] == 1
        assert res["classified_counts"]["representation"] == 1
        lfilter = eng.registry.invoke("concept.linguistic_filter.qualify_v063", ctx, {"canonical_db": str(db_path), "node_ids": ["n_conc_1", "n_ling_1"]})
        assert lfilter["linguistic_filtered"] == ["n_ling_1"]
        assert lfilter["conceptual_allowed"] == ["n_conc_1"]
        assert lfilter["destructive_deletions"] == 0
    finally:
        eng.close()


def test_v063_cross_version_discovery_and_execution(tmp_path: Path) -> None:
    db_path = tmp_path / "test_cv.sqlite3"
    _init_temp_db(db_path)
    eng = RuntimeEngine(":memory:")
    try:
        ctx = RuntimeContext(eng.store, "v063-test")
        disc = eng.registry.invoke("capability.cross_version.discover_v063", ctx, {"target_inputs": ["canonical_db"], "domain_hint": "fluid", "max_results": 10})
        assert disc["matched_count"] >= 1
        assert disc["sovereign_selector_built"] is False
        comp = eng.registry.invoke(
            "capability.cross_version.compose_exec_v063",
            ctx,
            {
                "canonical_db": str(db_path),
                "steps": [
                    {"capability": "universal.patrimony_index.build_v063", "args": {"limit": 50}},
                    {"capability": "science.obsidia_chain.converge_v063", "args": {}},
                ],
                "persist": True,
            },
        )
        assert comp["all_succeeded"] is True
        assert comp["executed_steps"] == 2
        assert comp["final_result"]["analogy_is_proof"] is False
    finally:
        eng.close()


def test_v063_darcy_weisbach_chain_and_prerequisite_blocking(tmp_path: Path) -> None:
    db_path = tmp_path / "test_dw.sqlite3"
    _init_temp_db(db_path)
    eng = RuntimeEngine(":memory:")
    try:
        ctx = RuntimeContext(eng.store, "v063-test")
        blocked = eng.registry.invoke("science.darcy_weisbach_chain.exec_v063", ctx, {"canonical_db": str(db_path), "persist": False})
        assert blocked["executed"] is False
        assert blocked["blocked"] is True

        gate_bad = eng.registry.invoke("chain.prerequisite_gate.check_v063", ctx, {"required_vars": ["Re", "f", "D"], "provided_vars": {"Re": 74715.5}, "required_units": {"D": "m"}, "provided_units": {"D": "cm"}})
        assert gate_bad["ready"] is False
        assert gate_bad["blocked"] is True
        assert gate_bad["invented_variables"] is False
        assert "D" in gate_bad["unit_mismatches"]

        dw = eng.registry.invoke("science.darcy_weisbach_chain.exec_v063", ctx, {"canonical_db": str(db_path), "reynolds_id": "re_v061", "blasius_id": "bl_v062", "persist": True})
        assert dw["executed"] is True
        assert dw["blocked"] is False
        assert dw["reynolds_reused"] is True
        assert dw["blasius_reused"] is True
        assert dw["empirical_validation_claimed"] is False
        assert dw["unit_dp"] == "Pa/m"
        assert 400.0 < dw["dp_per_L_pa_m"] < 450.0
        assert 0.04 < dw["hf_per_L_dimless"] < 0.05

        carnot = eng.registry.invoke("science.multidisciplinary_chain.exec_v063", ctx, {"canonical_db": str(db_path), "chain_kind": "carnot_efficiency", "params": {"T_hot_K": 600.0, "T_cold_K": 300.0}, "persist": True})
        assert carnot["executed"] is True
        assert carnot["result_value"] == 0.5
        assert carnot["empirical_validation_claimed"] is False
    finally:
        eng.close()


def test_v063_chains_15d_propagation_and_governance(tmp_path: Path) -> None:
    db_path = tmp_path / "test_gov.sqlite3"
    _init_temp_db(db_path)
    eng = RuntimeEngine(":memory:")
    try:
        ctx = RuntimeContext(eng.store, "v063-test")
        kchain = eng.registry.invoke("chain.executable_knowledge.build_v063", ctx, {"canonical_db": str(db_path), "chain_name": "fluid_chain", "steps": [{"required_inputs": ["U", "D"], "provided_inputs": ["U", "D"], "outputs": ["Re"]}, {"required_inputs": ["Re"], "outputs": ["f"]}], "persist": True})
        assert kchain["blocked"] is False
        assert kchain["persisted"] is True

        mchain = eng.registry.invoke("mechanism.executable_chain.compose_v063", ctx, {"canonical_db": str(db_path), "mechanisms": [{"outputs": ["Re"], "unit": "dimless"}, {"inputs": ["Re"], "unit": "dimless"}], "persist": True})
        assert mchain["executed"] is True
        assert mchain["causality_from_correlation_rejected"] is True

        d15 = eng.registry.invoke("dimension.fifteen_chain.exec_v063", ctx, {"canonical_db": str(db_path), "source_id": "re_v061", "shifts": ["scale_macro", "representation_spectral"], "persist": True})
        assert d15["shifts_executed"] == 2
        assert d15["metadata_only_rejected"] is True

        prop = eng.registry.invoke("propagation.chain_gain.trigger_v063", ctx, {"source_chain_id": kchain["chain_id"], "new_gain": "dp_per_L", "targets": ["n_conc_1", "n_trace_1"]})
        assert prop["reactivated_ids"] == ["n_conc_1"]
        assert prop["trace_loop_blocked"] is True

        (tmp_path / "v063_artifacts").mkdir(exist_ok=True)
        gov = eng.registry.invoke("governance.v063_invariants.verify_v063", ctx, {"canonical_db": str(db_path), "v063_dir": str(tmp_path / "v063_artifacts")})
        assert gov["checks"]["zero_v063_sqlite_copies"] is True
        assert gov["checks"]["kx108_untouched"] is True
        assert gov["total_contracts"] >= 2617
    finally:
        eng.close()
