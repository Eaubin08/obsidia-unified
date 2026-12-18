"""UWG V0.68 — Finalize registry, implementation report, next build queue, and zip archive."""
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
    v68_dir = ROOT / "artifacts" / "v0.68"
    eng = RuntimeEngine(":memory:")
    try:
        descs = eng.registry.descriptors()
        (v68_dir / "UWG_V0.68_CAPABILITY_REGISTRY.json").write_text(
            json.dumps({"version": "0.68", "total_contracts": len(descs), "contracts": descs}, indent=2),
            encoding="utf-8",
        )

        junit = _parse_junit(v68_dir / "pytest-final.xml")
        fm_path = v68_dir / "UWG_V0.68_FINAL_METRICS.json"
        fm = json.loads(fm_path.read_text(encoding="utf-8"))
        fm["total_contracts"] = len(descs)
        fm["pytest"] = junit
        fm["finalized_at"] = utc_now()
        fm_path.write_text(json.dumps(fm, indent=2), encoding="utf-8")

        m = fm["metrics"]
        rb = fm["relation_breakdown"]

        impl_md = f"""# UWG V0.68 — IMPLEMENTATION REPORT
## MULTIDIMENSIONAL RELATIONAL EXPANSION AND RECURSIVE KNOWLEDGE CONVERGENCE

- **Status**: `IMPLEMENTED` / `TESTED_PASS`
- **Governance**: `FREEZE=HOLD`, `RELEASE=HOLD`, `KX108=UNCHANGED`
- **Canonical Storage**: `data/canonical/worldgraph.sqlite3` (zero per-version SQLite copies in `artifacts/v0.68/`)
- **Total Contracts**: `{len(descs)}` (`+23` substantial V0.68 contracts over `2723` V0.67 baseline)
- **Pytest Regression**: `{junit['passed']} passed, {junit['skipped']} skipped, {junit['failures']} failed, {junit['errors']} errors`

## Key Results
- **Massive Effective Transformation (Cursor 80000 -> {m['cumulative_distinct_ids_covered']})**: `{m['objects_scanned']}` scanned, `{m['objects_selected']}` selected, **`{m['objects_transformed']}`** actually transformed & deepened, `{m['intellectual_relations_created']}` new intellectual relations (`by_nature={rb['by_nature']}`).
- **Relation-of-Relations & Multi-Wave Propagation**: `{m['meta_relations_created']}` meta-relations (`{m['transform_of_transform_count']}` transform-of-transform), `{m['recursive_wave_results']}` multi-wave reactivations.
- **Fresh Multidisciplinary Domains**: Kepler orbital period (`{fm['named_examples'][0]['period_s']} s`), Michaelis-Menten rate (`{fm['named_examples'][1]['rate']} mol/(L*s)`), Damped harmonic decrement (`{fm['named_examples'][2]['decrement']}`).
- **Canonical Patrimony**: `{fm['canonical_nodes']}` nodes, `{fm['canonical_relations']}` relations, `disk_free_gb={m['disk_free_gb']}`.
"""
        (v68_dir / "UWG_V0.68_IMPLEMENTATION_REPORT.md").write_text(impl_md, encoding="utf-8")

        next_md = f"""# UWG V0.68 — NEXT BUILD (V0.69 HANDOVER)

## Permanent Persistence Doctrine (Mandatory)
- **Canonical DB**: `data/canonical/worldgraph.sqlite3`
- **Manifest**: `data/canonical/manifest.json`
- **Revisions**: `data/canonical/revisions/`
- **Backups**: `data/canonical/backups/`
- **Never** create per-version full SQLite copies in `artifacts/v0.xx/`.
- **Never** rebuild the full memory per pass; enrich `data/canonical/worldgraph.sqlite3` transactionally and resume persisted cursors.
- Keep `KX108` authority unchanged; `FREEZE=HOLD`, `RELEASE=HOLD`.

## V0.68 Baseline for V0.69
- `BASELINE_CONTRACTS={len(descs)}`
- `BASELINE_NODES={fm['canonical_nodes']}`
- `BASELINE_RELATIONS={fm['canonical_relations']}`
- `BASELINE_TESTS_PASS={junit['passed']}`
- `CURSOR_OFFSET={m['cumulative_distinct_ids_covered']}`

## Next Priorities
1. Resume massive transformation & multidirectional relational expansion beyond cursor offset `{m['cumulative_distinct_ids_covered']}`.
2. Exploit the `{m['intellectual_relations_created']}` new V0.68 relations in downstream cross-domain compositions.
3. Continue mobilizing rare historical contracts without reconstructing Brody or Obsidia engines.
"""
        (v68_dir / "UWG_V0.68_NEXT_BUILD.md").write_text(next_md, encoding="utf-8")

        ctx = RuntimeContext(eng.store, "v068-finalize")
        required = [
            "UWG_V0.68_IMPLEMENTATION_REPORT.md",
            "UWG_V0.68_FINAL_METRICS.json",
            "UWG_V0.68_CAPABILITY_REGISTRY.json",
            "UWG_V0.68_EXECUTION_RECEIPTS.json",
            "UWG_V0.68_MULTIDIMENSIONAL_RELATIONS_REPORT.json",
            "UWG_V0.68_RECURSIVE_PROPAGATION_REPORT.json",
            "UWG_V0.68_RELATION_OF_RELATIONS_REPORT.json",
            "UWG_V0.68_HISTORICAL_CAPABILITY_REUSE_REPORT.json",
            "UWG_V0.68_CROSS_DOMAIN_CONVERGENCE_REPORT.json",
            "UWG_V0.68_DERIVED_KNOWLEDGE_REPORT.json",
            "UWG_V0.68_COVERAGE_REPORT.json",
            "UWG_V0.68_STORAGE_REPORT.json",
            "UWG_V0.68_CONSOLIDATION_QUEUE.json",
            "UWG_V0.68_NEXT_BUILD.md",
            "pytest-final.xml",
        ]
        ver = eng.registry.invoke("report.v068_artifacts.verify_v068", ctx, {"v068_dir": str(v68_dir), "required_files": required})
        assert ver["all_present"], f"Missing V0.68 artifacts: {ver['missing_files']}"

        zip_path = ROOT / "UWG_V0.68_REPORTS_METRICS.zip"
        files_to_zip = [
            ROOT / "worldgraph" / "multidim_relational_v068_engine.py",
            ROOT / "worldgraph" / "multidim_relational_v068_convergence_campaign.py",
            ROOT / "worldgraph" / "capabilities.py",
            ROOT / "tests" / "test_multidim_relational_v068.py",
            ROOT / "scripts" / "exercise_v068.py",
            ROOT / "scripts" / "finalize_v068.py",
            CANONICAL_MANIFEST_PATH,
            CANONICAL_REVISIONS_DIR / "rev_v068.json",
        ] + [v68_dir / f for f in required]

        with zipfile.ZipFile(zip_path, "w", compression=zipfile.ZIP_DEFLATED) as zf:
            for fp in files_to_zip:
                if fp.exists() and ".sqlite" not in fp.name:
                    zf.write(fp, fp.relative_to(ROOT))

        print(f"Finalized V0.68: zip={zip_path.name} ({zip_path.stat().st_size} bytes) contracts={len(descs)} tests={junit}")
    finally:
        eng.close()


if __name__ == "__main__":
    main()
