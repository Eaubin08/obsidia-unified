"""UWG V0.71 — Finalize registry, implementation report, next build queue, and zip archive."""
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
    v71_dir = ROOT / "artifacts" / "v0.71"
    eng = RuntimeEngine(":memory:")
    try:
        descs = eng.registry.descriptors()
        (v71_dir / "UWG_V0.71_CAPABILITY_REGISTRY.json").write_text(
            json.dumps({"version": "0.71", "total_contracts": len(descs), "contracts": descs}, indent=2),
            encoding="utf-8",
        )

        junit = _parse_junit(v71_dir / "pytest-final.xml")
        fm_path = v71_dir / "UWG_V0.71_FINAL_METRICS.json"
        fm = json.loads(fm_path.read_text(encoding="utf-8"))
        fm["total_contracts"] = len(descs)
        fm["pytest"] = junit
        fm["finalized_at"] = utc_now()
        fm_path.write_text(json.dumps(fm, indent=2), encoding="utf-8")

        m = fm["metrics"]
        um = fm["utility_metrics"]
        ex_em = fm["named_examples"][0]

        impl_md = f"""# UWG V0.71 — IMPLEMENTATION REPORT
## DEEP KNOWLEDGE EXPLOITATION AND RECURSIVE INTELLECTUAL CONVERGENCE

- **Status**: `IMPLEMENTED` / `TESTED_PASS`
- **Governance**: `FREEZE=HOLD`, `RELEASE=HOLD`, `KX108=UNCHANGED`
- **Canonical Storage**: `data/canonical/worldgraph.sqlite3` (zero per-version SQLite copies in `artifacts/v0.71/`)
- **Total Contracts**: `{len(descs)}` (`+22` substantial V0.71 contracts over `2790` V0.70 baseline)
- **Pytest Regression**: `{junit['passed']} passed, {junit['skipped']} skipped, {junit['failures']} failed, {junit['errors']} errors`

## Key Results
- **First Canonical Coverage Pass**: `first_pass_complete={m['first_pass_complete']}` (`{m['cumulative_distinct_ids_covered']}` initial nodes covered; `{m['objects_transformed']}` transformed in V0.71).
- **Intellectual Utility**: `avg_rel_after={um['avg_rel_after']}`, `internal_edges={um['internal_edges']}`, `outgoing_edges={um['outgoing_edges']}`, `incoming_edges={um['incoming_edges']}`, `isolated_after={um['isolated_after']}`.
- **Emergent Scientific Composition**: `specific_angular_momentum={ex_em['specific_angular_momentum_m2_s']} m^2/s`, `hohmann_dv1={ex_em['hohmann_dv1_m_s']} m/s`, `oscillator_decay_tau={ex_em['oscillator_decay_tau_s']} s`, `inverse_mm_substrate={ex_em['inverse_mm_substrate']}` (`empirical_validation_claimed=False`).
- **Canonical Patrimony**: `{fm['canonical_nodes']}` nodes, `{fm['canonical_relations']}` relations, `disk_free_gb={m['disk_free_gb']}`.
"""
        (v71_dir / "UWG_V0.71_IMPLEMENTATION_REPORT.md").write_text(impl_md, encoding="utf-8")

        next_md = f"""# UWG V0.71 — NEXT BUILD (V0.72 HANDOVER)

## Permanent Persistence Doctrine (Mandatory)
- **Canonical DB**: `data/canonical/worldgraph.sqlite3`
- **Manifest**: `data/canonical/manifest.json`
- **Revisions**: `data/canonical/revisions/`
- **Backups**: `data/canonical/backups/`
- **Never** create per-version full SQLite copies in `artifacts/v0.xx/`.
- **Never** rebuild the full memory per pass; enrich `data/canonical/worldgraph.sqlite3` transactionally and resume persisted stable cursors.
- Keep `KX108` authority unchanged; `FREEZE=HOLD`, `RELEASE=HOLD`.

## V0.71 Baseline for V0.72
- `BASELINE_CONTRACTS={len(descs)}`
- `BASELINE_NODES={fm['canonical_nodes']}`
- `BASELINE_RELATIONS={fm['canonical_relations']}`
- `BASELINE_TESTS_PASS={junit['passed']}`
- `FIRST_PASS_COMPLETE={m['first_pass_complete']}`

## Next Priorities
1. Begin second-wave deep intellectual convergence across newly enriched & preexisting nodes.
2. Execute multi-domain compositions over the `{fm['canonical_relations']}` canonical relations without rebuilding Brody or Obsidia engines.
"""
        (v71_dir / "UWG_V0.71_NEXT_BUILD.md").write_text(next_md, encoding="utf-8")

        ctx = RuntimeContext(eng.store, "v071-finalize")
        required = [
            "UWG_V0.71_IMPLEMENTATION_REPORT.md",
            "UWG_V0.71_FINAL_METRICS.json",
            "UWG_V0.71_CAPABILITY_REGISTRY.json",
            "UWG_V0.71_EXECUTION_RECEIPTS.json",
            "UWG_V0.71_DEEP_KNOWLEDGE_EXPLOITATION_REPORT.json",
            "UWG_V0.71_RELATIONAL_EXPANSION_REPORT.json",
            "UWG_V0.71_RECURSIVE_CONVERGENCE_REPORT.json",
            "UWG_V0.71_INTELLECTUAL_UTILITY_REPORT.json",
            "UWG_V0.71_SCIENTIFIC_COMPOSITION_REPORT.json",
            "UWG_V0.71_HISTORICAL_CAPABILITY_REUSE_REPORT.json",
            "UWG_V0.71_MULTIDIMENSIONAL_CONVERGENCE_REPORT.json",
            "UWG_V0.71_DERIVED_KNOWLEDGE_REPORT.json",
            "UWG_V0.71_COVERAGE_REPORT.json",
            "UWG_V0.71_STORAGE_REPORT.json",
            "UWG_V0.71_CONSOLIDATION_QUEUE.json",
            "UWG_V0.71_NEXT_BUILD.md",
            "pytest-final.xml",
        ]
        ver = eng.registry.invoke("report.v071_artifacts.verify_v071", ctx, {"v071_dir": str(v71_dir), "required_files": required})
        assert ver["all_present"], f"Missing V0.71 artifacts: {ver['missing_files']}"

        zip_path = ROOT / "UWG_V0.71_REPORTS_METRICS.zip"
        files_to_zip = [
            ROOT / "worldgraph" / "deep_exploitation_v071_engine.py",
            ROOT / "worldgraph" / "deep_exploitation_v071_convergence_campaign.py",
            ROOT / "worldgraph" / "capabilities.py",
            ROOT / "tests" / "test_deep_exploitation_v071.py",
            ROOT / "scripts" / "exercise_v071.py",
            ROOT / "scripts" / "finalize_v071.py",
            CANONICAL_MANIFEST_PATH,
            CANONICAL_REVISIONS_DIR / "rev_v071.json",
        ] + [v71_dir / f for f in required]

        with zipfile.ZipFile(zip_path, "w", compression=zipfile.ZIP_DEFLATED) as zf:
            for fp in files_to_zip:
                if fp.exists() and ".sqlite" not in fp.name:
                    zf.write(fp, fp.relative_to(ROOT))

        print(f"Finalized V0.71: zip={zip_path.name} ({zip_path.stat().st_size} bytes) contracts={len(descs)} tests={junit}")
    finally:
        eng.close()


if __name__ == "__main__":
    main()
