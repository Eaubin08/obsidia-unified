"""Tests for UWG V0.84 Multiscale Fractal Knowledge Convergence and Structural Transformation."""
from __future__ import annotations

import json
import sqlite3
from pathlib import Path

from worldgraph.runtime import RuntimeContext, RuntimeEngine


def _create_temp_db(tmp_path: Path) -> str:
    db_file = tmp_path / "test_v084.sqlite3"
    conn = sqlite3.connect(str(db_file))
    try:
        conn.execute(
            "CREATE TABLE nodes (id TEXT PRIMARY KEY, kind TEXT NOT NULL, payload TEXT NOT NULL, updated_at TEXT)"
        )
        conn.execute(
            "CREATE TABLE edges (id TEXT PRIMARY KEY, source TEXT NOT NULL, predicate TEXT NOT NULL, target TEXT NOT NULL, dimensions TEXT NOT NULL, payload TEXT NOT NULL, semantic_domain TEXT)"
        )
        sample_nodes = [
            ("v083-derived-component-space-bridge", "derived_knowledge", json.dumps({"label": "Component Space Bridge V0.83", "domain": "multidisciplinary"}), "2026-01-01T00:00:00Z"),
            ("n-1", "concept", json.dumps({"label": "Kleiber Scaling", "domain": "biology", "v083_enriched": True}), "2026-01-01T00:00:00Z"),
            ("n-2", "concept", json.dumps({"label": "Jeans Instability", "domain": "cosmology", "v083_enriched": True}), "2026-01-01T00:00:00Z"),
            ("n-3", "concept", json.dumps({"label": "Quotient Manifold", "domain": "mathematics"}), "2026-01-01T00:00:00Z"),
            ("n-log", "log_entry", json.dumps({"label": "Trace Entry", "domain": "system"}), "2026-01-01T00:00:00Z"),
        ]
        conn.executemany("INSERT INTO nodes VALUES (?, ?, ?, ?)", sample_nodes)
        sample_edges = [
            ("e-1", "n-1", "CROSS_COMPONENT_KNOWLEDGE_BRIDGE", "n-2", "[]", json.dumps({}), "biology"),
            ("e-2", "n-1", "STRUCTURALLY_RELATES", "n-3", "[]", json.dumps({}), "mathematics"),
            ("e-3", "n-2", "PROPERTY_TO_PROPERTY_RELATION", "n-3", "[]", json.dumps({}), "cosmology"),
        ]
        conn.executemany("INSERT INTO edges VALUES (?, ?, ?, ?, ?, ?, ?)", sample_edges)
        conn.commit()
    finally:
        conn.close()
    return str(db_file)


def test_v084_multiscale_quotient_and_components(tmp_path: Path):
    db_path = _create_temp_db(tmp_path)
    eng = RuntimeEngine(":memory:")
    try:
        ctx = RuntimeContext(eng.store, "test-v084-ms")
        descs = eng.registry.descriptors()
        assert len(descs) >= 3007

        ms = eng.registry.invoke("multiscale.global_local_transform.exec_v084", ctx, {"db_path": db_path})
        assert ms["universal_hierarchy_imposed"] is False
        assert ms["hierarchy_assumed_fractal"] is False
        assert len(ms["scales_supported"]) == 9

        ex = eng.registry.invoke("discovery.exploit_v083_components.exec_v084", ctx, {"db_path": db_path, "edge_limit": 50})
        assert ex["v083_cross_component_bridges_reused"] == 1
        assert ex["rejected_candidates_preserved_without_blind_reactivation"] is True
        assert ex["artificial_lambda2_maximization"] is False

        qc = eng.registry.invoke("math.quotient_contraction_cloud.exec_v084", ctx, {"db_path": db_path, "edge_limit": 50})
        assert qc["quotient_summary"]["quotient_nodes"] == 3
        assert qc["invented_coordinates_or_weights"] is False
        assert qc["projection_properties_assumed_global"] is False
    finally:
        eng.close()


def test_v084_enrichment_scaling_science_and_governance(tmp_path: Path):
    db_path = _create_temp_db(tmp_path)
    eng = RuntimeEngine(":memory:")
    try:
        ctx = RuntimeContext(eng.store, "test-v084-sci")
        au = eng.registry.invoke("enrichment.audit_16500_and_adapt.exec_v084", ctx, {"db_path": db_path, "scan_window": 50, "offset": 0, "persist": True})
        assert au["distinct_enriched_v080_to_v083"] == 2
        assert au["enriched_directly_v084"] >= 4
        assert au["idempotent_no_double_count"] is True

        sci = eng.registry.invoke("science.scaling_laws_and_models.exec_v084", ctx, {})
        assert sci["repeated_p4_c4_nernst_reynolds_helmholtz"] is False
        assert sci["empirical_validation_claimed"] is False
        assert sci["kleiber_allometry"]["b_1000kg_watts"] > 500.0
        assert sci["cosmology_jeans_instability"]["jeans_length_ly"] > 0.1

        der = eng.registry.invoke("propagation.derived_multiscale_v084.exec_v084", ctx, {"db_path": db_path, "persist": True})
        assert der["new_v084_derived_nodes_created"] == 2
        assert der["full_rescan_by_default"] is False
        assert der["ouroboros_anti_self_justification"] is True

        gov = eng.registry.invoke("governance.v084_invariants.check_v084", ctx, {"db_path": db_path})
        assert gov["kx108_authority_preserved"] is True
        assert gov["freeze"] == "HOLD"
        assert gov["release"] == "HOLD"
        assert gov["fixed_contract_quota"] == "NONE"
        assert gov["fixed_enrichment_quota"] == "NONE"
    finally:
        eng.close()
