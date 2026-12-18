"""Tests for UWG V0.83 Structural Discovery and Universal Knowledge Space Convergence."""
from __future__ import annotations

import json
import sqlite3
from pathlib import Path

from worldgraph.runtime import RuntimeContext, RuntimeEngine


def _create_temp_db(tmp_path: Path) -> str:
    db_file = tmp_path / "test_v083.sqlite3"
    conn = sqlite3.connect(str(db_file))
    try:
        conn.execute(
            "CREATE TABLE nodes (id TEXT PRIMARY KEY, kind TEXT NOT NULL, payload TEXT NOT NULL, updated_at TEXT)"
        )
        conn.execute(
            "CREATE TABLE edges (id TEXT PRIMARY KEY, source TEXT NOT NULL, predicate TEXT NOT NULL, target TEXT NOT NULL, dimensions TEXT NOT NULL, payload TEXT NOT NULL, semantic_domain TEXT)"
        )
        sample_nodes = [
            ("v082-derived-spectral-graph-invariant", "derived_knowledge", json.dumps({"label": "Spectral Invariant V0.82", "domain": "mathematics"}), "2026-01-01T00:00:00Z"),
            ("n-1", "concept", json.dumps({"label": "Acoustic Wave Dispersion", "domain": "acoustics", "v080_enriched": True}), "2026-01-01T00:00:00Z"),
            ("n-2", "concept", json.dumps({"label": "Wave Equation Resonance", "domain": "acoustics", "v081_enriched": True}), "2026-01-01T00:00:00Z"),
            ("n-3", "concept", json.dumps({"label": "Acoustic Impedance", "domain": "acoustics", "v082_enriched": True}), "2026-01-01T00:00:00Z"),
            ("n-4", "concept", json.dumps({"label": "Resonance Cavity Mode", "domain": "acoustics"}), "2026-01-01T00:00:00Z"),
            ("n-log", "log_entry", json.dumps({"label": "Trace Entry", "domain": "system"}), "2026-01-01T00:00:00Z"),
        ]
        conn.executemany("INSERT INTO nodes VALUES (?, ?, ?, ?)", sample_nodes)
        sample_edges = [
            # Component 1: n-1 -- n-2
            ("e-1", "n-1", "PHYSICALLY_GOVERNS", "n-2", "[]", json.dumps({}), "acoustics"),
            # Component 2: n-3 -- n-4 (disconnected, same domain)
            ("e-2", "n-3", "MATHEMATICALLY_MODELS", "n-4", "[]", json.dumps({}), "acoustics"),
            ("r-1", "n-1", "RECURSIVE_NETWORK_SYNTHESIS", "n-2", "[]", json.dumps({}), "acoustics"),
            ("r-2", "n-3", "RECURSIVE_NETWORK_SYNTHESIS", "n-4", "[]", json.dumps({}), "acoustics"),
        ]
        conn.executemany("INSERT INTO edges VALUES (?, ?, ?, ?, ?, ?, ?)", sample_edges)
        conn.commit()
    finally:
        conn.close()
    return str(db_file)


def test_v083_component_discovery_and_point_cloud(tmp_path: Path):
    db_path = _create_temp_db(tmp_path)
    eng = RuntimeEngine(":memory:")
    try:
        ctx = RuntimeContext(eng.store, "test-v083-comp")
        descs = eng.registry.descriptors()
        assert len(descs) >= 2996

        comp = eng.registry.invoke("discovery.component_space_converge.exec_v083", ctx, {"db_path": db_path, "edge_limit": 50, "persist": True})
        assert comp["status"] == "OK"
        assert comp["connected_components_count"] == 2
        assert comp["justified_cross_component_bridges_created"] >= 1
        assert comp["artificial_connectivity_maximization"] is False
        assert "capitalized_edge_id" in comp["complete_chain_example"]

        pc = eng.registry.invoke("math.transformations_point_cloud.exec_v083", ctx, {"db_path": db_path, "edge_limit": 50})
        assert pc["invented_coordinates_or_weights"] is False
        assert pc["geometric_proximity_is_semantic_equivalence"] is False
        assert pc["topological_connectivity_is_semantic_validity"] is False
    finally:
        eng.close()


def test_v083_enrichment_entropy_distinction_and_governance(tmp_path: Path):
    db_path = _create_temp_db(tmp_path)
    eng = RuntimeEngine(":memory:")
    try:
        ctx = RuntimeContext(eng.store, "test-v083-sci")
        enr = eng.registry.invoke("enrichment.exploit_12500_and_adapt.exec_v083", ctx, {"db_path": db_path, "scan_window": 50, "offset": 0, "persist": True})
        assert enr["distinct_enriched_v080_to_v082"] == 3
        assert enr["enriched_directly_v083"] >= 5

        net = eng.registry.invoke("network.derived_15d_v083.exec_v083", ctx, {"db_path": db_path, "persist": True})
        assert net["new_v083_derived_nodes_created"] == 2
        assert net["knowledge_space_network_edges_created"] == 1
        assert net["dimensions_assumed_vector_axes"] is False

        sci = eng.registry.invoke("science.transferable_structures.exec_v083", ctx, {})
        assert sci["entropies_distinguished"] is True
        assert abs(sci["p4_degree_distribution_entropy_bits"] - 1.0) < 1e-6
        assert sci["p4_degree_weighted_vertex_entropy_bits"] > 1.9
        assert sci["empirical_validation_claimed"] is False

        gov = eng.registry.invoke("governance.v083_invariants.check_v083", ctx, {"db_path": db_path})
        assert gov["kx108_authority_preserved"] is True
        assert gov["freeze"] == "HOLD"
        assert gov["release"] == "HOLD"
        assert gov["fixed_contract_quota"] == "NONE"
        assert gov["fixed_enrichment_quota"] == "NONE"
    finally:
        eng.close()
