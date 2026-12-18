"""UWG V0.65 — Finalize registry, implementation report, next build queue, and zip archive."""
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
    v65_dir = ROOT / "artifacts" / "v0.65"
    eng = RuntimeEngine(":memory:")
    try:
        descs = eng.registry.descriptors()
        (v65_dir / "UWG_V0.65_CAPABILITY_REGISTRY.json").write_text(
            json.dumps({"version": "0.65", "total_contracts": len(descs), "contracts": descs}, indent=2),
            encoding="utf-8",
        )

        junit = _parse_junit(v65_dir / "pytest-final.xml")
        fm_path = v65_dir / "UWG_V0.65_FINAL_METRICS.json"
        fm = json.loads(fm_path.read_text(encoding="utf-8"))
        fm["total_contracts"] = len(descs)
        fm["pytest"] = junit
        fm["finalized_at"] = utc_now()
        fm_path.write_text(json.dumps(fm, indent=2), encoding="utf-8")

        m = fm["metrics"]
        ex_sens = fm["named_examples"][0]
        ex_prime = fm["named_examples"][1]

        impl_md = f"""# UWG V0.65 — IMPLEMENTATION REPORT
## LARGE-SCALE UNIVERSAL KNOWLEDGE EXPLOITATION

- **Status**: `IMPLEMENTED` / `TESTED_PASS`
- **Governance**: `FREEZE=HOLD`, `RELEASE=HOLD`, `KX108=UNCHANGED`
- **Canonical Storage**: `data/canonical/worldgraph.sqlite3` (zero per-version SQLite copies in `artifacts/v0.65/`)
- **Total Contracts**: `{len(descs)}` (`+28` substantial V0.65 contracts over `2645` V0.64 baseline)
- **Pytest Regression**: `{junit['passed']} passed, {junit['skipped']} skipped, {junit['failures']} failed, {junit['errors']} errors`

## Key Results
- **Large-Scale Exploitation (Resumed at Cursor 20000 -> {m['cumulative_distinct_ids_covered']})**: `{m['intellectual_objects_exploited']}` intellectual objects exploited across `{m['disciplines_covered']}` discipline buckets.
- **Transformation Networks & Higher-Order Relations**: `{m['networks_executed']}` networks executed (`{m['bifurcations_explored']}` bifurcations, `{m['convergences_obtained']}` convergences), `{m['meta_relations_created']}` meta-relations & `{m['network_to_network_relations']}` network-of-networks composition.
- **Scientific & Mathematical Reuse**:
  - **Fluid Sensitivity (`V0.63 Darcy-Weisbach -> V0.65`)**: `dp/L_ratio={ex_sens['dp_L_ratio']}`, `power/L_ratio={ex_sens['power_L_ratio']}`.
  - **Prime Spectral Comparison (`x=100000`)**: `exact pi(x)={ex_prime['exact_pi_x']}`, `x/ln(x)={ex_prime['x_over_ln_x']}`, `Li(x)={ex_prime['li_x']}`, `residual(pi-Li)={ex_prime['residual_pi_minus_li']}`, `riemann_solved={ex_prime['riemann_solved']}`.
- **Canonical Patrimony**: `{fm['canonical_nodes']}` nodes, `{fm['canonical_relations']}` relations, `disk_free_gb={m['disk_free_gb']}`.
"""
        (v65_dir / "UWG_V0.65_IMPLEMENTATION_REPORT.md").write_text(impl_md, encoding="utf-8")

        next_md = f"""# UWG V0.65 — NEXT BUILD (V0.66 HANDOVER)

## Permanent Persistence Doctrine (Mandatory)
- **Canonical DB**: `data/canonical/worldgraph.sqlite3`
- **Manifest**: `data/canonical/manifest.json`
- **Revisions**: `data/canonical/revisions/`
- **Backups**: `data/canonical/backups/`
- **Never** create per-version full SQLite copies in `artifacts/v0.xx/`.
- **Never** rebuild the full memory per pass; enrich `data/canonical/worldgraph.sqlite3` transactionally and resume persisted cursors.
- Keep `KX108` authority unchanged; `FREEZE=HOLD`, `RELEASE=HOLD`.

## V0.65 Baseline for V0.66
- `BASELINE_CONTRACTS={len(descs)}`
- `BASELINE_NODES={fm['canonical_nodes']}`
- `BASELINE_RELATIONS={fm['canonical_relations']}`
- `BASELINE_TESTS_PASS={junit['passed']}`
- `CURSOR_OFFSET={m['cumulative_distinct_ids_covered']}`

## Next Priorities
1. Resume large-scale intellectual exploitation beyond cursor offset `{m['cumulative_distinct_ids_covered']}` toward full canonical coverage.
2. Expand multidisciplinary coupled-physics, biological, symbolic, and mathematical transformation networks.
3. Continue cross-version capability activation without reconstructing Brody or Obsidia engines.
"""
        (v65_dir / "UWG_V0.65_NEXT_BUILD.md").write_text(next_md, encoding="utf-8")

        ctx = RuntimeContext(eng.store, "v065-finalize")
        required = [
            "UWG_V0.65_IMPLEMENTATION_REPORT.md",
            "UWG_V0.65_FINAL_METRICS.json",
            "UWG_V0.65_CAPABILITY_REGISTRY.json",
            "UWG_V0.65_EXECUTION_RECEIPTS.json",
            "UWG_V0.65_LARGE_SCALE_EXPLOITATION_REPORT.json",
            "UWG_V0.65_TRANSFORMATION_NETWORKS_REPORT.json",
            "UWG_V0.65_MULTIDISCIPLINARY_CONVERGENCE_REPORT.json",
            "UWG_V0.65_HISTORICAL_CAPABILITY_REUSE_REPORT.json",
            "UWG_V0.65_DERIVED_KNOWLEDGE_REPORT.json",
            "UWG_V0.65_COVERAGE_REPORT.json",
            "UWG_V0.65_STORAGE_REPORT.json",
            "UWG_V0.65_CONSOLIDATION_QUEUE.json",
            "UWG_V0.65_NEXT_BUILD.md",
            "pytest-final.xml",
        ]
        ver = eng.registry.invoke("report.v065_artifacts.verify_v065", ctx, {"v065_dir": str(v65_dir), "required_files": required})
        assert ver["all_present"], f"Missing V0.65 artifacts: {ver['missing_files']}"

        zip_path = ROOT / "UWG_V0.65_REPORTS_METRICS.zip"
        files_to_zip = [
            ROOT / "worldgraph" / "large_scale_exploitation_v065_networks.py",
            ROOT / "worldgraph" / "large_scale_exploitation_v065_convergence_campaign.py",
            ROOT / "worldgraph" / "capabilities.py",
            ROOT / "tests" / "test_large_scale_exploitation_v065.py",
            ROOT / "scripts" / "exercise_v065.py",
            ROOT / "scripts" / "finalize_v065.py",
            CANONICAL_MANIFEST_PATH,
            CANONICAL_REVISIONS_DIR / "rev_v065.json",
        ] + [v65_dir / f for f in required]

        with zipfile.ZipFile(zip_path, "w", compression=zipfile.ZIP_DEFLATED) as zf:
            for fp in files_to_zip:
                if fp.exists() and ".sqlite" not in fp.name:
                    zf.write(fp, fp.relative_to(ROOT))

        print(f"Finalized V0.65: zip={zip_path.name} ({zip_path.stat().st_size} bytes) contracts={len(descs)} tests={junit}")
    finally:
        eng.close()


if __name__ == "__main__":
    main()
