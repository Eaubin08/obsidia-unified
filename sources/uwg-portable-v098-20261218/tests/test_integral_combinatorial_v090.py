"""Tests for UWG V0.90 Integral Combinatorial Knowledge Convergence & Determinism."""
from __future__ import annotations

import json
import sqlite3
import time
from pathlib import Path

from worldgraph.contracts import EvidenceRecord, MethodRecord, SourceRecord
from worldgraph.runtime import RuntimeContext, RuntimeEngine


def _create_temp_db_v090(tmp_path: Path) -> str:
    db_file = tmp_path / "test_v090.sqlite3"
    conn = sqlite3.connect(str(db_file))
    try:
        conn.execute(
            "CREATE TABLE nodes (id TEXT PRIMARY KEY, kind TEXT NOT NULL, payload TEXT NOT NULL, updated_at TEXT)"
        )
        conn.execute(
            "CREATE TABLE edges (id TEXT PRIMARY KEY, source TEXT NOT NULL, predicate TEXT NOT NULL, target TEXT NOT NULL, dimensions TEXT NOT NULL, payload TEXT NOT NULL, semantic_domain TEXT)"
        )
        sample_nodes = [
            ("v089-derived-0", "derived_knowledge", json.dumps({"label": "V0.89 Derived 0", "domain": "physics"}), "2026-12-11T14:20:00Z"),
            ("v089-derived-1", "derived_knowledge", json.dumps({"label": "V0.89 Derived 1", "domain": "biology"}), "2026-12-11T14:20:00Z"),
            ("rec-1", "MemoryRepresentation", json.dumps({"label": "Historical Memory Rep 1", "domain": "physics"}), "2026-01-01T00:00:00Z"),
            ("rec-2", "exploration_path", json.dumps({"label": "Historical Exploration Path 2", "domain": "biology", "organism": "mycelium"}), "2026-01-01T00:00:00Z"),
            ("rec-3", "concept", json.dumps({"label": "Recovered Concept 3", "domain": "history"}), "2026-01-01T00:00:00Z"),
            ("rec-4", "method", json.dumps({"label": "Recovered Method 4", "domain": "mathematics", "steps": ["s1"]}), "2026-01-01T00:00:00Z"),
            ("synth-1", "MemoryRepresentation", json.dumps({"label": "cli record", "synthetic": True}), "2026-12-11 12:55:28"),
        ]
        conn.executemany("INSERT INTO nodes VALUES (?, ?, ?, ?)", sample_nodes)
        sample_edges = [
            ("b-1", "rec-1", "HISTORICAL_RECENT_CONVERGENCE", "v089-derived-0", "[]", json.dumps({"historical": True}), "physics"),
            ("b-2", "rec-2", "INTEGRAL_PATRIMONY_BRIDGE_V088", "v089-derived-1", "[]", json.dumps({"integral": True}), "biology"),
            ("b-3", "rec-1", "HISTORICAL_RELATION_COMPOSITION_V089", "rec-2", "[]", json.dumps({}), "physics"),
            ("b-4", "rec-2", "DERIVED_MULTIGEN_BRIDGE_V089", "v089-derived-1", "[]", json.dumps({}), "biology"),
            ("e-synth", "synth-1", "TEST_SYNTHETIC_LINK", "rec-1", "[]", json.dumps({"synthetic": True}), "system"),
        ]
        conn.executemany("INSERT INTO edges VALUES (?, ?, ?, ?, ?, ?, ?)", sample_edges)
        conn.commit()
    finally:
        conn.close()
    return str(db_file)


def test_v090_transversal_determinism_across_clock_ticks(tmp_path: Path):
    """Ensure exploration.transversal preserves insertion order even when updated_at advances between inserts."""
    engine = RuntimeEngine(tmp_path / "determinism-transversal.sqlite3")
    try:
        sources = []
        for domain in ("physics", "biology", "manufacturing"):
            source = SourceRecord(
                id="source-" + domain,
                uri="fixture:" + domain,
                allowed=True,
                status="retrieved",
                domain=domain,
                content_hash=domain,
            )
            engine.store.put_node(source, "source")
            sources.append(source)

        shared_steps = ["measure periodic signal", "estimate period from repeated peaks"]
        left = MethodRecord(label="period estimation", domain="physics", steps=shared_steps, preconditions=["sampling interval is known"], provenance_ids=[sources[0].id])
        time.sleep(0.02)
        right = MethodRecord(label="estimate biological period", domain="biology", steps=shared_steps, preconditions=["sampling interval is known"], provenance_ids=[sources[1].id])
        time.sleep(0.02)
        incompatible = MethodRecord(label="manufacturing period estimation", domain="manufacturing", steps=shared_steps, preconditions=["signal is stationary"], provenance_ids=[sources[2].id])

        for idx, item in enumerate((left, right, incompatible)):
            proof = EvidenceRecord(claim_id=item.id, source_id=sources[idx].id, locator="fixture:method-steps", stance="asserted_in_source")
            item.evidence_ids.append(proof.id)
            engine.store.put_node(proof, "evidence")
            engine.store.put_node(item, "method")

        result = engine.public_api.transversal()
        compared = [item for item in result["comparisons"] if item["left_id"] == left.id and item["right_id"] == right.id]
        blocked = [item for item in result["comparisons"] if item["left_id"] == left.id and item["right_id"] == incompatible.id]
        assert compared and compared[0]["conditions_compatible"] is True
        assert blocked and blocked[0]["conditions_compatible"] is False
    finally:
        engine.close()


def test_v090_integral_combinatorial_contracts_and_invariants(tmp_path: Path):
    db_path = _create_temp_db_v090(tmp_path)
    eng = RuntimeEngine(":memory:")
    try:
        ctx = RuntimeContext(eng.store, "test-v090-conv")
        descs = eng.registry.descriptors()
        assert len(descs) >= 3055

        act = eng.registry.invoke(
            "patrimony.integral_combinatorial_activate_v090.exec_v090",
            ctx,
            {"db_path": db_path, "batch_limit": 8000, "persist": True},
        )
        assert act["status"] == "OK"
        assert act["newly_activated_v090"] >= 1
        assert act["excluded_synthetic_test_rows"] >= 1

        rel = eng.registry.invoke(
            "relation.combinatorial_network_v090.exec_v090",
            ctx,
            {"db_path": db_path, "persist": True},
        )
        assert rel["status"] == "OK"
        assert rel["relation_compositions_created"] >= 1
        assert rel["higher_order_relations_created"] >= 1
        assert rel["universal_transitivity_assumed"] is False
        assert rel["reciprocity_equals_symmetry"] is False

        mob = eng.registry.invoke(
            "interoperability.elementary_mobilize_v090.exec_v090",
            ctx,
            {},
        )
        assert mob["status"] == "OK"
        assert mob["distinct_historical_capabilities_executed"] >= 2
        assert mob["brody_selector_rebuilt"] is False

        mg = eng.registry.invoke(
            "knowledge.multigen_repres_v090.exec_v090",
            ctx,
            {"db_path": db_path, "persist": True},
        )
        assert mg["status"] == "OK"
        assert mg["new_v090_derived_nodes_created"] == 4
        assert mg["components_15_active"] == 15
        assert mg["representations_15_active"] == 15
        assert mg["dimensions_15_active"] == 15
        assert mg["invented_coordinates_or_weights"] is False
        assert mg["founder_methods_redefined"] is False

        sci = eng.registry.invoke(
            "science.interdisciplinary_v090.exec_v090",
            ctx,
            {"db_path": db_path},
        )
        assert sci["status"] == "OK"
        assert sci["open_problem_proof_claimed"] is False
        assert sci["empirical_validation_claimed"] is False
        assert sci["navier_stokes_reynolds_number"] > 0
        assert sci["second_runtime_built"] is False

        gov = eng.registry.invoke(
            "governance.v090_epistemic_revision.exec_v090",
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
