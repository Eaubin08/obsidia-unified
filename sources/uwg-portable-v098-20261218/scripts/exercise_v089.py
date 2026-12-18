"""Execute UWG V0.89 Massive Knowledge Construction & Recursive Historical Convergence on canonical DB."""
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

ARTIFACTS_DIR = Path("artifacts/v0.89")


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

    eng = RuntimeEngine(str(db_path))
    try:
        ctx = RuntimeContext(eng.store, "campaign-v089")
        total_contracts = len(eng.registry.descriptors())

        act = eng.registry.invoke(
            "patrimony.massive_historical_activate_v089.exec_v089",
            ctx,
            {"db_path": str(db_path), "batch_limit": 5000, "persist": True},
        )
        rel = eng.registry.invoke(
            "relation.historical_recovered_exploit_v089.exec_v089",
            ctx,
            {"db_path": str(db_path), "persist": True},
        )
        interop = eng.registry.invoke(
            "interoperability.elementary_cross_version_v089.exec_v089",
            ctx,
            {"db_path": str(db_path)},
        )
        derived = eng.registry.invoke(
            "knowledge.deep_derived_g123_v089.exec_v089",
            ctx,
            {"db_path": str(db_path), "persist": True},
        )
        sci = eng.registry.invoke(
            "science.novel_compositions_v089.exec_v089",
            ctx,
            {},
        )
        bio = eng.registry.invoke(
            "patrimony.bio_history_interfaces_v089.exec_v089",
            ctx,
            {"db_path": str(db_path)},
        )
        iso = eng.registry.invoke(
            "isolation.synthetic_and_counters_v089.exec_v089",
            ctx,
            {"db_path": str(db_path)},
        )
        rev = eng.registry.invoke(
            "persistence.canonical_revision_v089.update_v089",
            ctx,
            {"db_path": str(db_path), "persist_manifest": True},
        )
        gov = eng.registry.invoke(
            "governance.v089_invariants.check_v089",
            ctx,
            {"db_path": str(db_path)},
        )
    finally:
        eng.close()

    after_nodes, after_edges = _db_counts(db_path)
    ts = utc_now()

    _write_json(
        "UWG_V0.89_RECOVERED_PATRIMONY_COVERAGE_REPORT.json",
        {"version": "0.89", "timestamp": ts, **act},
    )
    _write_json(
        "UWG_V0.89_HISTORICAL_RELATION_EXPLOITATION_REPORT.json",
        {"version": "0.89", "timestamp": ts, **rel},
    )
    _write_json(
        "UWG_V0.89_ELEMENTARY_CAPABILITY_EXECUTION_REPORT.json",
        {"version": "0.89", "timestamp": ts, **interop},
    )
    _write_json(
        "UWG_V0.89_MULTIGENERATIONAL_KNOWLEDGE_REPORT.json",
        {"version": "0.89", "timestamp": ts, **derived},
    )
    _write_json(
        "UWG_V0.89_CONCEPTUAL_DEEPENING_REPORT.json",
        {
            "version": "0.89",
            "timestamp": ts,
            "new_v089_derived_nodes_created": derived.get("new_v089_derived_nodes_created"),
            "dimensions_15_active": derived.get("dimensions_15_active"),
            "representations_15_active": derived.get("representations_15_active"),
            "historical_methods_observed": derived.get("historical_methods_observed"),
            "founder_methods_redefined": derived.get("founder_methods_redefined"),
            "brody_world_physics_rebuilt": derived.get("brody_world_physics_rebuilt"),
        },
    )
    _write_json(
        "UWG_V0.89_SCIENTIFIC_NOVELTY_REPORT.json",
        {"version": "0.89", "timestamp": ts, **sci},
    )
    _write_json(
        "UWG_V0.89_SYNTHETIC_DEPENDENCY_ISOLATION_REPORT.json",
        {
            "version": "0.89",
            "timestamp": ts,
            "synthetic_nodes_identified": iso.get("synthetic_nodes_identified"),
            "synthetic_dependent_edges_identified": iso.get("synthetic_dependent_edges_identified"),
            "quarantine_second_memory_created": iso.get("quarantine_second_memory_created"),
            "arbitrary_deletion_performed": iso.get("arbitrary_deletion_performed"),
        },
    )
    _write_json(
        "UWG_V0.89_COUNTER_RECONCILIATION_REPORT.json",
        {
            "version": "0.89",
            "timestamp": ts,
            "v087_to_v088_reconciliation": iso.get("v087_to_v088_reconciliation"),
            "v088_to_v089_delta": {
                "before_nodes": before_nodes,
                "after_nodes": after_nodes,
                "delta_nodes": after_nodes - before_nodes,
                "before_edges": before_edges,
                "after_edges": after_edges,
                "delta_edges": after_edges - before_edges,
            },
        },
    )
    _write_json(
        "UWG_V0.89_CANONICAL_STORAGE_REPORT.json",
        {"version": "0.89", "timestamp": ts, **rev, **gov},
    )
    _write_json(
        "UWG_V0.89_MASSIVE_KNOWLEDGE_CONSTRUCTION_REPORT.json",
        {
            "version": "0.89",
            "timestamp": ts,
            "before": {"nodes": before_nodes, "relations": before_edges},
            "after": {"nodes": after_nodes, "relations": after_edges},
            "delta": {"nodes": after_nodes - before_nodes, "relations": after_edges - before_edges},
            "activation": act,
            "historical_relations": rel,
            "interoperability": interop,
            "derived_g123": derived,
            "novel_science": sci,
            "bio_history_interfaces": bio,
        },
    )
    _write_json(
        "UWG_V0.89_EXECUTION_RECEIPTS.json",
        {
            "version": "0.89",
            "timestamp": ts,
            "contracts_executed": [
                "patrimony.massive_historical_activate_v089.exec_v089",
                "relation.historical_recovered_exploit_v089.exec_v089",
                "interoperability.elementary_cross_version_v089.exec_v089",
                "knowledge.deep_derived_g123_v089.exec_v089",
                "science.novel_compositions_v089.exec_v089",
                "patrimony.bio_history_interfaces_v089.exec_v089",
                "isolation.synthetic_and_counters_v089.exec_v089",
                "persistence.canonical_revision_v089.update_v089",
                "governance.v089_invariants.check_v089",
            ],
            "receipts": {
                "act": act,
                "rel": rel,
                "interop": interop,
                "derived": derived,
                "sci": sci,
                "bio": bio,
                "iso": iso,
                "rev": rev,
                "gov": gov,
            },
        },
    )
    _write_json(
        "UWG_V0.89_CONSOLIDATION_QUEUE.json",
        {
            "version": "0.89",
            "timestamp": ts,
            "canonical_db_path": str(db_path),
            "cumulative_distinct_activated": act.get("cumulative_distinct_activated"),
            "newly_activated_v089": act.get("newly_activated_v089"),
            "excluded_synthetic_test_rows": act.get("excluded_synthetic_test_rows"),
            "next_priority": "Continue adaptive recovered patrimony activation, recursive multi-gen composition, and cross-version capability chaining in V0.90",
        },
    )
    _write_json(
        "UWG_V0.89_FINAL_METRICS.json",
        {
            "version": "0.89",
            "timestamp": ts,
            "status": "IMPLEMENTED",
            "total_contracts": total_contracts,
            "canonical_nodes": after_nodes,
            "canonical_relations": after_edges,
            "delta_nodes_v089": after_nodes - before_nodes,
            "delta_relations_v089": after_edges - before_edges,
            "newly_activated_v089": act.get("newly_activated_v089"),
            "cumulative_distinct_activated": act.get("cumulative_distinct_activated"),
            "historical_relation_compositions_created": rel.get("historical_relation_compositions_created"),
            "new_v089_derived_nodes_created": derived.get("new_v089_derived_nodes_created"),
            "derived_multigen_edges_created": derived.get("derived_multigen_edges_created"),
            "synthetic_nodes_identified": iso.get("synthetic_nodes_identified"),
            "synthetic_dependent_edges_identified": iso.get("synthetic_dependent_edges_identified"),
            "kx108_authority_preserved": gov.get("kx108_authority_preserved"),
            "freeze": gov.get("freeze"),
            "release": gov.get("release"),
        },
    )
    print(
        f"V0.89 campaign complete: contracts={total_contracts}, "
        f"nodes={before_nodes}->{after_nodes} (+{after_nodes - before_nodes}), "
        f"edges={before_edges}->{after_edges} (+{after_edges - before_edges})"
    )


if __name__ == "__main__":
    main()
