"""Execute UWG V0.92 Explanatory Synthesis, Deepening & Cross-Family Convergence on canonical DB."""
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

ARTIFACTS_DIR = Path("artifacts/v0.92")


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
        ctx = RuntimeContext(eng.store, "campaign-v092")
        total_contracts = len(eng.registry.descriptors())

        act = eng.registry.invoke(
            "patrimony.historical_deepen_activate_v092.exec_v092",
            ctx,
            {"db_path": str(db_path), "batch_limit": 5000, "deepen_limit": 300, "persist": True},
        )
        pipe = eng.registry.invoke(
            "interoperability.cross_family_pipeline_v092.exec_v092",
            ctx,
            {"db_path": str(db_path)},
        )
        syn = eng.registry.invoke(
            "knowledge.explanatory_synthesis_g123_v092.exec_v092",
            ctx,
            {"db_path": str(db_path), "persist": True},
        )
        gov = eng.registry.invoke(
            "governance.v092_epistemic_revision.exec_v092",
            ctx,
            {"db_path": str(db_path), "persist_manifest": True},
        )
    finally:
        eng.close()

    after_nodes, after_edges = _db_counts(db_path)
    ts = utc_now()

    _write_json(
        "UWG_V0.92_RECOVERED_PATRIMONY_COVERAGE_REPORT.json",
        {"version": "0.92", "timestamp": ts, **act},
    )
    _write_json(
        "UWG_V0.92_ELEMENTARY_CAPABILITY_EXECUTION_REPORT.json",
        {"version": "0.92", "timestamp": ts, **pipe},
    )
    _write_json(
        "UWG_V0.92_EXPLANATORY_SYNTHESIS_G123_REPORT.json",
        {"version": "0.92", "timestamp": ts, **syn},
    )
    _write_json(
        "UWG_V0.92_CANONICAL_STORAGE_REPORT.json",
        {"version": "0.92", "timestamp": ts, "canonical_db_size_mb": db_size_mb, **gov},
    )
    _write_json(
        "UWG_V0.92_EXECUTION_RECEIPTS.json",
        {
            "version": "0.92",
            "timestamp": ts,
            "contracts_executed": [
                "patrimony.historical_deepen_activate_v092.exec_v092",
                "interoperability.cross_family_pipeline_v092.exec_v092",
                "knowledge.explanatory_synthesis_g123_v092.exec_v092",
                "governance.v092_epistemic_revision.exec_v092",
            ],
            "receipts": {"act": act, "pipe": pipe, "syn": syn, "gov": gov},
        },
    )
    _write_json(
        "UWG_V0.92_CONSOLIDATION_QUEUE.json",
        {
            "version": "0.92",
            "timestamp": ts,
            "canonical_db_path": str(db_path),
            "cumulative_distinct_activated": act.get("cumulative_distinct_activated"),
            "newly_activated_v092": act.get("newly_activated_v092"),
            "existing_objects_deepened": act.get("existing_objects_deepened"),
            "next_priority": "Continue adaptive recovered patrimony activation, G1/G2/G3 operational model deepening, and cross-family pipelines in V0.93",
        },
    )
    _write_json(
        "UWG_V0.92_FINAL_METRICS.json",
        {
            "version": "0.92",
            "timestamp": ts,
            "status": "IMPLEMENTED",
            "total_contracts": total_contracts,
            "canonical_nodes": after_nodes,
            "canonical_relations": after_edges,
            "delta_nodes_v092": after_nodes - before_nodes,
            "delta_relations_v092": after_edges - before_edges,
            "newly_activated_v092": act.get("newly_activated_v092"),
            "existing_objects_deepened": act.get("existing_objects_deepened"),
            "cumulative_distinct_activated": act.get("cumulative_distinct_activated"),
            "new_v092_derived_nodes_created": syn.get("new_v092_derived_nodes_created"),
            "explanatory_synthesis_edges_created": syn.get("explanatory_synthesis_edges_created"),
            "synthetic_nodes_qualified": gov.get("synthetic_nodes_qualified"),
            "synthetic_dependent_edges_qualified": gov.get("synthetic_dependent_edges_qualified"),
            "kx108_authority_preserved": gov.get("kx108_authority_preserved"),
            "freeze": gov.get("freeze"),
            "release": gov.get("release"),
        },
    )
    print(
        f"V0.92 campaign complete: contracts={total_contracts}, "
        f"nodes={before_nodes}->{after_nodes} (+{after_nodes - before_nodes}), "
        f"edges={before_edges}->{after_edges} (+{after_edges - before_edges})"
    )


if __name__ == "__main__":
    main()
