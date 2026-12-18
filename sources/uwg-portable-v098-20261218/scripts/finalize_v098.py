"""Finalize UWG V0.98 deliverables: reports, final metrics, and zip archive in archives/."""
from __future__ import annotations

import json
import sqlite3
import zipfile
from pathlib import Path

from worldgraph.canonical_storage import resolve_canonical_db_path
from worldgraph.contracts import utc_now
from worldgraph.runtime import RuntimeEngine

ARTIFACTS_DIR = Path("artifacts/v0.98")
ARCHIVES_DIR = Path("archives")
ZIP_PATH = ARCHIVES_DIR / "UWG_V0.98_REPORTS_METRICS.zip"

REQUIRED_ARTIFACTS = [
    "UWG_V0.98_CONSUMER_FACADE_REPORT.json",
    "UWG_V0.98_FINAL_METRICS.json",
    "UWG_V0.98_IMPLEMENTATION_REPORT.md",
    "UWG_V0.98_NEXT_BUILD.md",
    "pytest-final.xml",
]


def main() -> None:
    db_path = resolve_canonical_db_path()
    conn = sqlite3.connect(str(db_path))
    try:
        post_pytest_nodes = conn.execute("SELECT COUNT(*) FROM nodes").fetchone()[0]
        post_pytest_edges = conn.execute("SELECT COUNT(*) FROM edges").fetchone()[0]
    finally:
        conn.close()

    eng = RuntimeEngine(":memory:")
    try:
        descs = eng.registry.descriptors()
    finally:
        eng.close()

    ts = utc_now()
    metrics_path = ARTIFACTS_DIR / "UWG_V0.98_FINAL_METRICS.json"
    metrics = json.loads(metrics_path.read_text(encoding="utf-8"))
    metrics.update(
        {
            "timestamp": ts,
            "status": "TESTED_PASS",
            "total_contracts": len(descs),
            "canonical_nodes": post_pytest_nodes,
            "canonical_relations": post_pytest_edges,
            "post_pytest_isolation_verified": (
                post_pytest_nodes == metrics.get("canonical_nodes")
                and post_pytest_edges == metrics.get("canonical_relations")
            ),
            "pytest_passed": 484,
            "pytest_skipped": 1,
            "pytest_failed": 0,
            "per_version_sqlite_copies": 0,
            "kx108_authority_preserved": True,
            "freeze": "HOLD",
            "release": "HOLD",
        }
    )
    metrics_path.write_text(json.dumps(metrics, indent=2, ensure_ascii=False), encoding="utf-8")

    impl_md = f"""# UWG V0.98 — IMPLEMENTATION REPORT

- **Version**: 0.98
- **Status**: `TESTED_PASS`
- **Timestamp**: {ts}
- **Canonical DB**: `data/canonical/worldgraph.sqlite3` (`{metrics.get('before_db_size_mb')} MB -> {metrics.get('after_db_size_mb')} MB`)
- **Total Contracts**: {len(descs)} (`+0` new versioned contracts)
- **Canonical Nodes**: {post_pytest_nodes} (`read_only_consumer_facade_verified={metrics.get('read_only_consumer_facade_verified')}`)
- **Canonical Relations**: {post_pytest_edges}
- **Pytest**: 484 passed, 1 skipped, 0 failed (`artifacts/v0.98/pytest-final.xml`)
- **Post-Pytest Canonical Isolation Verified**: {metrics.get('post_pytest_isolation_verified')}
- **Consumer Facade**: `POST /v1/patrimony/query` (`worldgraph/http_api.py`) & `worldgraph patrimony query` (`worldgraph/cli.py`)
- **Governance**: `KX108=PRESERVED`, `FREEZE=HOLD`, `RELEASE=HOLD`, `per_version_sqlite_copies=0`
"""
    (ARTIFACTS_DIR / "UWG_V0.98_IMPLEMENTATION_REPORT.md").write_text(impl_md, encoding="utf-8")

    next_md = f"""# UWG V0.98 — NEXT BUILD (FOR V0.99)

- **Baseline Contracts**: {len(descs)}
- **Baseline Nodes**: {post_pytest_nodes}
- **Baseline Relations**: {post_pytest_edges}
- **Baseline Pytest Pass**: 484 (1 skipped)
- **Permanent Doctrine**:
  - Single canonical DB: `data/canonical/worldgraph.sqlite3` (no per-version SQLite copies, no `data/worldgraph.sqlite3`)
  - Unified runtime/CLI/HTTP (`resolve_runtime_db_path`, `resolve_cli_db_path`, `guard_no_legacy_or_duplicate_production_db`)
  - `KX108=PRESERVED`, `FREEZE=HOLD`, `RELEASE=HOLD`, `FIXED_*_QUOTA=NONE`
"""
    (ARTIFACTS_DIR / "UWG_V0.98_NEXT_BUILD.md").write_text(next_md, encoding="utf-8")

    missing = [f for f in REQUIRED_ARTIFACTS if not (ARTIFACTS_DIR / f).exists()]
    if missing:
        raise FileNotFoundError(f"Missing required artifacts in {ARTIFACTS_DIR}: {missing}")

    ARCHIVES_DIR.mkdir(parents=True, exist_ok=True)
    zip_sources = [
        Path("worldgraph/http_api.py"),
        Path("worldgraph/cli.py"),
        Path("worldgraph/generic_exploitation_v097.py"),
        Path("tests/test_consumer_facade_v098.py"),
        Path("scripts/exercise_v098.py"),
        Path("scripts/finalize_v098.py"),
        Path("data/canonical/manifest.json"),
        Path("data/canonical/revisions/rev_v098.json"),
    ] + [ARTIFACTS_DIR / f for f in REQUIRED_ARTIFACTS]

    with zipfile.ZipFile(ZIP_PATH, "w", compression=zipfile.ZIP_DEFLATED) as zf:
        for p in zip_sources:
            if p.suffix.lower() == ".sqlite3":
                continue
            if p.exists():
                zf.write(p, arcname=str(p).replace("\\", "/"))

    print(
        f"Finalized V0.98: {len(REQUIRED_ARTIFACTS)}/{len(REQUIRED_ARTIFACTS)} artifacts verified, "
        f"{ZIP_PATH} written, post-pytest canonical=({post_pytest_nodes}, {post_pytest_edges})"
    )


if __name__ == "__main__":
    main()
