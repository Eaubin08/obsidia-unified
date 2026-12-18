"""Conservative helpers for coherent, versioned UWG SQLite checkpoints.

No helper overwrites a database. Restore is deliberately a copy to a new path;
promotion to an active candidate remains a separately reviewed action.
"""
from __future__ import annotations

import hashlib
import json
import os
import sqlite3
from pathlib import Path
from typing import Any

def sha256_file(path:Path)->str:
    h=hashlib.sha256()
    with path.open("rb") as f:
        for block in iter(lambda:f.read(1024*1024),b""): h.update(block)
    return h.hexdigest()

def _under(path:Path,root:Path)->bool:
    try: path.resolve().relative_to(root.resolve()); return True
    except ValueError: return False

def logical_content_sha256(path:str|Path)->str:
    """Hash schema definitions and table rows in stable order, independent of page layout."""
    src=Path(path).resolve(); db=sqlite3.connect(f"file:{src.as_posix()}?mode=ro",uri=True,timeout=60)
    h=hashlib.sha256()
    try:
        schema=db.execute("SELECT type,name,COALESCE(sql,'') FROM sqlite_master WHERE name NOT LIKE 'sqlite_%' ORDER BY type,name").fetchall()
        h.update(json.dumps(schema,ensure_ascii=False,separators=(",",":"),default=str).encode("utf-8"))
        tables=[row[0] for row in db.execute("SELECT name FROM sqlite_master WHERE type='table' AND name NOT LIKE 'sqlite_%' ORDER BY name")]
        for table in tables:
            h.update(table.encode("utf-8"))
            # Names come from sqlite_master, not caller input.
            cursor=db.execute(f'SELECT * FROM "{table}" ORDER BY rowid')
            while True:
                rows=cursor.fetchmany(1024)
                if not rows: break
                for row in rows:
                    safe=[("bytes:"+value.hex()) if isinstance(value,bytes) else value for value in row]
                    h.update(json.dumps(safe,ensure_ascii=False,separators=(",",":"),default=str).encode("utf-8")); h.update(b"\n")
        return h.hexdigest()
    finally: db.close()

def integrity_report(path:str|Path)->dict[str,Any]:
    src=Path(path).resolve()
    db=sqlite3.connect(f"file:{src.as_posix()}?mode=ro",uri=True,timeout=60)
    try:
        return {"path":str(src),"integrity":db.execute("PRAGMA integrity_check").fetchone()[0],"nodes":int(db.execute("SELECT COUNT(*) FROM nodes").fetchone()[0]),"relations":int(db.execute("SELECT COUNT(*) FROM edges").fetchone()[0]),"node_kind_counts":dict(db.execute("SELECT kind,COUNT(*) FROM nodes GROUP BY kind ORDER BY kind").fetchall()),"events":int(db.execute("SELECT COUNT(*) FROM events").fetchone()[0]),"revisions":int(db.execute("SELECT COUNT(*) FROM revisions").fetchone()[0]),"jobs":int(db.execute("SELECT COUNT(*) FROM jobs").fetchone()[0]),"bytes":src.stat().st_size,"sha256":sha256_file(src)}
    finally: db.close()

def coherent_backup_new(source:str|Path,destination:str|Path,*,allowed_root:str|Path)->dict[str,Any]:
    from .canonical_storage import guard_no_legacy_or_duplicate_production_db
    guard_no_legacy_or_duplicate_production_db(destination, allow_backup=True)
    src=Path(source).resolve(); dst=Path(destination).resolve(); root=Path(allowed_root).resolve()
    if not _under(dst,root): raise ValueError("checkpoint destination must remain inside allowed_root")
    if dst.exists(): raise FileExistsError(f"refusing to overwrite checkpoint: {dst}")
    manifest_path=dst.with_suffix(dst.suffix+".manifest.json")
    if manifest_path.exists(): raise FileExistsError(f"refusing to overwrite checkpoint manifest: {manifest_path}")
    dst.parent.mkdir(parents=True,exist_ok=True)
    before=integrity_report(src); before_logical=logical_content_sha256(src)
    if before["integrity"]!="ok": raise ValueError(f"source integrity check failed: {before['integrity']}")
    incoming=dst.with_name(dst.name+".incoming")
    if incoming.exists(): raise FileExistsError(f"refusing to overwrite interrupted backup: {incoming}")
    a=sqlite3.connect(f"file:{src.as_posix()}?mode=ro",uri=True,timeout=60); b=sqlite3.connect(incoming,timeout=60)
    try: a.backup(b,pages=2048,sleep=0.02)
    finally: b.close(); a.close()
    copied=integrity_report(incoming); copied_logical=logical_content_sha256(incoming)
    comparable=("integrity","nodes","relations","events","revisions","jobs")
    if any(before[k]!=copied[k] for k in comparable): raise ValueError(f"checkpoint does not match source metrics: {before} != {copied}")
    if before_logical!=copied_logical: raise ValueError("checkpoint logical contents differ from source")
    os.replace(incoming,dst)
    final=integrity_report(dst)
    manifest={"schema_version":"uwg.sqlite.checkpoint.v1","source":str(src),"checkpoint":str(dst),"source_metrics":before,"checkpoint_metrics":final,"source_logical_sha256":before_logical,"checkpoint_logical_sha256":copied_logical,"logical_contents_match":before_logical==copied_logical,"copy_method":"sqlite3.Connection.backup online snapshot","overwrite_performed":False,"created_with":"UWG candidate_persistence_v040"}
    manifest_path.write_text(json.dumps(manifest,ensure_ascii=False,indent=2,sort_keys=True),encoding="utf-8")
    return manifest

def restore_to_new_path(checkpoint:str|Path,destination:str|Path,*,allowed_root:str|Path)->dict[str,Any]:
    from .canonical_storage import guard_no_legacy_or_duplicate_production_db
    guard_no_legacy_or_duplicate_production_db(destination, allow_backup=True)
    src=Path(checkpoint).resolve(); dst=Path(destination).resolve(); root=Path(allowed_root).resolve()
    if not _under(dst,root): raise ValueError("restore destination must remain inside allowed_root")
    if dst.exists(): raise FileExistsError(f"refusing to overwrite restore destination: {dst}")
    report=integrity_report(src)
    if report["integrity"]!="ok": raise ValueError("checkpoint integrity is not ok")
    manifest_path=src.with_suffix(src.suffix+".manifest.json")
    if manifest_path.exists():
        manifest=json.loads(manifest_path.read_text(encoding="utf-8")); expected=manifest["checkpoint_metrics"]["sha256"]
        if expected!=report["sha256"]: raise ValueError("checkpoint hash differs from its manifest")
        expected_logical=manifest.get("checkpoint_logical_sha256")
        if expected_logical and expected_logical!=logical_content_sha256(src): raise ValueError("checkpoint logical contents differ from its manifest")
    dst.parent.mkdir(parents=True,exist_ok=True)
    a=sqlite3.connect(f"file:{src.as_posix()}?mode=ro",uri=True,timeout=60); b=sqlite3.connect(dst,timeout=60)
    try: a.backup(b,pages=2048,sleep=0.02)
    finally: b.close(); a.close()
    restored=integrity_report(dst)
    for key in ("integrity","nodes","relations","events","revisions","jobs"):
        if report[key]!=restored[key]: raise ValueError(f"restored database differs by {key}")
    source_logical=logical_content_sha256(src); restored_logical=logical_content_sha256(dst)
    if source_logical!=restored_logical: raise ValueError("restored SQLite logical contents differ from checkpoint")
    return {"checkpoint":str(src),"restored_to_new_path":str(dst),"checkpoint_sha256":report["sha256"],"checkpoint_logical_sha256":source_logical,"restored_logical_sha256":restored_logical,"logical_contents_match":True,"restored_metrics":restored,"active_candidate_overwritten":False,"promotion_performed":False}
