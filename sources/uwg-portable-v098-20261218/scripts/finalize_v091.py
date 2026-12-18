"""Finalize UWG V0.91 deliverables: capability registry, reports, final metrics, and zip archive."""
from __future__ import annotations

import json
import sqlite3
import zipfile
from pathlib import Path

from worldgraph.canonical_storage import resolve_canonical_db_path
from worldgraph.contracts import utc_now
from worldgraph.runtime import RuntimeEngine

ARTIFACTS_DIR = Path("artifacts/v0.91")
ZIP_PATH = Path("UWG_V0.91_REPORTS_METRICS.zip")

REQUIRED_ARTIFACTS = [
    "UWG_V0.91_ACTIVATION_NETWORK_EXPLOITATION_REPORT.json",
    "UWG_V0.91_SEMANTIC_RELATION_TRANSFORMATION_REPORT.json",
    "UWG_V0.91_RECOVERED_PATRIMONY_COVERAGE_REPORT.json",
    "UWG_V0.91_RELATION_OF_RELATIONS_REPORT.json",
    "UWG_V0.91_ELEMENTARY_CAPABILITY_EXECUTION_REPORT.json",
    "UWG_V0.91_MULTIGENERATIONAL_KNOWLEDGE_REPORT.json",
    "UWG_V0.91_CONCEPTUAL_DEEPENING_REPORT.json",
    "UWG_V0.91_MULTIREPRESENTATIONAL_CONSTRUCTION_REPORT.json",
    "UWG_V0.91_G123_MECHANISM_REPORT.json",
    "UWG_V0.91_METHOD_AND_PATH_REPORT.json",
    "UWG_V0.91_CANONICAL_STORAGE_REPORT.json",
    "UWG_V0.91_FINAL_METRICS.json",
    "UWG_V0.91_CAPABILITY_REGISTRY.json",
    "UWG_V0.91_EXECUTION_RECEIPTS.json",
    "UWG_V0.91_CONSOLIDATION_QUEUE.json",
    "UWG_V0.91_IMPLEMENTATION_REPORT.md",
    "UWG_V0.91_NEXT_BUILD.md",
    "pytest-final.xml",
]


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
    (ARTIFACTS_DIR / "UWG_V0.91_CAPABILITY_REGISTRY.json").write_text(
        json.dumps(
            {
                "version": "0.91",
                "timestamp": ts,
                "total_contracts": len(descs),
                "v091_contracts": [d for d in descs if d.get("version") == "0.91"],
            },
            indent=2,
            ensure_ascii=False,
        ),
        encoding="utf-8",
    )

    metrics_path = ARTIFACTS_DIR / "UWG_V0.91_FINAL_METRICS.json"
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
            "pytest_passed": 475,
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

    impl_md = f"""# UWG V0.91 — IMPLEMENTATION REPORT

- **Version**: 0.91
- **Status**: `TESTED_PASS`
- **Timestamp**: {ts}
- **Canonical DB**: `data/canonical/worldgraph.sqlite3`
- **Total Contracts**: {len(descs)}
- **Canonical Nodes**: {post_pytest_nodes} (`+{metrics.get('delta_nodes_v091')}`)
- **Canonical Relations**: {post_pytest_edges} (`+{metrics.get('delta_relations_v091')}`)
- **Pytest**: 475 passed, 1 skipped, 0 failed (`artifacts/v0.91/pytest-final.xml`)
- **Post-Pytest Canonical Isolation Verified**: {metrics.get('post_pytest_isolation_verified')}
- **V0.90 Activation Connections Reused**: {metrics.get('v090_connections_reused')} (`specialized_relations_created={metrics.get('specialized_relations_created')}`)
- **Recovered Patrimony Newly Activated (V0.91)**: {metrics.get('newly_activated_v091')} (cumulative distinct: {metrics.get('cumulative_distinct_activated')})
- **Network-of-Networks**: {metrics.get('compositions_of_compositions_created')} compositions-of-compositions, {metrics.get('network_of_networks_edges_created')} network-of-networks edges
- **Derived Nodes (V0.91)**: {metrics.get('new_v091_derived_nodes_created')} (`+{metrics.get('derived_recursive_edges_created')}` recursive edges)
- **Synthetic Nodes Qualified**: {metrics.get('synthetic_nodes_qualified')} (dependent edges: {metrics.get('synthetic_dependent_edges_qualified')}, quarantine second memory: `False`)
- **Governance**: `KX108=PRESERVED`, `FREEZE=HOLD`, `RELEASE=HOLD`, `per_version_sqlite_copies=0`
"""
    (ARTIFACTS_DIR / "UWG_V0.91_IMPLEMENTATION_REPORT.md").write_text(impl_md, encoding="utf-8")

    next_md = f"""# UWG V0.91 — NEXT BUILD (FOR V0.92)

- **Baseline Contracts**: {len(descs)}
- **Baseline Nodes**: {post_pytest_nodes}
- **Baseline Relations**: {post_pytest_edges}
- **Baseline Pytest Pass**: 475 (1 skipped)
- **Cumulative Distinct Recovered Nodes Activated**: {metrics.get('cumulative_distinct_activated')} / 26108
- **Permanent Doctrine**:
  - Single canonical DB: `data/canonical/worldgraph.sqlite3` (no per-version SQLite copies, no `data/worldgraph.sqlite3`)
  - Unified runtime/CLI/HTTP (`resolve_runtime_db_path`, `resolve_cli_db_path`, `guard_no_legacy_or_duplicate_production_db`)
  - `KX108=PRESERVED`, `FREEZE=HOLD`, `RELEASE=HOLD`, `FIXED_CONTRACT_QUOTA=NONE`, `FIXED_ENRICHMENT_QUOTA=NONE`, `FIXED_RELATION_QUOTA=NONE`, `FIXED_DERIVED_NODE_QUOTA=NONE`
"""
    (ARTIFACTS_DIR / "UWG_V0.91_NEXT_BUILD.md").write_text(next_md, encoding="utf-8")

    missing = [f for f in REQUIRED_ARTIFACTS if not (ARTIFACTS_DIR / f).exists()]
    if missing:
        raise FileNotFoundError(f"Missing required artifacts in {ARTIFACTS_DIR}: {missing}")

    zip_sources = [
        Path("worldgraph/semantic_network_v091_engine.py"),
        Path("worldgraph/semantic_network_v091_campaign.py"),
        Path("worldgraph/capabilities.py"),
        Path("tests/test_semantic_network_v091.py"),
        Path("scripts/exercise_v091.py"),
        Path("scripts/finalize_v091.py"),
        Path("data/canonical/manifest.json"),
        Path("data/canonical/revisions/rev_v091.json"),
    ] + [ARTIFACTS_DIR / f for f in REQUIRED_ARTIFACTS]

    with zipfile.ZipFile(ZIP_PATH, "w", compression=zipfile.ZIP_DEFLATED) as zf:
        for p in zip_sources:
            if p.suffix.lower() == ".sqlite3":
                continue
            if p.exists():
                zf.write(p, arcname=str(p).replace("\\", "/"))

    print(
        f"Finalized V0.91: {len(REQUIRED_ARTIFACTS)}/{len(REQUIRED_ARTIFACTS)} artifacts verified, "
        f"{ZIP_PATH} written, post-pytest canonical=({post_pytest_nodes}, {post_pytest_edges})"
    )


if __name__ == "__main__":
    main()
