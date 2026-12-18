from __future__ import annotations

import hashlib
import json
import os
import shutil
import sqlite3
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/"artifacts"/"v0.40"
SOURCE=ROOT/"artifacts"/"v0.38"/"uwg_v038_candidate.sqlite3"
ACTIVE=OUT/"uwg_v040_candidate.sqlite3"
INCOMING=OUT/"uwg_v040_candidate.sqlite3.incoming"
BASELINE=OUT/"checkpoints"/"uwg_v040_baseline_from_v038.sqlite3"

def sha256(path:Path)->str:
    h=hashlib.sha256()
    with path.open("rb") as f:
        for block in iter(lambda:f.read(1024*1024),b""): h.update(block)
    return h.hexdigest()

def metrics(path:Path)->dict:
    db=sqlite3.connect(f"file:{path.resolve().as_posix()}?mode=ro",uri=True,timeout=60)
    try:
        return {"integrity":db.execute("PRAGMA integrity_check").fetchone()[0],"nodes":db.execute("SELECT COUNT(*) FROM nodes").fetchone()[0],"relations":db.execute("SELECT COUNT(*) FROM edges").fetchone()[0],"jobs":db.execute("SELECT COUNT(*) FROM jobs").fetchone()[0]}
    finally: db.close()

def backup(source:Path,dest:Path)->None:
    src=sqlite3.connect(f"file:{source.resolve().as_posix()}?mode=ro",uri=True,timeout=60)
    dst=sqlite3.connect(dest,timeout=60)
    try: src.backup(dst,pages=2048,sleep=0.02)
    finally: dst.close(); src.close()

def main():
    OUT.mkdir(parents=True,exist_ok=True)
    (OUT/"checkpoints").mkdir(parents=True,exist_ok=True)
    if not SOURCE.is_file(): raise SystemExit(f"Historical source missing: {SOURCE}")
    if ACTIVE.exists() or INCOMING.exists() or BASELINE.exists(): raise SystemExit("V0.40 candidate or checkpoint path already exists; refusing overwrite")
    source_bytes=SOURCE.stat().st_size
    free=shutil.disk_usage(OUT).free
    required=source_bytes*3+2*1024**3
    if free<required: raise SystemExit(json.dumps({"status":"BLOCKED_PERSISTENCE_SPACE","free_bytes":free,"estimated_required_bytes":required,"source_bytes":source_bytes},indent=2))
    before=metrics(SOURCE)
    if before["integrity"]!="ok": raise SystemExit(f"Historical source integrity is {before['integrity']}; refusing backup")
    backup(SOURCE,INCOMING)
    copied=metrics(INCOMING)
    if copied!=before: raise SystemExit(f"Candidate backup metrics differ from source: source={before}, backup={copied}")
    os.replace(INCOMING,ACTIVE)
    backup(ACTIVE,BASELINE)
    checkpoint=metrics(BASELINE)
    if checkpoint!=copied: raise SystemExit("Baseline checkpoint integrity/count mismatch")
    source_after=metrics(SOURCE)
    if source_after!=before: raise SystemExit("Historical V0.38 changed during read-only backup")
    manifest={"version":"V0.40","status":"PERSISTED_CANDIDATE_CREATED","active_candidate":str(ACTIVE.relative_to(ROOT)),"baseline_checkpoint":str(BASELINE.relative_to(ROOT)),"source_checkpoint":"artifacts/v0.38/uwg_v038_candidate.sqlite3","source_mode":"read-only SQLite online backup","source_metrics_before":before,"source_metrics_after":source_after,"active_metrics":copied,"baseline_checkpoint_metrics":checkpoint,"available_bytes_before":free,"estimated_required_bytes":required,"source_sha256":sha256(SOURCE),"active_sha256":sha256(ACTIVE),"baseline_sha256":sha256(BASELINE),"restore_strategy":"Close active runtime, verify active integrity and compare its hash/metrics to a coherent online SQLite backup; restore only by copying a verified versioned checkpoint to a new path. No historical database is overwritten."}
    (OUT/"UWG_V0.40_PERSISTENCE_MANIFEST.json").write_text(json.dumps(manifest,ensure_ascii=False,indent=2,sort_keys=True),encoding="utf-8")
    print(json.dumps({"status":manifest["status"],"source_bytes":source_bytes,"free_bytes":free,"metrics":copied,"active_sha256":manifest["active_sha256"],"baseline_sha256":manifest["baseline_sha256"]},indent=2))

if __name__=="__main__": main()
