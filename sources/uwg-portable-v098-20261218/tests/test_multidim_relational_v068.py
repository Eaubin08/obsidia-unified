"""Unit tests for UWG V0.68 — Multidimensional Relational Expansion & Recursive Knowledge Convergence."""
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
            ("c_1", "crystallized_concept_v060", json.dumps({"definition": "orbital resonance"}), "2026-01-01T00:00:00Z"),
            ("c_2", "crystallized_concept_v060", json.dumps({"definition": "enzyme saturation"}), "2026-01-01T00:00:00Z"),
            ("bio_v067", "biological_multilevel_v067", json.dumps({"levels": ["molecular", "cellular"]}), "2026-01-01T00:00:00Z"),
        ]
        conn.executemany("INSERT INTO nodes (id, kind, payload, updated_at) VALUES (?, ?, ?, ?)", rows)
        conn.execute("INSERT INTO edges (id, source, predicate, target, dimensions, payload) VALUES (?, ?, ?, ?, ?, ?)", ("e_v067", "c_1", "transformed_and_deepened_v067", "c_2", json.dumps(["transformation"]), json.dumps({"ok": True})))
        conn.commit()
    finally:
        conn.close()


def test_v068_contracts_registered() -> None:
    eng = RuntimeEngine(":memory:")
    try:
        descs = eng.registry.descriptors()
        v068 = [d for d in descs if d.get("version") == "0.68"]
        assert len(descs) >= 2746
        assert len(v068) == 23
    finally:
        eng.close()


def test_v068_massive_scale_and_v067_relation_exploit(tmp_path: Path) -> None:
    db_path = tmp_path / "test_v068.sqlite3"
    _init_temp_db(db_path)
    eng = RuntimeEngine(":memory:")
    try:
        ctx = RuntimeContext(eng.store, "v068-test")
        res = eng.registry.invoke("transformation.massive_scale.exec_v068", ctx, {"canonical_db": str(db_path), "offset": 0, "batch_size": 50, "transform_limit": 10, "persist": True})
        assert res["transformed_count"] == 3
        assert res["source_to_derived_links"] == 3
        assert res["preexisting_intellectual_links"] >= 1

        v67e = eng.registry.invoke("relations.v067_exploit.exec_v068", ctx, {"canonical_db": str(db_path), "limit": 50, "persist": True})
        assert v67e["v067_relations_retrieved"] == 1
        assert v67e["new_composed_relations"] == 1
        assert v67e["manual_recreation_used"] is False
    finally:
        eng.close()


def test_v068_multidirectional_relations_and_fresh_science(tmp_path: Path) -> None:
    db_path = tmp_path / "test_sci.sqlite3"
    _init_temp_db(db_path)
    eng = RuntimeEngine(":memory:")
    try:
        ctx = RuntimeContext(eng.store, "v068-test")
        mdir = eng.registry.invoke("relations.multidirectional.build_v068", ctx, {"canonical_db": str(db_path), "links": [{"source": "c_1", "target": "c_2", "predicate": "saturation_asymptote", "nature": "intellectual_preexisting", "epistemic_status": "derived", "justification": "Both exhibit bounded asymptotic behavior"}, {"source": "c_1", "target": "c_2", "predicate": "bad", "lexical_only": True, "justification": "word"}], "persist": True})
        assert mdir["relations_created"] == 1
        assert mdir["lexical_only_rejected"] == 1

        kepler = eng.registry.invoke("science.fresh_domains.exec_v068", ctx, {"canonical_db": str(db_path), "model_kind": "kepler_orbital_period", "params": {"semi_major_axis_m": 1.495978707e11, "central_mass_kg": 1.98847e30}, "persist": True})
        assert kepler["executed"] is True
        assert 3.15e7 < kepler["result_value"] < 3.16e7
        assert kepler["empirical_validation_claimed"] is False

        mm = eng.registry.invoke("science.fresh_domains.exec_v068", ctx, {"canonical_db": str(db_path), "model_kind": "michaelis_menten_kinetics", "params": {"V_max": 10.0, "K_m": 2.0, "substrate_conc": 2.0}, "persist": True})
        assert mm["executed"] is True
        assert mm["result_value"] == 5.0
    finally:
        eng.close()


def test_v068_propagation_rare_mobilize_and_governance(tmp_path: Path) -> None:
    db_path = tmp_path / "test_gov.sqlite3"
    _init_temp_db(db_path)
    eng = RuntimeEngine(":memory:")
    try:
        ctx = RuntimeContext(eng.store, "v068-test")
        prop = eng.registry.invoke("propagation.multi_wave_cycle.exec_v068", ctx, {"canonical_db": str(db_path), "seed_ids": ["c_1", "trace_x"], "generations": 3})
        assert prop["reactivated_ids"] == ["c_1"]
        assert prop["trace_loops_blocked"] == 1

        rare = eng.registry.invoke("capability.rare_mobilize.exec_v068", ctx, {"canonical_db": str(db_path), "exec_steps": [{"capability": "representation.converge_v068", "args": {}}]})
        assert rare["all_succeeded"] is True
        assert rare["brody_reconstructed"] is False

        (tmp_path / "v068_artifacts").mkdir(exist_ok=True)
        gov = eng.registry.invoke("governance.v068_invariants.verify_v068", ctx, {"canonical_db": str(db_path), "v068_dir": str(tmp_path / "v068_artifacts")})
        assert gov["checks"]["zero_v068_sqlite_copies"] is True
        assert gov["total_contracts"] >= 2746
    finally:
        eng.close()
