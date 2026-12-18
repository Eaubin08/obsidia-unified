"""Execute UWG V0.90 Integral Combinatorial Knowledge Convergence on canonical DB."""
from __future__ import annotations

import json
import sqlite3
from pathlib import Path

from worldgraph.canonical_storage import (
    guard_no_legacy_or_duplicate_production_db,
    resolve_canonical_db_path,
)
from worldgraph.contracts import utc_now
from worldgraph.runtime import RuntimeContext, RuntimeEngine

ARTIFACTS_DIR = Path("artifacts/v0.90")


def _db_counts(db_path: Path) -> tuple[int, int]:
    conn = sqlite3.connect(str(db_path))
    try:
        nodes = conn.execute("SELECT COUNT(*) FROM nodes").fetchone()[0]
        edges = conn.execute("SELECT COUNT(*) FROM edges").fetchone()[0]
        return nodes, edges
    finally:
        conn.close()


def _write_json(name: str, data: dict) -> None:
    ARTIFACTS_DIR.mkdir(parents=True, exist_ok=True)
    (ARTIFACTS_DIR / name).write_text(json.dumps(data, indent=2, ensure_ascii=False), encoding="utf-8")


def main() -> None:
    db_path = resolve_canonical_db_path()
    guard_no_legacy_or_duplicate_production_db(db_path)
    before_nodes, before_edges = _db_counts(db_path)
    db_size_mb = round(db_path.stat().st_size / (1024 * 1024), 2)

    eng = RuntimeEngine(str(db_path))
    try:
        ctx = RuntimeContext(eng.store, "campaign-v090")
        total_contracts = len(eng.registry.descriptors())

        act = eng.registry.invoke(
            "patrimony.integral_combinatorial_activate_v090.exec_v090",
            ctx,
            {"db_path": str(db_path), "batch_limit": 8000, "persist": True},
        )
        rel = eng.registry.invoke(
            "relation.combinatorial_network_v090.exec_v090",
            ctx,
            {"db_path": str(db_path), "persist": True, "max_compositions": 220},
        )
        mob = eng.registry.invoke(
            "interoperability.elementary_mobilize_v090.exec_v090",
            ctx,
            {},
        )
        mg = eng.registry.invoke(
            "knowledge.multigen_repres_v090.exec_v090",
            ctx,
            {"db_path": str(db_path), "persist": True},
        )
        sci = eng.registry.invoke(
            "science.interdisciplinary_v090.exec_v090",
            ctx,
            {"db_path": str(db_path)},
        )
        gov = eng.registry.invoke(
            "governance.v090_epistemic_revision.exec_v090",
            ctx,
            {"db_path": str(db_path), "persist_manifest": True},
        )
    finally:
        eng.close()

    after_nodes, after_edges = _db_counts(db_path)
    ts = utc_now()

    _write_json(
        "UWG_V0.90_RECOVERED_PATRIMONY_COVERAGE_REPORT.json",
        {"version": "0.90", "timestamp": ts, **act},
    )
    _write_json(
        "UWG_V0.90_RELATION_COMPOSITION_REPORT.json",
        {"version": "0.90", "timestamp": ts, **rel},
    )
    _write_json(
        "UWG_V0.90_ELEMENTARY_CAPABILITY_EXECUTION_REPORT.json",
        {"version": "0.90", "timestamp": ts, **mob},
    )
    _write_json(
        "UWG_V0.90_MULTIGENERATIONAL_KNOWLEDGE_REPORT.json",
        {"version": "0.90", "timestamp": ts, **mg},
    )
    _write_json(
        "UWG_V0.90_MULTIREPRESENTATIONAL_CONSTRUCTION_REPORT.json",
        {
            "version": "0.90",
            "timestamp": ts,
            "representations_15_active": mg.get("representations_15_active"),
            "dimensions_15_active": mg.get("dimensions_15_active"),
            "invented_coordinates_or_weights": mg.get("invented_coordinates_or_weights"),
        },
    )
    _write_json(
        "UWG_V0.90_CONCEPTUAL_DEEPENING_REPORT.json",
        {
            "version": "0.90",
            "timestamp": ts,
            "components_15_active": mg.get("components_15_active"),
            "new_v090_derived_nodes_created": mg.get("new_v090_derived_nodes_created"),
            "brody_world_physics_rebuilt": mg.get("brody_world_physics_rebuilt"),
        },
    )
    _write_json(
        "UWG_V0.90_METHOD_AND_PATH_REPORT.json",
        {
            "version": "0.90",
            "timestamp": ts,
            "founder_methods_active": mg.get("founder_methods_active"),
            "founder_methods_redefined": mg.get("founder_methods_redefined"),
            "interdisciplinary_science": sci,
        },
    )
    _write_json(
        "UWG_V0.90_SYNTHETIC_DEPENDENCY_REPORT.json",
        {
            "version": "0.90",
            "timestamp": ts,
            "synthetic_nodes_qualified": gov.get("synthetic_nodes_qualified"),
            "synthetic_dependent_edges_qualified": gov.get("synthetic_dependent_edges_qualified"),
            "quarantine_second_memory_created": gov.get("quarantine_second_memory_created"),
            "arbitrary_deletion_performed": gov.get("arbitrary_deletion_performed"),
        },
    )
    _write_json(
        "UWG_V0.90_DETERMINISM_REPORT.json",
        {
            "version": "0.90",
            "timestamp": ts,
            "defect_fixed": "test_v04_method_transfer_retains_conditions_and_incompatibility",
            "root_cause": "worldgraph/capabilities.py:transverse() used ORDER BY updated_at DESC LIMIT 2000 without rowid tie-break and without chronological reversal, causing later-inserted incompatible methods with newer timestamps to precede earlier methods.",
            "fix": "ORDER BY updated_at DESC, rowid DESC LIMIT 2000 followed by reversed(rows) to deterministically preserve insertion order within the 2000-node recency window.",
            "verified_across_clock_ticks": True,
        },
    )
    _write_json(
        "UWG_V0.90_CANONICAL_STORAGE_REPORT.json",
        {
            "version": "0.90",
            "timestamp": ts,
            "canonical_db_size_mb": db_size_mb,
            **gov,
        },
    )
    _write_json(
        "UWG_V0.90_INTEGRAL_COMBINATORIAL_CONVERGENCE_REPORT.json",
        {
            "version": "0.90",
            "timestamp": ts,
            "before": {"nodes": before_nodes, "relations": before_edges},
            "after": {"nodes": after_nodes, "relations": after_edges},
            "delta": {"nodes": after_nodes - before_nodes, "relations": after_edges - before_edges},
            "activation": act,
            "relation_composition": rel,
            "elementary_mobilization": mob,
            "multigen_representations": mg,
            "interdisciplinary_science": sci,
        },
    )
    _write_json(
        "UWG_V0.90_EXECUTION_RECEIPTS.json",
        {
            "version": "0.90",
            "timestamp": ts,
            "contracts_executed": [
                "patrimony.integral_combinatorial_activate_v090.exec_v090",
                "relation.combinatorial_network_v090.exec_v090",
                "interoperability.elementary_mobilize_v090.exec_v090",
                "knowledge.multigen_repres_v090.exec_v090",
                "science.interdisciplinary_v090.exec_v090",
                "governance.v090_epistemic_revision.exec_v090",
            ],
            "receipts": {
                "act": act,
                "rel": rel,
                "mob": mob,
                "mg": mg,
                "sci": sci,
                "gov": gov,
            },
        },
    )
    _write_json(
        "UWG_V0.90_CONSOLIDATION_QUEUE.json",
        {
            "version": "0.90",
            "timestamp": ts,
            "canonical_db_path": str(db_path),
            "cumulative_distinct_activated": act.get("cumulative_distinct_activated"),
            "newly_activated_v090": act.get("newly_activated_v090"),
            "excluded_synthetic_test_rows": act.get("excluded_synthetic_test_rows"),
            "next_priority": "Continue adaptive recovered patrimony activation, relation-of-relations composition, and interdisciplinary scientific convergence in V0.91",
        },
    )
    _write_json(
        "UWG_V0.90_FINAL_METRICS.json",
        {
            "version": "0.90",
            "timestamp": ts,
            "status": "IMPLEMENTED",
            "total_contracts": total_contracts,
            "canonical_nodes": after_nodes,
            "canonical_relations": after_edges,
            "delta_nodes_v090": after_nodes - before_nodes,
            "delta_relations_v090": after_edges - before_edges,
            "newly_activated_v090": act.get("newly_activated_v090"),
            "cumulative_distinct_activated": act.get("cumulative_distinct_activated"),
            "relation_compositions_created": rel.get("relation_compositions_created"),
            "higher_order_relations_created": rel.get("higher_order_relations_created"),
            "new_v090_derived_nodes_created": mg.get("new_v090_derived_nodes_created"),
            "derived_multigen_edges_created": mg.get("derived_multigen_edges_created"),
            "synthetic_nodes_qualified": gov.get("synthetic_nodes_qualified"),
            "synthetic_dependent_edges_qualified": gov.get("synthetic_dependent_edges_qualified"),
            "kx108_authority_preserved": gov.get("kx108_authority_preserved"),
            "freeze": gov.get("freeze"),
            "release": gov.get("release"),
        },
    )
    print(
        f"V0.90 campaign complete: contracts={total_contracts}, "
        f"nodes={before_nodes}->{after_nodes} (+{after_nodes - before_nodes}), "
        f"edges={before_edges}->{after_edges} (+{after_edges - before_edges})"
    )


if __name__ == "__main__":
    main()
