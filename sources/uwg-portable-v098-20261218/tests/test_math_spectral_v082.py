"""Tests for UWG V0.82 Mathematical Knowledge Structures and Recursive Network Convergence."""
from __future__ import annotations

import json
import sqlite3
from pathlib import Path

from worldgraph.runtime import RuntimeContext, RuntimeEngine


def _create_temp_db(tmp_path: Path) -> str:
    db_file = tmp_path / "test_v082.sqlite3"
    conn = sqlite3.connect(str(db_file))
    try:
        conn.execute(
            "CREATE TABLE nodes (id TEXT PRIMARY KEY, kind TEXT NOT NULL, payload TEXT NOT NULL, updated_at TEXT)"
        )
        conn.execute(
            "CREATE TABLE edges (id TEXT PRIMARY KEY, source TEXT NOT NULL, predicate TEXT NOT NULL, target TEXT NOT NULL, dimensions TEXT NOT NULL, payload TEXT NOT NULL, semantic_domain TEXT)"
        )
        sample_nodes = [
            ("v081-derived-property-mechanism-law", "derived_knowledge", json.dumps({"label": "Property-Mechanism Law V0.81", "domain": "multidisciplinary"}), "2026-01-01T00:00:00Z"),
            ("n-1", "concept", json.dumps({"label": "Laplacian Eigenvalue", "domain": "mathematics", "v080_enriched": True}), "2026-01-01T00:00:00Z"),
            ("n-2", "concept", json.dumps({"label": "Nernst Cell Potential", "domain": "chemistry", "v081_enriched": True}), "2026-01-01T00:00:00Z"),
            ("n-3", "concept", json.dumps({"label": "Shannon Entropy", "domain": "information", "v080_enriched": True, "v081_enriched": True}), "2026-01-01T00:00:00Z"),
            ("n-4", "biological_system", json.dumps({"label": "Neural Signaling", "domain": "biology"}), "2026-01-01T00:00:00Z"),
            ("n-log", "log_entry", json.dumps({"label": "Trace Entry", "domain": "system"}), "2026-01-01T00:00:00Z"),
        ]
        conn.executemany("INSERT INTO nodes VALUES (?, ?, ?, ?)", sample_nodes)
        sample_edges = [
            ("e-1", "n-1", "MATHEMATICALLY_MODELS", "n-2", "[]", json.dumps({}), "mathematics"),
            ("e-2", "n-2", "PHYSICALLY_GOVERNS", "n-3", "[]", json.dumps({}), "chemistry"),
            ("e-3", "n-3", "INTER_NETWORK_CONVERGENCE", "n-4", "[]", json.dumps({}), "biology"),
            ("e-4", "n-4", "INTER_NETWORK_CONVERGENCE", "n-1", "[]", json.dumps({}), "multidisciplinary"),
            ("e-5", "n-1", "PROPERTY_TO_PROPERTY_RELATION", "n-2", "[]", json.dumps({}), "mathematics"),
            ("e-6", "n-2", "MECHANISM_TO_MECHANISM_RELATION", "n-3", "[]", json.dumps({}), "chemistry"),
            ("e-7", "n-1", "ENRICHED_PREMISE_BRIDGE", "n-3", "[]", json.dumps({}), "information"),
        ]
        conn.executemany("INSERT INTO edges VALUES (?, ?, ?, ?, ?, ?, ?)", sample_edges)
        conn.commit()
    finally:
        conn.close()
    return str(db_file)


def test_v082_sparse_spectral_projection_and_internal_relations(tmp_path: Path):
    db_path = _create_temp_db(tmp_path)
    eng = RuntimeEngine(":memory:")
    try:
        ctx = RuntimeContext(eng.store, "test-v082-spec")
        descs = eng.registry.descriptors()
        assert len(descs) >= 2986

        sp = eng.registry.invoke("math.graph_projection_spectral.exec_v082", ctx, {"db_path": db_path, "edge_limit": 50})
        assert sp["status"] == "OK"
        assert sp["dense_full_matrix_built"] is False
        assert sp["topological_connectivity_is_semantic_validity"] is False
        assert sp["projection_spec"]["invented_weights"] is False
        assert sp["sparse_graph_metrics"]["projected_nodes"] == 4
        assert sp["spectral_metrics"]["algebraic_connectivity_lambda2"] > 0.5

        ir = eng.registry.invoke("structural.internal_relations_v082.exec_v082", ctx, {"db_path": db_path, "persist": True})
        assert ir["invariant_dependencies_created"] == 1
        assert ir["reciprocity_equals_symmetry"] is False
    finally:
        eng.close()


def test_v082_enrichment_audit_derived_science_and_governance(tmp_path: Path):
    db_path = _create_temp_db(tmp_path)
    eng = RuntimeEngine(":memory:")
    try:
        ctx = RuntimeContext(eng.store, "test-v082-sci")
        au = eng.registry.invoke("enrichment.audit_v080_v081_and_adapt.exec_v082", ctx, {"db_path": db_path, "scan_window": 50, "offset": 0, "persist": True})
        assert au["v080_distinct_enriched_observed"] == 2
        assert au["v081_distinct_enriched_observed"] == 2
        assert au["v080_v081_overlap_observed"] == 1
        assert au["enriched_directly_v082"] >= 5

        net = eng.registry.invoke("network.recursive_derived_v082.exec_v082", ctx, {"db_path": db_path, "persist": True})
        assert net["recursive_network_edges_created_v082"] == 1
        assert net["new_v082_derived_nodes_created"] == 2

        sci = eng.registry.invoke("science.electro_spectral_systems.exec_v082", ctx, {})
        assert sci["empirical_validation_claimed"] is False
        assert sci["nernst_perturbed_q10_volts"] < sci["reused_v081_e0_volts"]
        assert sci["p4_degree_shannon_entropy_bits"] > 1.5

        gov = eng.registry.invoke("governance.v082_invariants.check_v082", ctx, {"db_path": db_path})
        assert gov["kx108_authority_preserved"] is True
        assert gov["freeze"] == "HOLD"
        assert gov["release"] == "HOLD"
        assert gov["fixed_contract_quota"] == "NONE"
        assert gov["fixed_enrichment_quota"] == "NONE"
    finally:
        eng.close()
