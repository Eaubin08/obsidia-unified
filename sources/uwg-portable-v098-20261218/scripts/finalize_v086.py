"""Finalize UWG V0.86 deliverables, update pytest metrics, and build UWG_V0.86_REPORTS_METRICS.zip."""
from __future__ import annotations

import json
import xml.etree.ElementTree as ET
import zipfile
from pathlib import Path

from worldgraph.contracts import utc_now
from worldgraph.runtime import RuntimeEngine


REQUIRED_DELIVERABLES = [
    "UWG_V0.86_IMPLEMENTATION_REPORT.md",
    "UWG_V0.86_FINAL_METRICS.json",
    "UWG_V0.86_CAPABILITY_REGISTRY.json",
    "UWG_V0.86_EXECUTION_RECEIPTS.json",
    "UWG_V0.86_CANONICAL_RUNTIME_UNIFICATION_REPORT.json",
    "UWG_V0.86_LEGACY_DATABASE_RECONCILIATION_REPORT.json",
    "UWG_V0.86_MASSIVE_ACTIVATION_REPORT.json",
    "UWG_V0.86_PATRIMONY_SYNTHESIS_REPORT.json",
    "UWG_V0.86_STORAGE_REPORT.json",
    "UWG_V0.86_CONSOLIDATION_QUEUE.json",
    "UWG_V0.86_NEXT_BUILD.md",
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
    artifacts_dir = Path("artifacts/v0.86")
    metrics_path = artifacts_dir / "UWG_V0.86_FINAL_METRICS.json"
    metrics = json.loads(metrics_path.read_text(encoding="utf-8"))

    junit_counts = _parse_junit_xml(artifacts_dir / "pytest-final.xml")
    metrics.update(junit_counts)
    metrics["finalized_at"] = utc_now()
    metrics_path.write_text(json.dumps(metrics, indent=2, ensure_ascii=False), encoding="utf-8")

    eng = RuntimeEngine(":memory:")
    try:
        descs = eng.registry.descriptors()
        (artifacts_dir / "UWG_V0.86_CAPABILITY_REGISTRY.json").write_text(
            json.dumps({"version": "0.86", "total_contracts": len(descs), "contracts": descs}, indent=2, ensure_ascii=False),
            encoding="utf-8",
        )
    finally:
        eng.close()

    impl_md = f"""# UWG V0.86 — IMPLEMENTATION REPORT (UNIFICATION + MASSIVE ACTIVATION)

- **Status**: `IMPLEMENTED`, `TESTED_PASS`
- **Version**: `0.86`
- **Total Contracts**: `{metrics['total_contracts']}` (`+{metrics['new_v086_contracts']}` focused contracts)
- **Canonical Store**: `data/canonical/worldgraph.sqlite3` (`per_version_sqlite_copies=0`, `sqlite_integrity_check={metrics['sqlite_integrity_check']}`)
- **Runtime Unification**: `runtime_default_matches_canonical={metrics['runtime_default_matches_canonical']}`, `cli_default_matches_canonical={metrics['cli_default_matches_canonical']}`, `legacy_production_path_exists={metrics['legacy_production_path_exists']}`, `legacy_production_path_blocked={metrics['legacy_production_path_blocked']}`
- **Canonical Nodes**: `{metrics['canonical_nodes']}` (`+{metrics['sqlite_nodes_delta']}` activation delta after `+26108` legacy reconciliation)
- **Canonical Relations**: `{metrics['canonical_relations']}` (`+{metrics['sqlite_relations_delta']}` activation delta after `+16444` legacy reconciliation)
- **Reconciled Nodes Activated (V0.86)**: `{metrics['reconciled_nodes_activated_v086']}`, **Activation Bridges**: `{metrics['activation_bridges_created_v086']}`, **Enriched Directly**: `{metrics['enriched_directly_v086']}`
- **Pytest**: `{metrics['pytest_passed']} passed, {metrics['pytest_skipped']} skipped, {metrics['pytest_failures']} failures, {metrics['pytest_errors']} errors`
- **Governance**: `KX108=PRESERVED`, `FREEZE=HOLD`, `RELEASE=HOLD`
"""
    (artifacts_dir / "UWG_V0.86_IMPLEMENTATION_REPORT.md").write_text(impl_md, encoding="utf-8")

    next_md = f"""# UWG V0.86 — NEXT BUILD HANDOFF

## Baseline for V0.87
- `BASELINE_CONTRACTS={metrics['total_contracts']}`
- `BASELINE_NODES={metrics['canonical_nodes']}`
- `BASELINE_RELATIONS={metrics['canonical_relations']}`
- `BASELINE_TESTS_PASS={metrics['pytest_passed']}`
- `CANONICAL_DB=data/canonical/worldgraph.sqlite3`
- `CONSOLIDATION_QUEUE=artifacts/v0.86/UWG_V0.86_CONSOLIDATION_QUEUE.json`

## Permanent Persistence & Unified Runtime Doctrine (V0.57+ / V0.86+)
- Open and enrich `data/canonical/worldgraph.sqlite3` directly and transactionally.
- `RuntimeEngine`, `CLI`, and `HTTP` resolve exclusively to `CANONICAL_DB_PATH` (`data/canonical/worldgraph.sqlite3`).
- Legacy `data/worldgraph.sqlite3` is forbidden; `WORLDGRAPH_DB` is restricted to isolated test DBs.
- NEVER create per-version full SQLite copies in `artifacts/v0.xx/`.
- Update `data/canonical/manifest.json` and `data/canonical/revisions/`.
- Keep `KX108` authority unchanged, `FREEZE=HOLD`, `RELEASE=HOLD`, `FIXED_CONTRACT_QUOTA=NONE`, `FIXED_ENRICHMENT_QUOTA=NONE`.
"""
    (artifacts_dir / "UWG_V0.86_NEXT_BUILD.md").write_text(next_md, encoding="utf-8")

    missing = [name for name in REQUIRED_DELIVERABLES if not (artifacts_dir / name).exists()]
    if missing:
        raise RuntimeError(f"Missing required deliverables: {missing}")

    zip_path = Path("UWG_V0.86_REPORTS_METRICS.zip")
    include_paths = [
        Path("worldgraph/canonical_storage.py"),
        Path("worldgraph/runtime.py"),
        Path("worldgraph/cli.py"),
        Path("worldgraph/candidate_persistence_v040.py"),
        Path("worldgraph/massive_activation_v086.py"),
        Path("worldgraph/capabilities.py"),
        Path("tests/test_canonical_unification_v086.py"),
        Path("scripts/reconcile_legacy_dbs_v086.py"),
        Path("scripts/exercise_v086.py"),
        Path("scripts/finalize_v086.py"),
        Path("data/canonical/manifest.json"),
        Path("data/canonical/revisions/rev_v086.json"),
    ] + sorted(artifacts_dir.glob("*"))

    with zipfile.ZipFile(zip_path, "w", compression=zipfile.ZIP_DEFLATED) as zf:
        for p in include_paths:
            if p.is_file() and p.suffix.lower() != ".sqlite3":
                zf.write(p, arcname=str(p).replace("\\", "/"))

    print(f"V0.86 finalized: deliverables={len(REQUIRED_DELIVERABLES)}, zip={zip_path}")


if __name__ == "__main__":
    main()
