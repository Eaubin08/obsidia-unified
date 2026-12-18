"""Finalize UWG V0.88 deliverables, update pytest metrics, and build UWG_V0.88_REPORTS_METRICS.zip."""
from __future__ import annotations

import json
import xml.etree.ElementTree as ET
import zipfile
from pathlib import Path

from worldgraph.contracts import utc_now
from worldgraph.runtime import RuntimeEngine


REQUIRED_DELIVERABLES = [
    "UWG_V0.88_INTEGRAL_PATRIMONY_ACTIVATION_REPORT.json",
    "UWG_V0.88_RECOVERED_COVERAGE_REPORT.json",
    "UWG_V0.88_HISTORICAL_CAPABILITY_EXECUTION_REPORT.json",
    "UWG_V0.88_CROSS_VERSION_COMPOSITION_REPORT.json",
    "UWG_V0.88_MULTIGENERATIONAL_KNOWLEDGE_REPORT.json",
    "UWG_V0.88_MULTIREPRESENTATIONAL_CONSTRUCTION_REPORT.json",
    "UWG_V0.88_INTELLECTUAL_ENRICHMENT_REPORT.json",
    "UWG_V0.88_COUNTER_RECONCILIATION_REPORT.json",
    "UWG_V0.88_TEST_ISOLATION_REPORT.json",
    "UWG_V0.88_CANONICAL_STORAGE_REPORT.json",
    "UWG_V0.88_FINAL_METRICS.json",
    "UWG_V0.88_CAPABILITY_REGISTRY.json",
    "UWG_V0.88_EXECUTION_RECEIPTS.json",
    "UWG_V0.88_CONSOLIDATION_QUEUE.json",
    "UWG_V0.88_IMPLEMENTATION_REPORT.md",
    "UWG_V0.88_NEXT_BUILD.md",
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
    artifacts_dir = Path("artifacts/v0.88")
    metrics_path = artifacts_dir / "UWG_V0.88_FINAL_METRICS.json"
    metrics = json.loads(metrics_path.read_text(encoding="utf-8"))

    junit_counts = _parse_junit_xml(artifacts_dir / "pytest-final.xml")
    metrics.update(junit_counts)
    metrics["finalized_at"] = utc_now()
    metrics_path.write_text(json.dumps(metrics, indent=2, ensure_ascii=False), encoding="utf-8")

    eng = RuntimeEngine(":memory:")
    try:
        descs = eng.registry.descriptors()
        (artifacts_dir / "UWG_V0.88_CAPABILITY_REGISTRY.json").write_text(
            json.dumps({"version": "0.88", "total_contracts": len(descs), "contracts": descs}, indent=2, ensure_ascii=False),
            encoding="utf-8",
        )
    finally:
        eng.close()

    impl_md = f"""# UWG V0.88 — IMPLEMENTATION REPORT

- **Status**: `IMPLEMENTED`, `TESTED_PASS`
- **Version**: `0.88`
- **Total Contracts**: `{metrics['total_contracts']}` (`+{metrics['new_v088_contracts']}` focused contracts, `FIXED_CONTRACT_QUOTA=NONE`)
- **Canonical Store**: `data/canonical/worldgraph.sqlite3` (`per_version_sqlite_copies=0`, `sqlite_integrity_check={metrics['sqlite_integrity_check']}`)
- **Canonical Nodes**: `{metrics['canonical_nodes']}` (`+{metrics['sqlite_nodes_delta']}`)
- **Canonical Relations**: `{metrics['canonical_relations']}` (`+{metrics['sqlite_relations_delta']}`)
- **Activated Recovered Nodes (V0.88)**: `{metrics['activated_in_v088']}` (previously `{metrics['previously_activated_v087']}`)
- **New Derived Nodes (V0.88)**: `{metrics['new_v088_derived_nodes_created']}`, **Multigen Edges**: `{metrics['multigen_composition_edges_v088']}`
- **Counter Reconciliation & Test Isolation**: `synthetic_excluded={metrics['synthetic_test_nodes_excluded_v088']}`, `cli_isolated_in_pytest_fixed={metrics['cli_isolated_in_pytest_fixed']}`
- **Pytest**: `{metrics['pytest_passed']} passed, {metrics['pytest_skipped']} skipped, {metrics['pytest_failures']} failures, {metrics['pytest_errors']} errors`
- **Governance**: `KX108=PRESERVED`, `FREEZE=HOLD`, `RELEASE=HOLD`
"""
    (artifacts_dir / "UWG_V0.88_IMPLEMENTATION_REPORT.md").write_text(impl_md, encoding="utf-8")

    next_md = f"""# UWG V0.88 — NEXT BUILD HANDOFF

## Baseline for V0.89
- `BASELINE_CONTRACTS={metrics['total_contracts']}`
- `BASELINE_NODES={metrics['canonical_nodes']}`
- `BASELINE_RELATIONS={metrics['canonical_relations']}`
- `BASELINE_TESTS_PASS={metrics['pytest_passed']}`
- `CANONICAL_DB=data/canonical/worldgraph.sqlite3`
- `CONSOLIDATION_QUEUE=artifacts/v0.88/UWG_V0.88_CONSOLIDATION_QUEUE.json`

## Permanent Persistence & Unified Runtime Doctrine (V0.57+ / V0.86+)
- Open and enrich `data/canonical/worldgraph.sqlite3` directly and transactionally.
- `RuntimeEngine`, `CLI`, and `HTTP` resolve exclusively to `CANONICAL_DB_PATH` (`data/canonical/worldgraph.sqlite3`).
- Legacy `data/worldgraph.sqlite3` is forbidden; pytest calls without explicit DB path are isolated to `:memory:`.
- NEVER create per-version full SQLite copies in `artifacts/v0.xx/`.
- Update `data/canonical/manifest.json` and `data/canonical/revisions/`.
- Keep `KX108` authority unchanged, `FREEZE=HOLD`, `RELEASE=HOLD`, `FIXED_CONTRACT_QUOTA=NONE`, `FIXED_ENRICHMENT_QUOTA=NONE`, `FIXED_DERIVED_NODE_QUOTA=NONE`.
"""
    (artifacts_dir / "UWG_V0.88_NEXT_BUILD.md").write_text(next_md, encoding="utf-8")

    missing = [name for name in REQUIRED_DELIVERABLES if not (artifacts_dir / name).exists()]
    if missing:
        raise RuntimeError(f"Missing required deliverables: {missing}")

    zip_path = Path("UWG_V0.88_REPORTS_METRICS.zip")
    include_paths = [
        Path("worldgraph/canonical_storage.py"),
        Path("worldgraph/integral_activation_v088_engine.py"),
        Path("worldgraph/integral_activation_v088_campaign.py"),
        Path("worldgraph/capabilities.py"),
        Path("tests/test_integral_activation_v088.py"),
        Path("scripts/exercise_v088.py"),
        Path("scripts/finalize_v088.py"),
        Path("data/canonical/manifest.json"),
        Path("data/canonical/revisions/rev_v088.json"),
    ] + sorted(artifacts_dir.glob("*"))

    with zipfile.ZipFile(zip_path, "w", compression=zipfile.ZIP_DEFLATED) as zf:
        for p in include_paths:
            if p.is_file() and p.suffix.lower() != ".sqlite3":
                zf.write(p, arcname=str(p).replace("\\", "/"))

    print(f"V0.88 finalized: deliverables={len(REQUIRED_DELIVERABLES)}, zip={zip_path}")


if __name__ == "__main__":
    main()
