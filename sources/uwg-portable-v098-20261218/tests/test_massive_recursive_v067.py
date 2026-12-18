"""Unit tests for UWG V0.67 — Massive Recursive Transformation & Cross-Domain Activation."""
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
            ("c_1", "crystallized_concept_v060", json.dumps({"definition": "spectral gap"}), "2026-01-01T00:00:00Z"),
            ("c_2", "crystallized_concept_v060", json.dumps({"definition": "turbulent dissipation"}), "2026-01-01T00:00:00Z"),
            ("bio_v066", "biological_network_deepened_v066", json.dumps({"domains": ["cells", "mycelium"]}), "2026-01-01T00:00:00Z"),
        ]
        conn.executemany("INSERT INTO nodes (id, kind, payload, updated_at) VALUES (?, ?, ?, ?)", rows)
        conn.execute("INSERT INTO edges (id, source, predicate, target, dimensions, payload) VALUES (?, ?, ?, ?, ?, ?)", ("e_v066", "c_1", "transformed_and_deepened_v066", "c_2", json.dumps(["transformation"]), json.dumps({"ok": True})))
        conn.commit()
    finally:
        conn.close()


def test_v067_contracts_registered() -> None:
    eng = RuntimeEngine(":memory:")
    try:
        descs = eng.registry.descriptors()
        v067 = [d for d in descs if d.get("version") == "0.67"]
        assert len(descs) >= 2723
        assert len(v067) == 22
    finally:
        eng.close()


def test_v067_massive_batch_and_v066_relation_reuse(tmp_path: Path) -> None:
    db_path = tmp_path / "test_mass.sqlite3"
    _init_temp_db(db_path)
    eng = RuntimeEngine(":memory:")
    try:
        ctx = RuntimeContext(eng.store, "v067-test")
        res = eng.registry.invoke("transformation.massive_batch.exec_v067", ctx, {"canonical_db": str(db_path), "offset": 0, "batch_size": 50, "transform_limit": 10, "persist": True})
        assert res["transformed_count"] == 3
        assert res["linked_count"] == 3

        v66e = eng.registry.invoke("relations.v066_exploit.exec_v067", ctx, {"canonical_db": str(db_path), "limit": 50, "persist": True})
        assert v66e["v066_relations_retrieved"] == 1
        assert v66e["new_higher_order_links"] == 1
        assert v66e["manual_recreation_used"] is False
    finally:
        eng.close()


def test_v067_generalization_and_failure_limits(tmp_path: Path) -> None:
    db_path = tmp_path / "test_gen.sqlite3"
    _init_temp_db(db_path)
    eng = RuntimeEngine(":memory:")
    try:
        ctx = RuntimeContext(eng.store, "v067-test")
        gen = eng.registry.invoke("science.convergence_generalize.exec_v067", ctx, {"canonical_db": str(db_path), "x_fresh": 50000, "velocity_m_s": 2.2, "diameter_m": 0.04, "persist": True})
        assert gen["executed"] is True
        assert gen["exact_pi_x_fresh"] == 5133
        assert gen["empirical_validation_claimed"] is False

        fail = eng.registry.invoke("science.operator_transfer.test_v067", ctx, {"reynolds_value": 1200.0})
        assert fail["blasius_applicable"] is False
        assert fail["failure_condition"] is not None
        assert fail["generalization_claimed_from_single_case"] is False
    finally:
        eng.close()


def test_v067_waves_biology_and_governance(tmp_path: Path) -> None:
    db_path = tmp_path / "test_gov.sqlite3"
    _init_temp_db(db_path)
    eng = RuntimeEngine(":memory:")
    try:
        ctx = RuntimeContext(eng.store, "v067-test")
        wave = eng.registry.invoke("propagation.recursive_waves.exec_v067", ctx, {"canonical_db": str(db_path), "seed_ids": ["c_1", "trace_x"], "wave_budget": 2})
        assert wave["reactivated_ids"] == ["c_1"]
        assert wave["trace_loops_blocked"] == 1

        bio = eng.registry.invoke("biology.multilevel_deepen.exec_v067", ctx, {"canonical_db": str(db_path), "v066_bio_id": "bio_v066", "persist": True})
        assert bio["retrieved_v066"] is True
        assert bio["levels_connected"] == 4
        assert bio["analogy_is_cognitive_proof"] is False

        (tmp_path / "v067_artifacts").mkdir(exist_ok=True)
        gov = eng.registry.invoke("governance.v067_invariants.verify_v067", ctx, {"canonical_db": str(db_path), "v067_dir": str(tmp_path / "v067_artifacts")})
        assert gov["checks"]["zero_v067_sqlite_copies"] is True
        assert gov["total_contracts"] >= 2723
    finally:
        eng.close()
