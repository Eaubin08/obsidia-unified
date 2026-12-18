#!/usr/bin/env python3
"""Vérifie que chaque instantané de sources/ est identique à son manifeste (zone en lecture seule).

Rend 0 si aucune dérive, 1 sinon. Liste les fichiers modifiés, manquants ou en trop.
"""
from __future__ import annotations

import hashlib
import json
import sys
from pathlib import Path

SOURCES = Path(__file__).resolve().parents[1] / "sources"


def verify_snapshot(folder: Path) -> dict:
    manifest = json.loads((folder / "MANIFEST.json").read_text(encoding="utf-8"))
    expected = {f["path"]: f["sha256"] for f in manifest["files"]}
    modified, missing = [], []
    for rel, digest in expected.items():
        path = folder / rel
        if not path.is_file():
            missing.append(rel)
        elif hashlib.sha256(path.read_bytes()).hexdigest() != digest:
            modified.append(rel)
    present = {p.relative_to(folder).as_posix() for p in folder.rglob("*") if p.is_file()} - {"MANIFEST.json"}
    extra = sorted(present - set(expected))
    return {"label": folder.name, "files": len(expected), "modified": modified, "missing": missing, "extra": extra,
            "ok": not (modified or missing or extra)}


def verify_all(root: Path = SOURCES) -> list[dict]:
    return [verify_snapshot(m.parent) for m in sorted(root.glob("*/MANIFEST.json"))]


def main() -> int:
    try:
        sys.stdout.reconfigure(encoding="utf-8")  # type: ignore[union-attr]
    except Exception:  # noqa: BLE001
        pass
    results = verify_all()
    if not results:
        print("Aucun instantané dans sources/ : rien à vérifier.")
        return 0
    bad = [r for r in results if not r["ok"]]
    for r in results:
        print(f"{'OK    ' if r['ok'] else 'DÉRIVE'} {r['label']} ({r['files']} fichiers)")
        for key, name in (("modified", "modifié"), ("missing", "manquant"), ("extra", "en trop")):
            for rel in r[key][:10]:
                print(f"         {name} : {rel}")
    print("Aucune dérive." if not bad else f"{len(bad)} instantané(s) avec dérive.")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
