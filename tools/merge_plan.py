#!/usr/bin/env python3
"""Carte de fusion : pour chaque fichier, que prend-on et d'où ? Écrit un CSV et un résumé.

Règles (par fichier, entre une base et des lignées d'instantanés) :
  - TAKE_ONLY      : une seule version distincte existe parmi les lignées qui l'ont -> on la prend ;
  - TAKE_CHANGED   : la base a le fichier, une seule version distincte diffère de la base -> on prend la modifiée ;
  - MULTI          : au moins deux versions distinctes (hors base) -> fusion à trois voies par paires, à trancher si conflit ;
  - BASE_ONLY      : personne ne l'a modifié -> on garde la base.
Les chemins listés dans --kernel-from sont exclus : leur source est imposée (ex. noyau = P1).
"""
from __future__ import annotations

import argparse
import csv
import itertools
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import three_way as tw  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]


def plan(base: str, lineages: list[str], match: str, kernel: dict[str, str] | None = None, root: Path = tw.SOURCES) -> list[dict]:
    maps = {l: tw.load(l, root) for l in [base, *lineages]}
    paths = sorted({p for m in maps.values() for p in m if re.search(match, p, re.I)})
    rows = []
    for p in paths:
        row = {"path": p, **{l: ("oui" if p in maps[l] else "") for l in [base, *lineages]}}
        forced = next((src for pat, src in (kernel or {}).items() if re.search(pat, p)), None)
        have = [l for l in lineages if p in maps[l]]
        versions = {maps[l][p] for l in have}
        base_hash = maps[base].get(p)
        changed = {l: maps[l][p] for l in have if maps[l][p] != base_hash}
        distinct = sorted({h for h in changed.values()})
        if forced and forced in maps and p in maps[forced]:
            row.update(rule="KERNEL_FORCED", source=forced, detail="noyau : source imposée")
        elif not changed:
            row.update(rule="BASE_ONLY" if base_hash else "TAKE_ONLY", source=base if base_hash else (have[0] if have else ""), detail="")
        elif len(distinct) == 1:
            src = [l for l, h in changed.items() if h == distinct[0]]
            row.update(rule="TAKE_CHANGED" if base_hash else "TAKE_ONLY", source="+".join(src), detail="")
        else:
            res = []
            reps = {h: next(l for l, hh in changed.items() if hh == h) for h in distinct}
            for a, b in itertools.combinations(sorted(reps.values()), 2):
                if base_hash:
                    r = tw.try_merge(base, a, b, p, root)
                    res.append(f"{a[:22]}+{b[:22]}={r['conflicts']}c")
            row.update(rule="MULTI", source="; ".join(sorted(reps.values())), detail=" | ".join(res))
        rows.append(row)
    return rows


def main(argv: list[str] | None = None) -> int:
    try:
        sys.stdout.reconfigure(encoding="utf-8")  # type: ignore[union-attr]
    except Exception:  # noqa: BLE001
        pass
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--base", required=True)
    ap.add_argument("--lineage", action="append", required=True)
    ap.add_argument("--match", default=".")
    ap.add_argument("--kernel", action="append", default=[], metavar="REGEX=LIBELLE", help="chemins dont la source est imposée")
    ap.add_argument("--out", default="registry/OBSIDURE_MERGE_PLAN.csv")
    a = ap.parse_args(argv)
    kernel = dict(k.split("=", 1) for k in a.kernel)
    rows = plan(a.base, a.lineage, a.match, kernel)
    cols = ["path", a.base, *a.lineage, "rule", "source", "detail"]
    out = ROOT / a.out
    out.parent.mkdir(parents=True, exist_ok=True)
    with out.open("w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=cols)
        w.writeheader()
        w.writerows(rows)
    from collections import Counter
    c = Counter(r["rule"] for r in rows)
    print(f"{len(rows)} fichiers -> {out}")
    for k, v in c.most_common():
        print(f"  {v:>4}  {k}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
