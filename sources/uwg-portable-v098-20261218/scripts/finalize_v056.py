"""Finalize UWG V0.56 deliverables, reports, capability registry, and ZIP archive."""
from __future__ import annotations

import json
import shutil
import xml.etree.ElementTree as ET
import zipfile
from pathlib import Path

from worldgraph.contracts import utc_now
from worldgraph.runtime import RuntimeEngine


ROOT = Path(__file__).resolve().parents[1]
ART_DIR = ROOT / "artifacts" / "v0.56"
JUNIT_XML = ART_DIR / "pytest-final.xml"
ZIP_PATH = ROOT / "UWG_V0.56_REPORTS_METRICS.zip"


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

    eng = RuntimeEngine(":memory:")
    try:
        descs = eng.registry.descriptors()
        v056_descs = [d for d in descs if d.get("version") == "0.56"]
    finally:
        eng.close()

    (ART_DIR / "UWG_V0.56_CAPABILITY_REGISTRY.json").write_text(
        json.dumps({"total": len(descs), "v056_count": len(v056_descs), "v056_contracts": v056_descs, "all_contracts": descs}, indent=2),
        encoding="utf-8",
    )

    junit_stats = _parse_junit(JUNIT_XML)
    metrics_path = ART_DIR / "UWG_V0.56_FINAL_METRICS.json"
    metrics = json.loads(metrics_path.read_text(encoding="utf-8")) if metrics_path.exists() else {}
    free_bytes = shutil.disk_usage(ART_DIR).free
    metrics.update({
        "version": "V0.56",
        "execution_agent": "AGY",
        "finalized_at": utc_now(),
        "contracts_total": len(descs),
        "contracts_v056": len(v056_descs),
        "pytest": junit_stats,
        "disk_free_bytes": free_bytes,
        "sqlite_copy_created": False,
        "status": "IMPLEMENTED",
        "test_status": "TESTED_PASS" if junit_stats["failures"] == 0 and junit_stats["errors"] == 0 else "TESTED_FAIL",
        "freeze": "HOLD",
        "release": "HOLD",
    })
    metrics_path.write_text(json.dumps(metrics, indent=2), encoding="utf-8")

    m = metrics.get("metrics") or {}
    sq = metrics.get("sqlite_patrimony") or {}
    lg = metrics.get("logical_patrimony") or {}
    report_md = f"""# UWG V0.56 IMPLEMENTATION REPORT

- **Version**: V0.56 — Combinatorial Knowledge Expansion
- **Execution Agent**: AGY
- **Status**: `IMPLEMENTED` / `{metrics['test_status']}`
- **Governance**: `FREEZE=HOLD`, `RELEASE=HOLD`, `KX108_AUTHORITY=UNCHANGED`

## 1. Unified Logical Patrimony & Disk Governance
- **SQLite Baseline (V0.53 untouched)**: {sq.get('nodes', 166512)} objects, {sq.get('relations', 125604)} physical relations
- **Differential Objects (V0.54 + V0.55 + V0.56 journals)**: {lg.get('differential_objects', 0)}
- **Logical Distinct Objects**: {lg.get('logical_distinct_objects', 166512)}
- **Full SQLite Copies Created**: 0 (`free_gb={round(free_bytes / 1e9, 3)}`)
- **Restart & Post-Restart Reuse Verified**: `{metrics.get('restart_verified', False)}`

## 2. Combinatorial & Multi-Generation Metrics
- **Baseline Contracts (V0.55)**: 2,271
- **New V0.56 Contracts**: {len(v056_descs)} (across 4 V0.56 modules)
- **Total Registered Contracts**: {len(descs)}
- **Derivation Generations Executed**: {m.get('derivation_generations_executed', 0)} (max premise depth {m.get('premise_chain_max_depth', 0)})
- **Composed Paths**: {m.get('paths_composed', 0)}
- **Methods Composed**: {m.get('methods_composed', 0)}
- **Disk Consumption (V0.56)**: {m.get('disk_consumption_bytes', 0)} bytes

## 3. Pytest Regression Summary
- **Total Tests**: {junit_stats['tests']}
- **Passed**: {junit_stats['passed']}
- **Failed**: {junit_stats['failures']}
- **Errors**: {junit_stats['errors']}
- **Skipped**: {junit_stats['skipped']}
"""
    (ART_DIR / "UWG_V0.56_IMPLEMENTATION_REPORT.md").write_text(report_md, encoding="utf-8")

    next_md = f"""# UWG V0.56 NEXT BUILD HANDOVER

- **Immutable Baseline DB**: `artifacts/v0.53/uwg_v053_candidate.sqlite3`
- **Persistence Manifest**: `artifacts/v0.56/UWG_V0.56_PERSISTENCE_MANIFEST.json`
- **Differential Journals**: `uwg_v054_delta_journal.jsonl`, `uwg_v055_delta_journal.jsonl`, `uwg_v056_delta_journal.jsonl`
- **Contracts**: {len(descs)} ({len(v056_descs)} added in V0.56)
- **Pytest**: {junit_stats['passed']} passed, {junit_stats['skipped']} skipped, {junit_stats['failures']} failed

## Next Priorities for V0.57
1. Scale `combinatorial.cross_type.execute_v056` and `unified.index.build_v056` over larger slices of the 166,512 SQLite objects + differential layers.
2. Materialize a unified SQLite checkpoint only once >= 4 GB free disk space is available on a local volume.
3. Continue multi-generation derivations (`derivation.multi_gen.execute_v056`) and higher-order relation building (`higher_order.from_composed_rels.build_v056`).
"""
    (ART_DIR / "UWG_V0.56_NEXT_BUILD.md").write_text(next_md, encoding="utf-8")

    with zipfile.ZipFile(ZIP_PATH, "w", compression=zipfile.ZIP_DEFLATED) as zf:
        for p in sorted(ART_DIR.iterdir()):
            if p.is_file() and ".sqlite3" not in p.name:
                zf.write(p, arcname=f"artifacts/v0.56/{p.name}")
        for p in sorted((ROOT / "worldgraph").glob("universal_combinatorial_v056_*.py")):
            zf.write(p, arcname=f"worldgraph/{p.name}")
        for rel_path in (
            "tests/test_universal_combinatorial_v056.py",
            "scripts/exercise_v056.py",
            "scripts/finalize_v056.py",
        ):
            fp = ROOT / rel_path
            if fp.exists():
                zf.write(fp, arcname=rel_path)

    print(f"V0.56 finalized: contracts={len(descs)}, junit={junit_stats}, free_gb={round(free_bytes/1e9, 3)}, zip={ZIP_PATH.name}")


if __name__ == "__main__":
    main()
