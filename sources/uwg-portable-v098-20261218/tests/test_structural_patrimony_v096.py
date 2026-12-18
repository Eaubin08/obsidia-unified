"""Tests for UWG V0.96 Universal Structural Patrimony & Method Composition."""
from __future__ import annotations

import json
import sqlite3
from pathlib import Path

from worldgraph.structural_patrimony_v096 import run_v096_structural_patrimony_pass


def _create_temp_db_v096(tmp_path: Path) -> Path:
    db_file = tmp_path / "test_v096.sqlite3"
    conn = sqlite3.connect(str(db_file))
    try:
        conn.execute(
            "CREATE TABLE nodes (id TEXT PRIMARY KEY, kind TEXT NOT NULL, payload TEXT NOT NULL, updated_at TEXT)"
        )
        conn.execute(
            "CREATE TABLE edges (id TEXT PRIMARY KEY, source TEXT NOT NULL, predicate TEXT NOT NULL, target TEXT NOT NULL, dimensions TEXT NOT NULL, payload TEXT NOT NULL, semantic_domain TEXT)"
        )
        sample_nodes = [
            ("v095-derived-oscillator-rlc-isomorphism", "derived_knowledge", json.dumps({"label": "Oscillator RLC", "domain": "physics"}), "2026-12-14T17:40:00Z"),
            ("v095-derived-diffusion-laplacian-generalization", "derived_knowledge", json.dumps({"label": "Diffusion Laplacian", "domain": "mathematics"}), "2026-12-14T17:40:00Z"),
            ("rec-1", "property", json.dumps({"label": "Damping Ratio", "domain": "physics"}), "2026-01-01T00:00:00Z"),
            ("rec-2", "mechanism", json.dumps({"label": "Laplacian Mixing", "domain": "mathematics"}), "2026-01-01T00:00:00Z"),
            ("synth-1", "MemoryRepresentation", json.dumps({"label": "cli record", "synthetic": True}), "2026-12-11 12:55:28"),
        ]
        conn.executemany("INSERT INTO nodes VALUES (?, ?, ?, ?)", sample_nodes)
        sample_edges = [
            ("v095-g1", "rec-1", "CONSERVATION_STRUCTURE_V095", "v095-derived-oscillator-rlc-isomorphism", "[]", json.dumps({}), "physics"),
            ("v095-g2", "rec-2", "DISSIPATION_REGIME_V095", "v095-derived-diffusion-laplacian-generalization", "[]", json.dumps({}), "mathematics"),
            ("e-synth", "synth-1", "TEST_SYNTHETIC_LINK", "rec-1", "[]", json.dumps({"synthetic": True}), "system"),
        ]
        conn.executemany("INSERT INTO edges VALUES (?, ?, ?, ?, ?, ?, ?)", sample_edges)
        conn.commit()
    finally:
        conn.close()
    return db_file


def test_v096_structural_patrimony_and_method_composition(tmp_path: Path):
    db_file = _create_temp_db_v096(tmp_path)
    res = run_v096_structural_patrimony_pass(
        db_file,
        specialize_limit=1500,
        persist=True,
        persist_manifest=False,
    )
    assert res["status"] == "OK"
    assert res["new_contracts_added_v096"] == 0
    assert res["total_contracts"] == 3074
    assert res["new_v096_structural_nodes_created"] == 3
    assert res["structure_of_structures_edges_created"] == 3
    assert res["specialized_relations_created"] == 2
    assert res["generic_activation_majority"] is False
    assert res["distinct_operators_executed"] >= 6
    assert res["method_transfers"][0]["status"] == "conditional_transfer"
    assert res["method_transfers"][1]["status"] == "blocked_incompatible"
    assert res["sqlite_integrity_check"] == "ok"
    assert res["synthetic_nodes_qualified"] >= 1
    assert res["quarantine_second_memory_created"] is False
    assert res["kx108_authority_preserved"] is True
    assert res["freeze"] == "HOLD"
    assert res["release"] == "HOLD"
