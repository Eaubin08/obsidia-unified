#!/usr/bin/env python3
"""Capacité JavaScript : copie fidèle d'un instantané (sans MANIFEST) + lab.json {"runner":"node","tests":[...]}.
python tools/build_node_capability.py CAP-X_nom instantané [--test tests/x.test.mjs ...] [--tests-glob tests/*.test.mjs]"""
import argparse, hashlib, json, shutil
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
ap = argparse.ArgumentParser(); ap.add_argument("name"); ap.add_argument("snapshot"); ap.add_argument("--tests-glob", default="tests/*.test.mjs")
a = ap.parse_args()
src, cap = ROOT / "sources" / a.snapshot, ROOT / "capabilities" / a.name
if cap.exists(): shutil.rmtree(cap)
rows = []
for f in sorted(p for p in src.rglob("*") if p.is_file() and p.name != "MANIFEST.json"):
    rel = f.relative_to(src).as_posix(); d = cap / rel; d.parent.mkdir(parents=True, exist_ok=True); shutil.copyfile(f, d)
    rows.append({"path": rel, "source": a.snapshot, "source_sha256": hashlib.sha256(f.read_bytes()).hexdigest(), "bytes": f.stat().st_size})
tests = sorted(p.relative_to(cap).as_posix() for p in cap.glob(a.tests_glob))
json.dump({"snapshot": a.snapshot, "copies": rows, "modified": []}, open(cap / "_copies.json", "w", encoding="utf-8"), indent=1)
json.dump({"runner": "node", "tests": tests, "data": [], "clear_env_prefix": ["OBSIDIA_KX108", "OBSIDIA_KEY", "OBSIDIA_ENV"], "env": {"LOCALAPPDATA": "{EMPTY_DIR}", "APPDATA": "{EMPTY_DIR}"}}, open(cap / "lab.json", "w", encoding="utf-8"), indent=1)
print({"files": len(rows), "tests": len(tests)})
