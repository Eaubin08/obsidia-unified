#!/usr/bin/env python3
"""Diagnostic d'une capacité : lance ses tests dans un laboratoire jetable isolé et résume les échecs par fichier et par cause.

    python tools/diagnose.py <NOM_DOSSIER> [--mark]      (--mark : écrit les échecs dans lab.json « deselect », avec une raison par défaut À RELIRE)
"""
from __future__ import annotations

import argparse
import collections
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DEFAULT = "CAUSE NON ÉTABLIE (mis à part automatiquement, non analysé). À rejouer sur le fixe ou à analyser."


def run(cap: Path, cfg: dict, timeout: int = 900) -> str:
    with tempfile.TemporaryDirectory() as t:
        lab = Path(t) / "lab"
        shutil.copytree(cap, lab, ignore=shutil.ignore_patterns("STATUS.json", "__pycache__", "PROVENANCE.md", "lab.json", "_copies.json"))
        empty = Path(t) / "_e"; empty.mkdir()
        env = {k: v for k, v in os.environ.items() if not k.upper().startswith(("OBSIDIA_KX108", "OBSIDIA_KEY", "OBSIDIA_ENV"))}
        env.update(PYTHONDONTWRITEBYTECODE="1", LOCALAPPDATA=str(empty), APPDATA=str(empty))
        for k, v in cfg.get("env", {}).items():
            env[k] = v.replace("{EMPTY_DIR}", str(empty))
        done = subprocess.run([sys.executable, "-m", "pytest", *cfg["tests"], "-q", "-p", "no:cacheprovider", "--tb=line", "-rfE"],
                              cwd=lab, capture_output=True, text=True, env=env, timeout=timeout)
        return done.stdout + done.stderr


def main() -> int:
    ap = argparse.ArgumentParser(); ap.add_argument("name"); ap.add_argument("--mark", action="store_true")
    a = ap.parse_args()
    cap = ROOT / "capabilities" / a.name
    cfg = json.load(open(cap / "lab.json", encoding="utf-8"))
    out = run(cap, cfg)
    print(out.strip().splitlines()[-1] if out.strip() else "(aucune sortie)")
    ids = [re.match(r"(?:FAILED|ERROR) (\S+)", l).group(1) for l in out.splitlines() if l.startswith(("FAILED", "ERROR"))]
    print("par fichier :"); [print(f"  {v:4d}  {k}") for k, v in collections.Counter(i.split("::")[0] for i in ids).most_common(12)]
    causes = collections.Counter()
    for l in out.splitlines():
        m = re.search(r"\.py:\d+: (.*)$", l) or re.match(r"^E\s+(.*)$", l)
        if m:
            causes[re.sub(r"(tmp\w+|0x[0-9a-f]+)", "…", m.group(1))[:140]] += 1
    print("par cause :"); [print(f"  {v:4d}  {k}") for k, v in causes.most_common(8)]
    if a.mark and ids:
        cfg["deselect"] = cfg.get("deselect", []) + [{"test": i, "reason": DEFAULT} for i in ids if i not in {d["test"] for d in cfg.get("deselect", [])}]
        json.dump(cfg, open(cap / "lab.json", "w", encoding="utf-8"), indent=1, ensure_ascii=False)
        print(f"{len(ids)} mis à part dans lab.json (raison par défaut : à relire)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
