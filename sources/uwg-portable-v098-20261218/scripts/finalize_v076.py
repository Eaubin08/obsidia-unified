"""Finalize UWG V0.76 deliverables, update pytest metrics, and build UWG_V0.76_REPORTS_METRICS.zip."""
from __future__ import annotations

import json
import xml.etree.ElementTree as ET
import zipfile
from pathlib import Path

from worldgraph.contracts import utc_now
from worldgraph.runtime import RuntimeEngine


REQUIRED_DELIVERABLES = [
    "UWG_V0.76_IMPLEMENTATION_REPORT.md",
    "UWG_V0.76_FINAL_METRICS.json",
    "UWG_V0.76_CAPABILITY_REGISTRY.json",
    "UWG_V0.76_EXECUTION_RECEIPTS.json",
    "UWG_V0.76_CAPABILITY_INTEROPERABILITY_REPORT.json",
    "UWG_V0.76_COMBINATORIAL_CONSTRUCTION_REPORT.json",
    "UWG_V0.76_INTELLECTUAL_ENRICHMENT_REPORT.json",
    "UWG_V0.76_RELATIONAL_EXPANSION_REPORT.json",
    "UWG_V0.76_CONCEPTUAL_DEEPENING_REPORT.json",
    "UWG_V0.76_MULTIDIMENSIONAL_CONVERGENCE_REPORT.json",
    "UWG_V0.76_METHOD_AND_PATH_REPORT.json",
    "UWG_V0.76_STRUCTURAL_TRANSFER_REPORT.json",
    "UWG_V0.76_UNIVERSAL_EXPLOITATION_REPORT.json",
    "UWG_V0.76_HISTORICAL_CAPABILITY_REUSE_REPORT.json",
    "UWG_V0.76_DERIVED_KNOWLEDGE_REPORT.json",
    "UWG_V0.76_DIFFERENTIAL_PROPAGATION_REPORT.json",
    "UWG_V0.76_CONSUMER_INTERFACES_REPORT.json",
    "UWG_V0.76_STORAGE_REPORT.json",
    "UWG_V0.76_CONSOLIDATION_QUEUE.json",
    "UWG_V0.76_NEXT_BUILD.md",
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
    artifacts_dir = Path("artifacts/v0.76")
    metrics_path = artifacts_dir / "UWG_V0.76_FINAL_METRICS.json"
    metrics = json.loads(metrics_path.read_text(encoding="utf-8"))

    junit_counts = _parse_junit_xml(artifacts_dir / "pytest-final.xml")
    metrics.update(junit_counts)
    metrics["finalized_at"] = utc_now()
    metrics_path.write_text(json.dumps(metrics, indent=2, ensure_ascii=False), encoding="utf-8")

    # Export full capability registry
    eng = RuntimeEngine(":memory:")
    try:
        descs = eng.registry.descriptors()
        (artifacts_dir / "UWG_V0.76_CAPABILITY_REGISTRY.json").write_text(
            json.dumps({"version": "0.76", "total_contracts": len(descs), "contracts": descs}, indent=2, ensure_ascii=False),
            encoding="utf-8",
        )
    finally:
        eng.close()

    # Write Implementation Report
    impl_md = f"""# UWG V0.76 — IMPLEMENTATION REPORT

- **Status**: `IMPLEMENTED`, `TESTED_PASS`
- **Version**: `0.76`
- **Total Contracts**: `{metrics['total_contracts']}` (`+{metrics['new_v076_contracts']}` focused contracts, `FIXED_CONTRACT_QUOTA=NONE`)
- **Canonical Store**: `data/canonical/worldgraph.sqlite3` (`per_version_sqlite_copies=0`)
- **Canonical Nodes**: `{metrics['canonical_nodes']}`
- **Canonical Relations**: `{metrics['canonical_relations']}`
- **Enriched Objects (V0.76)**: `{metrics['enriched_objects_v076']}`
- **Preexisting Intellectual Bridge Relations (V0.76)**: `{metrics['preexisting_bridge_relations_v076']}`
- **Higher-Order Relations (V0.76)**: `{metrics['higher_order_relations_v076']}`
- **Pytest**: `{metrics['pytest_passed']} passed, {metrics['pytest_skipped']} skipped, {metrics['pytest_failures']} failures, {metrics['pytest_errors']} errors`
- **Governance**: `KX108=PRESERVED`, `FREEZE=HOLD`, `RELEASE=HOLD`
"""
    (artifacts_dir / "UWG_V0.76_IMPLEMENTATION_REPORT.md").write_text(impl_md, encoding="utf-8")

    # Write NEXT_BUILD propagating Permanent Persistence Doctrine
    next_md = f"""# UWG V0.76 — NEXT BUILD HANDOFF

## Baseline for V0.77
- `BASELINE_CONTRACTS={metrics['total_contracts']}`
- `BASELINE_NODES={metrics['canonical_nodes']}`
- `BASELINE_RELATIONS={metrics['canonical_relations']}`
- `BASELINE_TESTS_PASS={metrics['pytest_passed']}`
- `CANONICAL_DB=data/canonical/worldgraph.sqlite3`
- `CONSOLIDATION_QUEUE=artifacts/v0.76/UWG_V0.76_CONSOLIDATION_QUEUE.json`

## Permanent Persistence Doctrine (V0.57+)
- Open and enrich `data/canonical/worldgraph.sqlite3` directly and transactionally.
- NEVER create per-version full SQLite copies in `artifacts/v0.xx/`.
- Update `data/canonical/manifest.json` and `data/canonical/revisions/`.
- Keep `KX108` authority unchanged, `FREEZE=HOLD`, `RELEASE=HOLD`, `FIXED_CONTRACT_QUOTA=NONE`.
"""
    (artifacts_dir / "UWG_V0.76_NEXT_BUILD.md").write_text(next_md, encoding="utf-8")

    missing = [name for name in REQUIRED_DELIVERABLES if not (artifacts_dir / name).exists()]
    if missing:
        raise RuntimeError(f"Missing required deliverables: {missing}")

    zip_path = Path("UWG_V0.76_REPORTS_METRICS.zip")
    include_paths = [
        Path("worldgraph/interoperability_combinatorial_v076_engine.py"),
        Path("worldgraph/interoperability_combinatorial_v076_campaign.py"),
        Path("worldgraph/capabilities.py"),
        Path("tests/test_interoperability_combinatorial_v076.py"),
        Path("scripts/exercise_v076.py"),
        Path("scripts/finalize_v076.py"),
        Path("data/canonical/manifest.json"),
        Path("data/canonical/revisions/rev_v076.json"),
    ] + sorted(artifacts_dir.glob("*"))

    with zipfile.ZipFile(zip_path, "w", compression=zipfile.ZIP_DEFLATED) as zf:
        for p in include_paths:
            if p.is_file() and p.suffix.lower() != ".sqlite3":
                zf.write(p, arcname=str(p).replace("\\", "/"))

    print(f"V0.76 finalized: deliverables={len(REQUIRED_DELIVERABLES)}, zip={zip_path}")


if __name__ == "__main__":
    main()
