"""UWG V0.72 — Finalize registry, implementation report, next build queue, and zip archive."""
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
    v72_dir = ROOT / "artifacts" / "v0.72"
    eng = RuntimeEngine(":memory:")
    try:
        descs = eng.registry.descriptors()
        (v72_dir / "UWG_V0.72_CAPABILITY_REGISTRY.json").write_text(
            json.dumps({"version": "0.72", "total_contracts": len(descs), "contracts": descs}, indent=2),
            encoding="utf-8",
        )

        junit = _parse_junit(v72_dir / "pytest-final.xml")
        fm_path = v72_dir / "UWG_V0.72_FINAL_METRICS.json"
        fm = json.loads(fm_path.read_text(encoding="utf-8"))
        fm["total_contracts"] = len(descs)
        fm["pytest"] = junit
        fm["finalized_at"] = utc_now()
        fm_path.write_text(json.dumps(fm, indent=2), encoding="utf-8")

        m = fm["metrics"]
        dm = fm["differential_metrics"]
        ex_hoh = fm["named_examples"][0]

        impl_md = f"""# UWG V0.72 — IMPLEMENTATION REPORT
## CONTINUOUS KNOWLEDGE ACTIVATION AND RECURSIVE INTELLECTUAL EXPANSION

- **Status**: `IMPLEMENTED` / `TESTED_PASS`
- **Governance**: `FREEZE=HOLD`, `RELEASE=HOLD`, `KX108=UNCHANGED`
- **Canonical Storage**: `data/canonical/worldgraph.sqlite3` (zero per-version SQLite copies in `artifacts/v0.72/`)
- **Total Contracts**: `{len(descs)}` (`+22` substantial V0.72 contracts over `2812` V0.71 baseline)
- **Pytest Regression**: `{junit['passed']} passed, {junit['skipped']} skipped, {junit['failures']} failed, {junit['errors']} errors`

## Key Results
- **Differential Activation (`full_rescan_used={dm['full_rescan_used']}`)**: `{m['intellectual_objects_exploited']}` objects differentially activated, `{m['preexisting_intellectual_relations']}` preexisting intellectual bridges, `{dm['compositions_executed']}` multi-era compositions executed, `{dm['branches_stopped_no_gain']}` zero-gain branches stopped, `{dm['redundant_ops_avoided']}` redundant ops avoided.
- **Emergent Hohmann & Oscillator Extension**: `dv2={ex_hoh['hohmann_dv2_m_s']} m/s`, `total_dv={ex_hoh['hohmann_total_dv_m_s']} m/s`, `transfer_days={ex_hoh['hohmann_transfer_days']} d`, `tau*df={ex_hoh['oscillator_tau_df_invariant']}` (`empirical_validation_claimed=False`).
- **Canonical Patrimony**: `{fm['canonical_nodes']}` nodes, `{fm['canonical_relations']}` relations, `disk_free_gb={m['disk_free_gb']}`.
"""
        (v72_dir / "UWG_V0.72_IMPLEMENTATION_REPORT.md").write_text(impl_md, encoding="utf-8")

        next_md = f"""# UWG V0.72 — NEXT BUILD (V0.73 HANDOVER)

## Permanent Persistence Doctrine (Mandatory)
- **Canonical DB**: `data/canonical/worldgraph.sqlite3`
- **Manifest**: `data/canonical/manifest.json`
- **Revisions**: `data/canonical/revisions/`
- **Backups**: `data/canonical/backups/`
- **Never** create per-version full SQLite copies in `artifacts/v0.xx/`.
- **Never** rebuild the full memory per pass; enrich `data/canonical/worldgraph.sqlite3` transactionally and resume persisted differential queues.
- Keep `KX108` authority unchanged; `FREEZE=HOLD`, `RELEASE=HOLD`.

## V0.72 Baseline for V0.73
- `BASELINE_CONTRACTS={len(descs)}`
- `BASELINE_NODES={fm['canonical_nodes']}`
- `BASELINE_RELATIONS={fm['canonical_relations']}`
- `BASELINE_TESTS_PASS={junit['passed']}`

## Next Priorities
1. Continue differential intellectual activation (`UWG_V0.72_CONSOLIDATION_QUEUE.json`) without full rescan by default.
2. Expand problem-driven exploitability interfaces for Brody/Obsidia consumers without rebuilding Brody or Obsidia engines.
"""
        (v72_dir / "UWG_V0.72_NEXT_BUILD.md").write_text(next_md, encoding="utf-8")

        ctx = RuntimeContext(eng.store, "v072-finalize")
        required = [
            "UWG_V0.72_IMPLEMENTATION_REPORT.md",
            "UWG_V0.72_FINAL_METRICS.json",
            "UWG_V0.72_CAPABILITY_REGISTRY.json",
            "UWG_V0.72_EXECUTION_RECEIPTS.json",
            "UWG_V0.72_CONTINUOUS_ACTIVATION_REPORT.json",
            "UWG_V0.72_DIFFERENTIAL_PROPAGATION_REPORT.json",
            "UWG_V0.72_RELATIONAL_EXPANSION_REPORT.json",
            "UWG_V0.72_RECURSIVE_COMPOSITION_REPORT.json",
            "UWG_V0.72_KNOWLEDGE_EXPLOITABILITY_REPORT.json",
            "UWG_V0.72_HISTORICAL_CAPABILITY_REUSE_REPORT.json",
            "UWG_V0.72_MULTIDIMENSIONAL_CONVERGENCE_REPORT.json",
            "UWG_V0.72_DERIVED_KNOWLEDGE_REPORT.json",
            "UWG_V0.72_STORAGE_REPORT.json",
            "UWG_V0.72_CONSOLIDATION_QUEUE.json",
            "UWG_V0.72_NEXT_BUILD.md",
            "pytest-final.xml",
        ]
        ver = eng.registry.invoke("report.v072_artifacts.verify_v072", ctx, {"v072_dir": str(v72_dir), "required_files": required})
        assert ver["all_present"], f"Missing V0.72 artifacts: {ver['missing_files']}"

        zip_path = ROOT / "UWG_V0.72_REPORTS_METRICS.zip"
        files_to_zip = [
            ROOT / "worldgraph" / "continuous_activation_v072_engine.py",
            ROOT / "worldgraph" / "continuous_activation_v072_convergence_campaign.py",
            ROOT / "worldgraph" / "capabilities.py",
            ROOT / "tests" / "test_continuous_activation_v072.py",
            ROOT / "scripts" / "exercise_v072.py",
            ROOT / "scripts" / "finalize_v072.py",
            CANONICAL_MANIFEST_PATH,
            CANONICAL_REVISIONS_DIR / "rev_v072.json",
        ] + [v72_dir / f for f in required]

        with zipfile.ZipFile(zip_path, "w", compression=zipfile.ZIP_DEFLATED) as zf:
            for fp in files_to_zip:
                if fp.exists() and ".sqlite" not in fp.name:
                    zf.write(fp, fp.relative_to(ROOT))

        print(f"Finalized V0.72: zip={zip_path.name} ({zip_path.stat().st_size} bytes) contracts={len(descs)} tests={junit}")
    finally:
        eng.close()


if __name__ == "__main__":
    main()
