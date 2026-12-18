"""Execute UWG V0.94 Integral Patrimony Exploitation & Operational Model Composition on canonical DB."""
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

ARTIFACTS_DIR = Path("artifacts/v0.94")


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
        ctx = RuntimeContext(eng.store, "campaign-v094")
        total_contracts = len(eng.registry.descriptors())

        rec = eng.registry.invoke(
            "patrimony.reconcile_and_specialize_v094.exec_v094",
            ctx,
            {"db_path": str(db_path), "specialize_limit": 500, "persist": True},
        )
        dyn = eng.registry.invoke(
            "model.dynamical_coupling_v094.exec_v094",
            ctx,
            {"db_path": str(db_path), "persist": True},
        )
        gov = eng.registry.invoke(
            "governance.v094_epistemic_revision.exec_v094",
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
        "UWG_V0.94_RECOVERED_COVERAGE_RECONCILIATION_REPORT.json",
        {"version": "0.94", "timestamp": ts, **rec.get("reconciliation", {})},
    )
    _write_json(
        "UWG_V0.94_ACTIVATION_NETWORK_EXPLOITATION_REPORT.json",
        {
            "version": "0.94",
            "timestamp": ts,
            "activation_bridges_reused": rec.get("activation_bridges_reused"),
            "specialized_relations_created": rec.get("specialized_relations_created"),
            "specialized_predicate_breakdown": rec.get("specialized_predicate_breakdown"),
            "generic_activation_majority": rec.get("generic_activation_majority"),
        },
    )
    _write_json(
        "UWG_V0.94_OPERATIONAL_MODEL_COMPOSITION_REPORT.json",
        {
            "version": "0.94",
            "timestamp": ts,
            "v093_models_reused": dyn.get("v093_models_reused"),
            "new_v094_model_nodes_created": dyn.get("new_v094_model_nodes_created"),
            "model_composition_edges_created": dyn.get("model_composition_edges_created"),
            "coupled_arrhenius_growth_rate": dyn.get("coupled_arrhenius_growth_rate"),
            "empirical_validation_claimed": dyn.get("empirical_validation_claimed"),
            "brody_world_physics_rebuilt": dyn.get("brody_world_physics_rebuilt"),
        },
    )
    _write_json(
        "UWG_V0.94_DYNAMIC_SYSTEMS_CONVERGENCE_REPORT.json",
        {
            "version": "0.94",
            "timestamp": ts,
            "coupled_arrhenius_growth_rate": dyn.get("coupled_arrhenius_growth_rate"),
            "linearization_residual_at_2d": dyn.get("linearization_residual_at_2d"),
            "global_equivalence_claimed": dyn.get("global_equivalence_claimed"),
        },
    )
    _write_json(
        "UWG_V0.94_INTERNAL_STRUCTURE_COMPOSITION_REPORT.json",
        {
            "version": "0.94",
            "timestamp": ts,
            "specialized_relations_created": rec.get("specialized_relations_created"),
            "model_composition_edges_created": dyn.get("model_composition_edges_created"),
        },
    )
    _write_json(
        "UWG_V0.94_ELEMENTARY_CAPABILITY_EXECUTION_REPORT.json",
        {
            "version": "0.94",
            "timestamp": ts,
            "total_registered_contracts": total_contracts,
            "distinct_operators_executed": dyn.get("distinct_operators_executed"),
            "operator_execution_traces": dyn.get("operator_execution_traces"),
            "brody_selector_rebuilt": dyn.get("brody_selector_rebuilt"),
        },
    )
    _write_json(
        "UWG_V0.94_MULTIREPRESENTATIONAL_TRANSFORMATION_REPORT.json",
        {
            "version": "0.94",
            "timestamp": ts,
            "representations_15_active": 15,
            "dimensions_15_active": 15,
        },
    )
    _write_json(
        "UWG_V0.94_METHOD_AND_PATH_REPORT.json",
        {
            "version": "0.94",
            "timestamp": ts,
            "founder_methods_active": 15,
            "operator_execution_traces": dyn.get("operator_execution_traces"),
        },
    )
    _write_json(
        "UWG_V0.94_RECURSIVE_KNOWLEDGE_REPORT.json",
        {
            "version": "0.94",
            "timestamp": ts,
            "v093_models_reused": dyn.get("v093_models_reused"),
            "new_v094_model_nodes_created": dyn.get("new_v094_model_nodes_created"),
            "model_composition_edges_created": dyn.get("model_composition_edges_created"),
        },
    )
    _write_json(
        "UWG_V0.94_CANONICAL_STORAGE_REPORT.json",
        {
            "version": "0.94",
            "timestamp": ts,
            "before_db_size_mb": before_db_size_mb,
            "after_db_size_mb": after_db_size_mb,
            "before_disk_free_gb": before_disk_free_gb,
            "after_disk_free_gb": after_disk_free_gb,
            **gov,
        },
    )
    _write_json(
        "UWG_V0.94_INTEGRAL_PATRIMONY_EXPLOITATION_REPORT.json",
        {
            "version": "0.94",
            "timestamp": ts,
            "before": {"nodes": before_nodes, "relations": before_edges, "db_size_mb": before_db_size_mb, "disk_free_gb": before_disk_free_gb},
            "after": {"nodes": after_nodes, "relations": after_edges, "db_size_mb": after_db_size_mb, "disk_free_gb": after_disk_free_gb},
            "delta": {"nodes": after_nodes - before_nodes, "relations": after_edges - before_edges},
            "reconcile_and_specialize": rec,
            "dynamical_coupling": dyn,
        },
    )
    _write_json(
        "UWG_V0.94_EXECUTION_RECEIPTS.json",
        {
            "version": "0.94",
            "timestamp": ts,
            "contracts_executed": [
                "patrimony.reconcile_and_specialize_v094.exec_v094",
                "model.dynamical_coupling_v094.exec_v094",
                "governance.v094_epistemic_revision.exec_v094",
            ],
            "receipts": {"rec": rec, "dyn": dyn, "gov": gov},
        },
    )
    _write_json(
        "UWG_V0.94_CONSOLIDATION_QUEUE.json",
        {
            "version": "0.94",
            "timestamp": ts,
            "canonical_db_path": str(db_path),
            "distinct_source_ids_activated": rec.get("reconciliation", {}).get("distinct_source_ids_activated"),
            "specialized_relations_created": rec.get("specialized_relations_created"),
            "new_v094_model_nodes_created": dyn.get("new_v094_model_nodes_created"),
            "next_priority": "Continue integral patrimony exploitation, dynamical model confrontation, and semantic specialization in V0.95",
        },
    )
    _write_json(
        "UWG_V0.94_FINAL_METRICS.json",
        {
            "version": "0.94",
            "timestamp": ts,
            "status": "IMPLEMENTED",
            "total_contracts": total_contracts,
            "canonical_nodes": after_nodes,
            "canonical_relations": after_edges,
            "delta_nodes_v094": after_nodes - before_nodes,
            "delta_relations_v094": after_edges - before_edges,
            "before_db_size_mb": before_db_size_mb,
            "after_db_size_mb": after_db_size_mb,
            "before_disk_free_gb": before_disk_free_gb,
            "after_disk_free_gb": after_disk_free_gb,
            "distinct_source_ids_activated": rec.get("reconciliation", {}).get("distinct_source_ids_activated"),
            "distinct_union_endpoints": rec.get("reconciliation", {}).get("distinct_union_endpoints"),
            "specialized_relations_created": rec.get("specialized_relations_created"),
            "new_v094_model_nodes_created": dyn.get("new_v094_model_nodes_created"),
            "model_composition_edges_created": dyn.get("model_composition_edges_created"),
            "synthetic_nodes_qualified": gov.get("synthetic_nodes_qualified"),
            "synthetic_dependent_edges_qualified": gov.get("synthetic_dependent_edges_qualified"),
            "kx108_authority_preserved": gov.get("kx108_authority_preserved"),
            "freeze": gov.get("freeze"),
            "release": gov.get("release"),
        },
    )
    print(
        f"V0.94 campaign complete: contracts={total_contracts}, "
        f"nodes={before_nodes}->{after_nodes} (+{after_nodes - before_nodes}), "
        f"edges={before_edges}->{after_edges} (+{after_edges - before_edges}), "
        f"db_mb={before_db_size_mb}->{after_db_size_mb}, free_gb={before_disk_free_gb}->{after_disk_free_gb}"
    )


if __name__ == "__main__":
    main()
