"""Unit tests for UWG V0.69 — Intellectual Network Densification & Recursive Relational Composition."""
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
            ("c_1", "crystallized_concept_v060", json.dumps({"definition": "orbital resonance"}), "2026-01-01T00:00:00Z"),
            ("c_2", "crystallized_concept_v060", json.dumps({"definition": "enzyme saturation"}), "2026-01-01T00:00:00Z"),
            ("c_3", "crystallized_concept_v060", json.dumps({"definition": "quality factor"}), "2026-01-01T00:00:00Z"),
            ("kepler_v068", "derived_scientific_v068", json.dumps({"model_kind": "kepler_orbital_period", "params": {"semi_major_axis_m": 1.495978707e11, "central_mass_kg": 1.98847e30}, "result_value": 31557718.872966}), "2026-01-01T00:00:00Z"),
            ("mm_v068", "derived_scientific_v068", json.dumps({"model_kind": "michaelis_menten_kinetics", "params": {"V_max": 12.0, "K_m": 3.0, "substrate_conc": 6.0}, "result_value": 8.0}), "2026-01-01T00:00:00Z"),
            ("osc_v068", "derived_scientific_v068", json.dumps({"model_kind": "damped_oscillator_decrement", "params": {"damping_ratio": 0.1}, "result_value": 0.631484}), "2026-01-01T00:00:00Z"),
        ]
        conn.executemany("INSERT INTO nodes (id, kind, payload, updated_at) VALUES (?, ?, ?, ?)", rows)
        conn.execute("INSERT INTO edges (id, source, predicate, target, dimensions, payload) VALUES (?, ?, ?, ?, ?, ?)", ("e_v068", "c_1", "v067_relation_composed_v068", "c_2", json.dumps(["higher_order"]), json.dumps({"ok": True})))
        conn.commit()
    finally:
        conn.close()


def test_v069_contracts_registered() -> None:
    eng = RuntimeEngine(":memory:")
    try:
        descs = eng.registry.descriptors()
        v069 = [d for d in descs if d.get("version") == "0.69"]
        assert len(descs) >= 2768
        assert len(v069) == 22
    finally:
        eng.close()


def test_v069_stable_cursor_and_preexisting_densification(tmp_path: Path) -> None:
    db_path = tmp_path / "test_v069.sqlite3"
    _init_temp_db(db_path)
    eng = RuntimeEngine(":memory:")
    try:
        ctx = RuntimeContext(eng.store, "v069-test")
        b1 = eng.registry.invoke("campaign.stable_cursor_batch.exec_v069", ctx, {"canonical_db": str(db_path), "last_rowid": 0, "batch_size": 3, "transform_limit": 3, "persist": True})
        assert b1["scanned_count"] == 3
        assert b1["last_rowid"] == 3
        assert b1["preexisting_links"] >= 1

        dense = eng.registry.invoke("relations.preexisting_densify.exec_v069", ctx, {"canonical_db": str(db_path), "node_ids": ["c_1", "c_2", "c_3"], "max_links_per_node": 2, "persist": True})
        assert dense["preexisting_relations_created"] == 6
        assert dense["isolated_after"] == 0
        assert dense["avg_relations_per_node"] > 2.0

        dm = eng.registry.invoke("metrics.intellectual_density.compute_v069", ctx, {"canonical_db": str(db_path), "subgraph_ids": ["c_1", "c_2", "c_3"], "isolated_before": 1})
        assert dm["isolated_after"] == 0
        assert dm["technical_traces_excluded"] is True
    finally:
        eng.close()


def test_v069_v068_scientific_extension_and_higher_order(tmp_path: Path) -> None:
    db_path = tmp_path / "test_sci.sqlite3"
    _init_temp_db(db_path)
    eng = RuntimeEngine(":memory:")
    try:
        ctx = RuntimeContext(eng.store, "v069-test")
        ext = eng.registry.invoke("science.v068_extend_network.exec_v069", ctx, {"canonical_db": str(db_path), "kepler_id": "kepler_v068", "mm_id": "mm_v068", "osc_id": "osc_v068", "persist": True})
        assert ext["executed"] is True
        assert ext["retrieved_v068_count"] == 3
        assert 29700.0 < ext["orbital_velocity_m_s"] < 29900.0
        assert ext["oscillator_quality_factor_Q"] == 5.0
        assert abs(ext["mm_saturation_fraction"] - (2.0 / 3.0)) < 1e-4
        assert ext["empirical_validation_claimed"] is False

        ho = eng.registry.invoke("relations.v068_higher_exploit.exec_v069", ctx, {"canonical_db": str(db_path), "limit": 50, "persist": True})
        assert ho["v068_higher_retrieved"] == 1
        assert ho["compositions_of_compositions_created"] == 1
        assert ho["universal_transitivity_assumed"] is False
    finally:
        eng.close()


def test_v069_governance_invariants(tmp_path: Path) -> None:
    db_path = tmp_path / "test_gov.sqlite3"
    _init_temp_db(db_path)
    eng = RuntimeEngine(":memory:")
    try:
        ctx = RuntimeContext(eng.store, "v069-test")
        (tmp_path / "v069_artifacts").mkdir(exist_ok=True)
        gov = eng.registry.invoke("governance.v069_invariants.verify_v069", ctx, {"canonical_db": str(db_path), "v069_dir": str(tmp_path / "v069_artifacts")})
        assert gov["checks"]["zero_v069_sqlite_copies"] is True
        assert gov["total_contracts"] >= 2768
    finally:
        eng.close()
