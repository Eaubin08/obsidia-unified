"""Tests for UWG V0.77 Semantic Relational Specialization and Universal Network Composition."""
from __future__ import annotations

import json
import sqlite3
from pathlib import Path

from worldgraph.runtime import RuntimeContext, RuntimeEngine


def _create_temp_db(tmp_path: Path) -> str:
    db_file = tmp_path / "test_v077.sqlite3"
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
        ]
        conn.executemany("INSERT INTO nodes VALUES (?, ?, ?, ?)", sample_nodes)
        sample_edges = [
            ("b-1", "n-phys-1", "INTELLECTUAL_DOMAIN_BRIDGE", "n-math-1", "[]", json.dumps({"shared_tokens": ["spectral"]}), "physics"),
            ("b-2", "n-method-1", "INTELLECTUAL_DOMAIN_BRIDGE", "n-bio-1", "[]", json.dumps({"shared_tokens": ["feedback"]}), "biology"),
            ("b-3", "n-bio-1", "INTELLECTUAL_DOMAIN_BRIDGE", "n-phys-1", "[]", json.dumps({"shared_tokens": ["wave"]}), "acoustics"),
        ]
        conn.executemany("INSERT INTO edges VALUES (?, ?, ?, ?, ?, ?, ?)", sample_edges)
        conn.commit()
    finally:
        conn.close()
    return str(db_file)


def test_v077_specialization_and_network_composition(tmp_path: Path):
    db_path = _create_temp_db(tmp_path)
    eng = RuntimeEngine(":memory:")
    try:
        ctx = RuntimeContext(eng.store, "test-v077-spec")
        descs = eng.registry.descriptors()
        assert len(descs) >= 2929

        spec = eng.registry.invoke("relation.semantic_specialize.exec_v077", ctx, {"db_path": db_path, "limit": 50, "persist": True})
        assert spec["status"] == "OK"
        assert spec["specialized_relations_created"] == 3
        assert spec["generic_historical_relations_preserved"] is True
        assert len(spec["named_examples"]) == 3

        comp = eng.registry.invoke("relation.specialized_compose.exec_v077", ctx, {"db_path": db_path, "limit": 50, "persist": True})
        assert comp["status"] == "OK"
        assert comp["universal_transitivity_assumed"] is False
        assert comp["reciprocity_equals_symmetry"] is False
    finally:
        eng.close()


def test_v077_cross_version_enrichment_and_science(tmp_path: Path):
    db_path = _create_temp_db(tmp_path)
    eng = RuntimeEngine(":memory:")
    try:
        ctx = RuntimeContext(eng.store, "test-v077-cross")
        pipes = eng.registry.invoke("interoperability.cross_version_exec.v077", ctx, {"db_path": db_path})
        assert pipes["status"] == "OK"
        assert pipes["executed_pipelines_count"] >= 2
        assert pipes["brody_rebuilt"] is False

        enr = eng.registry.invoke("enrichment.direct_patrimony.exec_v077", ctx, {"db_path": db_path, "target_count": 10, "offset": 0, "persist": True})
        assert enr["status"] == "OK"
        assert enr["enriched_directly_count"] >= 5

        sci = eng.registry.invoke("science.multidisciplinary_compose.exec_v077", ctx, {"db_path": db_path})
        assert sci["status"] == "OK"
        assert abs(sci["baseline_coupled_frequency_v076_hz"] - 152.183031) < 1e-4
        assert sci["inverse_residual_pa"] < 1e-6
        assert sci["empirical_validation_claimed"] is False
    finally:
        eng.close()


def test_v077_eval_propagation_and_governance(tmp_path: Path):
    db_path = _create_temp_db(tmp_path)
    eng = RuntimeEngine(":memory:")
    try:
        ctx = RuntimeContext(eng.store, "test-v077-gov")
        ev = eng.registry.invoke("evaluation.unprepared_v077.exec_v077", ctx, {"db_path": db_path})
        assert ev["status"] == "OK"
        assert ev["development_cases_count"] == 4
        assert ev["frozen_held_out_cases_count"] == 4
        assert ev["criteria_frozen_retroactively_modified"] is False
        assert ev["all_held_out_patrimony_gain_positive"] is True

        prop = eng.registry.invoke("propagation.recursive_ouroboros.exec_v077", ctx, {"db_path": db_path})
        assert prop["full_rescan_by_default"] is False
        assert prop["ouroboros_anti_self_justification"] is True

        gov = eng.registry.invoke("governance.v077_invariants.check_v077", ctx, {"db_path": db_path})
        assert gov["kx108_authority_preserved"] is True
        assert gov["freeze"] == "HOLD"
        assert gov["release"] == "HOLD"
        assert gov["fixed_contract_quota"] == "NONE"
    finally:
        eng.close()
