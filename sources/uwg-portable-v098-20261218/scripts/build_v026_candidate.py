"""Create a non-destructive V0.26 working copy from the measured V0.25 candidate."""
from __future__ import annotations
import hashlib,json,sqlite3
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/"artifacts"/"v0.26"
SOURCE=ROOT/"artifacts"/"v0.25"/"uwg_v025_candidate.sqlite3"
TARGET=OUT/"uwg_v026_candidate.sqlite3"
def sha(path):
 h=hashlib.sha256()
 with path.open("rb") as f:
  for block in iter(lambda:f.read(1024*1024),b""): h.update(block)
 return h.hexdigest()
def counts(db):
 return {"nodes":db.execute("select count(*) from nodes").fetchone()[0],"edges":db.execute("select count(*) from edges").fetchone()[0],"node_kinds":dict(db.execute("select kind,count(*) from nodes group by kind"))}
def main():
 OUT.mkdir(parents=True,exist_ok=True)
 if TARGET.exists(): raise SystemExit(f"Refusing to overwrite {TARGET}")
 before=sha(SOURCE); src=sqlite3.connect(SOURCE); dst=sqlite3.connect(TARGET)
 try:
  integrity=src.execute("pragma integrity_check").fetchone()[0]
  if integrity!="ok": raise SystemExit(f"V0.25 candidate integrity failed: {integrity}")
  base=counts(src); src.backup(dst); candidate=counts(dst); target_integrity=dst.execute("pragma integrity_check").fetchone()[0]
 finally: dst.close(); src.close()
 after=sha(SOURCE)
 manifest={"status":"CANDIDATE_COPIED_NON_DESTRUCTIVELY","source":str(SOURCE.relative_to(ROOT)),"source_sha256_before":before,"source_sha256_after":after,"source_mutated":before!=after,"source_integrity":integrity,"source_counts":base,"candidate":str(TARGET.relative_to(ROOT)),"candidate_integrity":target_integrity,"candidate_counts":candidate,"counts_match":base==candidate,"runtime_policy":"one V0.26 candidate graph; V0.25 and historical databases preserved"}
 (OUT/"MEMORY_BASE_V0.26.json").write_text(json.dumps(manifest,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
 print(json.dumps({k:v for k,v in manifest.items() if k!="candidate_counts"},ensure_ascii=False))
if __name__=="__main__": main()
