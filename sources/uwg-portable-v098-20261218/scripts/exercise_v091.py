"""Execute UWG V0.91 Massive Semantic Network Transformation & Recursive Knowledge Construction on canonical DB."""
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

ARTIFACTS_DIR = Path("artifacts/v0.91")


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
        ctx = RuntimeContext(eng.store, "campaign-v091")
        total_contracts = len(eng.registry.descriptors())

        act = eng.registry.invoke(
            "patrimony.activation_network_transform_v091.exec_v091",
            ctx,
            {"db_path": str(db_path), "batch_limit": 6000, "transform_limit": 400, "persist": True},
        )
        net = eng.registry.invoke(
            "relation.network_of_networks_v091.exec_v091",
            ctx,
            {"db_path": str(db_path), "persist": True, "max_compositions": 180},
        )
        pipe = eng.registry.invoke(
            "interoperability.elementary_pipeline_v091.exec_v091",
            ctx,
            {"db_path": str(db_path)},
        )
        rec = eng.registry.invoke(
            "knowledge.recursive_g123_repres_v091.exec_v091",
            ctx,
            {"db_path": str(db_path), "persist": True},
        )
        sci = eng.registry.invoke(
            "science.bio_history_interdisciplinary_v091.exec_v091",
            ctx,
            {"db_path": str(db_path)},
        )
        gov = eng.registry.invoke(
            "governance.v091_epistemic_revision.exec_v091",
            ctx,
            {"db_path": str(db_path), "persist_manifest": True},
        )
    finally:
        eng.close()

    after_nodes, after_edges = _db_counts(db_path)
    ts = utc_now()

    _write_json(
        "UWG_V0.91_ACTIVATION_NETWORK_EXPLOITATION_REPORT.json",
        {
            "version": "0.91",
            "timestamp": ts,
            "v090_connections_reused": act.get("v090_connections_reused"),
            "technical_connections": act.get("technical_connections"),
            "documentary_connections": act.get("documentary_connections"),
            "intellectual_specializable_connections": act.get("intellectual_specializable_connections"),
            "specialized_relations_created": act.get("specialized_relations_created"),
            "specialized_breakdown": act.get("specialized_breakdown"),
        },
    )
    _write_json(
        "UWG_V0.91_SEMANTIC_RELATION_TRANSFORMATION_REPORT.json",
        {
            "version": "0.91",
            "timestamp": ts,
            "specialized_relations_created": act.get("specialized_relations_created"),
            "specialized_breakdown": act.get("specialized_breakdown"),
            "compositions_of_compositions_created": net.get("compositions_of_compositions_created"),
            "network_of_networks_edges_created": net.get("network_of_networks_edges_created"),
        },
    )
    _write_json(
        "UWG_V0.91_RECOVERED_PATRIMONY_COVERAGE_REPORT.json",
        {
            "version": "0.91",
            "timestamp": ts,
            "scanned_nodes": act.get("scanned_nodes"),
            "excluded_synthetic_test_rows": act.get("excluded_synthetic_test_rows"),
            "newly_activated_v091": act.get("newly_activated_v091"),
            "cumulative_distinct_activated": act.get("cumulative_distinct_activated"),
        },
    )
    _write_json(
        "UWG_V0.91_RELATION_OF_RELATIONS_REPORT.json",
        {"version": "0.91", "timestamp": ts, **net},
    )
    _write_json(
        "UWG_V0.91_ELEMENTARY_CAPABILITY_EXECUTION_REPORT.json",
        {"version": "0.91", "timestamp": ts, **pipe},
    )
    _write_json(
        "UWG_V0.91_MULTIGENERATIONAL_KNOWLEDGE_REPORT.json",
        {"version": "0.91", "timestamp": ts, **rec},
    )
    _write_json(
        "UWG_V0.91_CONCEPTUAL_DEEPENING_REPORT.json",
        {
            "version": "0.91",
            "timestamp": ts,
            "components_15_active": rec.get("components_15_active"),
            "new_v091_derived_nodes_created": rec.get("new_v091_derived_nodes_created"),
            "brody_world_physics_rebuilt": rec.get("brody_world_physics_rebuilt"),
        },
    )
    _write_json(
        "UWG_V0.91_MULTIREPRESENTATIONAL_CONSTRUCTION_REPORT.json",
        {
            "version": "0.91",
            "timestamp": ts,
            "representations_15_active": rec.get("representations_15_active"),
            "dimensions_15_active": rec.get("dimensions_15_active"),
            "invented_coordinates_or_weights": rec.get("invented_coordinates_or_weights"),
        },
    )
    _write_json(
        "UWG_V0.91_G123_MECHANISM_REPORT.json",
        {
            "version": "0.91",
            "timestamp": ts,
            "new_v091_derived_nodes_created": rec.get("new_v091_derived_nodes_created"),
            "derived_recursive_edges_created": rec.get("derived_recursive_edges_created"),
            "brody_world_physics_rebuilt": rec.get("brody_world_physics_rebuilt"),
        },
    )
    _write_json(
        "UWG_V0.91_METHOD_AND_PATH_REPORT.json",
        {
            "version": "0.91",
            "timestamp": ts,
            "founder_methods_active": rec.get("founder_methods_active"),
            "founder_methods_redefined": rec.get("founder_methods_redefined"),
            "interdisciplinary_science": sci,
        },
    )
    _write_json(
        "UWG_V0.91_CANONICAL_STORAGE_REPORT.json",
        {
            "version": "0.91",
            "timestamp": ts,
            "canonical_db_size_mb": db_size_mb,
            **gov,
        },
    )
    _write_json(
        "UWG_V0.91_EXECUTION_RECEIPTS.json",
        {
            "version": "0.91",
            "timestamp": ts,
            "contracts_executed": [
                "patrimony.activation_network_transform_v091.exec_v091",
                "relation.network_of_networks_v091.exec_v091",
                "interoperability.elementary_pipeline_v091.exec_v091",
                "knowledge.recursive_g123_repres_v091.exec_v091",
                "science.bio_history_interdisciplinary_v091.exec_v091",
                "governance.v091_epistemic_revision.exec_v091",
            ],
            "receipts": {
                "act": act,
                "net": net,
                "pipe": pipe,
                "rec": rec,
                "sci": sci,
                "gov": gov,
            },
        },
    )
    _write_json(
        "UWG_V0.91_CONSOLIDATION_QUEUE.json",
        {
            "version": "0.91",
            "timestamp": ts,
            "canonical_db_path": str(db_path),
            "cumulative_distinct_activated": act.get("cumulative_distinct_activated"),
            "newly_activated_v091": act.get("newly_activated_v091"),
            "specialized_relations_created": act.get("specialized_relations_created"),
            "next_priority": "Continue semantic transformation of remaining activation bridges and recursive network-of-networks composition in V0.92",
        },
    )
    _write_json(
        "UWG_V0.91_FINAL_METRICS.json",
        {
            "version": "0.91",
            "timestamp": ts,
            "status": "IMPLEMENTED",
            "total_contracts": total_contracts,
            "canonical_nodes": after_nodes,
            "canonical_relations": after_edges,
            "delta_nodes_v091": after_nodes - before_nodes,
            "delta_relations_v091": after_edges - before_edges,
            "v090_connections_reused": act.get("v090_connections_reused"),
            "specialized_relations_created": act.get("specialized_relations_created"),
            "newly_activated_v091": act.get("newly_activated_v091"),
            "cumulative_distinct_activated": act.get("cumulative_distinct_activated"),
            "compositions_of_compositions_created": net.get("compositions_of_compositions_created"),
            "network_of_networks_edges_created": net.get("network_of_networks_edges_created"),
            "new_v091_derived_nodes_created": rec.get("new_v091_derived_nodes_created"),
            "derived_recursive_edges_created": rec.get("derived_recursive_edges_created"),
            "synthetic_nodes_qualified": gov.get("synthetic_nodes_qualified"),
            "synthetic_dependent_edges_qualified": gov.get("synthetic_dependent_edges_qualified"),
            "kx108_authority_preserved": gov.get("kx108_authority_preserved"),
            "freeze": gov.get("freeze"),
            "release": gov.get("release"),
        },
    )
    print(
        f"V0.91 campaign complete: contracts={total_contracts}, "
        f"nodes={before_nodes}->{after_nodes} (+{after_nodes - before_nodes}), "
        f"edges={before_edges}->{after_edges} (+{after_edges - before_edges})"
    )


if __name__ == "__main__":
    main()
