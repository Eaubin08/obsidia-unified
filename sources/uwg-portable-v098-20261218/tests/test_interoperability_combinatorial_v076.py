"""Tests for UWG V0.76 Interoperability and Combinatorial Knowledge Construction."""
from __future__ import annotations

import json
import sqlite3
from pathlib import Path

from worldgraph.runtime import RuntimeContext, RuntimeEngine


def _create_temp_db(tmp_path: Path) -> str:
    db_file = tmp_path / "test_v076.sqlite3"
    conn = sqlite3.connect(str(db_file))
    try:
        conn.execute(
            "CREATE TABLE nodes (id TEXT PRIMARY KEY, kind TEXT NOT NULL, payload TEXT NOT NULL, updated_at TEXT)"
        )
        conn.execute(
            "CREATE TABLE edges (id TEXT PRIMARY KEY, source TEXT NOT NULL, predicate TEXT NOT NULL, target TEXT NOT NULL, dimensions TEXT NOT NULL, payload TEXT NOT NULL, semantic_domain TEXT)"
        )
        sample_nodes = [
            ("n-world-1", "entity", json.dumps({"label": "Acoustic Wave Propagation", "domain": "acoustics"}), "2026-01-01T00:00:00Z"),
            ("n-concept-1", "concept", json.dumps({"label": "Resonance Frequency", "domain": "acoustics", "constituents": ["medium", "boundary"]}), "2026-01-01T00:00:00Z"),
            ("n-method-1", "method", json.dumps({"label": "AVDR Structural Balance", "domain": "methodology"}), "2026-01-01T00:00:00Z"),
            ("n-path-1", "path", json.dumps({"label": "Spectral To Thermodynamic Path", "domain": "physics"}), "2026-01-01T00:00:00Z"),
            ("n-bio-1", "biological_system", json.dumps({"label": "Cellular Feedback Loop", "domain": "biology"}), "2026-01-01T00:00:00Z"),
            ("n-log-1", "log_entry", json.dumps({"label": "Trace 001", "domain": "system"}), "2026-01-01T00:00:00Z"),
            ("afcb6bb3-e172-5194-aefc-43f4174de82d", "scientific_result", json.dumps({"label": "Acoustic Wavenumber V0.75", "wavenumber_rad_m": 2.828428}), "2026-01-01T00:00:00Z"),
            ("41efb373-0ba3-542d-9fb0-1bc7e19a9707", "scientific_result", json.dumps({"label": "Ideal Gas Pressure V0.75", "pressure_pa": 100002.300599}), "2026-01-01T00:00:00Z"),
        ]
        conn.executemany("INSERT INTO nodes VALUES (?, ?, ?, ?)", sample_nodes)
        conn.execute(
            "INSERT INTO edges VALUES (?, ?, ?, ?, ?, ?, ?)",
            ("r-1", "n-world-1", "MANIFESTS_AS", "n-concept-1", "[]", json.dumps({"provenance": "test"}), "acoustics"),
        )
        conn.execute(
            "INSERT INTO edges VALUES (?, ?, ?, ?, ?, ?, ?)",
            ("r-2", "n-concept-1", "MANIFESTS_AS", "n-path-1", "[]", json.dumps({"provenance": "test"}), "physics"),
        )
        conn.commit()
    finally:
        conn.close()
    return str(db_file)


def test_v076_contracts_registered_and_interoperability():
    eng = RuntimeEngine(":memory:")
    try:
        ctx = RuntimeContext(eng.store, "test-v076-interop")
        descs = eng.registry.descriptors()
        assert len(descs) >= 2916
        res = eng.registry.invoke("interoperability.capability_index.exec_v076", ctx, {"sample_limit": 50})
        assert res["status"] == "OK"
        assert res["registered_contracts_observed"] >= 2916
        assert res["compatible_pairs_count"] >= 1
        assert res["brody_rebuilt"] is False
    finally:
        eng.close()


def test_v076_enrichment_and_higher_order_relations(tmp_path: Path):
    db_path = _create_temp_db(tmp_path)
    eng = RuntimeEngine(":memory:")
    try:
        ctx = RuntimeContext(eng.store, "test-v076-enrich")
        enr = eng.registry.invoke(
            "enrichment.large_scale_adaptive.exec_v076",
            ctx,
            {"db_path": db_path, "target_count": 10, "offset": 0, "persist": True},
        )
        assert enr["status"] == "OK"
        assert enr["enriched_count"] >= 5
        labels = [s["label"] for s in enr["samples"]]
        assert "Cellular Feedback Loop" in labels
        assert "Trace 001" not in labels
        assert all("initial_content" in s and "new_intellectual_gain" in s for s in enr["samples"])

        ho = eng.registry.invoke(
            "relation.higher_order_network.exec_v076",
            ctx,
            {"db_path": db_path, "limit": 50, "persist": True},
        )
        assert ho["status"] == "OK"
        assert ho["higher_order_relations_built"] >= 1
        assert ho["reciprocity_equals_symmetry"] is False
        assert ho["universal_transitivity_assumed"] is False
    finally:
        eng.close()


def test_v076_scientific_eval_and_governance(tmp_path: Path):
    db_path = _create_temp_db(tmp_path)
    eng = RuntimeEngine(":memory:")
    try:
        ctx = RuntimeContext(eng.store, "test-v076-sci")
        sci = eng.registry.invoke("science.multidisciplinary_coupled.exec_v076", ctx, {"db_path": db_path})
        assert sci["status"] == "OK"
        assert sci["persisted_scientific_nodes_found"] == 2
        assert sci["empirical_validation_claimed"] is False
        assert sci["derived_coupled_frequency_hz"] > 100.0

        ev = eng.registry.invoke("evaluation.unprepared_dev_heldout.exec_v076", ctx, {"db_path": db_path})
        assert ev["status"] == "OK"
        assert ev["development_cases_count"] == 4
        assert ev["frozen_held_out_cases_count"] == 4
        assert ev["criteria_frozen_before_execution"] is True
        assert ev["all_held_out_patrimony_gain_positive"] is True

        tr = eng.registry.invoke("transfer.structural_domain.exec_v076", ctx, {})
        assert tr["analogy_is_proof"] is False

        d15 = eng.registry.invoke("transform.multidimensional_15d.project_v076", ctx, {})
        assert d15["total_dimensions"] == 15
        assert d15["invented_coordinates"] is False

        r15 = eng.registry.invoke("representation.15_converge.exec_v076", ctx, {})
        assert r15["total_representations"] == 15
        assert r15["invented_weights"] is False

        gov = eng.registry.invoke("governance.v076_invariants.check_v076", ctx, {"db_path": db_path})
        assert gov["kx108_authority_preserved"] is True
        assert gov["freeze"] == "HOLD"
        assert gov["release"] == "HOLD"
        assert gov["fixed_contract_quota"] == "NONE"
    finally:
        eng.close()
