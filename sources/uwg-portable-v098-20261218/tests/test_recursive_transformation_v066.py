"""Unit tests for UWG V0.66 — Large-Scale Knowledge Transformation, Numerical Confrontation & Recursive Enrichment."""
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
            ("c_1", "crystallized_concept_v060", json.dumps({"definition": "viscous dissipation"}), "2026-01-01T00:00:00Z"),
            ("c_2", "crystallized_concept_v060", json.dumps({"definition": "radiative transfer"}), "2026-01-01T00:00:00Z"),
            ("tr_1", "execution_trace", json.dumps({"step": 1}), "2026-01-01T00:00:00Z"),
            ("prime_v065", "derived_scientific_v065", json.dumps({"x": 100000, "exact_pi_x": 9592, "li_x": 9644.819165}), "2026-01-01T00:00:00Z"),
            ("bio_v065", "biological_mechanism_network_v065", json.dumps({"domains": ["cells", "mycelium", "ants"]}), "2026-01-01T00:00:00Z"),
        ]
        conn.executemany("INSERT INTO nodes (id, kind, payload, updated_at) VALUES (?, ?, ?, ?)", rows)
        conn.commit()
    finally:
        conn.close()


def test_v066_contracts_registered() -> None:
    eng = RuntimeEngine(":memory:")
    try:
        descs = eng.registry.descriptors()
        v066 = [d for d in descs if d.get("version") == "0.66"]
        assert len(descs) >= 2701
        assert len(v066) == 28
    finally:
        eng.close()


def test_v066_effective_batch_transformation_and_funnel(tmp_path: Path) -> None:
    db_path = tmp_path / "test_tr.sqlite3"
    _init_temp_db(db_path)
    eng = RuntimeEngine(":memory:")
    try:
        ctx = RuntimeContext(eng.store, "v066-test")
        res = eng.registry.invoke("transformation.batch_enrich.exec_v066", ctx, {"canonical_db": str(db_path), "offset": 0, "batch_size": 50, "transform_limit": 10, "persist": True})
        assert res["scanned_count"] == 5
        assert res["selected_count"] == 4
        assert res["transformed_count"] == 4
        assert res["deepened_count"] == 4
        assert res["linked_count"] == 4
        assert res["derived_built_count"] == 1
    finally:
        eng.close()


def test_v066_numerical_confrontation_li_100000(tmp_path: Path) -> None:
    db_path = tmp_path / "test_num.sqlite3"
    _init_temp_db(db_path)
    eng = RuntimeEngine(":memory:")
    try:
        ctx = RuntimeContext(eng.store, "v066-test")
        nc = eng.registry.invoke("math.numerical_confront.exec_v066", ctx, {"canonical_db": str(db_path), "v065_prime_id": "prime_v065", "x": 100000, "persist": True})
        assert nc["executed"] is True
        assert nc["v065_preserved_untouched"] is True
        assert abs(nc["integral_2_to_x_logsub"] - 9628.763837270681) < 1e-6
        assert abs(nc["li_x_recomputed"] - 9629.809001050798) < 1e-6
        assert nc["exact_pi_x"] == 9592

        chem = eng.registry.invoke("science.chemical_equilibrium.exec_v066", ctx, {"canonical_db": str(db_path), "temperature_K": 298.15, "k_eq": 10.0, "persist": True})
        assert chem["executed"] is True
        assert chem["empirical_validation_claimed"] is False
        assert chem["delta_G0_J_mol"] < -5700.0
    finally:
        eng.close()


def test_v066_biology_anti_ouroboros_and_governance(tmp_path: Path) -> None:
    db_path = tmp_path / "test_gov.sqlite3"
    _init_temp_db(db_path)
    eng = RuntimeEngine(":memory:")
    try:
        ctx = RuntimeContext(eng.store, "v066-test")
        bio = eng.registry.invoke("biology.network_deepen.exec_v066", ctx, {"canonical_db": str(db_path), "v065_bio_network_id": "bio_v065", "persist": True})
        assert bio["retrieved_v065"] is True
        assert bio["domains_deepened"] == 3
        assert bio["analogy_is_cognitive_proof"] is False

        prop = eng.registry.invoke("propagation.anti_ouroboros_recursive.exec_v066", ctx, {"source_id": "c_1", "targets": ["c_1", "c_2", "trace_1"], "already_visited": []})
        assert prop["reactivated_ids"] == ["c_2"]
        assert prop["self_justification_blocked"] is True
        assert prop["trace_loop_blocked"] is True

        (tmp_path / "v066_artifacts").mkdir(exist_ok=True)
        gov = eng.registry.invoke("governance.v066_invariants.verify_v066", ctx, {"canonical_db": str(db_path), "v066_dir": str(tmp_path / "v066_artifacts")})
        assert gov["checks"]["zero_v066_sqlite_copies"] is True
        assert gov["total_contracts"] >= 2701
    finally:
        eng.close()
