"""Create the isolated V0.27 graph from the measured V0.26 candidate."""
from __future__ import annotations

import hashlib
import json
import sqlite3
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "artifacts/v0.26/uwg_v026_candidate.sqlite3"
OUT = ROOT / "artifacts/v0.27"
TARGET = OUT / "uwg_v027_candidate.sqlite3"
MANIFEST = OUT / "MEMORY_BASE_V0.27.json"


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def graph_counts(db: sqlite3.Connection) -> dict:
    return {
        "nodes": db.execute("SELECT count(*) FROM nodes").fetchone()[0],
        "edges": db.execute("SELECT count(*) FROM edges").fetchone()[0],
        "node_kinds": dict(db.execute("SELECT kind,count(*) FROM nodes GROUP BY kind")),
        "edge_predicates": dict(db.execute("SELECT predicate,count(*) FROM edges GROUP BY predicate")),
    }


def main() -> None:
    if not SOURCE.is_file():
        raise SystemExit(f"V0.26 candidate is missing: {SOURCE}")
    if TARGET.exists() or MANIFEST.exists():
        raise SystemExit("Refusing to overwrite an existing V0.27 candidate or manifest")
    OUT.mkdir(parents=True, exist_ok=True)
    source_hash_before = sha256(SOURCE)
    source = sqlite3.connect(f"file:{SOURCE.as_posix()}?mode=ro", uri=True)
    target = sqlite3.connect(TARGET)
    try:
        source_integrity = source.execute("PRAGMA integrity_check").fetchone()[0]
        if source_integrity != "ok":
            raise SystemExit(f"V0.26 candidate integrity failed: {source_integrity}")
        source_counts = graph_counts(source)
        source.backup(target)
        target_integrity = target.execute("PRAGMA integrity_check").fetchone()[0]
        target_counts = graph_counts(target)
        if target_integrity != "ok" or target_counts != source_counts:
            raise SystemExit("V0.27 backup did not reproduce V0.26 graph counts/integrity")
    finally:
        target.close()
        source.close()
    source_hash_after = sha256(SOURCE)
    if source_hash_before != source_hash_after:
        TARGET.unlink(missing_ok=True)
        raise SystemExit("V0.26 source changed during backup; discarded incomplete V0.27 copy")
    manifest = {
        "status": "CANDIDATE_COPIED_NON_DESTRUCTIVELY",
        "source": str(SOURCE.relative_to(ROOT)),
        "source_sha256_before": source_hash_before,
        "source_sha256_after": source_hash_after,
        "source_mutated": False,
        "source_integrity": source_integrity,
        "source_counts": source_counts,
        "candidate": str(TARGET.relative_to(ROOT)),
        "candidate_sha256": sha256(TARGET),
        "candidate_integrity": target_integrity,
        "candidate_counts": target_counts,
        "counts_match": source_counts == target_counts,
        "runtime_policy": "single V0.27 candidate graph; V0.26 and historical databases preserved",
    }
    MANIFEST.write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({key: value for key, value in manifest.items() if key != "candidate_counts"}, ensure_ascii=False))


if __name__ == "__main__":
    main()
