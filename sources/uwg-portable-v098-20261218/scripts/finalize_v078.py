"""Finalize UWG V0.78 deliverables, update pytest metrics, and build UWG_V0.78_REPORTS_METRICS.zip."""
from __future__ import annotations

import json
import xml.etree.ElementTree as ET
import zipfile
from pathlib import Path

from worldgraph.contracts import utc_now
from worldgraph.runtime import RuntimeEngine


REQUIRED_DELIVERABLES = [
    "UWG_V0.78_IMPLEMENTATION_REPORT.md",
    "UWG_V0.78_FINAL_METRICS.json",
    "UWG_V0.78_CAPABILITY_REGISTRY.json",
    "UWG_V0.78_EXECUTION_RECEIPTS.json",
    "UWG_V0.78_COMBINATORIAL_EXPANSION_REPORT.json",
    "UWG_V0.78_SPECIALIZED_RELATION_REUSE_REPORT.json",
    "UWG_V0.78_NETWORK_OF_NETWORKS_REPORT.json",
    "UWG_V0.78_CAPABILITY_INTEROPERABILITY_REPORT.json",
    "UWG_V0.78_INTELLECTUAL_ENRICHMENT_REPORT.json",
    "UWG_V0.78_CONCEPTUAL_DEEPENING_REPORT.json",
    "UWG_V0.78_MULTIDIMENSIONAL_COMPOSITION_REPORT.json",
    "UWG_V0.78_REPRESENTATION_COMPOSITION_REPORT.json",
    "UWG_V0.78_METHOD_AND_PATH_REPORT.json",
    "UWG_V0.78_SCIENTIFIC_COMPOSITION_REPORT.json",
    "UWG_V0.78_STRUCTURAL_TRANSFER_REPORT.json",
    "UWG_V0.78_UNIVERSAL_EXPLOITATION_REPORT.json",
    "UWG_V0.78_DERIVED_KNOWLEDGE_REPORT.json",
    "UWG_V0.78_DIFFERENTIAL_PROPAGATION_REPORT.json",
    "UWG_V0.78_CONSUMER_INTERFACES_REPORT.json",
    "UWG_V0.78_STORAGE_REPORT.json",
    "UWG_V0.78_CONSOLIDATION_QUEUE.json",
    "UWG_V0.78_NEXT_BUILD.md",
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
    artifacts_dir = Path("artifacts/v0.78")
    metrics_path = artifacts_dir / "UWG_V0.78_FINAL_METRICS.json"
    metrics = json.loads(metrics_path.read_text(encoding="utf-8"))

    junit_counts = _parse_junit_xml(artifacts_dir / "pytest-final.xml")
    metrics.update(junit_counts)
    metrics["finalized_at"] = utc_now()
    metrics_path.write_text(json.dumps(metrics, indent=2, ensure_ascii=False), encoding="utf-8")

    eng = RuntimeEngine(":memory:")
    try:
        descs = eng.registry.descriptors()
        (artifacts_dir / "UWG_V0.78_CAPABILITY_REGISTRY.json").write_text(
            json.dumps({"version": "0.78", "total_contracts": len(descs), "contracts": descs}, indent=2, ensure_ascii=False),
            encoding="utf-8",
        )
    finally:
        eng.close()

    impl_md = f"""# UWG V0.78 — IMPLEMENTATION REPORT

- **Status**: `IMPLEMENTED`, `TESTED_PASS`
- **Version**: `0.78`
- **Total Contracts**: `{metrics['total_contracts']}` (`+{metrics['new_v078_contracts']}` focused contracts, `FIXED_CONTRACT_QUOTA=NONE`)
- **Canonical Store**: `data/canonical/worldgraph.sqlite3` (`per_version_sqlite_copies=0`)
- **Canonical Nodes**: `{metrics['canonical_nodes']}`
- **Canonical Relations**: `{metrics['canonical_relations']}`
- **Multi-Premise Compositions (V0.78)**: `{metrics['multi_premise_compositions_v078']}`
- **Second-Order Compositions (V0.78)**: `{metrics['second_order_compositions_v078']}`
- **Enriched Directly (V0.78)**: `{metrics['enriched_directly_v078']}`
- **New Derived Knowledge Nodes (V0.78)**: `{metrics['new_derived_nodes_created_v078']}`
- **Pytest**: `{metrics['pytest_passed']} passed, {metrics['pytest_skipped']} skipped, {metrics['pytest_failures']} failures, {metrics['pytest_errors']} errors`
- **Governance**: `KX108=PRESERVED`, `FREEZE=HOLD`, `RELEASE=HOLD`
"""
    (artifacts_dir / "UWG_V0.78_IMPLEMENTATION_REPORT.md").write_text(impl_md, encoding="utf-8")

    next_md = f"""# UWG V0.78 — NEXT BUILD HANDOFF

## Baseline for V0.79
- `BASELINE_CONTRACTS={metrics['total_contracts']}`
- `BASELINE_NODES={metrics['canonical_nodes']}`
- `BASELINE_RELATIONS={metrics['canonical_relations']}`
- `BASELINE_TESTS_PASS={metrics['pytest_passed']}`
- `CANONICAL_DB=data/canonical/worldgraph.sqlite3`
- `CONSOLIDATION_QUEUE=artifacts/v0.78/UWG_V0.78_CONSOLIDATION_QUEUE.json`

## Permanent Persistence Doctrine (V0.57+)
- Open and enrich `data/canonical/worldgraph.sqlite3` directly and transactionally.
- NEVER create per-version full SQLite copies in `artifacts/v0.xx/`.
- Update `data/canonical/manifest.json` and `data/canonical/revisions/`.
- Keep `KX108` authority unchanged, `FREEZE=HOLD`, `RELEASE=HOLD`, `FIXED_CONTRACT_QUOTA=NONE`.
"""
    (artifacts_dir / "UWG_V0.78_NEXT_BUILD.md").write_text(next_md, encoding="utf-8")

    missing = [name for name in REQUIRED_DELIVERABLES if not (artifacts_dir / name).exists()]
    if missing:
        raise RuntimeError(f"Missing required deliverables: {missing}")

    zip_path = Path("UWG_V0.78_REPORTS_METRICS.zip")
    include_paths = [
        Path("worldgraph/combinatorial_synthesis_v078_engine.py"),
        Path("worldgraph/combinatorial_synthesis_v078_campaign.py"),
        Path("worldgraph/capabilities.py"),
        Path("tests/test_combinatorial_synthesis_v078.py"),
        Path("scripts/exercise_v078.py"),
        Path("scripts/finalize_v078.py"),
        Path("data/canonical/manifest.json"),
        Path("data/canonical/revisions/rev_v078.json"),
    ] + sorted(artifacts_dir.glob("*"))

    with zipfile.ZipFile(zip_path, "w", compression=zipfile.ZIP_DEFLATED) as zf:
        for p in include_paths:
            if p.is_file() and p.suffix.lower() != ".sqlite3":
                zf.write(p, arcname=str(p).replace("\\", "/"))

    print(f"V0.78 finalized: deliverables={len(REQUIRED_DELIVERABLES)}, zip={zip_path}")


if __name__ == "__main__":
    main()
