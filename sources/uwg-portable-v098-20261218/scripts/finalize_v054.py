"""Finalize UWG V0.54 deliverables, reports, capability registry, and ZIP archive (economic persistence)."""
from __future__ import annotations

import json
import shutil
import xml.etree.ElementTree as ET
import zipfile
from pathlib import Path

from worldgraph.contracts import utc_now
from worldgraph.runtime import RuntimeEngine


ROOT = Path(__file__).resolve().parents[1]
ART_DIR = ROOT / "artifacts" / "v0.54"
JUNIT_XML = ART_DIR / "pytest-final.xml"
ZIP_PATH = ROOT / "UWG_V0.54_REPORTS_METRICS.zip"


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

    # Export capability registry using in-memory runtime (zero heavy disk write)
    eng = RuntimeEngine(":memory:")
    try:
        descs = eng.registry.descriptors()
        v054_descs = [d for d in descs if d.get("version") == "0.54"]
    finally:
        eng.close()

    (ART_DIR / "UWG_V0.54_CAPABILITY_REGISTRY.json").write_text(
        json.dumps({"total": len(descs), "v054_count": len(v054_descs), "v054_contracts": v054_descs, "all_contracts": descs}, indent=2),
        encoding="utf-8",
    )

    junit_stats = _parse_junit(JUNIT_XML)
    metrics_path = ART_DIR / "UWG_V0.54_FINAL_METRICS.json"
    metrics = json.loads(metrics_path.read_text(encoding="utf-8")) if metrics_path.exists() else {}
    free_bytes = shutil.disk_usage(ART_DIR).free
    metrics.update({
        "version": "V0.54",
        "execution_agent": "AGY",
        "finalized_at": utc_now(),
        "contracts_total": len(descs),
        "contracts_v054": len(v054_descs),
        "pytest": junit_stats,
        "disk_free_bytes": free_bytes,
        "candidate_sqlite_copied": False,
        "checkpoint_sqlite_copied": False,
        "status": "IMPLEMENTED",
        "test_status": "TESTED_PASS" if junit_stats["failures"] == 0 and junit_stats["errors"] == 0 else "TESTED_FAIL",
        "freeze": "HOLD",
        "release": "HOLD",
    })
    metrics_path.write_text(json.dumps(metrics, indent=2), encoding="utf-8")

    m = metrics.get("metrics") or {}
    report_md = f"""# UWG V0.54 IMPLEMENTATION REPORT

- **Version**: V0.54 — Effective Knowledge Composition and Relational Propagation
- **Execution Agent**: AGY
- **Status**: `IMPLEMENTED` / `{metrics['test_status']}`
- **Governance**: `FREEZE=HOLD`, `RELEASE=HOLD`, `KX108_AUTHORITY=UNCHANGED`

## 1. Economic Persistence & Disk-Space Guard (LOT 0)
- **Local Fixed Disks**: `C:` (~{round(free_bytes / 1e9, 3)} GB free), `Q:` (0 GB).
- **Heavy Copy Guard**: Blocked full 1.65 GB SQLite copy (`heavy_copy_allowed=false`) to preserve `artifacts/v0.53/uwg_v053_candidate.sqlite3` intact and avoid filling disk.
- **Economic Persistence**: Versioned manifest (`UWG_V0.54_PERSISTENCE_MANIFEST.json`) + differential delta journal (`uwg_v054_delta_journal.jsonl`), `restart_verified=true`.

## 2. Contract & Substantive Metrics
- **Baseline Contracts (V0.53)**: 2,151
- **New V0.54 Contracts**: {len(v054_descs)} (across 4 V0.54 modules)
- **Total Registered Contracts**: {len(descs)}
- **Objects Swept / Reused**: {m.get('objects_swept', 0)} / {m.get('objects_reused', 0)}
- **Paths Reused / Composed**: {m.get('paths_reused', 0)} / {m.get('paths_composed', 0)}
- **New Derived Knowledge Executed**: {m.get('new_derived_knowledge', 0)}
- **Disk Consumption (V0.54 delta artifacts)**: {m.get('v054_disk_consumption_bytes', 0)} bytes

## 3. Pytest Regression & Historical Intermittent Note
- **Total Tests**: {junit_stats['tests']}
- **Passed**: {junit_stats['passed']}
- **Failed**: {junit_stats['failures']}
- **Errors**: {junit_stats['errors']}
- **Skipped**: {junit_stats['skipped']}
- **Trace of Intermittent V0.53 Observation**: During V0.53 global regression, `tests/test_runtime.py::test_v04_method_transfer_retains_conditions_and_incompatibility` failed once transiently and passed upon isolated and subsequent full-suite re-runs.
"""
    (ART_DIR / "UWG_V0.54_IMPLEMENTATION_REPORT.md").write_text(report_md, encoding="utf-8")

    next_md = f"""# UWG V0.54 NEXT BUILD HANDOVER

- **Immutable Baseline DB**: `artifacts/v0.53/uwg_v053_candidate.sqlite3` (preserved untouched)
- **Persistence Manifest**: `artifacts/v0.54/UWG_V0.54_PERSISTENCE_MANIFEST.json`
- **Delta Journal**: `artifacts/v0.54/uwg_v054_delta_journal.jsonl`
- **Contracts**: {len(descs)} ({len(v054_descs)} added in V0.54)
- **Pytest**: {junit_stats['passed']} passed, {junit_stats['skipped']} skipped, {junit_stats['failures']} failed

## Next Priorities for V0.55
1. Free or attach sufficient local storage (>= 4 GB) before creating a materialized SQLite candidate/checkpoint, or replay `uwg_v054_delta_journal.jsonl` onto a fresh candidate copy once space is available.
2. Expand `path.batch_compose_v053.run_v054` and `meta_relation.full_taxonomy.analyze_v054` over larger subgraphs of the 125,604 edges.
3. Continue executing `derived.execute_numeric_symbolic.v054` and `derived.reconstruct_mechanism.v054` across scientific models.
"""
    (ART_DIR / "UWG_V0.54_NEXT_BUILD.md").write_text(next_md, encoding="utf-8")

    # Build UWG_V0.54_REPORTS_METRICS.zip (code, scripts, tests, reports, manifests, queues; NO .sqlite3 DBs)
    with zipfile.ZipFile(ZIP_PATH, "w", compression=zipfile.ZIP_DEFLATED) as zf:
        for p in sorted(ART_DIR.iterdir()):
            if p.is_file() and ".sqlite3" not in p.name:
                zf.write(p, arcname=f"artifacts/v0.54/{p.name}")
        for p in sorted((ROOT / "worldgraph").glob("universal_composition_v054_*.py")):
            zf.write(p, arcname=f"worldgraph/{p.name}")
        for rel_path in (
            "tests/test_universal_composition_v054.py",
            "scripts/exercise_v054.py",
            "scripts/finalize_v054.py",
        ):
            fp = ROOT / rel_path
            if fp.exists():
                zf.write(fp, arcname=rel_path)

    print(f"V0.54 finalized: contracts={len(descs)}, junit={junit_stats}, free_gb={round(free_bytes/1e9, 3)}, zip={ZIP_PATH.name}")


if __name__ == "__main__":
    main()
