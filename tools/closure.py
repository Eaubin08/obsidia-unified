#!/usr/bin/env python3
"""Fermeture des dépendances locales d'un ou plusieurs fichiers Python dans un instantané (analyse statique, rien n'est exécuté).

    python tools/closure.py <instantané> <fichier.py> [<fichier.py> ...] [--tests] [--json]

Suit `import x` / `from x import y` quand `x` correspond à un fichier ou un paquet de l'instantané (racine, scripts/, apps/, etc.).
Les imports dynamiques (importlib, chaînes) ne sont PAS vus : le résultat est un minimum, à confirmer en lançant les tests.
"""
from __future__ import annotations

import argparse
import ast
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SEARCH_BASES = ("", "scripts", "apps", "src")


def _resolve(snapshot: Path, module: str, current: Path) -> list[Path]:
    parts = module.split(".")
    found: list[Path] = []
    bases = [snapshot / b for b in SEARCH_BASES] + [current.parent]
    for base in bases:
        for end in range(len(parts), 0, -1):          # sous-modules d'abord : a.b.c, a.b, a
            candidate = base.joinpath(*parts[:end])
            for p in (candidate.with_suffix(".py"), candidate / "__init__.py"):
                if p.is_file() and snapshot in p.resolve().parents:
                    found.append(p)
            if found:
                break
        if found:
            break
    # __init__.py des paquets parents (nécessaires à l'import)
    extra = []
    for p in found:
        for parent in p.resolve().parents:
            if parent == snapshot.resolve() or snapshot.resolve() not in parent.parents:
                break
            if (parent / "__init__.py").is_file():
                extra.append(parent / "__init__.py")
    return found + extra


def _imports(path: Path, snapshot: Path) -> set[str]:
    try:
        tree = ast.parse(path.read_bytes())
    except (SyntaxError, ValueError):
        return set()
    names: set[str] = set()
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            names |= {a.name for a in node.names}
        elif isinstance(node, ast.ImportFrom):
            if node.level:
                rel = path.parent
                for _ in range(node.level - 1):
                    rel = rel.parent
                try:
                    base = ".".join(rel.relative_to(snapshot).parts)
                except ValueError:
                    continue
                mod = ".".join(x for x in (base, node.module or "") if x)
                names.add(mod)
                names |= {f"{mod}.{a.name}" if mod else a.name for a in node.names}
            elif node.module:
                names.add(node.module)
                names |= {f"{node.module}.{a.name}" for a in node.names}
    return names


def closure(snapshot: Path, entries: list[str]) -> list[str]:
    snapshot = snapshot.resolve()
    todo = [snapshot / e for e in entries]
    seen: dict[Path, None] = {}
    while todo:
        path = todo.pop().resolve()
        if path in seen or not path.is_file():
            continue
        seen[path] = None
        for module in _imports(path, snapshot):
            for dep in _resolve(snapshot, module, path):
                if dep.resolve() not in seen:
                    todo.append(dep)
    return sorted(str(p.relative_to(snapshot)).replace("\\", "/") for p in seen)


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("snapshot"); ap.add_argument("files", nargs="+"); ap.add_argument("--json", action="store_true")
    a = ap.parse_args()
    snap = Path(a.snapshot)
    if not snap.is_dir():
        snap = ROOT / "sources" / a.snapshot
    out = closure(snap, a.files)
    print(json.dumps(out, indent=1) if a.json else "\n".join(out))
    print(f"# {len(out)} fichier(s)", file=sys.stderr)
    return 0


if __name__ == "__main__":
    sys.exit(main())
