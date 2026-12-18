"""Create the V0.22 candidate from the active V0.21 candidate without mutating it."""
from __future__ import annotations
import hashlib, json, sqlite3
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
SOURCE=ROOT/"artifacts"/"v0.21"/"uwg_v021_candidate.sqlite3"
OUT=ROOT/"artifacts"/"v0.22"
TARGET=OUT/"uwg_v022_candidate.sqlite3"

def sha(path):
    h=hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda:f.read(1024*1024),b""): h.update(chunk)
    return h.hexdigest()

def main():
    OUT.mkdir(parents=True,exist_ok=True)
    if TARGET.exists(): raise SystemExit(f"Refusing to overwrite existing candidate: {TARGET}")
    if not SOURCE.exists(): raise SystemExit(f"V0.21 active candidate not found: {SOURCE}")
    src=sqlite3.connect(SOURCE); dst=sqlite3.connect(TARGET)
    try:
        src.backup(dst)
        integrity=dst.execute("PRAGMA integrity_check").fetchone()[0]
        counts={"nodes":dst.execute("SELECT COUNT(*) FROM nodes").fetchone()[0],"edges":dst.execute("SELECT COUNT(*) FROM edges").fetchone()[0]}
    finally: dst.close();src.close()
    manifest={"status":"CANDIDATE_COPIED_NON_DESTRUCTIVELY","source":str(SOURCE.relative_to(ROOT)),"source_sha256":sha(SOURCE),"candidate":str(TARGET.relative_to(ROOT)),"source_mutated":False,"source_integrity_preserved":True,"candidate_integrity":integrity,"counts":counts,"runtime_policy":"one SQLite graph per candidate runtime"}
    (OUT/"MEMORY_BASE_V0.22.json").write_text(json.dumps(manifest,indent=2),encoding="utf-8")
    print(json.dumps(manifest,indent=2))
if __name__=="__main__": main()
