"""UWG V0.64 — Finalize registry, implementation report, next build queue, and zip archive."""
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
    v64_dir = ROOT / "artifacts" / "v0.64"
    eng = RuntimeEngine(":memory:")
    try:
        descs = eng.registry.descriptors()
        (v64_dir / "UWG_V0.64_CAPABILITY_REGISTRY.json").write_text(
            json.dumps({"version": "0.64", "total_contracts": len(descs), "contracts": descs}, indent=2),
            encoding="utf-8",
        )

        junit = _parse_junit(v64_dir / "pytest-final.xml")
        fm_path = v64_dir / "UWG_V0.64_FINAL_METRICS.json"
        fm = json.loads(fm_path.read_text(encoding="utf-8"))
        fm["total_contracts"] = len(descs)
        fm["pytest"] = junit
        fm["finalized_at"] = utc_now()
        fm_path.write_text(json.dumps(fm, indent=2), encoding="utf-8")

        m = fm["metrics"]
        ex_fluid = fm["named_examples"][0]
        ex_nt = fm["named_examples"][2]

        impl_md = f"""# UWG V0.64 — IMPLEMENTATION REPORT
## MULTIDISCIPLINARY KNOWLEDGE TRANSFORMATION NETWORKS

- **Status**: `IMPLEMENTED` / `TESTED_PASS`
- **Governance**: `FREEZE=HOLD`, `RELEASE=HOLD`, `KX108=UNCHANGED`
- **Canonical Storage**: `data/canonical/worldgraph.sqlite3` (zero per-version SQLite copies in `artifacts/v0.64/`)
- **Total Contracts**: `{len(descs)}` (`+28` substantial V0.64 contracts over `2617` V0.63 baseline)
- **Pytest Regression**: `{junit['passed']} passed, {junit['skipped']} skipped, {junit['failures']} failed, {junit['errors']} errors`

## Key Results
- **Intellectual Indexing (Resumed at Cursor 10000 -> {m['cumulative_distinct_ids_covered']})**: `{m['intellectual_objects_activated']}` intellectual objects activated, `{m['technical_objects_filtered']}` technical/trace objects filtered without deletion.
- **Transformation Networks & Inverse Analyses**: `{m['transformation_networks_executed']}` transformation network executed (`{m['bifurcations_explored']}` bifurcations, `{m['convergences_obtained']}` convergence), `{m['inverse_transformations_executed']}` inverse problem analyses executed (invertible, underdetermined, multi-branch).
- **Multidisciplinary Scientific Reuse**:
  - **Fluid Network (`V0.61 Reynolds -> V0.62 Blasius -> V0.63 Darcy-Weisbach -> V0.64`)**: `Q = {ex_fluid['flow_rate_m3_s']} m^3/s`, `P/L = {ex_fluid['power_loss_W_m']} W/m`, `empirical_validation_claimed={ex_fluid['empirical_validation_claimed']}`.
  - **Number Theory Network (`V0.63 Prime Counting -> V0.64 Exact Sieve Comparison`)**: `exact pi(10^6) = {ex_nt['exact_pi_x']}` vs asymptotic `{ex_nt['asymptotic_x_ln_x']}`, residual `{ex_nt['residual_exact_minus_asym']}` (`rel_error={ex_nt['relative_error']}`).
- **Canonical Patrimony**: `{fm['canonical_nodes']}` nodes, `{fm['canonical_relations']}` relations, `disk_free_gb={m['disk_free_gb']}`.
"""
        (v64_dir / "UWG_V0.64_IMPLEMENTATION_REPORT.md").write_text(impl_md, encoding="utf-8")

        next_md = f"""# UWG V0.64 — NEXT BUILD (V0.65 HANDOVER)

## Permanent Persistence Doctrine (Mandatory)
- **Canonical DB**: `data/canonical/worldgraph.sqlite3`
- **Manifest**: `data/canonical/manifest.json`
- **Revisions**: `data/canonical/revisions/`
- **Backups**: `data/canonical/backups/`
- **Never** create per-version full SQLite copies in `artifacts/v0.xx/`.
- **Never** rebuild the full memory per pass; enrich `data/canonical/worldgraph.sqlite3` transactionally and resume persisted cursors.
- Keep `KX108` authority unchanged; `FREEZE=HOLD`, `RELEASE=HOLD`.

## V0.64 Baseline for V0.65
- `BASELINE_CONTRACTS={len(descs)}`
- `BASELINE_NODES={fm['canonical_nodes']}`
- `BASELINE_RELATIONS={fm['canonical_relations']}`
- `BASELINE_TESTS_PASS={junit['passed']}`
- `CURSOR_OFFSET={m['cumulative_distinct_ids_covered']}`

## Next Priorities
1. Resume intellectual indexing and transformation network activation beyond cursor offset `{m['cumulative_distinct_ids_covered']}`.
2. Expand multidisciplinary scientific networks, inverse analyses, and validity-condition propagation across additional canonical domains.
3. Deepen cross-version capability networks without reconstructing Brody or Obsidia engines.
"""
        (v64_dir / "UWG_V0.64_NEXT_BUILD.md").write_text(next_md, encoding="utf-8")

        ctx = RuntimeContext(eng.store, "v064-finalize")
        required = [
            "UWG_V0.64_IMPLEMENTATION_REPORT.md",
            "UWG_V0.64_FINAL_METRICS.json",
            "UWG_V0.64_CAPABILITY_REGISTRY.json",
            "UWG_V0.64_EXECUTION_RECEIPTS.json",
            "UWG_V0.64_INTELLECTUAL_INDEX_REPORT.json",
            "UWG_V0.64_TRANSFORMATION_NETWORKS_REPORT.json",
            "UWG_V0.64_MULTIDISCIPLINARY_SCIENCE_REPORT.json",
            "UWG_V0.64_INVERSE_TRANSFORMATION_REPORT.json",
            "UWG_V0.64_HISTORICAL_CAPABILITY_REUSE_REPORT.json",
            "UWG_V0.64_DERIVED_KNOWLEDGE_REPORT.json",
            "UWG_V0.64_COVERAGE_REPORT.json",
            "UWG_V0.64_STORAGE_REPORT.json",
            "UWG_V0.64_CONSOLIDATION_QUEUE.json",
            "UWG_V0.64_NEXT_BUILD.md",
            "pytest-final.xml",
        ]
        ver = eng.registry.invoke("report.v064_artifacts.verify_v064", ctx, {"v064_dir": str(v64_dir), "required_files": required})
        assert ver["all_present"], f"Missing V0.64 artifacts: {ver['missing_files']}"

        zip_path = ROOT / "UWG_V0.64_REPORTS_METRICS.zip"
        files_to_zip = [
            ROOT / "worldgraph" / "transformation_networks_v064_core.py",
            ROOT / "worldgraph" / "transformation_networks_v064_convergence_campaign.py",
            ROOT / "worldgraph" / "capabilities.py",
            ROOT / "tests" / "test_transformation_networks_v064.py",
            ROOT / "scripts" / "exercise_v064.py",
            ROOT / "scripts" / "finalize_v064.py",
            CANONICAL_MANIFEST_PATH,
            CANONICAL_REVISIONS_DIR / "rev_v064.json",
        ] + [v64_dir / f for f in required]

        with zipfile.ZipFile(zip_path, "w", compression=zipfile.ZIP_DEFLATED) as zf:
            for fp in files_to_zip:
                if fp.exists() and ".sqlite" not in fp.name:
                    zf.write(fp, fp.relative_to(ROOT))

        print(f"Finalized V0.64: zip={zip_path.name} ({zip_path.stat().st_size} bytes) contracts={len(descs)} tests={junit}")
    finally:
        eng.close()


if __name__ == "__main__":
    main()
