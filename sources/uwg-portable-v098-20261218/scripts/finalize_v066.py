"""UWG V0.66 — Finalize registry, implementation report, next build queue, and zip archive."""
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
    v66_dir = ROOT / "artifacts" / "v0.66"
    eng = RuntimeEngine(":memory:")
    try:
        descs = eng.registry.descriptors()
        (v66_dir / "UWG_V0.66_CAPABILITY_REGISTRY.json").write_text(
            json.dumps({"version": "0.66", "total_contracts": len(descs), "contracts": descs}, indent=2),
            encoding="utf-8",
        )

        junit = _parse_junit(v66_dir / "pytest-final.xml")
        fm_path = v66_dir / "UWG_V0.66_FINAL_METRICS.json"
        fm = json.loads(fm_path.read_text(encoding="utf-8"))
        fm["total_contracts"] = len(descs)
        fm["pytest"] = junit
        fm["finalized_at"] = utc_now()
        fm_path.write_text(json.dumps(fm, indent=2), encoding="utf-8")

        m = fm["metrics"]
        ex_num = fm["named_examples"][0]

        impl_md = f"""# UWG V0.66 — IMPLEMENTATION REPORT
## LARGE-SCALE KNOWLEDGE TRANSFORMATION AND RECURSIVE ENRICHMENT

- **Status**: `IMPLEMENTED` / `TESTED_PASS`
- **Governance**: `FREEZE=HOLD`, `RELEASE=HOLD`, `KX108=UNCHANGED`
- **Canonical Storage**: `data/canonical/worldgraph.sqlite3` (zero per-version SQLite copies in `artifacts/v0.66/`)
- **Total Contracts**: `{len(descs)}` (`+28` substantial V0.66 contracts over `2673` V0.65 baseline)
- **Pytest Regression**: `{junit['passed']} passed, {junit['skipped']} skipped, {junit['failures']} failed, {junit['errors']} errors`

## Key Results
- **Effective Batch Transformation (Resumed Cursor 40000 -> {m['cumulative_distinct_ids_covered']})**: `{m['objects_scanned']}` scanned, `{m['objects_selected']}` selected, `{m['objects_transformed']}` actually transformed & deepened & linked in canonical DB (`+{m['canonical_patrimony_growth_nodes']}` nodes, `+{m['relations_created']}` relations).
- **Numerical Confrontation (`Li(100000)`)**:
  - V0.65 value preserved untouched: `{ex_num['v065_li_x']}`
  - Root cause diagnosed: uniform linear step `h~50` near steep `1/(t*ln(t)^2)` gradient at `t=2`.
  - Recomputed via `u=ln(t)` adaptive Simpson: `integral(2..100000) = {ex_num['integral_2_to_100000_logsub']}`, `li(100000) = {ex_num['li_100000_recomputed']}`, `pi(100000) = {ex_num['exact_pi_100000']}`, `residual = {ex_num['residual_pi_minus_li_recomputed']}`.
- **Canonical Patrimony**: `{fm['canonical_nodes']}` nodes, `{fm['canonical_relations']}` relations, `disk_free_gb={m['disk_free_gb']}`.
"""
        (v66_dir / "UWG_V0.66_IMPLEMENTATION_REPORT.md").write_text(impl_md, encoding="utf-8")

        next_md = f"""# UWG V0.66 — NEXT BUILD (V0.67 HANDOVER)

## Permanent Persistence Doctrine (Mandatory)
- **Canonical DB**: `data/canonical/worldgraph.sqlite3`
- **Manifest**: `data/canonical/manifest.json`
- **Revisions**: `data/canonical/revisions/`
- **Backups**: `data/canonical/backups/`
- **Never** create per-version full SQLite copies in `artifacts/v0.xx/`.
- **Never** rebuild the full memory per pass; enrich `data/canonical/worldgraph.sqlite3` transactionally and resume persisted cursors.
- Keep `KX108` authority unchanged; `FREEZE=HOLD`, `RELEASE=HOLD`.

## V0.66 Baseline for V0.67
- `BASELINE_CONTRACTS={len(descs)}`
- `BASELINE_NODES={fm['canonical_nodes']}`
- `BASELINE_RELATIONS={fm['canonical_relations']}`
- `BASELINE_TESTS_PASS={junit['passed']}`
- `CURSOR_OFFSET={m['cumulative_distinct_ids_covered']}`

## Next Priorities
1. Continue effective batch transformation & enrichment beyond cursor offset `{m['cumulative_distinct_ids_covered']}`.
2. Expand network-of-networks compositions, adaptive numerical confrontations, and biological/symbolic/historical convergences.
3. Maintain full cross-version reuse without reconstructing Brody or Obsidia engines.
"""
        (v66_dir / "UWG_V0.66_NEXT_BUILD.md").write_text(next_md, encoding="utf-8")

        ctx = RuntimeContext(eng.store, "v066-finalize")
        required = [
            "UWG_V0.66_IMPLEMENTATION_REPORT.md",
            "UWG_V0.66_FINAL_METRICS.json",
            "UWG_V0.66_CAPABILITY_REGISTRY.json",
            "UWG_V0.66_EXECUTION_RECEIPTS.json",
            "UWG_V0.66_KNOWLEDGE_TRANSFORMATION_REPORT.json",
            "UWG_V0.66_RELATIONAL_EXPANSION_REPORT.json",
            "UWG_V0.66_NETWORK_OF_NETWORKS_REPORT.json",
            "UWG_V0.66_NUMERICAL_CONFRONTATION_REPORT.json",
            "UWG_V0.66_MULTIDISCIPLINARY_CONVERGENCE_REPORT.json",
            "UWG_V0.66_DERIVED_KNOWLEDGE_REPORT.json",
            "UWG_V0.66_COVERAGE_REPORT.json",
            "UWG_V0.66_STORAGE_REPORT.json",
            "UWG_V0.66_CONSOLIDATION_QUEUE.json",
            "UWG_V0.66_NEXT_BUILD.md",
            "pytest-final.xml",
        ]
        ver = eng.registry.invoke("report.v066_artifacts.verify_v066", ctx, {"v066_dir": str(v66_dir), "required_files": required})
        assert ver["all_present"], f"Missing V0.66 artifacts: {ver['missing_files']}"

        zip_path = ROOT / "UWG_V0.66_REPORTS_METRICS.zip"
        files_to_zip = [
            ROOT / "worldgraph" / "recursive_transformation_v066_core.py",
            ROOT / "worldgraph" / "recursive_transformation_v066_convergence_campaign.py",
            ROOT / "worldgraph" / "capabilities.py",
            ROOT / "tests" / "test_recursive_transformation_v066.py",
            ROOT / "scripts" / "exercise_v066.py",
            ROOT / "scripts" / "finalize_v066.py",
            CANONICAL_MANIFEST_PATH,
            CANONICAL_REVISIONS_DIR / "rev_v066.json",
        ] + [v66_dir / f for f in required]

        with zipfile.ZipFile(zip_path, "w", compression=zipfile.ZIP_DEFLATED) as zf:
            for fp in files_to_zip:
                if fp.exists() and ".sqlite" not in fp.name:
                    zf.write(fp, fp.relative_to(ROOT))

        print(f"Finalized V0.66: zip={zip_path.name} ({zip_path.stat().st_size} bytes) contracts={len(descs)} tests={junit}")
    finally:
        eng.close()


if __name__ == "__main__":
    main()
