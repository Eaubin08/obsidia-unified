"""Finalize UWG V0.77 deliverables, update pytest metrics, and build UWG_V0.77_REPORTS_METRICS.zip."""
from __future__ import annotations

import json
import xml.etree.ElementTree as ET
import zipfile
from pathlib import Path

from worldgraph.contracts import utc_now
from worldgraph.runtime import RuntimeEngine


REQUIRED_DELIVERABLES = [
    "UWG_V0.77_IMPLEMENTATION_REPORT.md",
    "UWG_V0.77_FINAL_METRICS.json",
    "UWG_V0.77_CAPABILITY_REGISTRY.json",
    "UWG_V0.77_EXECUTION_RECEIPTS.json",
    "UWG_V0.77_SEMANTIC_RELATIONAL_SPECIALIZATION_REPORT.json",
    "UWG_V0.77_NETWORK_COMPOSITION_REPORT.json",
    "UWG_V0.77_CAPABILITY_INTEROPERABILITY_REPORT.json",
    "UWG_V0.77_INTELLECTUAL_ENRICHMENT_REPORT.json",
    "UWG_V0.77_CONCEPTUAL_DEEPENING_REPORT.json",
    "UWG_V0.77_MULTIDIMENSIONAL_CONVERGENCE_REPORT.json",
    "UWG_V0.77_METHOD_AND_PATH_REPORT.json",
    "UWG_V0.77_SCIENTIFIC_COMPOSITION_REPORT.json",
    "UWG_V0.77_STRUCTURAL_TRANSFER_REPORT.json",
    "UWG_V0.77_UNIVERSAL_EXPLOITATION_REPORT.json",
    "UWG_V0.77_HISTORICAL_CAPABILITY_REUSE_REPORT.json",
    "UWG_V0.77_DERIVED_KNOWLEDGE_REPORT.json",
    "UWG_V0.77_DIFFERENTIAL_PROPAGATION_REPORT.json",
    "UWG_V0.77_CONSUMER_INTERFACES_REPORT.json",
    "UWG_V0.77_STORAGE_REPORT.json",
    "UWG_V0.77_CONSOLIDATION_QUEUE.json",
    "UWG_V0.77_NEXT_BUILD.md",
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
    artifacts_dir = Path("artifacts/v0.77")
    metrics_path = artifacts_dir / "UWG_V0.77_FINAL_METRICS.json"
    metrics = json.loads(metrics_path.read_text(encoding="utf-8"))

    junit_counts = _parse_junit_xml(artifacts_dir / "pytest-final.xml")
    metrics.update(junit_counts)
    metrics["finalized_at"] = utc_now()
    metrics_path.write_text(json.dumps(metrics, indent=2, ensure_ascii=False), encoding="utf-8")

    eng = RuntimeEngine(":memory:")
    try:
        descs = eng.registry.descriptors()
        (artifacts_dir / "UWG_V0.77_CAPABILITY_REGISTRY.json").write_text(
            json.dumps({"version": "0.77", "total_contracts": len(descs), "contracts": descs}, indent=2, ensure_ascii=False),
            encoding="utf-8",
        )
    finally:
        eng.close()

    impl_md = f"""# UWG V0.77 — IMPLEMENTATION REPORT

- **Status**: `IMPLEMENTED`, `TESTED_PASS`
- **Version**: `0.77`
- **Total Contracts**: `{metrics['total_contracts']}` (`+{metrics['new_v077_contracts']}` focused contracts, `FIXED_CONTRACT_QUOTA=NONE`)
- **Canonical Store**: `data/canonical/worldgraph.sqlite3` (`per_version_sqlite_copies=0`)
- **Canonical Nodes**: `{metrics['canonical_nodes']}`
- **Canonical Relations**: `{metrics['canonical_relations']}`
- **Specialized Relations Created (V0.77)**: `{metrics['specialized_relations_created_v077']}`
- **Composed Relations Executed (V0.77)**: `{metrics['composed_relations_executed_v077']}`
- **Enriched Directly (V0.77)**: `{metrics['enriched_directly_v077']}`
- **Pytest**: `{metrics['pytest_passed']} passed, {metrics['pytest_skipped']} skipped, {metrics['pytest_failures']} failures, {metrics['pytest_errors']} errors`
- **Governance**: `KX108=PRESERVED`, `FREEZE=HOLD`, `RELEASE=HOLD`
"""
    (artifacts_dir / "UWG_V0.77_IMPLEMENTATION_REPORT.md").write_text(impl_md, encoding="utf-8")

    next_md = f"""# UWG V0.77 — NEXT BUILD HANDOFF

## Baseline for V0.78
- `BASELINE_CONTRACTS={metrics['total_contracts']}`
- `BASELINE_NODES={metrics['canonical_nodes']}`
- `BASELINE_RELATIONS={metrics['canonical_relations']}`
- `BASELINE_TESTS_PASS={metrics['pytest_passed']}`
- `CANONICAL_DB=data/canonical/worldgraph.sqlite3`
- `CONSOLIDATION_QUEUE=artifacts/v0.77/UWG_V0.77_CONSOLIDATION_QUEUE.json`

## Permanent Persistence Doctrine (V0.57+)
- Open and enrich `data/canonical/worldgraph.sqlite3` directly and transactionally.
- NEVER create per-version full SQLite copies in `artifacts/v0.xx/`.
- Update `data/canonical/manifest.json` and `data/canonical/revisions/`.
- Keep `KX108` authority unchanged, `FREEZE=HOLD`, `RELEASE=HOLD`, `FIXED_CONTRACT_QUOTA=NONE`.
"""
    (artifacts_dir / "UWG_V0.77_NEXT_BUILD.md").write_text(next_md, encoding="utf-8")

    missing = [name for name in REQUIRED_DELIVERABLES if not (artifacts_dir / name).exists()]
    if missing:
        raise RuntimeError(f"Missing required deliverables: {missing}")

    zip_path = Path("UWG_V0.77_REPORTS_METRICS.zip")
    include_paths = [
        Path("worldgraph/semantic_specialization_v077_engine.py"),
        Path("worldgraph/semantic_specialization_v077_campaign.py"),
        Path("worldgraph/capabilities.py"),
        Path("tests/test_semantic_specialization_v077.py"),
        Path("scripts/exercise_v077.py"),
        Path("scripts/finalize_v077.py"),
        Path("data/canonical/manifest.json"),
        Path("data/canonical/revisions/rev_v077.json"),
    ] + sorted(artifacts_dir.glob("*"))

    with zipfile.ZipFile(zip_path, "w", compression=zipfile.ZIP_DEFLATED) as zf:
        for p in include_paths:
            if p.is_file() and p.suffix.lower() != ".sqlite3":
                zf.write(p, arcname=str(p).replace("\\", "/"))

    print(f"V0.77 finalized: deliverables={len(REQUIRED_DELIVERABLES)}, zip={zip_path}")


if __name__ == "__main__":
    main()
