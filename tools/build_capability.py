#!/usr/bin/env python3
"""Construit une capacité à partir d'un instantané : fermeture des imports, copie fidèle, tests d'origine, essai.

    python tools/build_capability.py <NOM_DOSSIER> <instantané> --entry f.py [--entry ...] --test t.py [--test ...] [--extra chemin ...]

Écrit capabilities/<NOM_DOSSIER>/ (copies + _copies.json avec empreintes + lab.json isolé des clés de la machine).
Ne modifie JAMAIS le code copié. Les fichiers lus à l'exécution (données) ne sont pas vus : à ajouter avec --extra après un essai.
"""
from __future__ import annotations

import argparse
import hashlib
import importlib.util
import json
import shutil
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
_spec = importlib.util.spec_from_file_location("closure", ROOT / "tools" / "closure.py")
_closure = importlib.util.module_from_spec(_spec); _spec.loader.exec_module(_closure)


def build(name: str, snapshot: str, entries: list[str], tests: list[str], extra: list[str], root: Path = ROOT, overlay: str | None = None) -> dict:
    base = root / "sources" / snapshot
    over = root / "sources" / overlay if overlay else None
    tmp = None
    if over:                                   # règle D5 : la ligne `overlay` (ex. P1) par-dessus la base (ex. épine A), dans un dossier temporaire
        tmp = Path(tempfile.mkdtemp())
        shutil.copytree(base, tmp / "m", ignore=shutil.ignore_patterns("MANIFEST.json", ".git"), copy_function=shutil.copyfile)
        for f in over.rglob("*"):
            if f.is_file() and f.name != "MANIFEST.json":
                d = tmp / "m" / f.relative_to(over); d.parent.mkdir(parents=True, exist_ok=True)
                if d.exists():
                    d.chmod(0o666)
                shutil.copyfile(f, d)
        src = tmp / "m"
    else:
        src = base
    cap = root / "capabilities" / name
    wanted = _closure.closure(src, [e for e in entries + tests if (src / e).is_file()])
    for e in extra:
        wanted += [f for f in _closure.closure(src, [e]) if (src / e).is_file()] if e.endswith(".py") else [e]
    for t in tests:                                        # conftest et __init__ des dossiers de tests
        d = Path(t).parent
        while str(d) != ".":
            wanted += [f"{d.as_posix()}/{n}" for n in ("conftest.py", "__init__.py") if (src / d / n).is_file()]
            d = d.parent
    if cap.exists():
        shutil.rmtree(cap)
    rows = []
    for f in sorted(set(wanted)):
        if not (src / f).is_file():
            continue
        dst = cap / f
        dst.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(src / f, dst)
        origin = overlay if (over and (over / f).is_file()) else snapshot
        rows.append({"path": f, "source": origin, "source_sha256": hashlib.sha256((src / f).read_bytes()).hexdigest(), "bytes": (src / f).stat().st_size})
    present = [t for t in tests if (src / t).is_file()]
    json.dump({"snapshot": snapshot, "overlay": overlay, "copies": rows, "modified": []}, open(cap / "_copies.json", "w", encoding="utf-8"), indent=1)
    json.dump({"tests": present, "data": [], "clear_env_prefix": ["OBSIDIA_KX108", "OBSIDIA_KEY", "OBSIDIA_ENV"],
               "env": {"LOCALAPPDATA": "{EMPTY_DIR}", "APPDATA": "{EMPTY_DIR}"}}, open(cap / "lab.json", "w", encoding="utf-8"), indent=1)
    if tmp:
        shutil.rmtree(tmp, ignore_errors=True)
    return {"files": len(rows), "tests": len(present), "missing_tests": [t for t in tests if t not in present]}


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("name"); ap.add_argument("snapshot")
    ap.add_argument("--entry", action="append", default=[]); ap.add_argument("--test", action="append", default=[])
    ap.add_argument("--extra", action="append", default=[]); ap.add_argument("--overlay")
    a = ap.parse_args()
    print(json.dumps(build(a.name, a.snapshot, a.entry, a.test, a.extra, overlay=a.overlay), ensure_ascii=False))
    return 0


if __name__ == "__main__":
    sys.exit(main())
