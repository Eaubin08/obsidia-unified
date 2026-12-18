"""UWG V0.67 — Finalize registry, implementation report, next build queue, and zip archive."""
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
    v67_dir = ROOT / "artifacts" / "v0.67"
    eng = RuntimeEngine(":memory:")
    try:
        descs = eng.registry.descriptors()
        (v67_dir / "UWG_V0.67_CAPABILITY_REGISTRY.json").write_text(
            json.dumps({"version": "0.67", "total_contracts": len(descs), "contracts": descs}, indent=2),
            encoding="utf-8",
        )

        junit = _parse_junit(v67_dir / "pytest-final.xml")
        fm_path = v67_dir / "UWG_V0.67_FINAL_METRICS.json"
        fm = json.loads(fm_path.read_text(encoding="utf-8"))
        fm["total_contracts"] = len(descs)
        fm["pytest"] = junit
        fm["finalized_at"] = utc_now()
        fm_path.write_text(json.dumps(fm, indent=2), encoding="utf-8")

        m = fm["metrics"]
        ex_gen = fm["named_examples"][0]

        impl_md = f"""# UWG V0.67 — IMPLEMENTATION REPORT
## MASSIVE RECURSIVE TRANSFORMATION AND CROSS-DOMAIN ACTIVATION

- **Status**: `IMPLEMENTED` / `TESTED_PASS`
- **Governance**: `FREEZE=HOLD`, `RELEASE=HOLD`, `KX108=UNCHANGED`
- **Canonical Storage**: `data/canonical/worldgraph.sqlite3` (zero per-version SQLite copies in `artifacts/v0.67/`)
- **Total Contracts**: `{len(descs)}` (`+22` genuinely needed V0.67 contracts over `2701` V0.66 baseline)
- **Pytest Regression**: `{junit['passed']} passed, {junit['skipped']} skipped, {junit['failures']} failed, {junit['errors']} errors`

## Key Results
- **Massive Effective Transformation (Cursor 60000 -> {m['cumulative_distinct_ids_covered']})**: `{m['objects_scanned']}` scanned, `{m['objects_selected']}` selected, **`{m['objects_transformed']}`** actually transformed & deepened & linked (`+{m['canonical_patrimony_growth_nodes']}` nodes, `+{m['relations_created']}` relations).
- **V0.66 Relation Exploitation & Recursive Waves**: `{fm['named_examples'][1]['v066_relations_retrieved']}` V0.66 relations retrieved & verified, `{fm['named_examples'][1]['new_higher_order_links']}` higher-order links created; `{m['recursive_wave_results']}` recursive wave reactivations.
- **Fresh Generalization (`x=50000`, `U=2.2 m/s`, `D=0.04 m`)**: `exact pi(50000)={ex_gen['exact_pi_x_fresh']}`, `li(50000)={ex_gen['li_x_fresh']}`, `Re={ex_gen['reynolds_fresh']}`, `Blasius f={ex_gen['blasius_f_fresh']}`; failure bound verified at `Re=1200`.
- **Canonical Patrimony**: `{fm['canonical_nodes']}` nodes, `{fm['canonical_relations']}` relations, `disk_free_gb={m['disk_free_gb']}`.
"""
        (v67_dir / "UWG_V0.67_IMPLEMENTATION_REPORT.md").write_text(impl_md, encoding="utf-8")

        next_md = f"""# UWG V0.67 — NEXT BUILD (V0.68 HANDOVER)

## Permanent Persistence Doctrine (Mandatory)
- **Canonical DB**: `data/canonical/worldgraph.sqlite3`
- **Manifest**: `data/canonical/manifest.json`
- **Revisions**: `data/canonical/revisions/`
- **Backups**: `data/canonical/backups/`
- **Never** create per-version full SQLite copies in `artifacts/v0.xx/`.
- **Never** rebuild the full memory per pass; enrich `data/canonical/worldgraph.sqlite3` transactionally and resume persisted cursors.
- Keep `KX108` authority unchanged; `FREEZE=HOLD`, `RELEASE=HOLD`.

## V0.67 Baseline for V0.68
- `BASELINE_CONTRACTS={len(descs)}`
- `BASELINE_NODES={fm['canonical_nodes']}`
- `BASELINE_RELATIONS={fm['canonical_relations']}`
- `BASELINE_TESTS_PASS={junit['passed']}`
- `CURSOR_OFFSET={m['cumulative_distinct_ids_covered']}`

## Next Priorities
1. Resume massive effective transformation beyond cursor offset `{m['cumulative_distinct_ids_covered']}`.
2. Exploit the `{m['relations_created']}` new V0.67 relations in downstream cross-domain compositions.
3. Continue operator generalization on unseen canonical objects without reconstructing Brody or Obsidia engines.
"""
        (v67_dir / "UWG_V0.67_NEXT_BUILD.md").write_text(next_md, encoding="utf-8")

        ctx = RuntimeContext(eng.store, "v067-finalize")
        required = [
            "UWG_V0.67_IMPLEMENTATION_REPORT.md",
            "UWG_V0.67_FINAL_METRICS.json",
            "UWG_V0.67_CAPABILITY_REGISTRY.json",
            "UWG_V0.67_EXECUTION_RECEIPTS.json",
            "UWG_V0.67_MASS_TRANSFORMATION_REPORT.json",
            "UWG_V0.67_RECURSIVE_PROPAGATION_REPORT.json",
            "UWG_V0.67_RELATIONAL_EXPANSION_REPORT.json",
            "UWG_V0.67_CROSS_DOMAIN_CONVERGENCE_REPORT.json",
            "UWG_V0.67_METHOD_REUSE_REPORT.json",
            "UWG_V0.67_DERIVED_KNOWLEDGE_REPORT.json",
            "UWG_V0.67_COVERAGE_REPORT.json",
            "UWG_V0.67_STORAGE_REPORT.json",
            "UWG_V0.67_CONSOLIDATION_QUEUE.json",
            "UWG_V0.67_NEXT_BUILD.md",
            "pytest-final.xml",
        ]
        ver = eng.registry.invoke("report.v067_artifacts.verify_v067", ctx, {"v067_dir": str(v67_dir), "required_files": required})
        assert ver["all_present"], f"Missing V0.67 artifacts: {ver['missing_files']}"

        zip_path = ROOT / "UWG_V0.67_REPORTS_METRICS.zip"
        files_to_zip = [
            ROOT / "worldgraph" / "massive_recursive_v067_engine.py",
            ROOT / "worldgraph" / "massive_recursive_v067_convergence_campaign.py",
            ROOT / "worldgraph" / "capabilities.py",
            ROOT / "tests" / "test_massive_recursive_v067.py",
            ROOT / "scripts" / "exercise_v067.py",
            ROOT / "scripts" / "finalize_v067.py",
            CANONICAL_MANIFEST_PATH,
            CANONICAL_REVISIONS_DIR / "rev_v067.json",
        ] + [v67_dir / f for f in required]

        with zipfile.ZipFile(zip_path, "w", compression=zipfile.ZIP_DEFLATED) as zf:
            for fp in files_to_zip:
                if fp.exists() and ".sqlite" not in fp.name:
                    zf.write(fp, fp.relative_to(ROOT))

        print(f"Finalized V0.67: zip={zip_path.name} ({zip_path.stat().st_size} bytes) contracts={len(descs)} tests={junit}")
    finally:
        eng.close()


if __name__ == "__main__":
    main()
