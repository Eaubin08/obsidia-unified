"""Execute UWG V0.93 Operational Knowledge Convergence on canonical DB."""
from __future__ import annotations

import json
import shutil
import sqlite3
from pathlib import Path

from worldgraph.canonical_storage import (
    guard_no_legacy_or_duplicate_production_db,
    resolve_canonical_db_path,
)
from worldgraph.contracts import utc_now
from worldgraph.runtime import RuntimeContext, RuntimeEngine

ARTIFACTS_DIR = Path("artifacts/v0.93")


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
    before_db_size_mb = round(db_path.stat().st_size / (1024 * 1024), 2)
    before_disk_free_gb = round(shutil.disk_usage(str(db_path.parent)).free / (1024 ** 3), 3)

    eng = RuntimeEngine(str(db_path))
    try:
        ctx = RuntimeContext(eng.store, "campaign-v093")
        total_contracts = len(eng.registry.descriptors())

        cov = eng.registry.invoke(
            "patrimony.complete_coverage_transform_v093.exec_v093",
            ctx,
            {"db_path": str(db_path), "batch_limit": 12000, "transform_limit": 400, "persist": True},
        )
        mut = eng.registry.invoke(
            "knowledge.mutual_seven_operational_v093.exec_v093",
            ctx,
            {"db_path": str(db_path), "persist": True},
        )
        ops = eng.registry.invoke(
            "interoperability.cross_version_operators_v093.exec_v093",
            ctx,
            {"db_path": str(db_path)},
        )
        gov = eng.registry.invoke(
            "governance.v093_epistemic_revision.exec_v093",
            ctx,
            {"db_path": str(db_path), "persist_manifest": True},
        )
    finally:
        eng.close()

    after_nodes, after_edges = _db_counts(db_path)
    after_db_size_mb = round(db_path.stat().st_size / (1024 * 1024), 2)
    after_disk_free_gb = round(shutil.disk_usage(str(db_path.parent)).free / (1024 ** 3), 3)
    ts = utc_now()

    _write_json(
        "UWG_V0.93_RECOVERED_PATRIMONY_COVERAGE_REPORT.json",
        {"version": "0.93", "timestamp": ts, **cov},
    )
    _write_json(
        "UWG_V0.93_SEVEN_KNOWLEDGE_CONSTRUCTIONS_EXPLOITATION_REPORT.json",
        {"version": "0.93", "timestamp": ts, **mut},
    )
    _write_json(
        "UWG_V0.93_ACTIVATION_NETWORK_EXPLOITATION_REPORT.json",
        {
            "version": "0.93",
            "timestamp": ts,
            "adaptive_and_deepening_bridges_reused": cov.get("adaptive_and_deepening_bridges_reused"),
            "internal_structure_relations_created": cov.get("internal_structure_relations_created"),
        },
    )
    _write_json(
        "UWG_V0.93_INTERNAL_STRUCTURE_COMPOSITION_REPORT.json",
        {
            "version": "0.93",
            "timestamp": ts,
            "internal_structure_relations_created": cov.get("internal_structure_relations_created"),
            "mutual_and_premise_edges_created": mut.get("mutual_and_premise_edges_created"),
        },
    )
    _write_json(
        "UWG_V0.93_ELEMENTARY_CAPABILITY_EXECUTION_REPORT.json",
        {"version": "0.93", "timestamp": ts, **ops},
    )
    _write_json(
        "UWG_V0.93_OPERATIONAL_MODEL_EXECUTION_REPORT.json",
        {
            "version": "0.93",
            "timestamp": ts,
            "operational_models_executed": mut.get("operational_models_executed"),
            "empirical_validation_claimed": mut.get("empirical_validation_claimed"),
            "brody_world_physics_rebuilt": mut.get("brody_world_physics_rebuilt"),
        },
    )
    _write_json(
        "UWG_V0.93_MULTIREPRESENTATIONAL_TRANSFORMATION_REPORT.json",
        {
            "version": "0.93",
            "timestamp": ts,
            "representations_15_active": 15,
            "dimensions_15_active": 15,
            "invented_coordinates_or_weights": mut.get("invented_coordinates_or_weights"),
        },
    )
    _write_json(
        "UWG_V0.93_METHOD_AND_PATH_REPORT.json",
        {
            "version": "0.93",
            "timestamp": ts,
            "founder_methods_active": 15,
            "operator_execution_traces": ops.get("operator_execution_traces"),
        },
    )
    _write_json(
        "UWG_V0.93_RECURSIVE_KNOWLEDGE_REPORT.json",
        {
            "version": "0.93",
            "timestamp": ts,
            "v092_constructions_exploited": mut.get("v092_constructions_exploited"),
            "new_v093_operational_nodes_created": mut.get("new_v093_operational_nodes_created"),
            "mutual_and_premise_edges_created": mut.get("mutual_and_premise_edges_created"),
        },
    )
    _write_json(
        "UWG_V0.93_CANONICAL_STORAGE_REPORT.json",
        {
            "version": "0.93",
            "timestamp": ts,
            "before_db_size_mb": before_db_size_mb,
            "after_db_size_mb": after_db_size_mb,
            "before_disk_free_gb": before_disk_free_gb,
            "after_disk_free_gb": after_disk_free_gb,
            **gov,
        },
    )
    _write_json(
        "UWG_V0.93_OPERATIONAL_KNOWLEDGE_CONVERGENCE_REPORT.json",
        {
            "version": "0.93",
            "timestamp": ts,
            "before": {"nodes": before_nodes, "relations": before_edges, "db_size_mb": before_db_size_mb, "disk_free_gb": before_disk_free_gb},
            "after": {"nodes": after_nodes, "relations": after_edges, "db_size_mb": after_db_size_mb, "disk_free_gb": after_disk_free_gb},
            "delta": {"nodes": after_nodes - before_nodes, "relations": after_edges - before_edges},
            "coverage": cov,
            "mutual_seven_operational": mut,
            "cross_version_operators": ops,
        },
    )
    _write_json(
        "UWG_V0.93_EXECUTION_RECEIPTS.json",
        {
            "version": "0.93",
            "timestamp": ts,
            "contracts_executed": [
                "patrimony.complete_coverage_transform_v093.exec_v093",
                "knowledge.mutual_seven_operational_v093.exec_v093",
                "interoperability.cross_version_operators_v093.exec_v093",
                "governance.v093_epistemic_revision.exec_v093",
            ],
            "receipts": {"cov": cov, "mut": mut, "ops": ops, "gov": gov},
        },
    )
    _write_json(
        "UWG_V0.93_CONSOLIDATION_QUEUE.json",
        {
            "version": "0.93",
            "timestamp": ts,
            "canonical_db_path": str(db_path),
            "cumulative_distinct_activated": cov.get("cumulative_distinct_activated"),
            "newly_activated_v093": cov.get("newly_activated_v093"),
            "internal_structure_relations_created": cov.get("internal_structure_relations_created"),
            "next_priority": "Continue differential reactivation, operational model confrontation, and cross-version compositions in V0.94",
        },
    )
    _write_json(
        "UWG_V0.93_FINAL_METRICS.json",
        {
            "version": "0.93",
            "timestamp": ts,
            "status": "IMPLEMENTED",
            "total_contracts": total_contracts,
            "canonical_nodes": after_nodes,
            "canonical_relations": after_edges,
            "delta_nodes_v093": after_nodes - before_nodes,
            "delta_relations_v093": after_edges - before_edges,
            "before_db_size_mb": before_db_size_mb,
            "after_db_size_mb": after_db_size_mb,
            "before_disk_free_gb": before_disk_free_gb,
            "after_disk_free_gb": after_disk_free_gb,
            "newly_activated_v093": cov.get("newly_activated_v093"),
            "cumulative_distinct_activated": cov.get("cumulative_distinct_activated"),
            "internal_structure_relations_created": cov.get("internal_structure_relations_created"),
            "new_v093_operational_nodes_created": mut.get("new_v093_operational_nodes_created"),
            "mutual_and_premise_edges_created": mut.get("mutual_and_premise_edges_created"),
            "synthetic_nodes_qualified": gov.get("synthetic_nodes_qualified"),
            "synthetic_dependent_edges_qualified": gov.get("synthetic_dependent_edges_qualified"),
            "kx108_authority_preserved": gov.get("kx108_authority_preserved"),
            "freeze": gov.get("freeze"),
            "release": gov.get("release"),
        },
    )
    print(
        f"V0.93 campaign complete: contracts={total_contracts}, "
        f"nodes={before_nodes}->{after_nodes} (+{after_nodes - before_nodes}), "
        f"edges={before_edges}->{after_edges} (+{after_edges - before_edges}), "
        f"db_mb={before_db_size_mb}->{after_db_size_mb}, free_gb={before_disk_free_gb}->{after_disk_free_gb}"
    )


if __name__ == "__main__":
    main()
