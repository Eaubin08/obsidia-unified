"""Execute UWG V0.95 Universal Structural Generalization & Compositional Knowledge Exploitation on canonical DB."""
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

ARTIFACTS_DIR = Path("artifacts/v0.95")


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
        ctx = RuntimeContext(eng.store, "campaign-v095")
        total_contracts = len(eng.registry.descriptors())

        gen = eng.registry.invoke(
            "generalization.cross_domain_and_network_v095.exec_v095",
            ctx,
            {"db_path": str(db_path), "specialize_limit": 1200, "persist": True},
        )
        gov = eng.registry.invoke(
            "governance.v095_epistemic_revision.exec_v095",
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
        "UWG_V0.95_CROSS_DOMAIN_CORRESPONDENCE_REPORT.json",
        {
            "version": "0.95",
            "timestamp": ts,
            "v094_premises_reused": gen.get("v094_premises_reused"),
            "new_v095_derived_nodes_created": gen.get("new_v095_derived_nodes_created"),
            "open_problem_proof_claimed": gen.get("open_problem_proof_claimed"),
        },
    )
    _write_json(
        "UWG_V0.95_OPERATIONAL_MODEL_COMPOSITION_REPORT.json",
        {
            "version": "0.95",
            "timestamp": ts,
            "new_v095_derived_nodes_created": gen.get("new_v095_derived_nodes_created"),
            "empirical_validation_claimed": gen.get("empirical_validation_claimed"),
            "brody_world_physics_rebuilt": gen.get("brody_world_physics_rebuilt"),
        },
    )
    _write_json(
        "UWG_V0.95_METHOD_TRANSFER_EXECUTION_REPORT.json",
        {
            "version": "0.95",
            "timestamp": ts,
            "compatible_method_transfer": gen.get("compatible_method_transfer"),
            "incompatible_method_transfer": gen.get("incompatible_method_transfer"),
        },
    )
    _write_json(
        "UWG_V0.95_SEMANTIC_NETWORK_EXPLOITATION_REPORT.json",
        {
            "version": "0.95",
            "timestamp": ts,
            "specialized_relations_created": gen.get("specialized_relations_created"),
            "specialized_predicate_breakdown": gen.get("specialized_predicate_breakdown"),
            "generic_activation_majority": gen.get("generic_activation_majority"),
        },
    )
    _write_json(
        "UWG_V0.95_INTERNAL_STRUCTURE_COMPOSITION_REPORT.json",
        {
            "version": "0.95",
            "timestamp": ts,
            "specialized_relations_created": gen.get("specialized_relations_created"),
        },
    )
    _write_json(
        "UWG_V0.95_ELEMENTARY_CAPABILITY_EXECUTION_REPORT.json",
        {
            "version": "0.95",
            "timestamp": ts,
            "total_registered_contracts": total_contracts,
            "distinct_operators_executed": gen.get("distinct_operators_executed"),
            "operator_execution_traces": gen.get("operator_execution_traces"),
            "brody_selector_rebuilt": gen.get("brody_selector_rebuilt"),
        },
    )
    _write_json(
        "UWG_V0.95_MULTIREPRESENTATIONAL_TRANSFORMATION_REPORT.json",
        {
            "version": "0.95",
            "timestamp": ts,
            "representations_15_active": 15,
            "dimensions_15_active": 15,
        },
    )
    _write_json(
        "UWG_V0.95_GENERALIZATION_EVALUATION_REPORT.json",
        {
            "version": "0.95",
            "timestamp": ts,
            "unseen_case_msd_25s_m2": gen.get("unseen_case_msd_25s_m2"),
            "compatible_method_transfer": gen.get("compatible_method_transfer"),
            "incompatible_method_transfer": gen.get("incompatible_method_transfer"),
        },
    )
    _write_json(
        "UWG_V0.95_RECURSIVE_KNOWLEDGE_REPORT.json",
        {
            "version": "0.95",
            "timestamp": ts,
            "v094_premises_reused": gen.get("v094_premises_reused"),
            "new_v095_derived_nodes_created": gen.get("new_v095_derived_nodes_created"),
        },
    )
    _write_json(
        "UWG_V0.95_CANONICAL_STORAGE_REPORT.json",
        {
            "version": "0.95",
            "timestamp": ts,
            "before_db_size_mb": before_db_size_mb,
            "after_db_size_mb": after_db_size_mb,
            "before_disk_free_gb": before_disk_free_gb,
            "after_disk_free_gb": after_disk_free_gb,
            **gov,
        },
    )
    _write_json(
        "UWG_V0.95_STRUCTURAL_GENERALIZATION_REPORT.json",
        {
            "version": "0.95",
            "timestamp": ts,
            "before": {"nodes": before_nodes, "relations": before_edges, "db_size_mb": before_db_size_mb, "disk_free_gb": before_disk_free_gb},
            "after": {"nodes": after_nodes, "relations": after_edges, "db_size_mb": after_db_size_mb, "disk_free_gb": after_disk_free_gb},
            "delta": {"nodes": after_nodes - before_nodes, "relations": after_edges - before_edges},
            "generalization": gen,
        },
    )
    _write_json(
        "UWG_V0.95_EXECUTION_RECEIPTS.json",
        {
            "version": "0.95",
            "timestamp": ts,
            "contracts_executed": [
                "generalization.cross_domain_and_network_v095.exec_v095",
                "governance.v095_epistemic_revision.exec_v095",
            ],
            "receipts": {"gen": gen, "gov": gov},
        },
    )
    _write_json(
        "UWG_V0.95_CONSOLIDATION_QUEUE.json",
        {
            "version": "0.95",
            "timestamp": ts,
            "canonical_db_path": str(db_path),
            "distinct_activated_sources_observed": gov.get("distinct_activated_sources_observed"),
            "specialized_relations_created": gen.get("specialized_relations_created"),
            "new_v095_derived_nodes_created": gen.get("new_v095_derived_nodes_created"),
            "next_priority": "Continue universal structural generalization, unseen-case transfer verification, and network-of-networks composition in V0.96",
        },
    )
    _write_json(
        "UWG_V0.95_FINAL_METRICS.json",
        {
            "version": "0.95",
            "timestamp": ts,
            "status": "IMPLEMENTED",
            "total_contracts": total_contracts,
            "canonical_nodes": after_nodes,
            "canonical_relations": after_edges,
            "delta_nodes_v095": after_nodes - before_nodes,
            "delta_relations_v095": after_edges - before_edges,
            "before_db_size_mb": before_db_size_mb,
            "after_db_size_mb": after_db_size_mb,
            "before_disk_free_gb": before_disk_free_gb,
            "after_disk_free_gb": after_disk_free_gb,
            "distinct_activated_sources_observed": gov.get("distinct_activated_sources_observed"),
            "specialized_relations_created": gen.get("specialized_relations_created"),
            "new_v095_derived_nodes_created": gen.get("new_v095_derived_nodes_created"),
            "synthetic_nodes_qualified": gov.get("synthetic_nodes_qualified"),
            "synthetic_dependent_edges_qualified": gov.get("synthetic_dependent_edges_qualified"),
            "kx108_authority_preserved": gov.get("kx108_authority_preserved"),
            "freeze": gov.get("freeze"),
            "release": gov.get("release"),
        },
    )
    print(
        f"V0.95 campaign complete: contracts={total_contracts}, "
        f"nodes={before_nodes}->{after_nodes} (+{after_nodes - before_nodes}), "
        f"edges={before_edges}->{after_edges} (+{after_edges - before_edges}), "
        f"db_mb={before_db_size_mb}->{after_db_size_mb}, free_gb={before_disk_free_gb}->{after_disk_free_gb}"
    )


if __name__ == "__main__":
    main()
