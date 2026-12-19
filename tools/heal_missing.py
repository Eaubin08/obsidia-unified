#!/usr/bin/env python3
"""Ajoute à une capacité les fichiers que ses tests lisent à l'exécution (FileNotFoundError), en les prenant dans les instantanés.

    python tools/heal_missing.py <NOM_DOSSIER> [--rounds 6]

Boucle : collecte les tests, repère les chemins manquants dans les erreurs, les copie depuis la base / la surcouche, recommence.
Ne copie qu'un fichier qui existe réellement dans un instantané ; ne devine rien.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
import closure as _closure  # noqa: E402
MODULE_BASES = ("", "scripts/", "apps/", "src/")


def _collect_missing(cap: Path, cfg: dict) -> set[str]:
    with tempfile.TemporaryDirectory() as t:
        lab = Path(t) / "lab"
        shutil.copytree(cap, lab, ignore=shutil.ignore_patterns("STATUS.json", "__pycache__", "PROVENANCE.md", "lab.json", "_copies.json"))
        empty = Path(t) / "_e"; empty.mkdir()
        env = {k: v for k, v in os.environ.items() if not k.upper().startswith(("OBSIDIA_KX108", "OBSIDIA_KEY", "OBSIDIA_ENV"))}
        env.update(PYTHONDONTWRITEBYTECODE="1", LOCALAPPDATA=str(empty), APPDATA=str(empty))
        done = subprocess.run([sys.executable, "-m", "pytest", *cfg["tests"], "-q", "-p", "no:cacheprovider", "--tb=short"],
                              cwd=lab, capture_output=True, text=True, env=env, timeout=900)
        prefix = str(lab).replace("\\", "/") + "/"
        found = set()
        for m in re.finditer(r"No such file or directory: '([^']+)'", done.stdout + done.stderr):
            path = m.group(1).replace('\\\\', "/").replace('\\', "/")
            if path.startswith(prefix):
                found.add(path[len(prefix):])
            elif not re.match(r"^([A-Za-z]:|/)", path):          # chemin relatif à la racine du laboratoire
                found.add(path.lstrip("./"))
        for m in re.finditer(r"No module named '([A-Za-z0-9_.]+)'", done.stdout + done.stderr):          # module introuvable : on cherche son fichier
            found.add("module:" + m.group(1))
        for m in re.finditer(r"can't open file '([^']+)'", done.stdout + done.stderr):          # script lancé en sous-processus
            path = m.group(1).replace('\\\\', "/").replace('\\', "/")
            if path.startswith(prefix):
                found.add(path[len(prefix):])
        return found


def main() -> int:
    ap = argparse.ArgumentParser(); ap.add_argument("name"); ap.add_argument("--rounds", type=int, default=6)
    a = ap.parse_args()
    cap = ROOT / "capabilities" / a.name
    cfg = json.load(open(cap / "lab.json", encoding="utf-8")); copies = json.load(open(cap / "_copies.json", encoding="utf-8"))
    names = [x for x in (copies.get("overlay"), copies["snapshot"]) if x]          # surcouche d'abord
    added: list[str] = []
    for _ in range(a.rounds):
        missing = _collect_missing(cap, cfg)
        todo = []
        resolved: list[str] = []
        for rel in sorted(missing):
            if rel.startswith("module:"):
                mod = rel[7:].replace(".", "/")
                for snap in names:
                    root = ROOT / "sources" / snap
                    hit = next((b + mod + ext for b in MODULE_BASES for ext in (".py", "/__init__.py") if (root / (b + mod + ext)).is_file()), None)
                    if hit:
                        resolved += _closure.closure(root, [hit]); break
                continue
            resolved.append(rel)
        for rel in sorted(set(resolved) - {x["path"] for x in copies["copies"]}):
            for snap in names:
                src = ROOT / "sources" / snap / rel
                if src.is_file():
                    dst = cap / rel; dst.parent.mkdir(parents=True, exist_ok=True); shutil.copyfile(src, dst)
                    copies["copies"].append({"path": rel, "source": snap, "source_sha256": hashlib.sha256(src.read_bytes()).hexdigest(), "bytes": src.stat().st_size, "added_for_runtime_read": True})
                    todo.append(rel); break
        added += todo
        if not todo:
            break
    json.dump(copies, open(cap / "_copies.json", "w", encoding="utf-8"), indent=1)
    print(json.dumps({"ajoutés": len(added), "exemples": added[:8], "restent_introuvables": sorted(_collect_missing(cap, cfg))[:8]}, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    sys.exit(main())
