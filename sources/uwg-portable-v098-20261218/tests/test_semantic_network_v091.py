"""Tests for UWG V0.91 Massive Semantic Network Transformation & Recursive Knowledge Construction."""
from __future__ import annotations

import json
import sqlite3
from pathlib import Path

from worldgraph.runtime import RuntimeContext, RuntimeEngine


def _create_temp_db_v091(tmp_path: Path) -> str:
    db_file = tmp_path / "test_v091.sqlite3"
    conn = sqlite3.connect(str(db_file))
    try:
        conn.execute(
            "CREATE TABLE nodes (id TEXT PRIMARY KEY, kind TEXT NOT NULL, payload TEXT NOT NULL, updated_at TEXT)"
        )
        conn.execute(
            "CREATE TABLE edges (id TEXT PRIMARY KEY, source TEXT NOT NULL, predicate TEXT NOT NULL, target TEXT NOT NULL, dimensions TEXT NOT NULL, payload TEXT NOT NULL, semantic_domain TEXT)"
        )
        sample_nodes = [
            ("v090-derived-combinatorial-g123", "derived_knowledge", json.dumps({"label": "V0.90 G123", "domain": "physics"}), "2026-12-11T14:58:00Z"),
            ("v090-derived-repres-invariant", "derived_knowledge", json.dumps({"label": "V0.90 Repres", "domain": "mathematics"}), "2026-12-11T14:58:00Z"),
            ("prop-1", "property", json.dumps({"label": "Thermal Conductivity", "domain": "physics"}), "2026-01-01T00:00:00Z"),
            ("mech-1", "mechanism", json.dumps({"label": "Heat Conduction", "domain": "physics"}), "2026-01-01T00:00:00Z"),
            ("cond-1", "condition", json.dumps({"label": "Steady Gradient", "domain": "physics"}), "2026-01-01T00:00:00Z"),
            ("law-1", "law", json.dumps({"label": "Fourier Law", "domain": "physics"}), "2026-01-01T00:00:00Z"),
            ("rec-5", "concept", json.dumps({"label": "Recovered Concept 5", "domain": "biology"}), "2026-01-01T00:00:00Z"),
            ("synth-1", "MemoryRepresentation", json.dumps({"label": "cli record", "synthetic": True}), "2026-12-11 12:55:28"),
        ]
        conn.executemany("INSERT INTO nodes VALUES (?, ?, ?, ?)", sample_nodes)
        sample_edges = [
            ("v090-b1", "prop-1", "INTEGRAL_COMBINATORIAL_BRIDGE_V090", "mech-1", "[]", json.dumps({}), "physics"),
            ("v090-b2", "cond-1", "INTEGRAL_COMBINATORIAL_BRIDGE_V090", "law-1", "[]", json.dumps({}), "physics"),
            ("v090-c1", "prop-1", "RELATION_COMPOSITION_V090", "cond-1", "[]", json.dumps({}), "physics"),
            ("v090-c2", "mech-1", "HIGHER_ORDER_INVARIANT_V090", "law-1", "[]", json.dumps({}), "physics"),
            ("v090-c3", "rec-5", "DERIVED_MULTIGEN_BRIDGE_V090", "v090-derived-repres-invariant", "[]", json.dumps({}), "biology"),
            ("e-synth", "synth-1", "TEST_SYNTHETIC_LINK", "prop-1", "[]", json.dumps({"synthetic": True}), "system"),
        ]
        conn.executemany("INSERT INTO edges VALUES (?, ?, ?, ?, ?, ?, ?)", sample_edges)
        conn.commit()
    finally:
        conn.close()
    return str(db_file)


def test_v091_semantic_network_and_governance(tmp_path: Path):
    db_path = _create_temp_db_v091(tmp_path)
    eng = RuntimeEngine(":memory:")
    try:
        ctx = RuntimeContext(eng.store, "test-v091-sem")
        descs = eng.registry.descriptors()
        assert len(descs) >= 3061

        act = eng.registry.invoke(
            "patrimony.activation_network_transform_v091.exec_v091",
            ctx,
            {"db_path": db_path, "batch_limit": 6000, "transform_limit": 400, "persist": True},
        )
        assert act["status"] == "OK"
        assert act["v090_connections_reused"] == 2
        assert act["specialized_relations_created"] == 2
        assert act["newly_activated_v091"] >= 1
        assert act["excluded_synthetic_test_rows"] >= 1

        net = eng.registry.invoke(
            "relation.network_of_networks_v091.exec_v091",
            ctx,
            {"db_path": db_path, "persist": True},
        )
        assert net["status"] == "OK"
        assert net["compositions_of_compositions_created"] >= 1
        assert net["network_of_networks_edges_created"] >= 1
        assert net["universal_transitivity_assumed"] is False
        assert net["reciprocity_equals_symmetry"] is False

        pipe = eng.registry.invoke(
            "interoperability.elementary_pipeline_v091.exec_v091",
            ctx,
            {"db_path": db_path},
        )
        assert pipe["status"] == "OK"
        assert pipe["distinct_historical_capabilities_executed"] >= 3
        assert pipe["brody_selector_rebuilt"] is False

        rec = eng.registry.invoke(
            "knowledge.recursive_g123_repres_v091.exec_v091",
            ctx,
            {"db_path": db_path, "persist": True},
        )
        assert rec["status"] == "OK"
        assert rec["new_v091_derived_nodes_created"] == 3
        assert rec["components_15_active"] == 15
        assert rec["representations_15_active"] == 15
        assert rec["dimensions_15_active"] == 15
        assert rec["brody_world_physics_rebuilt"] is False

        sci = eng.registry.invoke(
            "science.bio_history_interdisciplinary_v091.exec_v091",
            ctx,
            {"db_path": db_path},
        )
        assert sci["status"] == "OK"
        assert sci["open_problem_proof_claimed"] is False
        assert sci["empirical_validation_claimed"] is False
        assert sci["equilibrium_constant_k_eq"] > 1.0
        assert sci["second_runtime_built"] is False

        gov = eng.registry.invoke(
            "governance.v091_epistemic_revision.exec_v091",
            ctx,
            {"db_path": db_path, "persist_manifest": False},
        )
        assert gov["status"] == "OK"
        assert gov["sqlite_integrity_check"] == "ok"
        assert gov["synthetic_nodes_qualified"] >= 1
        assert gov["quarantine_second_memory_created"] is False
        assert gov["kx108_authority_preserved"] is True
        assert gov["freeze"] == "HOLD"
        assert gov["release"] == "HOLD"
        assert gov["fixed_contract_quota"] == "NONE"
    finally:
        eng.close()
