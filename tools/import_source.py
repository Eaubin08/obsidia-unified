#!/usr/bin/env python3
"""Importe un instantané (dossier local ou branche GitHub) dans sources/ avec un manifeste de provenance.

- Ne conserve que le code et la documentation (extensions listées), 300 Ko au plus par fichier.
- Écarte secrets (nom ou contenu), dossiers générés, chemins suspects.
- Refuse d'écraser un instantané existant (sauf --force, limité à sources/).
- GitHub : passe par le produit P1 local (127.0.0.1:8413) ; le jeton reste dans son coffre.
Bibliothèque standard uniquement.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import shutil
import sys
import urllib.parse
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone
from pathlib import Path
from typing import Iterable

ROOT = Path(__file__).resolve().parents[1]
SOURCES = ROOT / "sources"
BASE = "http://127.0.0.1:8413"
OWNER = "Eaubin08"
EXT = {".py", ".ts", ".tsx", ".js", ".jsx", ".cjs", ".mjs", ".ps1", ".sh", ".html", ".md", ".txt", ".rst", ".lean", ".json", ".csv", ".toml", ".yml", ".yaml"}
MAX_BYTES = 300_000
SKIP_DIRS = {"node_modules", "dist", "build", "__pycache__", ".git", "artifacts", "vendor", ".venv", "venv", "site-packages", "coverage"}
SKIP_NAMES = re.compile(r"(^\.env|\.pem$|\.key$|\.p12$|\.pfx$|id_rsa|credentials|secret|token)", re.I)
SECRET = re.compile(r"github_pat_|ghp_[A-Za-z0-9]{20}|BEGIN (RSA |EC |OPENSSH )?PRIVATE KEY|sk-[A-Za-z0-9]{20}|AIza[0-9A-Za-z_-]{30}")
LABEL = re.compile(r"^[A-Za-z0-9._-]{1,120}$")


def wanted(rel: str, size: int) -> bool:
    parts = rel.split("/")
    name = parts[-1]
    if size > MAX_BYTES or ".." in parts or rel.startswith("/") or ":" in rel or "\\" in rel:
        return False
    if any(p in SKIP_DIRS for p in parts[:-1]) or SKIP_NAMES.search(name):
        return False
    return ("." + name.rsplit(".", 1)[-1].lower()) in EXT if "." in name else False


def snapshot_id(files: list[dict]) -> str:
    """Identité du contenu : SHA-256 de la liste triée (chemin, empreinte)."""
    canon = json.dumps(sorted((f["path"], f["sha256"]) for f in files), separators=(",", ":"), ensure_ascii=False)
    return hashlib.sha256(canon.encode("utf-8")).hexdigest()


def write_snapshot(label: str, items: Iterable[tuple[str, bytes]], origin: dict, root: Path = SOURCES, force: bool = False) -> dict:
    if not LABEL.match(label):
        raise ValueError("Libellé invalide (lettres, chiffres, point, tiret, souligné).")
    target = (root / label).resolve()
    if root.resolve() not in target.parents:
        raise ValueError("Dossier hors de sources/.")
    if target.exists():
        if not force:
            raise FileExistsError(f"{label} existe déjà : un instantané ne s'écrase pas (utiliser un autre libellé ou --force).")
        shutil.rmtree(target)
    files, skipped = [], {"secret": 0, "chemin": 0}
    for rel, data in items:
        text = data.decode("utf-8", errors="replace")
        if SECRET.search(text):
            skipped["secret"] += 1
            continue
        dest = (target / rel).resolve()
        if target not in dest.parents:
            skipped["chemin"] += 1
            continue
        dest.parent.mkdir(parents=True, exist_ok=True)
        dest.write_bytes(data)
        files.append({"path": rel, "bytes": len(data), "sha256": hashlib.sha256(data).hexdigest()})
    manifest = {"schema": "OBSIDIA_UNIFIED_SOURCE_MANIFEST_V1", "label": label, "origin": origin,
                "imported_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
                "filters": {"extensions": sorted(EXT), "max_bytes": MAX_BYTES},
                "snapshot_sha256": snapshot_id(files), "file_count": len(files), "skipped": skipped, "files": sorted(files, key=lambda f: f["path"])}
    target.mkdir(parents=True, exist_ok=True)
    (target / "MANIFEST.json").write_text(json.dumps(manifest, ensure_ascii=False, indent=1), encoding="utf-8")
    return manifest


def local_items(src: Path) -> Iterable[tuple[str, bytes]]:
    for folder, dirnames, filenames in os.walk(src, followlinks=False):
        dirnames[:] = [d for d in dirnames if d not in SKIP_DIRS and not d.startswith(".")]
        for name in filenames:
            path = Path(folder) / name
            rel = path.relative_to(src).as_posix()
            try:
                if path.is_symlink() or not wanted(rel, path.stat().st_size):
                    continue
                yield rel, path.read_bytes()
            except OSError:
                continue


def import_local(src: Path, label: str, root: Path = SOURCES, force: bool = False) -> dict:
    if not src.is_dir():
        raise FileNotFoundError(f"Dossier introuvable : {src}")
    return write_snapshot(label, local_items(src), {"kind": "local", "path": str(src)}, root, force)


def _call(endpoint: str, **query):
    query["environment"] = "FOUNDER"
    request = urllib.request.Request(f"{BASE}{endpoint}?{urllib.parse.urlencode(query)}", headers={"X-Obsidia-Environment": "FOUNDER"})
    with urllib.request.urlopen(request, timeout=90) as response:
        return json.loads(response.read().decode("utf-8"))


def import_github(repo: str, ref: str, label: str | None = None, root: Path = SOURCES, force: bool = False, workers: int = 6) -> dict:
    if not re.fullmatch(r"[A-Za-z0-9._-]{1,100}", repo):
        raise ValueError("Nom de dépôt invalide.")
    api = f"/api/v16/github/repositories/{OWNER}/{urllib.parse.quote(repo, safe='')}"
    tree = _call(f"{api}/tree", ref=ref)
    files = [f for f in tree["files"] if wanted(f["path"], f["size"])]

    def fetch(path: str) -> tuple[str, bytes | None]:
        for _ in range(2):
            try:
                content = _call(f"{api}/contents", path=path, ref=ref)["file"].get("content")
                return path, content.encode("utf-8") if content is not None else None
            except Exception:  # noqa: BLE001
                continue
        return path, None

    def gen():
        with ThreadPoolExecutor(max_workers=workers) as pool:
            for path, data in pool.map(lambda f: fetch(f["path"]), files):
                if data is not None:
                    yield path, data

    label = label or f"{repo}@{re.sub(r'[^A-Za-z0-9._-]+', '-', ref)}"
    return write_snapshot(label, gen(), {"kind": "github", "repository": f"{OWNER}/{repo}", "ref": ref, "tree_sha": tree.get("tree_sha", "")}, root, force)


def main(argv: list[str] | None = None) -> int:
    for stream in (sys.stdout, sys.stderr):
        try:
            stream.reconfigure(encoding="utf-8")  # type: ignore[union-attr]
        except Exception:  # noqa: BLE001
            pass
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    source = parser.add_mutually_exclusive_group(required=True)
    source.add_argument("--local", metavar="DOSSIER")
    source.add_argument("--github", metavar="DEPOT")
    parser.add_argument("--ref", help="branche GitHub (avec --github)")
    parser.add_argument("--label", help="nom du dossier dans sources/")
    parser.add_argument("--force", action="store_true", help="remplacer un instantané existant (sources/ seulement)")
    args = parser.parse_args(argv)
    try:
        if args.local:
            if not args.label:
                parser.error("--label est requis avec --local")
            manifest = import_local(Path(args.local), args.label, force=args.force)
        else:
            if not args.ref:
                parser.error("--ref est requis avec --github")
            manifest = import_github(args.github, args.ref, args.label, force=args.force)
    except (OSError, ValueError) as exc:
        sys.stderr.write(f"Erreur : {exc}\n")
        return 1
    print(f"{manifest['label']} : {manifest['file_count']} fichiers, écartés {manifest['skipped']}, instantané {manifest['snapshot_sha256'][:16]}…")
    return 0


if __name__ == "__main__":
    sys.exit(main())
