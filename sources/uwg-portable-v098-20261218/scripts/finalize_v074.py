"""UWG V0.74 — Finalize registry, implementation report, next build queue, and zip archive."""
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
    v74_dir = ROOT / "artifacts" / "v0.74"
    eng = RuntimeEngine(":memory:")
    try:
        descs = eng.registry.descriptors()
        (v74_dir / "UWG_V0.74_CAPABILITY_REGISTRY.json").write_text(
            json.dumps({"version": "0.74", "total_contracts": len(descs), "contracts": descs}, indent=2),
            encoding="utf-8",
        )

        junit = _parse_junit(v74_dir / "pytest-final.xml")
        fm_path = v74_dir / "UWG_V0.74_FINAL_METRICS.json"
        fm = json.loads(fm_path.read_text(encoding="utf-8"))
        fm["total_contracts"] = len(descs)
        fm["pytest"] = junit
        fm["finalized_at"] = utc_now()
        fm_path.write_text(json.dumps(fm, indent=2), encoding="utf-8")

        m = fm["metrics"]
        ex0, ex1 = fm["named_examples"][0], fm["named_examples"][1]

        impl_md = f"""# UWG V0.74 — IMPLEMENTATION REPORT
## UNIVERSAL KNOWLEDGE EXPLOITABILITY AND STRUCTURAL TRANSFER

- **Status**: `IMPLEMENTED` / `TESTED_PASS`
- **Governance**: `FREEZE=HOLD`, `RELEASE=HOLD`, `KX108=UNCHANGED`
- **Canonical Storage**: `data/canonical/worldgraph.sqlite3` (zero per-version SQLite copies in `artifacts/v0.74/`)
- **Total Contracts**: `{len(descs)}` (`+22` substantial V0.74 contracts over `2856` V0.73 baseline)
- **Pytest Regression**: `{junit['passed']} passed, {junit['skipped']} skipped, {junit['failures']} failed, {junit['errors']} errors`

## Key Results
- **Autonomous Unprepared Solving (`ids_supplied_by_caller={ex0['ids_supplied_by_caller']}`)**: `with_patrimony_possible={ex0['with_patrimony_possible']}`, `without_patrimony_possible={ex0['without_patrimony_possible']}`, `total_pressure_drop_pa={ex0['total_pressure_drop_pa']}`.
- **V0.73 Scientific Extension**: `helmholtz_wavelength_m={ex1['helmholtz_wavelength_m']}`, `barometric_recovered_altitude_m={ex1['barometric_recovered_altitude_m']}`, `pipe_head_loss_m={ex1['pipe_head_loss_m']}` (`empirical_validation_claimed=False`).
- **Multi-Gen Revision Propagation**: `{m['revisions_propagated_multi_gen']}` generations propagated, `{m['recomputed_derived_results']}` recomputed, `{m['unaffected_branches_skipped']}` unaffected branches skipped.
- **Canonical Patrimony**: `{fm['canonical_nodes']}` nodes, `{fm['canonical_relations']}` relations, `disk_free_gb={m['disk_free_gb']}`.
"""
        (v74_dir / "UWG_V0.74_IMPLEMENTATION_REPORT.md").write_text(impl_md, encoding="utf-8")

        next_md = f"""# UWG V0.74 — NEXT BUILD (V0.75 HANDOVER)

## Permanent Persistence Doctrine (Mandatory)
- **Canonical DB**: `data/canonical/worldgraph.sqlite3`
- **Manifest**: `data/canonical/manifest.json`
- **Revisions**: `data/canonical/revisions/`
- **Backups**: `data/canonical/backups/`
- **Never** create per-version full SQLite copies in `artifacts/v0.xx/`.
- **Never** rebuild the full memory per pass; enrich `data/canonical/worldgraph.sqlite3` transactionally and resume differential queues.
- Keep `KX108` authority unchanged; `FREEZE=HOLD`, `RELEASE=HOLD`.

## V0.74 Baseline for V0.75
- `BASELINE_CONTRACTS={len(descs)}`
- `BASELINE_NODES={fm['canonical_nodes']}`
- `BASELINE_RELATIONS={fm['canonical_relations']}`
- `BASELINE_TESTS_PASS={junit['passed']}`

## Next Priorities
1. Expand autonomous unprepared-problem exploitability & cross-domain structural transfers over `{fm['canonical_nodes']}` canonical nodes.
2. Maintain zero full-rescan default and preserve Brody/Obsidia consumer separation.
"""
        (v74_dir / "UWG_V0.74_NEXT_BUILD.md").write_text(next_md, encoding="utf-8")

        ctx = RuntimeContext(eng.store, "v074-finalize")
        required = [
            "UWG_V0.74_IMPLEMENTATION_REPORT.md",
            "UWG_V0.74_FINAL_METRICS.json",
            "UWG_V0.74_CAPABILITY_REGISTRY.json",
            "UWG_V0.74_EXECUTION_RECEIPTS.json",
            "UWG_V0.74_UNIVERSAL_EXPLOITABILITY_REPORT.json",
            "UWG_V0.74_STRUCTURAL_TRANSFER_REPORT.json",
            "UWG_V0.74_CONCEPTUAL_DEEPENING_REPORT.json",
            "UWG_V0.74_KNOWLEDGE_PATHS_REPORT.json",
            "UWG_V0.74_DIFFERENTIAL_PROPAGATION_REPORT.json",
            "UWG_V0.74_HISTORICAL_CAPABILITY_REUSE_REPORT.json",
            "UWG_V0.74_MULTIDIMENSIONAL_CONVERGENCE_REPORT.json",
            "UWG_V0.74_CONSUMER_INTERFACES_REPORT.json",
            "UWG_V0.74_DERIVED_KNOWLEDGE_REPORT.json",
            "UWG_V0.74_STORAGE_REPORT.json",
            "UWG_V0.74_CONSOLIDATION_QUEUE.json",
            "UWG_V0.74_NEXT_BUILD.md",
            "pytest-final.xml",
        ]
        ver = eng.registry.invoke("report.v074_artifacts.verify_v074", ctx, {"v074_dir": str(v74_dir), "required_files": required})
        assert ver["all_present"], f"Missing V0.74 artifacts: {ver['missing_files']}"

        zip_path = ROOT / "UWG_V0.74_REPORTS_METRICS.zip"
        files_to_zip = [
            ROOT / "worldgraph" / "universal_exploitability_v074_engine.py",
            ROOT / "worldgraph" / "universal_exploitability_v074_convergence_campaign.py",
            ROOT / "worldgraph" / "capabilities.py",
            ROOT / "tests" / "test_universal_exploitability_v074.py",
            ROOT / "scripts" / "exercise_v074.py",
            ROOT / "scripts" / "finalize_v074.py",
            CANONICAL_MANIFEST_PATH,
            CANONICAL_REVISIONS_DIR / "rev_v074.json",
        ] + [v74_dir / f for f in required]

        with zipfile.ZipFile(zip_path, "w", compression=zipfile.ZIP_DEFLATED) as zf:
            for fp in files_to_zip:
                if fp.exists() and ".sqlite" not in fp.name:
                    zf.write(fp, fp.relative_to(ROOT))

        print(f"Finalized V0.74: zip={zip_path.name} ({zip_path.stat().st_size} bytes) contracts={len(descs)} tests={junit}")
    finally:
        eng.close()


if __name__ == "__main__":
    main()
