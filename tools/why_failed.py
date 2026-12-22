#!/usr/bin/env python3
"""Affiche, pour une capacité, la cause de chaque test en échec (une ligne par test). python tools/why_failed.py CAP-X"""
import json, os, re, shutil, subprocess, sys, tempfile
from pathlib import Path
root = Path(__file__).resolve().parents[1]
cap = next((root / "capabilities").glob(sys.argv[1] + "*"))
cfg = json.loads((cap / "lab.json").read_text(encoding="utf-8"))
with tempfile.TemporaryDirectory() as t:
    lab = Path(t) / "lab"
    shutil.copytree(cap, lab, ignore=shutil.ignore_patterns("__pycache__", "STATUS.json"))
    for it in cfg.get("data", []):
        d = lab / it["to"]; d.parent.mkdir(parents=True, exist_ok=True); shutil.copyfile(root / "sources" / it["from"], d)
    des = [a for x in cfg.get("deselect", []) for a in ("--deselect", x["test"])]
    r = subprocess.run([sys.executable, "-m", "pytest", "-q", *cfg["tests"], *des, "--tb=line", "-p", "no:cacheprovider"], cwd=lab, capture_output=True, text=True,
                       encoding="utf-8", errors="replace", env=dict(os.environ, PYTHONUTF8="1"))
    cause = {}
    for l in r.stdout.splitlines():
        m = re.match(r"(?:[A-Za-z]:)?[^:]*lab[\\/](\S+?):(\d+): (.*)", l)
        if m: last = re.sub(r"[A-Za-z]:\\[^ ']*", "<chemin>", m.group(3))[:170]
        f = re.match(r"FAILED (\S+)", l)
        if f: cause[f.group(1)] = last if 'last' in dir() else "?"
    for k, v in cause.items(): print(k.split("/")[-1][:90], "|", v)
