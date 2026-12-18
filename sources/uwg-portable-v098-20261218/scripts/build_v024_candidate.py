"""Create a non-destructive V0.24 graph candidate from the V0.23 candidate."""
from __future__ import annotations

import hashlib
import json
import sqlite3
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "artifacts" / "v0.24"
SOURCE = ROOT / "artifacts" / "v0.23" / "uwg_v023_candidate.sqlite3"
TARGET = OUT / "uwg_v024_candidate.sqlite3"


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def counts(connection: sqlite3.Connection) -> dict:
    result = {}
    tables = {row[0] for row in connection.execute("SELECT name FROM sqlite_master WHERE type='table'")}
    for table in ("nodes", "edges", "events", "jobs", "revisions", "paths"):
        if table in tables:
            result[table] = int(connection.execute(f'SELECT COUNT(*) FROM "{table}"').fetchone()[0])
    if "nodes" in tables:
        result["node_kinds"] = dict(connection.execute("SELECT kind, COUNT(*) FROM nodes GROUP BY kind ORDER BY kind").fetchall())
    return result


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    if TARGET.exists():
        raise SystemExit(f"Refusing to overwrite existing V0.24 candidate: {TARGET}")
    if not SOURCE.exists():
        raise SystemExit(f"V0.23 candidate not found: {SOURCE}")
    before = sha256(SOURCE)
    src = sqlite3.connect(SOURCE)
    dst = sqlite3.connect(TARGET)
    try:
        integrity = src.execute("PRAGMA integrity_check").fetchone()[0]
        if integrity != "ok":
            raise SystemExit(f"V0.23 source integrity failed: {integrity}")
        source_counts = counts(src)
        src.backup(dst)
        candidate_integrity = dst.execute("PRAGMA integrity_check").fetchone()[0]
        candidate_counts = counts(dst)
    finally:
        dst.close()
        src.close()
    after = sha256(SOURCE)
    manifest = {
        "status": "CANDIDATE_COPIED_NON_DESTRUCTIVELY",
        "source": str(SOURCE.relative_to(ROOT)),
        "source_sha256_before": before,
        "source_sha256_after": after,
        "source_mutated": before != after,
        "source_integrity": integrity,
        "source_counts": source_counts,
        "candidate": str(TARGET.relative_to(ROOT)),
        "candidate_integrity": candidate_integrity,
        "candidate_counts": candidate_counts,
        "counts_match": source_counts == candidate_counts,
        "runtime_policy": "one SQLite graph per candidate runtime; all historical databases remain untouched",
    }
    (OUT / "MEMORY_BASE_V0.24.json").write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(manifest, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
