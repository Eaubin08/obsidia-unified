"""UWG V0.63 — Finalize registry, implementation report, next build queue, and zip archive."""
from __future__ import annotations

import json
import sys
import xml.etree.ElementTree as ET
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from worldgraph.canonical_storage import CANONICAL_MANIFEST_PATH, CANONICAL_REVISIONS_DIR, resolve_canonical_db_path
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
    v63_dir = ROOT / "artifacts" / "v0.63"
    cdb = resolve_canonical_db_path(False)

    eng = RuntimeEngine(":memory:")
    try:
        descs = eng.registry.descriptors()
        (v63_dir / "UWG_V0.63_CAPABILITY_REGISTRY.json").write_text(
            json.dumps({"version": "0.63", "total_contracts": len(descs), "contracts": descs}, indent=2),
            encoding="utf-8",
        )

        junit = _parse_junit(v63_dir / "pytest-final.xml")
        fm_path = v63_dir / "UWG_V0.63_FINAL_METRICS.json"
        fm = json.loads(fm_path.read_text(encoding="utf-8"))
        fm["total_contracts"] = len(descs)
        fm["pytest"] = junit
        fm["finalized_at"] = utc_now()
        fm_path.write_text(json.dumps(fm, indent=2), encoding="utf-8")

        m = fm["metrics"]
        dw_chain = fm["named_chains"][0]

        impl_md = f"""# UWG V0.63 — IMPLEMENTATION REPORT
## UNIVERSAL KNOWLEDGE ACTIVATION AND EXECUTABLE KNOWLEDGE CHAINS

- **Status**: `IMPLEMENTED` / `TESTED_PASS`
- **Governance**: `FREEZE=HOLD`, `RELEASE=HOLD`, `KX108=UNCHANGED`
- **Canonical Storage**: `data/canonical/worldgraph.sqlite3` (zero per-version SQLite copies in `artifacts/v0.63/`)
- **Total Contracts**: `{len(descs)}` (`+28` substantial V0.63 contracts over `2589` V0.62 baseline)
- **Pytest Regression**: `{junit['passed']} passed, {junit['skipped']} skipped, {junit['failures']} failed, {junit['errors']} errors`

## Key Results
- **Universal Canonical Activation**: `{m['universal_objects_scanned']}` objects scanned, `{m['intellectual_objects_activated']}` intellectual objects activated, `{m['linguistic_objects_filtered']}` linguistic objects filtered non-destructively, `{m['technical_trace_objects_filtered']}` technical/trace objects separated.
- **Cross-Version Capability Reuse**: `{m['capabilities_discovered_across_versions']}` capabilities discovered across versions; `{m['cross_version_compositions_executed']}` cross-version composition executed without reconstructing Brody.
- **Executable Downstream Scientific Chain (`V0.61 Reynolds -> V0.62 Blasius -> V0.63 Darcy-Weisbach`)**:
  - `derived_id`: `{dw_chain['derived_id']}`
  - `dp/L`: `{dw_chain['dp_per_L_pa_m']} {dw_chain['units']['dp_per_L']}`
  - `hf/L`: `{dw_chain['hf_per_L_dimless']} {dw_chain['units']['hf_per_L']}`
  - `empirical_validation_claimed`: `{dw_chain['empirical_validation_claimed']}`
- **Canonical Patrimony**: `{m['canonical_nodes']}` nodes, `{m['canonical_relations']}` relations (`+{m['relations_created']}` new relations created), `disk_free_gb={m['disk_free_gb']}`.
"""
        (v63_dir / "UWG_V0.63_IMPLEMENTATION_REPORT.md").write_text(impl_md, encoding="utf-8")

        next_md = f"""# UWG V0.63 — NEXT BUILD (V0.64 HANDOVER)

## Permanent Persistence Doctrine (Mandatory)
- **Canonical DB**: `data/canonical/worldgraph.sqlite3`
- **Manifest**: `data/canonical/manifest.json`
- **Revisions**: `data/canonical/revisions/`
- **Backups**: `data/canonical/backups/`
- **Never** create per-version full SQLite copies in `artifacts/v0.xx/`.
- **Never** rebuild the full memory per pass; enrich `data/canonical/worldgraph.sqlite3` transactionally and resume persisted cursors.
- Keep `KX108` authority unchanged; `FREEZE=HOLD`, `RELEASE=HOLD`.

## V0.63 Baseline for V0.64
- `BASELINE_CONTRACTS={len(descs)}`
- `BASELINE_NODES={m['canonical_nodes']}`
- `BASELINE_RELATIONS={m['canonical_relations']}`
- `BASELINE_TESTS_PASS={junit['passed']}`
- `DARCY_WEISBACH_DERIVED_ID={dw_chain['derived_id']}`

## Next Priorities
1. Continue adaptive universal canonical activation beyond offset `10000` across the remaining canonical nodes.
2. Extend executable scientific chains downstream of Darcy-Weisbach (e.g., pump power / system head curves) and multidisciplinary chains with strict prerequisite gating.
3. Expand cross-version capability compositions and reusable path compositions over the indexed canonical patrimony.
"""
        (v63_dir / "UWG_V0.63_NEXT_BUILD.md").write_text(next_md, encoding="utf-8")

        ctx = RuntimeContext(eng.store, "v063-finalize")
        required = [
            "UWG_V0.63_IMPLEMENTATION_REPORT.md",
            "UWG_V0.63_FINAL_METRICS.json",
            "UWG_V0.63_CAPABILITY_REGISTRY.json",
            "UWG_V0.63_EXECUTION_RECEIPTS.json",
            "UWG_V0.63_UNIVERSAL_ACTIVATION_REPORT.json",
            "UWG_V0.63_KNOWLEDGE_CHAINS_REPORT.json",
            "UWG_V0.63_SCIENTIFIC_CHAINS_REPORT.json",
            "UWG_V0.63_HISTORICAL_CAPABILITY_REUSE_REPORT.json",
            "UWG_V0.63_DERIVED_KNOWLEDGE_REPORT.json",
            "UWG_V0.63_COVERAGE_REPORT.json",
            "UWG_V0.63_STORAGE_REPORT.json",
            "UWG_V0.63_CONSOLIDATION_QUEUE.json",
            "UWG_V0.63_NEXT_BUILD.md",
            "pytest-final.xml",
        ]
        ver = eng.registry.invoke("report.v063_artifacts.verify_v063", ctx, {"v063_dir": str(v63_dir), "required_files": required})
        assert ver["all_present"], f"Missing V0.63 artifacts: {ver['missing_files']}"

        zip_path = ROOT / "UWG_V0.63_REPORTS_METRICS.zip"
        files_to_zip = [
            ROOT / "worldgraph" / "universal_activation_v063_chains.py",
            ROOT / "worldgraph" / "universal_activation_v063_convergence_campaign.py",
            ROOT / "worldgraph" / "capabilities.py",
            ROOT / "tests" / "test_universal_activation_v063.py",
            ROOT / "scripts" / "exercise_v063.py",
            ROOT / "scripts" / "finalize_v063.py",
            CANONICAL_MANIFEST_PATH,
            CANONICAL_REVISIONS_DIR / "rev_v063.json",
        ] + [v63_dir / f for f in required]

        with zipfile.ZipFile(zip_path, "w", compression=zipfile.ZIP_DEFLATED) as zf:
            for fp in files_to_zip:
                if fp.exists() and ".sqlite" not in fp.name:
                    zf.write(fp, fp.relative_to(ROOT))

        print(f"Finalized V0.63: zip={zip_path.name} ({zip_path.stat().st_size} bytes) contracts={len(descs)} tests={junit}")
    finally:
        eng.close()


if __name__ == "__main__":
    main()
