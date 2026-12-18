"""Finalize UWG V0.57 deliverables, reports, capability registry, and ZIP archive."""
from __future__ import annotations

import json
import shutil
import xml.etree.ElementTree as ET
import zipfile
from pathlib import Path

from worldgraph.canonical_storage import CANONICAL_BACKUPS_DIR, resolve_canonical_db_path
from worldgraph.contracts import utc_now
from worldgraph.runtime import RuntimeEngine


ROOT = Path(__file__).resolve().parents[1]
ART_DIR = ROOT / "artifacts" / "v0.57"
JUNIT_XML = ART_DIR / "pytest-final.xml"
ZIP_PATH = ROOT / "UWG_V0.57_REPORTS_METRICS.zip"


def _parse_junit(xml_path: Path) -> dict:
    if not xml_path.exists():
        return {"tests": 0, "passed": 0, "failures": 0, "errors": 0, "skipped": 0}
    tree = ET.parse(xml_path)
    root = tree.getroot()
    suite = root if root.tag == "testsuite" else root.find("testsuite")
    if suite is None:
        return {"tests": 0, "passed": 0, "failures": 0, "errors": 0, "skipped": 0}
    tests = int(suite.attrib.get("tests", 0))
    failures = int(suite.attrib.get("failures", 0))
    errors = int(suite.attrib.get("errors", 0))
    skipped = int(suite.attrib.get("skipped", 0))
    passed = tests - failures - errors - skipped
    return {"tests": tests, "passed": passed, "failures": failures, "errors": errors, "skipped": skipped}


def main() -> None:
    ART_DIR.mkdir(parents=True, exist_ok=True)
    canon_db = resolve_canonical_db_path(False)
    backup_db = CANONICAL_BACKUPS_DIR / "worldgraph_v057_backup.sqlite3"

    eng = RuntimeEngine(":memory:")
    try:
        descs = eng.registry.descriptors()
        v057_descs = [d for d in descs if d.get("version") == "0.57"]
    finally:
        eng.close()

    (ART_DIR / "UWG_V0.57_CAPABILITY_REGISTRY.json").write_text(
        json.dumps({"total": len(descs), "v057_count": len(v057_descs), "v057_contracts": v057_descs, "all_contracts": descs}, indent=2),
        encoding="utf-8",
    )

    junit_stats = _parse_junit(JUNIT_XML)
    metrics_path = ART_DIR / "UWG_V0.57_FINAL_METRICS.json"
    metrics = json.loads(metrics_path.read_text(encoding="utf-8")) if metrics_path.exists() else {}
    free_bytes = shutil.disk_usage(".").free
    metrics.update({
        "version": "V0.57",
        "execution_agent": "AGY",
        "finalized_at": utc_now(),
        "contracts_total": len(descs),
        "contracts_v057": len(v057_descs),
        "pytest": junit_stats,
        "disk_free_bytes": free_bytes,
        "disk_free_gb": round(free_bytes / 1e9, 3),
        "status": "IMPLEMENTED",
        "test_status": "TESTED_PASS" if junit_stats["failures"] == 0 and junit_stats["errors"] == 0 else "TESTED_FAIL",
        "freeze": "HOLD",
        "release": "HOLD",
    })
    metrics_path.write_text(json.dumps(metrics, indent=2), encoding="utf-8")

    m = metrics.get("metrics") or {}
    report_md = f"""# UWG V0.57 IMPLEMENTATION REPORT

- **Version**: V0.57 — Canonical Patrimony Unification and Continuous Expansion
- **Execution Agent**: AGY
- **Status**: `IMPLEMENTED` / `{metrics['test_status']}`
- **Governance**: `FREEZE=HOLD`, `RELEASE=HOLD`, `KX108_AUTHORITY=UNCHANGED`

## 1. Permanent Canonical Storage & Unification
- **Permanent Canonical DB**: `{canon_db}`
- **Canonical Manifest**: `data/canonical/manifest.json`
- **Revisions Directory**: `data/canonical/revisions/`
- **Independent Restorable Backup**: `{backup_db}`
- **Historical DBs Examined / Integrated**: {m.get('historical_dbs_examined', 0)} / {m.get('historical_dbs_integrated', 0)}
- **Historical Unique Objects / Relations Recovered**: {m.get('historical_unique_objects_recovered', 0)} / {m.get('historical_unique_relations_recovered', 0)}
- **Differential Objects Reunified (V0.54-V0.56)**: {m.get('differential_objects_integrated', 0)}
- **Identity Conflicts Preserved**: {m.get('identity_conflicts_preserved', 0)}
- **Canonical Distinct Objects / Relations**: {m.get('canonical_distinct_objects', 0)} / {m.get('canonical_distinct_relations', 0)}

## 2. Verified Redundant Storage Cleanup
- **Space Recovered**: {round(int(m.get('space_recovered_bytes', 0)) / 1e9, 3)} GB ({m.get('space_recovered_bytes', 0)} bytes)
- **Disk Free After Cleanup**: {round(free_bytes / 1e9, 3)} GB
- **Cleanup Report**: `artifacts/v0.57/UWG_V0.57_STORAGE_CLEANUP_REPORT.json`

## 3. Functional & Combinatorial Metrics
- **Baseline Contracts (V0.56)**: 2,331
- **New V0.57 Contracts**: {len(v057_descs)} (across 4 V0.57 modules + `worldgraph/canonical_storage.py`)
- **Total Registered Contracts**: {len(descs)}
- **New Knowledge / Compositions Executed**: {m.get('new_knowledge_constructed', 0)} / {m.get('new_compositions_executed', 0)}

## 4. Pytest Regression Summary
- **Total Tests**: {junit_stats['tests']}
- **Passed**: {junit_stats['passed']}
- **Failed**: {junit_stats['failures']}
- **Errors**: {junit_stats['errors']}
- **Skipped**: {junit_stats['skipped']}
"""
    (ART_DIR / "UWG_V0.57_IMPLEMENTATION_REPORT.md").write_text(report_md, encoding="utf-8")

    next_md = f"""# UWG V0.57 NEXT BUILD HANDOVER

## MANDATORY PERMANENT PERSISTENCE DOCTRINE (V0.57+)
- **Canonical Database**: `data/canonical/worldgraph.sqlite3`
- **Canonical Manifest**: `data/canonical/manifest.json`
- **Revisions**: `data/canonical/revisions/`
- **Independent Backups**: `data/canonical/backups/`
- **Rules**: Every future version (V0.58+) MUST open, resume cursors from, and transactionally enrich `data/canonical/worldgraph.sqlite3`. NEVER create full per-version SQLite copies (`uwg_v0xx_candidate.sqlite3` or `uwg_v0xx_final_checkpoint.sqlite3`) in `artifacts/v0.xx/`. See `docs/PERSISTENCE_DOCTRINE.md` and `AGENTS.md`.

## State Summary
- **Contracts**: {len(descs)} ({len(v057_descs)} added in V0.57)
- **Canonical Distinct Objects**: {m.get('canonical_distinct_objects', 0)}
- **Canonical Distinct Relations**: {m.get('canonical_distinct_relations', 0)}
- **Pytest**: {junit_stats['passed']} passed, {junit_stats['skipped']} skipped, {junit_stats['failures']} failed
"""
    (ART_DIR / "UWG_V0.57_NEXT_BUILD.md").write_text(next_md, encoding="utf-8")

    with zipfile.ZipFile(ZIP_PATH, "w", compression=zipfile.ZIP_DEFLATED) as zf:
        for p in sorted(ART_DIR.iterdir()):
            if p.is_file() and ".sqlite3" not in p.name:
                zf.write(p, arcname=f"artifacts/v0.57/{p.name}")
        for p in sorted((ROOT / "worldgraph").glob("universal_canonical_v057_*.py")):
            zf.write(p, arcname=f"worldgraph/{p.name}")
        for rel_path in (
            "worldgraph/canonical_storage.py",
            "docs/PERSISTENCE_DOCTRINE.md",
            "data/canonical/manifest.json",
            "tests/test_universal_canonical_v057.py",
            "scripts/exercise_v057.py",
            "scripts/finalize_v057.py",
        ):
            fp = ROOT / rel_path
            if fp.exists():
                zf.write(fp, arcname=rel_path)

    print(f"V0.57 finalized: contracts={len(descs)}, junit={junit_stats}, free_gb={round(free_bytes/1e9, 3)}, zip={ZIP_PATH.name}")


if __name__ == "__main__":
    main()
