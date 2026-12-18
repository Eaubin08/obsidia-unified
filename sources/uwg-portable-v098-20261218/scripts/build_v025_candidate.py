"""Make an online, non-destructive V0.24 to V0.25 candidate backup."""
import hashlib, json, sqlite3
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/"artifacts"/"v0.25"
SOURCE=ROOT/"artifacts"/"v0.24"/"uwg_v024_candidate.sqlite3"
TARGET=OUT/"uwg_v025_candidate.sqlite3"

def sha(path):
    h=hashlib.sha256()
    with path.open("rb") as f:
        for block in iter(lambda:f.read(1024*1024),b""): h.update(block)
    return h.hexdigest()

def counts(db):
    result={"nodes":db.execute("select count(*) from nodes").fetchone()[0],"edges":db.execute("select count(*) from edges").fetchone()[0],"node_kinds":dict(db.execute("select kind,count(*) from nodes group by kind"))}
    return result

def main():
    OUT.mkdir(parents=True,exist_ok=True)
    if TARGET.exists(): raise SystemExit(f"Refusing to overwrite {TARGET}")
    before=sha(SOURCE)
    src=sqlite3.connect(SOURCE); dst=sqlite3.connect(TARGET)
    try:
        src.row_factory=sqlite3.Row
        integrity=src.execute("pragma integrity_check").fetchone()[0]
        if integrity!="ok": raise SystemExit(f"Source integrity check failed: {integrity}")
        base=counts(src); src.backup(dst); candidate=counts(dst)
        dst_integrity=dst.execute("pragma integrity_check").fetchone()[0]
    finally: dst.close(); src.close()
    after=sha(SOURCE)
    manifest={"status":"CANDIDATE_COPIED_NON_DESTRUCTIVELY","source":str(SOURCE.relative_to(ROOT)),"source_sha256_before":before,"source_sha256_after":after,"source_mutated":before!=after,"source_integrity":integrity,"source_counts":base,"candidate":str(TARGET.relative_to(ROOT)),"candidate_integrity":dst_integrity,"candidate_counts":candidate,"counts_match":base==candidate,"runtime_policy":"one candidate SQLite graph; historical databases are not modified"}
    (OUT/"MEMORY_BASE_V0.25.json").write_text(json.dumps(manifest,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    print(json.dumps(manifest,ensure_ascii=False))

if __name__=="__main__": main()
