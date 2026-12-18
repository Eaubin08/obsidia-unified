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
import stat
import subprocess
import sys
import zipfile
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
# Une vraie clé privée : marqueur avec tirets, puis un long corps codé. Une simple liste de motifs de détection
# (« PATTERN: BEGIN RSA PRIVATE KEY ») n'en est pas une.
SECRET = re.compile(r"github_pat_|ghp_[A-Za-z0-9]{20}|-----BEGIN (?:RSA |EC |OPENSSH |ENCRYPTED |DSA )?PRIVATE KEY-----\s*[A-Za-z0-9+/=\r\n]{40,}|sk-[A-Za-z0-9]{20}|AIza[0-9A-Za-z_-]{30}")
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


def _clear_readonly(func, path, _exc) -> None:
    os.chmod(path, stat.S_IWRITE)
    func(path)


def lock_readonly(target: Path) -> int:
    """Passe tous les fichiers d'un instantané en lecture seule."""
    count = 0
    for path in target.rglob("*"):
        if path.is_file():
            os.chmod(path, stat.S_IREAD)
            count += 1
    return count


def write_snapshot(label: str, items: Iterable[tuple[str, bytes]], origin: dict, root: Path = SOURCES, force: bool = False) -> dict:
    if not LABEL.match(label):
        raise ValueError("Libellé invalide (lettres, chiffres, point, tiret, souligné).")
    target = (root / label).resolve()
    if root.resolve() not in target.parents:
        raise ValueError("Dossier hors de sources/.")
    if target.exists():
        if not force:
            raise FileExistsError(f"{label} existe déjà : un instantané ne s'écrase pas (utiliser un autre libellé ou --force).")
        shutil.rmtree(target, onerror=_clear_readonly)
    files, skipped = [], {"secret": 0, "chemin": 0}
    secret_paths: list[str] = []
    for rel, data in items:
        text = data.decode("utf-8", errors="replace")
        if SECRET.search(text):
            skipped["secret"] += 1
            secret_paths.append(rel)  # le chemin seulement, jamais le contenu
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
                "snapshot_sha256": snapshot_id(files), "file_count": len(files), "skipped": skipped, "skipped_secret_paths": sorted(secret_paths), "files": sorted(files, key=lambda f: f["path"])}
    target.mkdir(parents=True, exist_ok=True)
    (target / "MANIFEST.json").write_text(json.dumps(manifest, ensure_ascii=False, indent=1), encoding="utf-8")
    return manifest


def _skipped(rel: str, exclude: tuple[str, ...], match: str = "") -> bool:
    """Vrai si le chemin est exclu, ou s'il ne correspond pas à l'expression --match (insensible à la casse)."""
    return _excluded(rel, exclude) or bool(match and not re.search(match, rel, re.I))


def _excluded(rel: str, exclude: tuple[str, ...]) -> bool:
    return any(rel == e.strip('/') or rel.startswith(e.strip('/') + '/') for e in exclude)


def local_items(src: Path, exclude: tuple[str, ...] = (), match: str = "") -> Iterable[tuple[str, bytes]]:
    for folder, dirnames, filenames in os.walk(src, followlinks=False):
        dirnames[:] = [d for d in dirnames if d not in SKIP_DIRS and not d.startswith(".")]
        for name in filenames:
            path = Path(folder) / name
            rel = path.relative_to(src).as_posix()
            try:
                if path.is_symlink() or _skipped(rel, exclude, match) or not wanted(rel, path.stat().st_size):
                    continue
                yield rel, path.read_bytes()
            except OSError:
                continue


def import_local(src: Path, label: str, root: Path = SOURCES, force: bool = False, exclude: tuple[str, ...] = (), match: str = "") -> dict:
    if not src.is_dir():
        raise FileNotFoundError(f"Dossier introuvable : {src}")
    return write_snapshot(label, local_items(src, exclude, match), {"kind": "local", "path": str(src), "exclude": list(exclude), "match": match}, root, force)


def _git(repo: Path, *args: str) -> bytes:
    return subprocess.run(["git", "-C", str(repo), *args], capture_output=True, check=True).stdout


def git_items(repo: Path, commit: str, exclude: tuple[str, ...] = (), match: str = "") -> Iterable[tuple[str, bytes]]:
    """Fichiers d'un commit lus directement dans la base Git (le dépôt n'est ni modifié ni extrait)."""
    wanted_blobs: list[tuple[str, str]] = []
    for entry in _git(repo, "ls-tree", "-r", "-l", "-z", commit).split(b"\0"):
        if not entry:
            continue
        meta, _, raw_path = entry.partition(b"\t")
        mode, kind, obj, size = meta.decode().split(None, 3)
        path = raw_path.decode("utf-8", errors="replace")
        if kind == "blob" and mode in ("100644", "100755") and not _skipped(path, exclude, match) and wanted(path, int(size) if size.strip().isdigit() else MAX_BYTES + 1):
            wanted_blobs.append((path, obj))
    proc = subprocess.Popen(["git", "-C", str(repo), "cat-file", "--batch"], stdin=subprocess.PIPE, stdout=subprocess.PIPE)
    try:
        for path, obj in wanted_blobs:
            proc.stdin.write(obj.encode() + b"\n")
            proc.stdin.flush()
            header = proc.stdout.readline().split()
            if len(header) != 3 or header[1] != b"blob":
                continue
            data = proc.stdout.read(int(header[2]))
            proc.stdout.read(1)
            yield path, data
    finally:
        proc.stdin.close()
        proc.wait()


def import_git(repo: Path, ref: str, label: str, root: Path = SOURCES, force: bool = False, exclude: tuple[str, ...] = (), match: str = "") -> dict:
    try:
        _git(repo, "rev-parse", "--git-dir")  # dépôt normal ou nu (bare)
    except (subprocess.CalledProcessError, FileNotFoundError, OSError) as exc:
        raise FileNotFoundError(f"Pas un dépôt Git : {repo}") from exc
    commit = _git(repo, "rev-parse", "--verify", f"{ref}^{{commit}}").decode().strip()
    try:
        remote = re.sub(r"://[^@/\s]+@", "://", _git(repo, "remote", "get-url", "origin").decode().strip())
    except subprocess.CalledProcessError:
        remote = ""  # dépôt sans origine
    return write_snapshot(label, git_items(repo, commit, exclude, match), {"kind": "git", "path": str(repo), "origin_url": remote, "ref": ref, "commit": commit, "exclude": list(exclude), "match": match}, root, force)


def zip_items(archive: Path, exclude: tuple[str, ...] = (), match: str = "", strip_root: bool = True) -> Iterable[tuple[str, bytes]]:
    """Fichiers d'une archive .zip lus en mémoire : rien n'est extrait sur le disque, seuls les fichiers retenus sont écrits."""
    with zipfile.ZipFile(archive) as z:
        names = [i for i in z.infolist() if not i.is_dir()]
        roots = {i.filename.replace("\\", "/").split("/")[0] for i in names}
        prefix = (roots.pop() + "/") if strip_root and len(roots) == 1 and all("/" in i.filename.replace("\\", "/") for i in names) else ""
        for info in names:
            rel = info.filename.replace("\\", "/")
            if prefix and rel.startswith(prefix):
                rel = rel[len(prefix):]
            if (info.external_attr >> 16) & 0o170000 == 0o120000:  # lien symbolique : ignoré
                continue
            if _skipped(rel, exclude, match) or not wanted(rel, info.file_size):
                continue
            yield rel, z.read(info)


def import_zip(archive: Path, label: str, root: Path = SOURCES, force: bool = False, exclude: tuple[str, ...] = (), match: str = "") -> dict:
    if not archive.is_file():
        raise FileNotFoundError(f"Archive introuvable : {archive}")
    digest = hashlib.sha256(archive.read_bytes()).hexdigest() if archive.stat().st_size < 600_000_000 else ""
    return write_snapshot(label, zip_items(archive, exclude, match), {"kind": "zip", "archive": archive.name, "archive_sha256": digest, "exclude": list(exclude), "match": match}, root, force)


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
    return write_snapshot(label, gen(), {"kind": "github", "repository": f"{OWNER}/{repo}", "ref": ref, "ref_sha": tree.get("ref_sha") or tree.get("tree_sha", "")}, root, force)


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
    source.add_argument("--zip", metavar="ARCHIVE", help="archive .zip lue sans extraction")
    source.add_argument("--git", metavar="DEPOT_LOCAL", help="dépôt Git local : lit la branche --ref sans rien modifier")
    parser.add_argument("--ref", help="branche (avec --github ou --git)")
    parser.add_argument("--exclude", action="append", default=[], metavar="PREFIXE", help="dossier à ne pas importer (répétable)")
    parser.add_argument("--match", default="", metavar="REGEX", help="ne garder que les chemins qui correspondent (insensible à la casse)")
    parser.add_argument("--ext", action="append", default=[], metavar=".EXT", help="extension de données en plus (ex. .jsonl), à utiliser avec --match et --max-bytes")
    parser.add_argument("--max-bytes", type=int, default=0, help="taille maximale par fichier (défaut 300 000)")
    parser.add_argument("--readonly", action="store_true", help="verrouiller les fichiers en lecture seule")
    parser.add_argument("--label", help="nom du dossier dans sources/")
    parser.add_argument("--force", action="store_true", help="remplacer un instantané existant (sources/ seulement)")
    args = parser.parse_args(argv)
    if args.ext:
        globals()["EXT"] = EXT | {e if e.startswith(".") else "." + e for e in args.ext}
    if args.max_bytes:
        globals()["MAX_BYTES"] = args.max_bytes
    try:
        if args.local:
            if not args.label:
                parser.error("--label est requis avec --local")
            manifest = import_local(Path(args.local), args.label, force=args.force, exclude=tuple(args.exclude), match=args.match)
        elif args.zip:
            if not args.label:
                parser.error("--label est requis avec --zip")
            manifest = import_zip(Path(args.zip), args.label, force=args.force, exclude=tuple(args.exclude), match=args.match)
        elif args.git:
            if not args.label or not args.ref:
                parser.error("--label et --ref sont requis avec --git")
            manifest = import_git(Path(args.git), args.ref, args.label, force=args.force, exclude=tuple(args.exclude), match=args.match)
        else:
            if not args.ref:
                parser.error("--ref est requis avec --github")
            manifest = import_github(args.github, args.ref, args.label, force=args.force)
    except (OSError, ValueError, subprocess.CalledProcessError, zipfile.BadZipFile) as exc:
        sys.stderr.write(f"Erreur : {exc}\n")
        return 1
    if args.readonly:
        lock_readonly(SOURCES / manifest["label"])
    print(f"{manifest['label']} : {manifest['file_count']} fichiers, écartés {manifest['skipped']}, instantané {manifest['snapshot_sha256'][:16]}…")
    return 0


if __name__ == "__main__":
    sys.exit(main())
