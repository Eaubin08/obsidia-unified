#!/usr/bin/env python3
"""État d'OBSIDIA_UNIFIED en une commande : instantanés, avancement du registre, dérive éventuelle.

  python tools/status.py            # rapide
  python tools/status.py --verify   # recalcule aussi toutes les empreintes (plus long)
"""
from __future__ import annotations

import argparse
import csv
import json
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(Path(__file__).resolve().parent))


def snapshots(root: Path = ROOT / "sources") -> list[dict]:
    out = []
    for m in sorted(root.glob("*/MANIFEST.json")):
        d = json.loads(m.read_text(encoding="utf-8"))
        o = d.get("origin", {})
        out.append({"label": d["label"], "files": d["file_count"], "kind": o.get("kind", "?"), "when": d.get("imported_at", "")[:10], "ref": o.get("ref") or o.get("archive") or o.get("path", "")})
    return out


def registry(path: Path = ROOT / "registry" / "CAPABILITIES.csv") -> Counter:
    with path.open(encoding="utf-8", newline="") as f:
        return Counter(r["unified_status"] for r in csv.DictReader(f))


def main(argv: list[str] | None = None) -> int:
    try:
        sys.stdout.reconfigure(encoding="utf-8")  # type: ignore[union-attr]
    except Exception:  # noqa: BLE001
        pass
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--verify", action="store_true")
    args = ap.parse_args(argv)
    snaps = snapshots()
    print(f"Instantanés dans sources/ : {len(snaps)} ({sum(s['files'] for s in snaps)} fichiers)")
    for s in snaps:
        print(f"  {s['files']:>6}  {s['kind']:<7} {s['when']}  {s['label']}")
    print("\nAvancement des 78 capacités :")
    for k, v in registry().most_common():
        print(f"  {v:>3}  {k}")
    caps = [p for p in (ROOT / "capabilities").glob("CAP-*") if p.is_dir()]
    print(f"\nCapacités construites dans capabilities/ : {len(caps)}")
    if args.verify:
        import verify_sources
        bad = [r for r in verify_sources.verify_all() if not r["ok"]]
        print("\nVérification des empreintes :", "aucune dérive" if not bad else f"{len(bad)} instantané(s) avec dérive")
        return 1 if bad else 0
    return 0


if __name__ == "__main__":
    sys.exit(main())
