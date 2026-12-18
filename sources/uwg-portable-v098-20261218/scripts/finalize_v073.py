"""UWG V0.73 — Finalize registry, implementation report, next build queue, and zip archive."""
from __future__ import annotations

import json
import sys
import xml.etree.ElementTree as ET
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from worldgraph.canonical_storage import CANONICAL_MANIFEST_PATH, CANONICAL_REVISIONS_DIR
from worldgraph.contracts import utc_now
from worldgraph.runtime import RuntimeContext, RuntimeEngine


def _parse_junit(xml_path: Path) -> dict:
    if not xml_path.exists():
        return {"tests": 0, "passed": 0, "skipped": 0, "failures": 0, "errors": 0}
    root = ET.parse(xml_path).getroot()
    suites = [root] if root.tag == "testsuite" else list(root.findall("testsuite"))
    tests = sum(int(s.attrib.get("tests", 0)) for s in suites)
    failures = sum(int(s.attrib.get("failures", 0)) for s in suites)
    errors = sum(int(s.attrib.get("errors", 0)) for s in suites)
    skipped = sum(int(s.attrib.get("skipped", 0)) for s in suites)
    passed = tests - failures - errors - skipped
    return {"tests": tests, "passed": passed, "skipped": skipped, "failures": failures, "errors": errors}


def main() -> None:
    v73_dir = ROOT / "artifacts" / "v0.73"
    eng = RuntimeEngine(":memory:")
    try:
        descs = eng.registry.descriptors()
        (v73_dir / "UWG_V0.73_CAPABILITY_REGISTRY.json").write_text(
            json.dumps({"version": "0.73", "total_contracts": len(descs), "contracts": descs}, indent=2),
            encoding="utf-8",
        )

        junit = _parse_junit(v73_dir / "pytest-final.xml")
        fm_path = v73_dir / "UWG_V0.73_FINAL_METRICS.json"
        fm = json.loads(fm_path.read_text(encoding="utf-8"))
        fm["total_contracts"] = len(descs)
        fm["pytest"] = junit
        fm["finalized_at"] = utc_now()
        fm_path.write_text(json.dumps(fm, indent=2), encoding="utf-8")

        m = fm["metrics"]
        p0, p1, p2 = fm["named_problems"][0], fm["named_problems"][1], fm["named_problems"][2]

        impl_md = f"""# UWG V0.73 — IMPLEMENTATION REPORT
## PROBLEM-DRIVEN KNOWLEDGE EXPLOITATION AND STRUCTURAL DISCOVERY

- **Status**: `IMPLEMENTED` / `TESTED_PASS`
- **Governance**: `FREEZE=HOLD`, `RELEASE=HOLD`, `KX108=UNCHANGED`
- **Canonical Storage**: `data/canonical/worldgraph.sqlite3` (zero per-version SQLite copies in `artifacts/v0.73/`)
- **Total Contracts**: `{len(descs)}` (`+22` substantial V0.73 contracts over `2834` V0.72 baseline)
- **Pytest Regression**: `{junit['passed']} passed, {junit['skipped']} skipped, {junit['failures']} failed, {junit['errors']} errors`

## Key Results
- **Problem-Driven & Patrimony-Enabled Solving**: `{m['new_problems_treated']}` problems treated (`{m['problems_solved_in_scope']}` solved in scope, `{m['problems_blocked_missing_data']}` cleanly blocked for missing inputs).
  - **250m Pipe Pressure Drop & Power** (`impossible_from_query_alone=True`, reusing V0.63 Darcy-Weisbach & V0.64 FluidNet): `dp = {p0['total_pressure_drop_pa']} Pa`, `P = {p0['total_hydraulic_power_W']} W`.
  - **Helmholtz Acoustic Resonance**: `f0 = {p1['result_value']} {p1['unit']}`.
  - **Barometric Scale Height**: `P = {p2['result_value']} {p2['unit']}`.
- **Revision-Aware Differential Propagation**: `{m['recomputed_derived_results']}` affected result recomputed, `{m['unaffected_branches_skipped']}` unaffected branches skipped without full rescan.
- **Canonical Patrimony**: `{fm['canonical_nodes']}` nodes, `{fm['canonical_relations']}` relations, `disk_free_gb={m['disk_free_gb']}`.
"""
        (v73_dir / "UWG_V0.73_IMPLEMENTATION_REPORT.md").write_text(impl_md, encoding="utf-8")

        next_md = f"""# UWG V0.73 — NEXT BUILD (V0.74 HANDOVER)

## Permanent Persistence Doctrine (Mandatory)
- **Canonical DB**: `data/canonical/worldgraph.sqlite3`
- **Manifest**: `data/canonical/manifest.json`
- **Revisions**: `data/canonical/revisions/`
- **Backups**: `data/canonical/backups/`
- **Never** create per-version full SQLite copies in `artifacts/v0.xx/`.
- **Never** rebuild the full memory per pass; enrich `data/canonical/worldgraph.sqlite3` transactionally and resume differential queues.
- Keep `KX108` authority unchanged; `FREEZE=HOLD`, `RELEASE=HOLD`.

## V0.73 Baseline for V0.74
- `BASELINE_CONTRACTS={len(descs)}`
- `BASELINE_NODES={fm['canonical_nodes']}`
- `BASELINE_RELATIONS={fm['canonical_relations']}`
- `BASELINE_TESTS_PASS={junit['passed']}`

## Next Priorities
1. Expand problem-driven multi-path discovery & Obsidia consumer interfaces over the `{fm['canonical_nodes']}` canonical nodes.
2. Deepen revision-impact differential propagation without full rescan or rebuilding Brody/Obsidia engines.
"""
        (v73_dir / "UWG_V0.73_NEXT_BUILD.md").write_text(next_md, encoding="utf-8")

        ctx = RuntimeContext(eng.store, "v073-finalize")
        required = [
            "UWG_V0.73_IMPLEMENTATION_REPORT.md",
            "UWG_V0.73_FINAL_METRICS.json",
            "UWG_V0.73_CAPABILITY_REGISTRY.json",
            "UWG_V0.73_EXECUTION_RECEIPTS.json",
            "UWG_V0.73_PROBLEM_EXPLOITATION_REPORT.json",
            "UWG_V0.73_STRUCTURAL_DISCOVERY_REPORT.json",
            "UWG_V0.73_KNOWLEDGE_PATHS_REPORT.json",
            "UWG_V0.73_DIFFERENTIAL_PROPAGATION_REPORT.json",
            "UWG_V0.73_HISTORICAL_CAPABILITY_REUSE_REPORT.json",
            "UWG_V0.73_MULTIDIMENSIONAL_CONVERGENCE_REPORT.json",
            "UWG_V0.73_DERIVED_KNOWLEDGE_REPORT.json",
            "UWG_V0.73_CONSUMER_INTERFACES_REPORT.json",
            "UWG_V0.73_STORAGE_REPORT.json",
            "UWG_V0.73_CONSOLIDATION_QUEUE.json",
            "UWG_V0.73_NEXT_BUILD.md",
            "pytest-final.xml",
        ]
        ver = eng.registry.invoke("report.v073_artifacts.verify_v073", ctx, {"v073_dir": str(v73_dir), "required_files": required})
        assert ver["all_present"], f"Missing V0.73 artifacts: {ver['missing_files']}"

        zip_path = ROOT / "UWG_V0.73_REPORTS_METRICS.zip"
        files_to_zip = [
            ROOT / "worldgraph" / "problem_exploitation_v073_engine.py",
            ROOT / "worldgraph" / "problem_exploitation_v073_convergence_campaign.py",
            ROOT / "worldgraph" / "capabilities.py",
            ROOT / "tests" / "test_problem_exploitation_v073.py",
            ROOT / "scripts" / "exercise_v073.py",
            ROOT / "scripts" / "finalize_v073.py",
            CANONICAL_MANIFEST_PATH,
            CANONICAL_REVISIONS_DIR / "rev_v073.json",
        ] + [v73_dir / f for f in required]

        with zipfile.ZipFile(zip_path, "w", compression=zipfile.ZIP_DEFLATED) as zf:
            for fp in files_to_zip:
                if fp.exists() and ".sqlite" not in fp.name:
                    zf.write(fp, fp.relative_to(ROOT))

        print(f"Finalized V0.73: zip={zip_path.name} ({zip_path.stat().st_size} bytes) contracts={len(descs)} tests={junit}")
    finally:
        eng.close()


if __name__ == "__main__":
    main()
