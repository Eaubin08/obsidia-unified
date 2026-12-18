"""Unit tests for UWG V0.72 — Continuous Knowledge Activation & Recursive Intellectual Expansion."""
from __future__ import annotations

import json
import math
import sqlite3
from pathlib import Path

from worldgraph.runtime import RuntimeContext, RuntimeEngine


def _init_temp_db(db_path: Path) -> None:
    conn = sqlite3.connect(db_path)
    try:
        conn.execute("CREATE TABLE IF NOT EXISTS nodes (id TEXT PRIMARY KEY, kind TEXT, payload TEXT, updated_at TEXT)")
        conn.execute("CREATE TABLE IF NOT EXISTS edges (id TEXT PRIMARY KEY, source TEXT, predicate TEXT, target TEXT, dimensions TEXT, payload TEXT)")
        rows = [
            ("c_1", "crystallized_concept_v060", json.dumps({"definition": "hohmann impulse"}), "2026-01-01T00:00:00Z"),
            ("c_2", "crystallized_concept_v060", json.dumps({"definition": "orbital transfer"}), "2026-01-01T00:00:00Z"),
            ("kepler_v068", "derived_scientific_v068", json.dumps({"params": {"semi_major_axis_m": 1.495978707e11, "central_mass_kg": 1.98847e30}}), "2026-01-01T00:00:00Z"),
            ("sci_v071", "derived_scientific_v071", json.dumps({"hohmann_dv1_m_s": 2946.0997, "oscillator_decay_tau_s": 1.0}), "2026-01-01T00:00:00Z"),
            ("comp_v071", "executed_relation_composition_v071", json.dumps({"id": "comp_v071"}), "2026-01-01T00:00:00Z"),
            ("comp_v071_b", "executed_relation_composition_v071", json.dumps({"id": "comp_v071_b"}), "2026-01-01T00:00:00Z"),
        ]
        conn.executemany("INSERT INTO nodes (id, kind, payload, updated_at) VALUES (?, ?, ?, ?)", rows)
        conn.execute("INSERT INTO edges (id, source, predicate, target, dimensions, payload) VALUES (?, ?, ?, ?, ?, ?)", ("e_v071", "c_1", "preexisting_deep_bridge_v071", "c_2", json.dumps(["intellectual"]), json.dumps({"ok": True})))
        conn.commit()
    finally:
        conn.close()


def test_v072_contracts_registered() -> None:
    eng = RuntimeEngine(":memory:")
    try:
        descs = eng.registry.descriptors()
        v072 = [d for d in descs if d.get("version") == "0.72"]
        assert len(descs) >= 2834
        assert len(v072) == 22
    finally:
        eng.close()


def test_v072_differential_activation_and_inverse_propagation(tmp_path: Path) -> None:
    db_path = tmp_path / "test_v072.sqlite3"
    _init_temp_db(db_path)
    eng = RuntimeEngine(":memory:")
    try:
        ctx = RuntimeContext(eng.store, "v072-test")
        diff = eng.registry.invoke("activation.differential_queue.step_v072", ctx, {"canonical_db": str(db_path), "prev_max_rowid": 0, "batch_limit": 50, "persist": True})
        assert diff["full_rescan_used"] is False
        assert diff["activated_count"] == 6
        assert diff["preexisting_links_created"] >= 1

        prop = eng.registry.invoke("propagation.inverse_dependency.trigger_v072", ctx, {"canonical_db": str(db_path), "changed_ids": ["c_1", "c_1", "trace_x"], "already_visited": []})
        assert prop["reactivated_ids"] == ["c_1"]
        assert prop["redundant_ops_avoided"] == 1
        assert prop["branches_stopped_no_gain"] == 1

        ho = eng.registry.invoke("relations.v071_comp_chain.exec_v072", ctx, {"canonical_db": str(db_path), "limit": 50, "persist": True})
        assert ho["v071_comp_retrieved"] == 2
        assert ho["chained_links_created"] == 1
    finally:
        eng.close()


def test_v072_hohmann_oscillator_and_problem_exploitability(tmp_path: Path) -> None:
    db_path = tmp_path / "test_sci.sqlite3"
    _init_temp_db(db_path)
    eng = RuntimeEngine(":memory:")
    try:
        ctx = RuntimeContext(eng.store, "v072-test")
        ext = eng.registry.invoke("science.v071_hohmann_osc_extend.exec_v072", ctx, {"canonical_db": str(db_path), "v071_sci_id": "sci_v071", "kepler_id": "kepler_v068", "persist": True})
        assert ext["executed"] is True
        assert 2600.0 < ext["hohmann_dv2_m_s"] < 2700.0
        assert 5500.0 < ext["hohmann_total_dv_m_s"] < 5700.0
        assert 250.0 < ext["hohmann_transfer_days"] < 270.0
        assert abs(ext["oscillator_tau_df_invariant"] - (1.0 / math.pi)) < 1e-6
        assert ext["empirical_validation_claimed"] is False

        pq = eng.registry.invoke("exploitability.problem_query.solve_v072", ctx, {"canonical_db": str(db_path), "problem_query": "Compute interplanetary Hohmann delta-v budget", "domain_hint": "hohmann"})
        assert pq["pertinent_nodes_count"] >= 1
        assert pq["second_brody_built"] is False
    finally:
        eng.close()


def test_v072_governance_invariants(tmp_path: Path) -> None:
    db_path = tmp_path / "test_gov.sqlite3"
    _init_temp_db(db_path)
    eng = RuntimeEngine(":memory:")
    try:
        ctx = RuntimeContext(eng.store, "v072-test")
        (tmp_path / "v072_artifacts").mkdir(exist_ok=True)
        gov = eng.registry.invoke("governance.v072_invariants.verify_v072", ctx, {"canonical_db": str(db_path), "v072_dir": str(tmp_path / "v072_artifacts")})
        assert gov["checks"]["zero_v072_sqlite_copies"] is True
        assert gov["total_contracts"] >= 2834
    finally:
        eng.close()
