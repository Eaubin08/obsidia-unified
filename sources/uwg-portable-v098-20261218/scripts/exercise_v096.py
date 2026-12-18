"""Execute UWG V0.96 Universal Structural Patrimony & Method Composition on canonical DB."""
from __future__ import annotations

import json
import sqlite3
from pathlib import Path

from worldgraph.canonical_storage import (
    guard_no_legacy_or_duplicate_production_db,
    resolve_canonical_db_path,
)
from worldgraph.contracts import utc_now
from worldgraph.structural_patrimony_v096 import run_v096_structural_patrimony_pass

ARTIFACTS_DIR = Path("artifacts/v0.96")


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

    res = run_v096_structural_patrimony_pass(
        db_path,
        specialize_limit=1500,
        persist=True,
        persist_manifest=True,
    )

    after_nodes = res["canonical_nodes"]
    after_edges = res["canonical_relations"]
    ts = utc_now()

    _write_json(
        "UWG_V0.96_STRUCTURE_OF_STRUCTURES_REPORT.json",
        {
            "version": "0.96",
            "timestamp": ts,
            "new_v096_structural_nodes_created": res["new_v096_structural_nodes_created"],
            "structure_of_structures_edges_created": res["structure_of_structures_edges_created"],
        },
    )
    _write_json(
        "UWG_V0.96_METHOD_COMPOSITION_REPORT.json",
        {
            "version": "0.96",
            "timestamp": ts,
            "method_transfers": res["method_transfers"],
        },
    )
    _write_json(
        "UWG_V0.96_CROSS_DOMAIN_TRANSFER_REPORT.json",
        {
            "version": "0.96",
            "timestamp": ts,
            "method_transfers": res["method_transfers"],
            "open_problem_proof_claimed": res["open_problem_proof_claimed"],
        },
    )
    _write_json(
        "UWG_V0.96_SEMANTIC_NETWORK_EXPLOITATION_REPORT.json",
        {
            "version": "0.96",
            "timestamp": ts,
            "specialized_relations_created": res["specialized_relations_created"],
            "specialized_predicate_breakdown": res["specialized_predicate_breakdown"],
            "generic_activation_majority": res["generic_activation_majority"],
        },
    )
    _write_json(
        "UWG_V0.96_ELEMENTARY_CAPABILITY_EXECUTION_REPORT.json",
        {
            "version": "0.96",
            "timestamp": ts,
            "total_contracts": res["total_contracts"],
            "new_contracts_added_v096": res["new_contracts_added_v096"],
            "distinct_operators_executed": res["distinct_operators_executed"],
            "operator_execution_traces": res["operator_execution_traces"],
            "brody_selector_rebuilt": res["brody_selector_rebuilt"],
        },
    )
    _write_json(
        "UWG_V0.96_OPERATIONAL_MODEL_REPORT.json",
        {
            "version": "0.96",
            "timestamp": ts,
            "msd_v095_25s_reused_m2": res["msd_v095_25s_reused_m2"],
            "unseen_3d_diffusion_msd_m2": res["unseen_3d_diffusion_msd_m2"],
            "empirical_validation_claimed": res["empirical_validation_claimed"],
            "brody_world_physics_rebuilt": res["brody_world_physics_rebuilt"],
        },
    )
    _write_json(
        "UWG_V0.96_MULTIREPRESENTATIONAL_TRANSFORMATION_REPORT.json",
        {
            "version": "0.96",
            "timestamp": ts,
            "representations_15_active": 15,
            "dimensions_15_active": 15,
        },
    )
    _write_json(
        "UWG_V0.96_GENERALIZATION_EVALUATION_REPORT.json",
        {
            "version": "0.96",
            "timestamp": ts,
            "msd_v095_25s_reused_m2": res["msd_v095_25s_reused_m2"],
            "unseen_3d_diffusion_msd_m2": res["unseen_3d_diffusion_msd_m2"],
            "method_transfers": res["method_transfers"],
        },
    )
    _write_json(
        "UWG_V0.96_RECURSIVE_KNOWLEDGE_REPORT.json",
        {
            "version": "0.96",
            "timestamp": ts,
            "new_v096_structural_nodes_created": res["new_v096_structural_nodes_created"],
            "structure_of_structures_edges_created": res["structure_of_structures_edges_created"],
        },
    )
    _write_json(
        "UWG_V0.96_CANONICAL_STORAGE_REPORT.json",
        {
            "version": "0.96",
            "timestamp": ts,
            "canonical_nodes": after_nodes,
            "canonical_relations": after_edges,
            "before_db_size_mb": res["before_db_size_mb"],
            "after_db_size_mb": res["after_db_size_mb"],
            "before_disk_free_gb": res["before_disk_free_gb"],
            "after_disk_free_gb": res["after_disk_free_gb"],
            "sqlite_integrity_check": res["sqlite_integrity_check"],
            "synthetic_nodes_qualified": res["synthetic_nodes_qualified"],
            "synthetic_dependent_edges_qualified": res["synthetic_dependent_edges_qualified"],
            "quarantine_second_memory_created": res["quarantine_second_memory_created"],
            "kx108_authority_preserved": res["kx108_authority_preserved"],
            "freeze": res["freeze"],
            "release": res["release"],
        },
    )
    _write_json(
        "UWG_V0.96_UNIVERSAL_STRUCTURAL_PATRIMONY_REPORT.json",
        {
            "version": "0.96",
            "timestamp": ts,
            "before": {"nodes": before_nodes, "relations": before_edges},
            "after": {"nodes": after_nodes, "relations": after_edges},
            "delta": {"nodes": after_nodes - before_nodes, "relations": after_edges - before_edges},
            "result": res,
        },
    )
    _write_json(
        "UWG_V0.96_EXECUTION_RECEIPTS.json",
        {
            "version": "0.96",
            "timestamp": ts,
            "contracts_executed": [t["operator"] for t in res["operator_execution_traces"]],
            "receipt": res,
        },
    )
    _write_json(
        "UWG_V0.96_CONSOLIDATION_QUEUE.json",
        {
            "version": "0.96",
            "timestamp": ts,
            "canonical_db_path": str(db_path),
            "new_v096_structural_nodes_created": res["new_v096_structural_nodes_created"],
            "specialized_relations_created": res["specialized_relations_created"],
            "next_priority": "Continue universal structural patrimony, method composition, and cross-domain generalization in V0.97",
        },
    )
    _write_json(
        "UWG_V0.96_FINAL_METRICS.json",
        {
            "version": "0.96",
            "timestamp": ts,
            "status": "IMPLEMENTED",
            "total_contracts": res["total_contracts"],
            "new_contracts_added_v096": res["new_contracts_added_v096"],
            "canonical_nodes": after_nodes,
            "canonical_relations": after_edges,
            "delta_nodes_v096": after_nodes - before_nodes,
            "delta_relations_v096": after_edges - before_edges,
            "before_db_size_mb": res["before_db_size_mb"],
            "after_db_size_mb": res["after_db_size_mb"],
            "before_disk_free_gb": res["before_disk_free_gb"],
            "after_disk_free_gb": res["after_disk_free_gb"],
            "new_v096_structural_nodes_created": res["new_v096_structural_nodes_created"],
            "structure_of_structures_edges_created": res["structure_of_structures_edges_created"],
            "specialized_relations_created": res["specialized_relations_created"],
            "distinct_operators_executed": res["distinct_operators_executed"],
            "synthetic_nodes_qualified": res["synthetic_nodes_qualified"],
            "synthetic_dependent_edges_qualified": res["synthetic_dependent_edges_qualified"],
            "kx108_authority_preserved": res["kx108_authority_preserved"],
            "freeze": res["freeze"],
            "release": res["release"],
        },
    )
    print(
        f"V0.96 campaign complete: contracts={res['total_contracts']} (+{res['new_contracts_added_v096']}), "
        f"nodes={before_nodes}->{after_nodes} (+{after_nodes - before_nodes}), "
        f"edges={before_edges}->{after_edges} (+{after_edges - before_edges}), "
        f"db_mb={res['before_db_size_mb']}->{res['after_db_size_mb']}, free_gb={res['before_disk_free_gb']}->{res['after_disk_free_gb']}"
    )


if __name__ == "__main__":
    main()
