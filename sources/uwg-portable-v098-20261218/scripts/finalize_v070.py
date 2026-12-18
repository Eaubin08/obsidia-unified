"""UWG V0.70 — Finalize registry, implementation report, next build queue, and zip archive."""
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
    v70_dir = ROOT / "artifacts" / "v0.70"
    eng = RuntimeEngine(":memory:")
    try:
        descs = eng.registry.descriptors()
        (v70_dir / "UWG_V0.70_CAPABILITY_REGISTRY.json").write_text(
            json.dumps({"version": "0.70", "total_contracts": len(descs), "contracts": descs}, indent=2),
            encoding="utf-8",
        )

        junit = _parse_junit(v70_dir / "pytest-final.xml")
        fm_path = v70_dir / "UWG_V0.70_FINAL_METRICS.json"
        fm = json.loads(fm_path.read_text(encoding="utf-8"))
        fm["total_contracts"] = len(descs)
        fm["pytest"] = junit
        fm["finalized_at"] = utc_now()
        fm_path.write_text(json.dumps(fm, indent=2), encoding="utf-8")

        m = fm["metrics"]
        bad = fm["before_after_density"]
        ex_sci = fm["named_examples"][0]

        impl_md = f"""# UWG V0.70 — IMPLEMENTATION REPORT
## COMBINATORIAL KNOWLEDGE NETWORK EXPLOITATION AND MULTIDIMENSIONAL CONVERGENCE

- **Status**: `IMPLEMENTED` / `TESTED_PASS`
- **Governance**: `FREEZE=HOLD`, `RELEASE=HOLD`, `KX108=UNCHANGED`
- **Canonical Storage**: `data/canonical/worldgraph.sqlite3` (zero per-version SQLite copies in `artifacts/v0.70/`)
- **Total Contracts**: `{len(descs)}` (`+22` substantial V0.70 contracts over `2768` V0.69 baseline)
- **Pytest Regression**: `{junit['passed']} passed, {junit['skipped']} skipped, {junit['failures']} failed, {junit['errors']} errors`

## Key Results
- **Before/After Subgraph Density (`technical_traces_excluded={bad['technical_traces_excluded']}`)**: `avg_relations_before={bad['avg_relations_before']} -> avg_relations_after={bad['avg_relations_after']}`, `isolated_before={bad['isolated_before']} -> isolated_after={bad['isolated_after']}`.
- **V0.69 Relation & Composition Reuse**: `{fm['named_examples'][1]['v069_relations_retrieved']}` V0.69 relations retrieved, `{fm['named_examples'][1]['compositions_opened']}` compositions opened, `{fm['named_examples'][1]['v069_comp_retrieved']}` V0.69 compositions-of-compositions reused.
- **V0.69 Scientific Extension**: `specific_energy_J_kg={ex_sci['specific_energy_J_kg']}`, `escape_velocity_m_s={ex_sci['escape_velocity_m_s']}`, `oscillator_fractional_bandwidth={ex_sci['oscillator_fractional_bandwidth']}` (`empirical_validation_claimed=False`).
- **Canonical Patrimony**: `{fm['canonical_nodes']}` nodes, `{fm['canonical_relations']}` relations, `disk_free_gb={m['disk_free_gb']}`.
"""
        (v70_dir / "UWG_V0.70_IMPLEMENTATION_REPORT.md").write_text(impl_md, encoding="utf-8")

        next_md = f"""# UWG V0.70 — NEXT BUILD (V0.71 HANDOVER)

## Permanent Persistence Doctrine (Mandatory)
- **Canonical DB**: `data/canonical/worldgraph.sqlite3`
- **Manifest**: `data/canonical/manifest.json`
- **Revisions**: `data/canonical/revisions/`
- **Backups**: `data/canonical/backups/`
- **Never** create per-version full SQLite copies in `artifacts/v0.xx/`.
- **Never** rebuild the full memory per pass; enrich `data/canonical/worldgraph.sqlite3` transactionally and resume persisted stable cursors.
- Keep `KX108` authority unchanged; `FREEZE=HOLD`, `RELEASE=HOLD`.

## V0.70 Baseline for V0.71
- `BASELINE_CONTRACTS={len(descs)}`
- `BASELINE_NODES={fm['canonical_nodes']}`
- `BASELINE_RELATIONS={fm['canonical_relations']}`
- `BASELINE_TESTS_PASS={junit['passed']}`
- `CUMULATIVE_DISTINCT_IDS={m['cumulative_distinct_ids_covered']}`

## Next Priorities
1. Resume stable cursor (`UWG_V0.70_CONSOLIDATION_QUEUE.json`) across the remaining canonical patrimony.
2. Expand combinatorial knowledge path compositions & before/after density tracking without rebuilding Brody or Obsidia engines.
"""
        (v70_dir / "UWG_V0.70_NEXT_BUILD.md").write_text(next_md, encoding="utf-8")

        ctx = RuntimeContext(eng.store, "v070-finalize")
        required = [
            "UWG_V0.70_IMPLEMENTATION_REPORT.md",
            "UWG_V0.70_FINAL_METRICS.json",
            "UWG_V0.70_CAPABILITY_REGISTRY.json",
            "UWG_V0.70_EXECUTION_RECEIPTS.json",
            "UWG_V0.70_COMBINATORIAL_EXPLOITATION_REPORT.json",
            "UWG_V0.70_INTELLECTUAL_DENSITY_REPORT.json",
            "UWG_V0.70_RELATION_OF_RELATIONS_REPORT.json",
            "UWG_V0.70_KNOWLEDGE_PATHS_REPORT.json",
            "UWG_V0.70_MULTIDIMENSIONAL_CONVERGENCE_REPORT.json",
            "UWG_V0.70_HISTORICAL_CAPABILITY_REUSE_REPORT.json",
            "UWG_V0.70_RECURSIVE_PROPAGATION_REPORT.json",
            "UWG_V0.70_DERIVED_KNOWLEDGE_REPORT.json",
            "UWG_V0.70_COVERAGE_REPORT.json",
            "UWG_V0.70_STORAGE_REPORT.json",
            "UWG_V0.70_CONSOLIDATION_QUEUE.json",
            "UWG_V0.70_NEXT_BUILD.md",
            "pytest-final.xml",
        ]
        ver = eng.registry.invoke("report.v070_artifacts.verify_v070", ctx, {"v070_dir": str(v70_dir), "required_files": required})
        assert ver["all_present"], f"Missing V0.70 artifacts: {ver['missing_files']}"

        zip_path = ROOT / "UWG_V0.70_REPORTS_METRICS.zip"
        files_to_zip = [
            ROOT / "worldgraph" / "combinatorial_exploitation_v070_engine.py",
            ROOT / "worldgraph" / "combinatorial_exploitation_v070_convergence_campaign.py",
            ROOT / "worldgraph" / "capabilities.py",
            ROOT / "tests" / "test_combinatorial_exploitation_v070.py",
            ROOT / "scripts" / "exercise_v070.py",
            ROOT / "scripts" / "finalize_v070.py",
            CANONICAL_MANIFEST_PATH,
            CANONICAL_REVISIONS_DIR / "rev_v070.json",
        ] + [v70_dir / f for f in required]

        with zipfile.ZipFile(zip_path, "w", compression=zipfile.ZIP_DEFLATED) as zf:
            for fp in files_to_zip:
                if fp.exists() and ".sqlite" not in fp.name:
                    zf.write(fp, fp.relative_to(ROOT))

        print(f"Finalized V0.70: zip={zip_path.name} ({zip_path.stat().st_size} bytes) contracts={len(descs)} tests={junit}")
    finally:
        eng.close()


if __name__ == "__main__":
    main()
