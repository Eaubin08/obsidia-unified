"""Create an isolated V0.23 working graph from the preserved V0.22 candidate."""
from __future__ import annotations

import hashlib
import json
import sqlite3
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "artifacts" / "v0.23"
SOURCE = ROOT / "artifacts" / "v0.22" / "uwg_v022_candidate.sqlite3"
TARGET = OUT / "uwg_v023_candidate.sqlite3"


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def counts(connection: sqlite3.Connection) -> dict:
    tables = {r[0] for r in connection.execute("SELECT name FROM sqlite_master WHERE type='table'")}
    result = {}
    for table in ("nodes", "edges"):
        if table in tables:
            result[table] = int(connection.execute(f"SELECT COUNT(*) FROM {table}").fetchone()[0])
    if "nodes" in tables and "kind" in {r[1] for r in connection.execute("PRAGMA table_info(nodes)")}:
        result["node_kinds"] = dict(connection.execute("SELECT kind, COUNT(*) FROM nodes GROUP BY kind ORDER BY kind").fetchall())
    return result


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    if TARGET.exists():
        raise SystemExit(f"Refusing to overwrite existing candidate: {TARGET}")
    if not SOURCE.exists():
        raise SystemExit(f"Preserved V0.22 candidate not found: {SOURCE}")
    source_hash_before = sha256(SOURCE)
    src = sqlite3.connect(SOURCE)
    dst = sqlite3.connect(TARGET)
    try:
        source_integrity = src.execute("PRAGMA integrity_check").fetchone()[0]
        if source_integrity != "ok":
            raise SystemExit(f"Source integrity check failed: {source_integrity}")
        source_counts = counts(src)
        src.backup(dst)
        target_integrity = dst.execute("PRAGMA integrity_check").fetchone()[0]
        target_counts = counts(dst)
    finally:
        dst.close()
        src.close()
    source_hash_after = sha256(SOURCE)
    manifest = {
        "status": "CANDIDATE_COPIED_NON_DESTRUCTIVELY",
        "source": str(SOURCE.relative_to(ROOT)),
        "source_sha256_before": source_hash_before,
        "source_sha256_after": source_hash_after,
        "source_mutated": source_hash_before != source_hash_after,
        "source_integrity": source_integrity,
        "source_counts": source_counts,
        "candidate": str(TARGET.relative_to(ROOT)),
        "candidate_integrity": target_integrity,
        "candidate_counts": target_counts,
        "counts_match": source_counts == target_counts,
        "runtime_policy": "one SQLite graph per candidate runtime; historical source databases preserved",
    }
    (OUT / "MEMORY_BASE_V0.23.json").write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(manifest, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
