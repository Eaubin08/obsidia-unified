"""Tests for UWG V0.81 Deep Structural Knowledge Expansion and Multidimensional Network Exploitation."""
from __future__ import annotations

import json
import sqlite3
from pathlib import Path

from worldgraph.runtime import RuntimeContext, RuntimeEngine


def _create_temp_db(tmp_path: Path) -> str:
    db_file = tmp_path / "test_v081.sqlite3"
    conn = sqlite3.connect(str(db_file))
    try:
        conn.execute(
            "CREATE TABLE nodes (id TEXT PRIMARY KEY, kind TEXT NOT NULL, payload TEXT NOT NULL, updated_at TEXT)"
        )
        conn.execute(
            "CREATE TABLE edges (id TEXT PRIMARY KEY, source TEXT NOT NULL, predicate TEXT NOT NULL, target TEXT NOT NULL, dimensions TEXT NOT NULL, payload TEXT NOT NULL, semantic_domain TEXT)"
        )
        sample_nodes = [
            ("v080-derived-integral-convergence", "derived_knowledge", json.dumps({"label": "Integral Convergence V0.80", "domain": "multidisciplinary"}), "2026-01-01T00:00:00Z"),
            ("n-phys-1", "concept", json.dumps({"label": "Gibbs Free Energy", "domain": "thermochemistry", "v080_enriched": True, "v080_intellectual_gain": {"domain": "thermochemistry", "semantic_role": "law"}}), "2026-01-01T00:00:00Z"),
            ("n-phys-2", "concept", json.dumps({"label": "Nernst Potential", "domain": "thermochemistry", "v080_enriched": True, "v080_intellectual_gain": {"domain": "thermochemistry", "semantic_role": "property"}}), "2026-01-01T00:00:00Z"),
            ("n-bio-1", "biological_system", json.dumps({"label": "Mycelium Signaling", "domain": "biology"}), "2026-01-01T00:00:00Z"),
            ("n-log-1", "log_entry", json.dumps({"label": "Trace Entry", "domain": "system"}), "2026-01-01T00:00:00Z"),
        ]
        conn.executemany("INSERT INTO nodes VALUES (?, ?, ?, ?)", sample_nodes)
        sample_edges = [
            ("net-1", "n-phys-1", "NETWORK_OF_NETWORKS_COMPOSITION", "n-phys-2", "[]", json.dumps({"provenance": "v080"}), "thermochemistry"),
            ("net-2", "n-phys-2", "NETWORK_OF_NETWORKS_COMPOSITION", "n-bio-1", "[]", json.dumps({"provenance": "v080"}), "biology"),
        ]
        conn.executemany("INSERT INTO edges VALUES (?, ?, ?, ?, ?, ?, ?)", sample_edges)
        conn.commit()
    finally:
        conn.close()
    return str(db_file)


def test_v081_structural_relations_and_enrichment_reuse(tmp_path: Path):
    db_path = _create_temp_db(tmp_path)
    eng = RuntimeEngine(":memory:")
    try:
        ctx = RuntimeContext(eng.store, "test-v081-struct")
        descs = eng.registry.descriptors()
        assert len(descs) >= 2975

        sr = eng.registry.invoke("structural.property_mechanism_relations.exec_v081", ctx, {"db_path": db_path, "limit": 50, "persist": True})
        assert sr["status"] == "OK"
        assert sr["total_structural_relations_created"] >= 2
        assert sr["auto_copied_neighbor_properties"] is False

        er = eng.registry.invoke("enrichment.reuse_v080_and_adapt.exec_v081", ctx, {"db_path": db_path, "scan_window": 100, "offset": 0, "persist": True})
        assert er["status"] == "OK"
        assert er["fixed_enrichment_quota"] == "NONE"
        assert er["v080_enriched_nodes_reused"] == 2
        assert er["enriched_premise_bridges_created"] == 1
        assert er["enriched_directly_v081"] >= 4
    finally:
        eng.close()


def test_v081_networks_science_and_governance(tmp_path: Path):
    db_path = _create_temp_db(tmp_path)
    eng = RuntimeEngine(":memory:")
    try:
        ctx = RuntimeContext(eng.store, "test-v081-net")
        net = eng.registry.invoke("network.exploit_v080_networks.exec_v081", ctx, {"db_path": db_path, "persist": True})
        assert net["status"] == "OK"
        assert net["v080_network_edges_retrieved"] == 2
        assert net["inter_network_convergence_edges_created"] == 1
        assert net["new_v081_derived_nodes_created"] == 2
        assert net["universal_transitivity_assumed"] is False

        sci = eng.registry.invoke("science.multi_law_systems.exec_v081", ctx, {})
        assert sci["repeated_152_vs_154_hz"] is False
        assert sci["empirical_validation_claimed"] is False
        assert sci["electrochemistry"]["e_cell_volts"] > 0.1

        gov = eng.registry.invoke("governance.v081_invariants.check_v081", ctx, {"db_path": db_path})
        assert gov["kx108_authority_preserved"] is True
        assert gov["freeze"] == "HOLD"
        assert gov["release"] == "HOLD"
        assert gov["fixed_contract_quota"] == "NONE"
        assert gov["fixed_enrichment_quota"] == "NONE"
    finally:
        eng.close()
