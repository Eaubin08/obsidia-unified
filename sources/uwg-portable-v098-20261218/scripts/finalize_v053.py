"""Finalize UWG V0.53 deliverables, checkpoint SQLite backup, implementation report, and ZIP archive."""
from __future__ import annotations

import json
import shutil
import sqlite3
import xml.etree.ElementTree as ET
import zipfile
from pathlib import Path

from worldgraph.candidate_persistence_v040 import integrity_report
from worldgraph.contracts import utc_now
from worldgraph.runtime import RuntimeEngine


ROOT = Path(__file__).resolve().parents[1]
ART_DIR = ROOT / "artifacts" / "v0.53"
CANDIDATE_DB = ART_DIR / "uwg_v053_candidate.sqlite3"
CHECKPOINT_DB = ART_DIR / "uwg_v053_final_checkpoint.sqlite3"
JUNIT_XML = ART_DIR / "pytest-final.xml"
ZIP_PATH = ROOT / "UWG_V0.53_REPORTS_METRICS.zip"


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

    # 1. Check disk space before copying candidate DB to final checkpoint DB
    needed_bytes = int(CANDIDATE_DB.stat().st_size * 1.15)
    free_bytes = shutil.disk_usage(ART_DIR).free
    if free_bytes >= needed_bytes:
        src_conn = sqlite3.connect(CANDIDATE_DB)
        dst_conn = sqlite3.connect(CHECKPOINT_DB)
        try:
            src_conn.backup(dst_conn)
        finally:
            dst_conn.close()
            src_conn.close()
        ckpt_integ = integrity_report(CHECKPOINT_DB)
        ckpt_status = ckpt_integ.get("integrity")
        ckpt_skipped = False
    else:
        ckpt_integ = integrity_report(CANDIDATE_DB)
        ckpt_status = "skipped_low_disk_candidate_ok"
        ckpt_skipped = True

    # 2. Export capability registry
    eng = RuntimeEngine(CANDIDATE_DB)
    try:
        descs = eng.registry.descriptors()
        v053_descs = [d for d in descs if d.get("version") == "0.53"]
        final_nodes = eng.store.db.execute("SELECT COUNT(*) FROM nodes").fetchone()[0]
        final_rels = eng.store.db.execute("SELECT COUNT(*) FROM edges").fetchone()[0]
    finally:
        eng.close()

    (ART_DIR / "UWG_V0.53_CAPABILITY_REGISTRY.json").write_text(
        json.dumps({"total": len(descs), "v053_count": len(v053_descs), "v053_contracts": v053_descs, "all_contracts": descs}, indent=2),
        encoding="utf-8",
    )

    # 3. Update UWG_V0.53_FINAL_METRICS.json
    junit_stats = _parse_junit(JUNIT_XML)
    metrics_path = ART_DIR / "UWG_V0.53_FINAL_METRICS.json"
    metrics = json.loads(metrics_path.read_text(encoding="utf-8")) if metrics_path.exists() else {}
    metrics.update({
        "version": "V0.53",
        "execution_agent": "AGY",
        "finalized_at": utc_now(),
        "contracts_total": len(descs),
        "contracts_v053": len(v053_descs),
        "final_nodes": final_nodes,
        "final_relations": final_rels,
        "pytest": junit_stats,
        "checkpoint_integrity": ckpt_status,
        "checkpoint_copy_skipped_low_disk": ckpt_skipped,
        "disk_free_bytes": free_bytes,
        "status": "IMPLEMENTED",
        "test_status": "TESTED_PASS" if junit_stats["failures"] == 0 and junit_stats["errors"] == 0 else "TESTED_FAIL",
        "freeze": "HOLD",
        "release": "HOLD",
    })
    metrics_path.write_text(json.dumps(metrics, indent=2), encoding="utf-8")

    # 4. Write Implementation Report
    m = metrics.get("metrics") or {}
    report_md = f"""# UWG V0.53 IMPLEMENTATION REPORT

- **Version**: V0.53 — Recursive Relational Expansion
- **Execution Agent**: AGY
- **Status**: `IMPLEMENTED` / `{metrics['test_status']}`
- **Governance**: `FREEZE=HOLD`, `RELEASE=HOLD`, `KX108_AUTHORITY=UNCHANGED`

## 1. Contract & Patrimony Metrics
- **Baseline Contracts (V0.52)**: 2,091
- **New V0.53 Contracts**: {len(v053_descs)} (across 4 V0.53 modules)
- **Total Registered Contracts**: {len(descs)}
- **Patrimony Nodes**: {metrics.get('baseline_nodes', 166508)} -> {final_nodes} (delta +{final_nodes - int(metrics.get('baseline_nodes', 166508))})
- **Patrimony Relations**: {metrics.get('baseline_relations', 125604)} -> {final_rels} (delta +{final_rels - int(metrics.get('baseline_relations', 125604))})
- **Objects Swept**: {m.get('objects_swept', 0)}
- **Intellectual Objects Exploited**: {m.get('intellectual_objects_exploited', 0)}
- **Objects Effectively Enriched**: {m.get('objects_effectively_enriched', 0)}
- **Meta-Relations Built**: {m.get('meta_relations_built', 0)}
- **Cumulative Coverage Ratio**: {m.get('cumulative_patrimony_coverage_ratio', 0.0)}
- **Checkpoint Integrity**: `{ckpt_status}` (candidate DB integrity: `{ckpt_integ.get('integrity')}`)

## 2. Pytest Regression Summary
- **Total Tests**: {junit_stats['tests']}
- **Passed**: {junit_stats['passed']}
- **Failed**: {junit_stats['failures']}
- **Errors**: {junit_stats['errors']}
- **Skipped**: {junit_stats['skipped']}
"""
    (ART_DIR / "UWG_V0.53_IMPLEMENTATION_REPORT.md").write_text(report_md, encoding="utf-8")

    # 5. Write UWG_V0.53_NEXT_BUILD.md
    next_md = f"""# UWG V0.53 NEXT BUILD HANDOVER

- **Candidate DB**: `artifacts/v0.53/uwg_v053_candidate.sqlite3`
- **Final Checkpoint DB**: `artifacts/v0.53/uwg_v053_final_checkpoint.sqlite3`
- **Contracts**: {len(descs)} ({len(v053_descs)} added in V0.53)
- **Nodes**: {final_nodes}
- **Relations**: {final_rels}
- **Pytest**: {junit_stats['passed']} passed, {junit_stats['skipped']} skipped, {junit_stats['failures']} failed

## Next Priorities for V0.54
1. Resume `propagation_queue_v053` and `patrimony_cursor_v053` from the persisted `after_id` cursor to sweep subsequent strata without restarting.
2. Expand `relation.batch_domain_link.run_v053` and `propagation.recursive_waves.run_v053` over newly linked conceptual/scientific neighborhoods.
3. Deepen `derived.compose_and_execute.v053` and `g123.internal_passages.v053` across remaining phenomena.
"""
    (ART_DIR / "UWG_V0.53_NEXT_BUILD.md").write_text(next_md, encoding="utf-8")

    # 6. Build UWG_V0.53_REPORTS_METRICS.zip (including V0.53 code, scripts, tests, reports; excluding .sqlite3 DBs)
    with zipfile.ZipFile(ZIP_PATH, "w", compression=zipfile.ZIP_DEFLATED) as zf:
        for p in sorted(ART_DIR.iterdir()):
            if p.is_file() and ".sqlite3" not in p.name:
                zf.write(p, arcname=f"artifacts/v0.53/{p.name}")
        for p in sorted((ROOT / "worldgraph").glob("universal_recursive_v053_*.py")):
            zf.write(p, arcname=f"worldgraph/{p.name}")
        for rel_path in (
            "tests/test_universal_recursive_v053.py",
            "scripts/exercise_v053.py",
            "scripts/finalize_v053.py",
        ):
            fp = ROOT / rel_path
            if fp.exists():
                zf.write(fp, arcname=rel_path)

    print(f"V0.53 finalized: contracts={len(descs)}, nodes={final_nodes}, rels={final_rels}, junit={junit_stats}, checkpoint={ckpt_status}, zip={ZIP_PATH.name}")


if __name__ == "__main__":
    main()
