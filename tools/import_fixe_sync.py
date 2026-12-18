#!/usr/bin/env python3
"""Reçoit un export du fixe (EXPORT_FIXE_FOR_UNIFIED.ps1 -Go) dans OBSIDIA_UNIFIED.

1. vérifie MANIFEST.tsv (taille et SHA-256 de chaque fichier) ;
2. importe chaque paquet x138/*.zip en instantané daté dans sources/ (lecture sans extraction) ;
3. reconstruit chaque bundle Git en dépôt nu dans work/mirrors/ (ignoré par Git) et liste ses branches ;
4. liste les worktrees avec travail non commité (patch, fichiers non suivis).
Rien n'est écrit hors de sources/ et work/mirrors/. Aucun dépôt source n'est touché.
"""
from __future__ import annotations

import argparse
import hashlib
import re
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import import_source as imp  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]


def sha256_of(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest().upper()


def verify_manifest(folder: Path) -> dict:
    manifest = folder / "MANIFEST.tsv"
    if not manifest.is_file():
        raise FileNotFoundError("MANIFEST.tsv absent : export incomplet ?")
    ok, bad, missing = 0, [], []
    for line in manifest.read_text(encoding="utf-8-sig").splitlines():
        parts = line.rstrip("\r").split("\t")
        if len(parts) != 3 or parts[0] == "MANIFEST.tsv":
            continue
        rel, size, digest = parts
        f = folder / rel
        if not f.is_file():
            missing.append(rel)
        elif f.stat().st_size != int(size) or sha256_of(f) != digest.upper():
            bad.append(rel)
        else:
            ok += 1
    return {"ok": ok, "bad": bad, "missing": missing}


def mirror_bundle(bundle: Path, root: Path | None = None) -> dict:
    root = root or ROOT
    name = re.sub(r"_all$", "", bundle.stem)
    repo = root / "work" / "mirrors" / f"{name}.git"
    repo.parent.mkdir(parents=True, exist_ok=True)
    if not repo.exists():
        subprocess.run(["git", "init", "--bare", "-q", str(repo)], check=True)
    subprocess.run(["git", "-C", str(repo), "fetch", "-q", str(bundle), "+refs/*:refs/*"], check=True, capture_output=True)
    refs = subprocess.run(["git", "-C", str(repo), "for-each-ref", "--format=%(refname:short)"], capture_output=True, text=True).stdout.split()
    return {"name": name, "path": repo, "refs": refs}


def main(argv: list[str] | None = None) -> int:
    try:
        sys.stdout.reconfigure(encoding="utf-8")  # type: ignore[union-attr]
    except Exception:  # noqa: BLE001
        pass
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("folder", help="dossier sync_AAAAMMJJ_HHMM rapporté du fixe")
    ap.add_argument("--no-x138", action="store_true", help="ne pas importer les paquets x138")
    args = ap.parse_args(argv)
    folder = Path(args.folder)
    stamp = re.search(r"(\d{8}_\d{4})", folder.name)
    date = stamp.group(1) if stamp else "inconnu"
    v = verify_manifest(folder)
    print(f"Manifeste : {v['ok']} fichiers conformes, {len(v['bad'])} différents, {len(v['missing'])} manquants")
    for x in (v["bad"] + v["missing"])[:10]:
        print("   ✗", x)
    if v["bad"] or v["missing"]:
        print("ARRÊT : l'export est abîmé ou incomplet ; rien n'a été importé.")
        return 1
    if not args.no_x138:
        for z in sorted((folder / "x138").glob("*.zip")) if (folder / "x138").is_dir() else []:
            label = f"x138-fixe-{re.sub(r'[^A-Za-z0-9._-]+', '-', z.stem)[:70]}-{date}"
            try:
                m = imp.import_zip(z, label, root=imp.SOURCES)
                imp.lock_readonly(imp.SOURCES / label)
                print(f"X138 : {label} : {m['file_count']} fichiers, écartés {m['skipped']}")
            except FileExistsError:
                print(f"X138 : {label} existe déjà (ignoré)")
    for b in sorted((folder / "bundles").glob("*.bundle")) if (folder / "bundles").is_dir() else []:
        info = mirror_bundle(b)
        print(f"Dépôt : {info['name']} : {len(info['refs'])} références -> {info['path'].relative_to(ROOT)}")
    wts = [d for d in sorted((folder / "worktrees").glob("*")) if d.is_dir() and ((d / "tracked.patch").exists() or (d / "untracked.zip").exists())] if (folder / "worktrees").is_dir() else []
    if wts:
        print(f"Worktrees avec travail non commité : {len(wts)}")
        for d in wts[:15]:
            print("   -", d.name, "(patch)" if (d / "tracked.patch").exists() else "", "(non suivis)" if (d / "untracked.zip").exists() else "")
    print("\nPour importer une branche d'un dépôt reconstruit :")
    print("  python tools/import_source.py --git work/mirrors/<depot>.git --ref <branche> --label <libellé> --readonly")
    return 0


if __name__ == "__main__":
    sys.exit(main())
