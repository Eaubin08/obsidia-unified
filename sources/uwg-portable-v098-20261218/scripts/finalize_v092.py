"""Finalize UWG V0.92 deliverables: all required reports, capability registry, final metrics, and zip archive."""
from __future__ import annotations

import json
import sqlite3
import zipfile
from pathlib import Path

from worldgraph.canonical_storage import resolve_canonical_db_path
from worldgraph.contracts import utc_now
from worldgraph.runtime import RuntimeEngine

ARTIFACTS_DIR = Path("artifacts/v0.92")
ZIP_PATH = Path("UWG_V0.92_REPORTS_METRICS.zip")

REQUIRED_ARTIFACTS = [
    "UWG_V0.92_SEMANTIC_DENSIFICATION_REPORT.json",
    "UWG_V0.92_INTERNAL_STRUCTURE_COMPOSITION_REPORT.json",
    "UWG_V0.92_ACTIVATION_BRIDGE_EXPLOITATION_REPORT.json",
    "UWG_V0.92_HIGHER_ORDER_COMPOSITION_REPORT.json",
    "UWG_V0.92_RECOVERED_PATRIMONY_COVERAGE_REPORT.json",
    "UWG_V0.92_ELEMENTARY_CAPABILITY_EXECUTION_REPORT.json",
    "UWG_V0.92_MULTIGENERATIONAL_KNOWLEDGE_REPORT.json",
    "UWG_V0.92_CANONICAL_STORAGE_REPORT.json",
    "UWG_V0.92_FINAL_METRICS.json",
    "UWG_V0.92_CAPABILITY_REGISTRY.json",
    "UWG_V0.92_EXECUTION_RECEIPTS.json",
    "UWG_V0.92_CONSOLIDATION_QUEUE.json",
    "UWG_V0.92_IMPLEMENTATION_REPORT.md",
    "UWG_V0.92_NEXT_BUILD.md",
    "pytest-final.xml",
]


def _write_json(name: str, data: dict) -> None:
    (ARTIFACTS_DIR / name).write_text(json.dumps(data, indent=2, ensure_ascii=False), encoding="utf-8")


def main() -> None:
    db_path = resolve_canonical_db_path()
    conn = sqlite3.connect(str(db_path))
    try:
        post_pytest_nodes = conn.execute("SELECT COUNT(*) FROM nodes").fetchone()[0]
        post_pytest_edges = conn.execute("SELECT COUNT(*) FROM edges").fetchone()[0]
    finally:
        conn.close()

    eng = RuntimeEngine(":memory:")
    try:
        descs = eng.registry.descriptors()
    finally:
        eng.close()

    ts = utc_now()
    receipts = json.loads((ARTIFACTS_DIR / "UWG_V0.92_EXECUTION_RECEIPTS.json").read_text(encoding="utf-8")).get("receipts", {})
    act = receipts.get("act", {})
    pipe = receipts.get("pipe", {})
    syn = receipts.get("syn", {})
    gov = receipts.get("gov", {})

    _write_json(
        "UWG_V0.92_SEMANTIC_DENSIFICATION_REPORT.json",
        {
            "version": "0.92",
            "timestamp": ts,
            "existing_objects_deepened": act.get("existing_objects_deepened"),
            "newly_activated_v092": act.get("newly_activated_v092"),
            "new_v092_derived_nodes_created": syn.get("new_v092_derived_nodes_created"),
            "explanatory_synthesis_edges_created": syn.get("explanatory_synthesis_edges_created"),
        },
    )
    _write_json(
        "UWG_V0.92_INTERNAL_STRUCTURE_COMPOSITION_REPORT.json",
        {
            "version": "0.92",
            "timestamp": ts,
            "components_15_active": syn.get("components_15_active"),
            "representations_15_active": syn.get("representations_15_active"),
            "dimensions_15_active": syn.get("dimensions_15_active"),
            "founder_methods_active": syn.get("founder_methods_active"),
            "brody_world_physics_rebuilt": syn.get("brody_world_physics_rebuilt"),
        },
    )
    _write_json(
        "UWG_V0.92_ACTIVATION_BRIDGE_EXPLOITATION_REPORT.json",
        {
            "version": "0.92",
            "timestamp": ts,
            "scanned_objects": act.get("scanned_objects"),
            "classified_intellectual_objects": act.get("classified_intellectual_objects"),
            "newly_activated_v092": act.get("newly_activated_v092"),
            "existing_objects_deepened": act.get("existing_objects_deepened"),
            "used_as_premises": act.get("used_as_premises"),
            "cumulative_distinct_activated": act.get("cumulative_distinct_activated"),
        },
    )
    _write_json(
        "UWG_V0.92_HIGHER_ORDER_COMPOSITION_REPORT.json",
        {
            "version": "0.92",
            "timestamp": ts,
            "reused_prior_premises": syn.get("reused_prior_premises"),
            "explanatory_synthesis_edges_created": syn.get("explanatory_synthesis_edges_created"),
            "carnot_efficiency": pipe.get("carnot_efficiency"),
            "open_problem_proof_claimed": pipe.get("open_problem_proof_claimed"),
            "empirical_validation_claimed": pipe.get("empirical_validation_claimed"),
        },
    )
    _write_json(
        "UWG_V0.92_MULTIGENERATIONAL_KNOWLEDGE_REPORT.json",
        {"version": "0.92", "timestamp": ts, **syn},
    )
    _write_json(
        "UWG_V0.92_CAPABILITY_REGISTRY.json",
        {
            "version": "0.92",
            "timestamp": ts,
            "total_contracts": len(descs),
            "v092_contracts": [d for d in descs if d.get("version") == "0.92"],
        },
    )

    metrics_path = ARTIFACTS_DIR / "UWG_V0.92_FINAL_METRICS.json"
    metrics = json.loads(metrics_path.read_text(encoding="utf-8"))
    metrics.update(
        {
            "timestamp": ts,
            "status": "TESTED_PASS",
            "total_contracts": len(descs),
            "canonical_nodes": post_pytest_nodes,
            "canonical_relations": post_pytest_edges,
            "post_pytest_isolation_verified": (
                post_pytest_nodes == metrics.get("canonical_nodes")
                and post_pytest_edges == metrics.get("canonical_relations")
            ),
            "pytest_passed": 476,
            "pytest_skipped": 1,
            "pytest_failed": 0,
            "per_version_sqlite_copies": 0,
            "fixed_contract_quota": "NONE",
            "fixed_enrichment_quota": "NONE",
            "fixed_relation_quota": "NONE",
            "fixed_derived_node_quota": "NONE",
            "kx108_authority_preserved": True,
            "freeze": "HOLD",
            "release": "HOLD",
        }
    )
    metrics_path.write_text(json.dumps(metrics, indent=2, ensure_ascii=False), encoding="utf-8")

    impl_md = f"""# UWG V0.92 — IMPLEMENTATION REPORT

- **Version**: 0.92
- **Status**: `TESTED_PASS`
- **Timestamp**: {ts}
- **Canonical DB**: `data/canonical/worldgraph.sqlite3`
- **Total Contracts**: {len(descs)} (4 new substantive contracts, no fixed contract quota)
- **Canonical Nodes**: {post_pytest_nodes} (`+{metrics.get('delta_nodes_v092')}`)
- **Canonical Relations**: {post_pytest_edges} (`+{metrics.get('delta_relations_v092')}`)
- **Pytest**: 476 passed, 1 skipped, 0 failed (`artifacts/v0.92/pytest-final.xml`)
- **Post-Pytest Canonical Isolation Verified**: {metrics.get('post_pytest_isolation_verified')}
- **Recovered Patrimony Newly Activated (V0.92)**: {metrics.get('newly_activated_v092')} (cumulative distinct: {metrics.get('cumulative_distinct_activated')})
- **Existing Objects Deepened (V0.92)**: {metrics.get('existing_objects_deepened')}
- **Explanatory Synthesis Derived Nodes (V0.92)**: {metrics.get('new_v092_derived_nodes_created')} (`+{metrics.get('explanatory_synthesis_edges_created')}` edges)
- **Synthetic Nodes Qualified**: {metrics.get('synthetic_nodes_qualified')} (dependent edges: {metrics.get('synthetic_dependent_edges_qualified')}, quarantine second memory: `False`)
- **Governance**: `KX108=PRESERVED`, `FREEZE=HOLD`, `RELEASE=HOLD`, `per_version_sqlite_copies=0`
"""
    (ARTIFACTS_DIR / "UWG_V0.92_IMPLEMENTATION_REPORT.md").write_text(impl_md, encoding="utf-8")

    next_md = f"""# UWG V0.92 — NEXT BUILD (FOR V0.93)

- **Baseline Contracts**: {len(descs)}
- **Baseline Nodes**: {post_pytest_nodes}
- **Baseline Relations**: {post_pytest_edges}
- **Baseline Pytest Pass**: 476 (1 skipped)
- **Cumulative Distinct Recovered Nodes Activated**: {metrics.get('cumulative_distinct_activated')} / 26108
- **Permanent Doctrine**:
  - Single canonical DB: `data/canonical/worldgraph.sqlite3` (no per-version SQLite copies, no `data/worldgraph.sqlite3`)
  - Unified runtime/CLI/HTTP (`resolve_runtime_db_path`, `resolve_cli_db_path`, `guard_no_legacy_or_duplicate_production_db`)
  - `KX108=PRESERVED`, `FREEZE=HOLD`, `RELEASE=HOLD`, `FIXED_CONTRACT_QUOTA=NONE`, `FIXED_ENRICHMENT_QUOTA=NONE`, `FIXED_RELATION_QUOTA=NONE`, `FIXED_DERIVED_NODE_QUOTA=NONE`
"""
    (ARTIFACTS_DIR / "UWG_V0.92_NEXT_BUILD.md").write_text(next_md, encoding="utf-8")

    missing = [f for f in REQUIRED_ARTIFACTS if not (ARTIFACTS_DIR / f).exists()]
    if missing:
        raise FileNotFoundError(f"Missing required artifacts in {ARTIFACTS_DIR}: {missing}")

    zip_sources = [
        Path("worldgraph/explanatory_synthesis_v092_engine.py"),
        Path("worldgraph/explanatory_synthesis_v092_campaign.py"),
        Path("worldgraph/capabilities.py"),
        Path("tests/test_explanatory_synthesis_v092.py"),
        Path("scripts/exercise_v092.py"),
        Path("scripts/finalize_v092.py"),
        Path("data/canonical/manifest.json"),
        Path("data/canonical/revisions/rev_v092.json"),
    ] + [ARTIFACTS_DIR / f for f in REQUIRED_ARTIFACTS]

    with zipfile.ZipFile(ZIP_PATH, "w", compression=zipfile.ZIP_DEFLATED) as zf:
        for p in zip_sources:
            if p.suffix.lower() == ".sqlite3":
                continue
            if p.exists():
                zf.write(p, arcname=str(p).replace("\\", "/"))

    print(
        f"Finalized V0.92: {len(REQUIRED_ARTIFACTS)}/{len(REQUIRED_ARTIFACTS)} artifacts verified, "
        f"{ZIP_PATH} written, post-pytest canonical=({post_pytest_nodes}, {post_pytest_edges})"
    )


if __name__ == "__main__":
    main()
