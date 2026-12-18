#!/usr/bin/env python3
"""Carte à trois voies entre une base et des lignées (instantanés de sources/), avec essai de fusion en laboratoire.

Pour chaque chemin qui correspond à --match : la base et chaque lignée sont-elles identiques, modifiées ou absentes ?
Quand au moins deux lignées modifient le même fichier, tente `git merge-file` (aucun fichier source n'est touché) et
écrit le résultat dans work/<nom>/ : fusion propre ou marqueurs de conflit comptés.
"""
from __future__ import annotations

import argparse
import ast
import json
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SOURCES = ROOT / "sources"


def load(label: str, root: Path = SOURCES) -> dict[str, str]:
    manifest = json.loads((root / label / "MANIFEST.json").read_text(encoding="utf-8"))
    return {f["path"]: f["sha256"] for f in manifest["files"]}


def state(base: dict[str, str], other: dict[str, str], path: str) -> str:
    if path not in other:
        return "absent"
    if path not in base:
        return "ajouté"
    return "identique" if base[path] == other[path] else "modifié"


def three_way(base: str, others: list[str], match: str = "", root: Path = SOURCES) -> list[dict]:
    import re
    maps = {label: load(label, root) for label in [base, *others]}
    paths = sorted({p for m in maps.values() for p in m if not match or re.search(match, p, re.I)})
    rows = []
    for p in paths:
        states = {o: state(maps[base], maps[o], p) for o in others}
        in_base = p in maps[base]
        changed = [o for o, s in states.items() if s in ("modifié", "ajouté")]
        distinct = {maps[o][p] for o in changed}
        rows.append({"path": p, "in_base": in_base, "states": states, "changed": changed, "needs_merge": len(distinct) >= 2 and in_base})
    return rows


def try_merge(base: str, ours: str, theirs: str, path: str, root: Path = SOURCES) -> dict:
    """Fusion à trois voies d'un fichier (ours = lignée 1, theirs = lignée 2). N'écrit que dans un dossier temporaire."""
    with tempfile.TemporaryDirectory() as tmp:
        files = []
        for label in (ours, base, theirs):
            f = Path(tmp) / label[:20]
            f.write_bytes((root / label / path).read_bytes())
            files.append(str(f))
        proc = subprocess.run(["git", "merge-file", "-p", "--diff3", "-L", ours, "-L", base, "-L", theirs, *files], capture_output=True)
    text = proc.stdout.decode("utf-8", errors="replace")
    conflicts = proc.returncode if proc.returncode >= 0 else -1
    syntax = ""
    if path.endswith(".py") and conflicts == 0:
        try:
            ast.parse(text)
            syntax = "syntaxe Python valide"
        except SyntaxError as exc:
            syntax = f"erreur de syntaxe ligne {exc.lineno}"
    return {"conflicts": conflicts, "text": text, "raw": proc.stdout, "syntax": syntax}


def main(argv: list[str] | None = None) -> int:
    try:
        sys.stdout.reconfigure(encoding="utf-8")  # type: ignore[union-attr]
    except Exception:  # noqa: BLE001
        pass
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--base", required=True)
    parser.add_argument("--branch", action="append", required=True, help="lignée à comparer (répétable)")
    parser.add_argument("--match", default="")
    parser.add_argument("--merge-lab", metavar="NOM", help="écrire les essais de fusion dans work/NOM/")
    parser.add_argument("--merge-pair", metavar="A,B", help="ne fusionner que ces deux lignées (libellés séparés par une virgule)")
    args = parser.parse_args(argv)
    rows = three_way(args.base, args.branch, args.match)
    print(f"{len(rows)} chemins ; base = {args.base}")
    kinds = {}
    for r in rows:
        key = "base seule" if not r["changed"] and r["in_base"] else ("à fusionner (≥ 2 lignées différentes)" if r["needs_merge"] else ("modifié par 1 lignée" if r["in_base"] and r["changed"] else "nouveau (absent de la base)"))
        kinds[key] = kinds.get(key, 0) + 1
    for k, v in kinds.items():
        print(f"  {v:>5}  {k}")
    if args.merge_lab:
        out = ROOT / "work" / args.merge_lab
        out.mkdir(parents=True, exist_ok=True)
        pair = tuple(args.merge_pair.split(",")) if args.merge_pair else None
        maps = {label: load(label) for label in [args.base, *args.branch]}
        for r in rows:
            if not r["in_base"]:
                continue
            if pair:
                a, b = pair
                if not (r["path"] in maps[a] and r["path"] in maps[b] and maps[a][r["path"]] != maps[b][r["path"]] and maps[a][r["path"]] != maps[args.base][r["path"]] and maps[b][r["path"]] != maps[args.base][r["path"]]):
                    continue
            elif r["needs_merge"]:
                a, b = r["changed"][0], r["changed"][1]
            else:
                continue
            res = try_merge(args.base, a, b, r["path"])
            name = r["path"].replace("/", "__") + (f".{a}+{b}" if pair else "")
            (out / f"{name}.merged").write_bytes(res["raw"])  # octets bruts : les fins de ligne ne sont pas modifiées
            print(f"  fusion {r['path']}: {res['conflicts']} conflit(s) {res['syntax']} [{a[:24]} + {b[:24]}]")
    return 0


if __name__ == "__main__":
    sys.exit(main())
