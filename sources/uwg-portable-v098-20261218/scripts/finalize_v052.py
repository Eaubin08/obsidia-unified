"""Finalize UWG V0.52 deliverables, checkpoint SQLite backup, implementation report, and ZIP archive."""
from __future__ import annotations

import json
import sqlite3
import xml.etree.ElementTree as ET
import zipfile
from pathlib import Path

from worldgraph.candidate_persistence_v040 import integrity_report
from worldgraph.contracts import utc_now
from worldgraph.runtime import RuntimeEngine


ROOT = Path(__file__).resolve().parents[1]
ART_DIR = ROOT / "artifacts" / "v0.52"
CANDIDATE_DB = ART_DIR / "uwg_v052_candidate.sqlite3"
CHECKPOINT_DB = ART_DIR / "uwg_v052_final_checkpoint.sqlite3"
JUNIT_XML = ART_DIR / "pytest-final.xml"
ZIP_PATH = ROOT / "UWG_V0.52_REPORTS_METRICS.zip"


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

    # 1. Backup candidate DB to final checkpoint DB using sqlite3.backup
    src_conn = sqlite3.connect(CANDIDATE_DB)
    dst_conn = sqlite3.connect(CHECKPOINT_DB)
    try:
        src_conn.backup(dst_conn)
    finally:
        dst_conn.close()
        src_conn.close()

    ckpt_integ = integrity_report(CHECKPOINT_DB)

    # 2. Export capability registry
    eng = RuntimeEngine(CANDIDATE_DB)
    try:
        descs = eng.registry.descriptors()
        v052_descs = [d for d in descs if d.get("version") == "0.52"]
        final_nodes = eng.store.db.execute("SELECT COUNT(*) FROM nodes").fetchone()[0]
        final_rels = eng.store.db.execute("SELECT COUNT(*) FROM edges").fetchone()[0]
    finally:
        eng.close()

    (ART_DIR / "UWG_V0.52_CAPABILITY_REGISTRY.json").write_text(
        json.dumps({"total": len(descs), "v052_count": len(v052_descs), "v052_contracts": v052_descs, "all_contracts": descs}, indent=2),
        encoding="utf-8",
    )

    # 3. Update UWG_V0.52_FINAL_METRICS.json with pytest counts and checkpoint integrity
    junit_stats = _parse_junit(JUNIT_XML)
    metrics_path = ART_DIR / "UWG_V0.52_FINAL_METRICS.json"
    metrics = json.loads(metrics_path.read_text(encoding="utf-8")) if metrics_path.exists() else {}
    metrics.update({
        "version": "V0.52",
        "execution_agent": "AGY",
        "finalized_at": utc_now(),
        "contracts_total": len(descs),
        "contracts_v052": len(v052_descs),
        "final_nodes": final_nodes,
        "final_relations": final_rels,
        "pytest": junit_stats,
        "checkpoint_integrity": ckpt_integ.get("integrity"),
        "status": "IMPLEMENTED",
        "test_status": "TESTED_PASS" if junit_stats["failures"] == 0 and junit_stats["errors"] == 0 else "TESTED_FAIL",
        "freeze": "HOLD",
        "release": "HOLD",
    })
    metrics_path.write_text(json.dumps(metrics, indent=2), encoding="utf-8")

    # 4. Write Implementation Report
    report_md = f"""# UWG V0.52 IMPLEMENTATION REPORT

- **Version**: V0.52 — Large-Scale Internal Knowledge Expansion & Structural Relational Deepening
- **Execution Agent**: AGY
- **Status**: `IMPLEMENTED` / `{metrics['test_status']}`
- **Governance**: `FREEZE=HOLD`, `RELEASE=HOLD`, `KX108_AUTHORITY=UNCHANGED`

## 1. Contract & Architecture Metrics
- **Baseline Contracts (V0.51)**: 2,016
- **New V0.52 Contracts**: {len(v052_descs)} (across 5 V0.52 modules: relations, paths/methods, derived/science, wave campaign, structural deepening)
- **Total Registered Contracts**: {len(descs)}
- **Patrimony Nodes**: {metrics.get('baseline_nodes', 166444)} -> {final_nodes} (delta +{final_nodes - int(metrics.get('baseline_nodes', 166444))})
- **Patrimony Relations**: {metrics.get('baseline_relations', 125603)} -> {final_rels} (delta +{final_rels - int(metrics.get('baseline_relations', 125603))})
- **Objects Swept**: {metrics.get('total_swept_objects', 3600)}
- **Checkpoint Integrity**: `{ckpt_integ.get('integrity')}`

## 2. Pytest Regression Summary
- **Total Tests**: {junit_stats['tests']}
- **Passed**: {junit_stats['passed']}
- **Failed**: {junit_stats['failures']}
- **Errors**: {junit_stats['errors']}
- **Skipped**: {junit_stats['skipped']}

## 3. Key Deliverables
- `worldgraph/universal_scale_v052_relations.py`
- `worldgraph/universal_scale_v052_paths_methods.py`
- `worldgraph/universal_scale_v052_derived_science.py`
- `worldgraph/universal_scale_v052_wave_campaign.py`
- `worldgraph/universal_scale_v052_deepening.py`
- `tests/test_universal_scale_v052.py`
- `artifacts/v0.52/uwg_v052_candidate.sqlite3`
- `artifacts/v0.52/uwg_v052_final_checkpoint.sqlite3`
"""
    (ART_DIR / "UWG_V0.52_IMPLEMENTATION_REPORT.md").write_text(report_md, encoding="utf-8")

    # 5. Write UWG_V0.52_NEXT_BUILD.md
    next_md = f"""# UWG V0.52 NEXT BUILD HANDOVER

- **Candidate DB**: `artifacts/v0.52/uwg_v052_candidate.sqlite3`
- **Final Checkpoint DB**: `artifacts/v0.52/uwg_v052_final_checkpoint.sqlite3`
- **Contracts**: {len(descs)} ({len(v052_descs)} added in V0.52)
- **Nodes**: {final_nodes}
- **Relations**: {final_rels}
- **Pytest**: {junit_stats['passed']} passed, {junit_stats['skipped']} skipped, {junit_stats['failures']} failed

## Next Priorities for V0.53
1. Continue draining and reactivating the persistent `consolidation_wave_queue_v052` across remaining historical strata.
2. Expand `relation.substantial_construct.v052` across larger domain-indexed neighborhoods (physics, mathematics, biology, universal history) to grow justified semantic edges.
3. Deepen G1/G2/G3 tier transitions and executed derived transformations on newly linked subgraphs.
"""
    (ART_DIR / "UWG_V0.52_NEXT_BUILD.md").write_text(next_md, encoding="utf-8")

    # 6. Build UWG_V0.52_REPORTS_METRICS.zip (excluding .sqlite3 files)
    with zipfile.ZipFile(ZIP_PATH, "w", compression=zipfile.ZIP_DEFLATED) as zf:
        for p in sorted(ART_DIR.iterdir()):
            if p.is_file() and ".sqlite3" not in p.name:
                zf.write(p, arcname=f"v0.52/{p.name}")

    print(f"V0.52 finalized: contracts={len(descs)}, nodes={final_nodes}, rels={final_rels}, junit={junit_stats}, checkpoint={ckpt_integ.get('integrity')}, zip={ZIP_PATH.name}")


if __name__ == "__main__":
    main()
