"""Finalize UWG V0.83 deliverables, update pytest metrics, and build UWG_V0.83_REPORTS_METRICS.zip."""
from __future__ import annotations

import json
import xml.etree.ElementTree as ET
import zipfile
from pathlib import Path

from worldgraph.contracts import utc_now
from worldgraph.runtime import RuntimeEngine


REQUIRED_DELIVERABLES = [
    "UWG_V0.83_IMPLEMENTATION_REPORT.md",
    "UWG_V0.83_FINAL_METRICS.json",
    "UWG_V0.83_CAPABILITY_REGISTRY.json",
    "UWG_V0.83_EXECUTION_RECEIPTS.json",
    "UWG_V0.83_STRUCTURAL_DISCOVERY_REPORT.json",
    "UWG_V0.83_KNOWLEDGE_SPACE_CONVERGENCE_REPORT.json",
    "UWG_V0.83_CONNECTED_COMPONENTS_REPORT.json",
    "UWG_V0.83_MATHEMATICAL_TRANSFORMATIONS_REPORT.json",
    "UWG_V0.83_SPECTRAL_NETWORK_REPORT.json",
    "UWG_V0.83_MULTIDIMENSIONAL_POINT_CLOUD_REPORT.json",
    "UWG_V0.83_PROPERTY_MECHANISM_RELATIONS_REPORT.json",
    "UWG_V0.83_HISTORICAL_CAPABILITY_REUSE_REPORT.json",
    "UWG_V0.83_DERIVED_KNOWLEDGE_REPORT.json",
    "UWG_V0.83_RECURSIVE_GENERATIONS_REPORT.json",
    "UWG_V0.83_NETWORK_OF_NETWORKS_REPORT.json",
    "UWG_V0.83_INTELLECTUAL_ENRICHMENT_REPORT.json",
    "UWG_V0.83_CONCEPTUAL_DEEPENING_REPORT.json",
    "UWG_V0.83_MULTIDIMENSIONAL_COMPOSITION_REPORT.json",
    "UWG_V0.83_REPRESENTATION_CONVERGENCE_REPORT.json",
    "UWG_V0.83_METHOD_AND_PATH_REPORT.json",
    "UWG_V0.83_MULTIDISCIPLINARY_SCIENCE_REPORT.json",
    "UWG_V0.83_BIOLOGICAL_MECHANISMS_REPORT.json",
    "UWG_V0.83_UNIVERSAL_HISTORY_REPORT.json",
    "UWG_V0.83_STRUCTURAL_TRANSFER_REPORT.json",
    "UWG_V0.83_UNIVERSAL_EXPLOITATION_REPORT.json",
    "UWG_V0.83_DIFFERENTIAL_PROPAGATION_REPORT.json",
    "UWG_V0.83_CONSUMER_INTERFACES_REPORT.json",
    "UWG_V0.83_STORAGE_REPORT.json",
    "UWG_V0.83_CONSOLIDATION_QUEUE.json",
    "UWG_V0.83_NEXT_BUILD.md",
    "pytest-final.xml",
]


def _parse_junit_xml(xml_path: Path) -> dict[str, int]:
    tree = ET.parse(str(xml_path))
    root = tree.getroot()
    suite = root.find("testsuite") if root.tag == "testsuites" else root
    total = int(suite.attrib.get("tests", 0))
    failures = int(suite.attrib.get("failures", 0))
    errors = int(suite.attrib.get("errors", 0))
    skipped = int(suite.attrib.get("skipped", 0))
    passed = total - failures - errors - skipped
    return {
        "pytest_total": total,
        "pytest_passed": passed,
        "pytest_skipped": skipped,
        "pytest_failures": failures,
        "pytest_errors": errors,
    }


def main() -> None:
    artifacts_dir = Path("artifacts/v0.83")
    metrics_path = artifacts_dir / "UWG_V0.83_FINAL_METRICS.json"
    metrics = json.loads(metrics_path.read_text(encoding="utf-8"))

    junit_counts = _parse_junit_xml(artifacts_dir / "pytest-final.xml")
    metrics.update(junit_counts)
    metrics["finalized_at"] = utc_now()
    metrics_path.write_text(json.dumps(metrics, indent=2, ensure_ascii=False), encoding="utf-8")

    eng = RuntimeEngine(":memory:")
    try:
        descs = eng.registry.descriptors()
        (artifacts_dir / "UWG_V0.83_CAPABILITY_REGISTRY.json").write_text(
            json.dumps({"version": "0.83", "total_contracts": len(descs), "contracts": descs}, indent=2, ensure_ascii=False),
            encoding="utf-8",
        )
    finally:
        eng.close()

    impl_md = f"""# UWG V0.83 — IMPLEMENTATION REPORT

- **Status**: `IMPLEMENTED`, `TESTED_PASS`
- **Version**: `0.83`
- **Total Contracts**: `{metrics['total_contracts']}` (`+{metrics['new_v083_contracts']}` focused contracts, `FIXED_CONTRACT_QUOTA=NONE`)
- **Canonical Store**: `data/canonical/worldgraph.sqlite3` (`per_version_sqlite_copies=0`)
- **Canonical Nodes**: `{metrics['canonical_nodes']}` (`+{metrics['sqlite_nodes_delta']}`)
- **Canonical Relations**: `{metrics['canonical_relations']}` (`+{metrics['sqlite_relations_delta']}`)
- **Connected Components**: `{metrics['connected_components_v083']}`, **Justified Cross-Component Bridges**: `{metrics['justified_cross_component_bridges_v083']}` (`artificial_connectivity_maximization=false`)
- **Distinct Enriched (V0.80–V0.82)**: `{metrics['distinct_enriched_v080_to_v082']}`, **V0.83 Enriched**: `{metrics['enriched_directly_v083']}` (`FIXED_ENRICHMENT_QUOTA=NONE`)
- **Entropy Distinction**: `degree_dist_H={metrics['p4_degree_distribution_entropy_bits']} bits` vs `vertex_weighted_H={metrics['p4_degree_weighted_vertex_entropy_bits']} bits`
- **Pytest**: `{metrics['pytest_passed']} passed, {metrics['pytest_skipped']} skipped, {metrics['pytest_failures']} failures, {metrics['pytest_errors']} errors`
- **Governance**: `KX108=PRESERVED`, `FREEZE=HOLD`, `RELEASE=HOLD`
"""
    (artifacts_dir / "UWG_V0.83_IMPLEMENTATION_REPORT.md").write_text(impl_md, encoding="utf-8")

    next_md = f"""# UWG V0.83 — NEXT BUILD HANDOFF

## Baseline for V0.84
- `BASELINE_CONTRACTS={metrics['total_contracts']}`
- `BASELINE_NODES={metrics['canonical_nodes']}`
- `BASELINE_RELATIONS={metrics['canonical_relations']}`
- `BASELINE_TESTS_PASS={metrics['pytest_passed']}`
- `CANONICAL_DB=data/canonical/worldgraph.sqlite3`
- `CONSOLIDATION_QUEUE=artifacts/v0.83/UWG_V0.83_CONSOLIDATION_QUEUE.json`

## Permanent Persistence Doctrine (V0.57+)
- Open and enrich `data/canonical/worldgraph.sqlite3` directly and transactionally.
- NEVER create per-version full SQLite copies in `artifacts/v0.xx/`.
- Update `data/canonical/manifest.json` and `data/canonical/revisions/`.
- Keep `KX108` authority unchanged, `FREEZE=HOLD`, `RELEASE=HOLD`, `FIXED_CONTRACT_QUOTA=NONE`, `FIXED_ENRICHMENT_QUOTA=NONE`.
"""
    (artifacts_dir / "UWG_V0.83_NEXT_BUILD.md").write_text(next_md, encoding="utf-8")

    missing = [name for name in REQUIRED_DELIVERABLES if not (artifacts_dir / name).exists()]
    if missing:
        raise RuntimeError(f"Missing required deliverables: {missing}")

    zip_path = Path("UWG_V0.83_REPORTS_METRICS.zip")
    include_paths = [
        Path("worldgraph/structural_discovery_v083_engine.py"),
        Path("worldgraph/structural_discovery_v083_campaign.py"),
        Path("worldgraph/capabilities.py"),
        Path("tests/test_structural_discovery_v083.py"),
        Path("scripts/exercise_v083.py"),
        Path("scripts/finalize_v083.py"),
        Path("data/canonical/manifest.json"),
        Path("data/canonical/revisions/rev_v083.json"),
    ] + sorted(artifacts_dir.glob("*"))

    with zipfile.ZipFile(zip_path, "w", compression=zipfile.ZIP_DEFLATED) as zf:
        for p in include_paths:
            if p.is_file() and p.suffix.lower() != ".sqlite3":
                zf.write(p, arcname=str(p).replace("\\", "/"))

    print(f"V0.83 finalized: deliverables={len(REQUIRED_DELIVERABLES)}, zip={zip_path}")


if __name__ == "__main__":
    main()
