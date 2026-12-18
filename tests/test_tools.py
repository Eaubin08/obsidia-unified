"""Outils d'import et de vérification : provenance, filtres, secrets, chemins, immuabilité."""
from __future__ import annotations

import json
from pathlib import Path
import sys

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))
import import_source as imp  # noqa: E402
import verify_sources as ver  # noqa: E402

FAKE = "github_pat_" + "A1b2C3d4E5f6G7h8I9j0K1l2"


def _src(tmp_path):
    s = tmp_path / "depot"
    (s / "pkg").mkdir(parents=True)
    (s / "node_modules" / "x").mkdir(parents=True)
    (s / ".venv").mkdir()
    (s / "pkg" / "a.py").write_text("def a():\n    return 1\n", encoding="utf-8")
    (s / "README.md").write_text("# Titre\nDoc d'essai.", encoding="utf-8")
    (s / "pkg" / "leak.py").write_text(f"TOKEN = '{FAKE}'\n", encoding="utf-8")
    (s / "node_modules" / "x" / "lib.js").write_text("x", encoding="utf-8")
    (s / ".venv" / "v.py").write_text("v", encoding="utf-8")
    (s / "secrets.json").write_text("{}", encoding="utf-8")
    (s / "image.png").write_bytes(b"\x89PNG")
    (s / "gros.py").write_bytes(b"x" * (imp.MAX_BYTES + 1))
    return s


def test_import_local_keeps_only_code_and_docs_and_records_provenance(tmp_path):
    root = tmp_path / "sources"
    m = imp.import_local(_src(tmp_path), "essai", root)
    assert sorted(f["path"] for f in m["files"]) == ["README.md", "pkg/a.py"]
    assert m["skipped"]["secret"] == 1 and m["skipped_secret_paths"] == ["pkg/leak.py"] and FAKE not in json.dumps(m)
    assert m["origin"]["kind"] == "local" and len(m["snapshot_sha256"]) == 64
    assert not (root / "essai" / "pkg" / "leak.py").exists() and (root / "essai" / "MANIFEST.json").is_file()


def test_snapshot_is_never_overwritten_without_force_and_label_is_checked(tmp_path):
    root = tmp_path / "sources"
    src = _src(tmp_path)
    imp.import_local(src, "essai", root)
    with pytest.raises(FileExistsError):
        imp.import_local(src, "essai", root)
    for bad in ("../evasion", "a/b", "", "x" * 200):
        with pytest.raises(ValueError):
            imp.write_snapshot(bad, [], {}, root)
    assert imp.import_local(src, "essai", root, force=True)["file_count"] == 2


def test_path_traversal_in_items_is_rejected(tmp_path):
    root = tmp_path / "sources"
    m = imp.write_snapshot("x", [("../../dehors.txt", b"x"), ("ok.md", b"# ok")], {}, root)
    assert [f["path"] for f in m["files"]] == ["ok.md"] and m["skipped"]["chemin"] == 1
    assert not (tmp_path / "dehors.txt").exists()


def test_verify_detects_modified_missing_and_extra_files(tmp_path):
    root = tmp_path / "sources"
    imp.import_local(_src(tmp_path), "essai", root)
    assert all(r["ok"] for r in ver.verify_all(root))
    (root / "essai" / "pkg" / "a.py").write_text("def a():\n    return 2\n", encoding="utf-8")
    (root / "essai" / "README.md").unlink()
    (root / "essai" / "nouveau.md").write_text("# ajout manuel", encoding="utf-8")
    r = ver.verify_all(root)[0]
    assert not r["ok"] and r["modified"] == ["pkg/a.py"] and r["missing"] == ["README.md"] and r["extra"] == ["nouveau.md"]


def test_snapshot_id_depends_on_content_not_on_order():
    a = [{"path": "a", "sha256": "1"}, {"path": "b", "sha256": "2"}]
    assert imp.snapshot_id(a) == imp.snapshot_id(list(reversed(a)))
    assert imp.snapshot_id(a) != imp.snapshot_id([{"path": "a", "sha256": "1"}, {"path": "b", "sha256": "3"}])


def test_registry_has_78_capabilities_with_scope_split():
    import csv
    rows = list(csv.DictReader(open(Path(__file__).resolve().parents[1] / "registry" / "CAPABILITIES.csv", encoding="utf-8", newline="")))
    assert len(rows) >= 78 and len({r["capability_id"] for r in rows}) == len(rows)   # 78 de la cartographie + les ajoutées
    status = {r["capability_id"]: r["unified_status"] for r in rows}
    assert {k for k, v in status.items() if v == "X138_SCOPE"} == {"CAP-BRD-01", "CAP-BRD-02", "CAP-BRD-03", "CAP-BRD-07"}
    assert status["CAP-BRD-04"] == "TO_DECIDE"
    allowed = {"NOT_IMPORTED", "SOURCES_IMPORTED", "MERGED_IN_LAB", "FUNCTIONAL_FOR_P1", "X138_SCOPE", "TO_DECIDE"}
    assert set(status.values()) <= allowed, set(status.values()) - allowed
    assert all(r["source_ref"] for r in rows if r["unified_status"] in ("SOURCES_IMPORTED", "MERGED_IN_LAB", "FUNCTIONAL_FOR_P1"))  # un statut avancé exige une provenance


def _git_repo(tmp_path):
    import subprocess
    repo = tmp_path / "gitdepot"
    repo.mkdir()
    run = lambda *a: subprocess.run(["git", "-C", str(repo), "-c", "user.name=t", "-c", "user.email=t@t.invalid", *a], check=True, capture_output=True)
    run("init", "-q", "-b", "main")
    (repo / "k.py").write_text("def k():\n    return 'noyau'\n", encoding="utf-8")
    (repo / "docs").mkdir()
    (repo / "docs" / "d.md").write_text("# Doc", encoding="utf-8")
    (repo / "prive").mkdir()
    (repo / "prive" / "x.py").write_text("x = 1\n", encoding="utf-8")
    (repo / "leak.py").write_text(f"T = '{FAKE}'\n", encoding="utf-8")
    run("add", "-A")
    run("commit", "-q", "-m", "un")
    (repo / "k.py").write_text("def k():\n    return 'MODIFIÉ APRÈS'\n", encoding="utf-8")  # copie de travail différente du commit
    return repo


def test_import_git_reads_the_commit_not_the_working_copy_and_leaves_repo_untouched(tmp_path):
    import subprocess
    repo = _git_repo(tmp_path)
    before = subprocess.run(["git", "-C", str(repo), "status", "--porcelain"], capture_output=True, text=True).stdout
    m = imp.import_git(repo, "main", "socle", tmp_path / "sources", exclude=("prive",))
    assert sorted(f["path"] for f in m["files"]) == ["docs/d.md", "k.py"] and m["skipped"]["secret"] == 1
    assert "noyau" in (tmp_path / "sources" / "socle" / "k.py").read_text(encoding="utf-8")  # contenu du commit
    assert m["origin"]["kind"] == "git" and len(m["origin"]["commit"]) == 40
    assert subprocess.run(["git", "-C", str(repo), "status", "--porcelain"], capture_output=True, text=True).stdout == before


def test_readonly_lock_and_force_replace(tmp_path):
    import os
    root = tmp_path / "sources"
    src = _src(tmp_path)
    imp.import_local(src, "gele", root)
    assert imp.lock_readonly(root / "gele") == 3
    assert not os.access(root / "gele" / "pkg" / "a.py", os.W_OK)
    assert imp.import_local(src, "gele", root, force=True, exclude=("pkg",))["file_count"] == 1


def test_exclude_prefix_does_not_match_similar_names(tmp_path):
    assert imp._excluded("apps/x.py", ("apps",)) and imp._excluded("apps", ("apps/",))
    assert not imp._excluded("applications/x.py", ("apps",))


def test_match_filter_keeps_only_matching_paths_for_local_and_git(tmp_path):
    root = tmp_path / "sources"
    src = _src(tmp_path)
    assert [f["path"] for f in imp.import_local(src, "m1", root, match=r"^pkg/")["files"]] == ["pkg/a.py"]
    repo = _git_repo(tmp_path)
    m = imp.import_git(repo, "main", "m2", root, match=r"\.md$")
    assert [f["path"] for f in m["files"]] == ["docs/d.md"] and m["origin"]["match"] == r"\.md$"


def test_three_way_merge_keeps_crlf_and_merges_independent_changes(tmp_path):
    import three_way as tw
    root = tmp_path / "sources"
    base = "def a():\r\n    return 1\r\n\r\ndef b():\r\n    return 2\r\n"
    ours = base.replace("return 1", "return 10")        # change a()
    theirs = base.replace("return 2", "return 20")      # change b()
    for label, text in (("base", base), ("ours", ours), ("theirs", theirs)):
        d = root / label
        d.mkdir(parents=True)
        (d / "m.py").write_bytes(text.encode())
        (d / "MANIFEST.json").write_text(json.dumps({"files": [{"path": "m.py", "bytes": len(text), "sha256": __import__("hashlib").sha256(text.encode()).hexdigest()}]}), encoding="utf-8")
    rows = tw.three_way("base", ["ours", "theirs"], root=root)
    assert rows[0]["needs_merge"] and rows[0]["changed"] == ["ours", "theirs"]
    res = tw.try_merge("base", "ours", "theirs", "m.py", root)
    assert res["conflicts"] == 0 and res["syntax"].startswith("syntaxe") and b"return 10" in res["raw"] and b"return 20" in res["raw"]
    assert res["raw"].count(b"\r\n") == 5 and b"\r\r" not in res["raw"]   # pas de doublement des fins de ligne


def test_import_zip_reads_in_memory_strips_single_root_and_rejects_bad_entries(tmp_path):
    import zipfile
    archive = tmp_path / "paquet.zip"
    with zipfile.ZipFile(archive, "w") as z:
        z.writestr("racine/pkg/a.py", "def a():\n    return 1\n")
        z.writestr("racine/README.md", "# Titre\nDoc.")
        z.writestr("racine/../evasion.py", "x = 1\n")
        z.writestr("racine/.venv/v.py", "v = 1\n")
        z.writestr("racine/leak.py", f"T = '{FAKE}'\n")
        z.writestr("racine/image.png", b"\x89PNG")
    m = imp.import_zip(archive, "z", tmp_path / "sources")
    assert sorted(f["path"] for f in m["files"]) == ["README.md", "pkg/a.py"]
    assert m["skipped"]["secret"] == 1 and m["origin"]["kind"] == "zip" and len(m["origin"]["archive_sha256"]) == 64
    assert not (tmp_path / "evasion.py").exists()


def test_import_fixe_sync_verifies_manifest_imports_zip_and_mirrors_bundle(tmp_path, monkeypatch):
    import hashlib
    import subprocess
    import zipfile
    import import_fixe_sync as sync

    monkeypatch.setattr(imp, "SOURCES", tmp_path / "sources")
    monkeypatch.setattr(sync, "ROOT", tmp_path)
    export = tmp_path / "sync_20261218_1200"
    (export / "x138").mkdir(parents=True)
    (export / "bundles").mkdir()
    with zipfile.ZipFile(export / "x138" / "paquet.zip", "w") as z:
        z.writestr("racine/a.py", "def a():\n    return 1\n")
    repo = _git_repo(tmp_path)
    subprocess.run(["git", "-C", str(repo), "-c", "user.name=t", "-c", "user.email=t@t.invalid", "stash", "-q"], check=False, capture_output=True)
    subprocess.run(["git", "-C", str(repo), "bundle", "create", str(export / "bundles" / "depot_all.bundle"), "--all"], check=True, capture_output=True)
    lines = []
    for f in sorted(export.rglob("*")):
        if f.is_file():
            lines.append(f"{f.relative_to(export).as_posix()}\t{f.stat().st_size}\t{hashlib.sha256(f.read_bytes()).hexdigest().upper()}")
    (export / "MANIFEST.tsv").write_text("\n".join(lines), encoding="utf-8")
    assert sync.verify_manifest(export) == {"ok": 2, "bad": [], "missing": []}
    assert sync.main([str(export)]) == 0
    assert (tmp_path / "sources" / "x138-fixe-paquet-20261218_1200" / "a.py").is_file()
    assert (tmp_path / "work" / "mirrors" / "depot.git").is_dir()
    (export / "x138" / "paquet.zip").write_bytes(b"corrompu")           # une altération doit tout arrêter
    assert sync.verify_manifest(export)["bad"] == ["x138/paquet.zip"] and sync.main([str(export), "--no-x138"]) == 1


def test_extra_extension_and_size_limit_are_explicit_opt_in(tmp_path, monkeypatch):
    src = tmp_path / "d"
    src.mkdir()
    (src / "index.jsonl").write_text('{"a": 1}\n' * 100, encoding="utf-8")
    assert imp.import_local(src, "sans", tmp_path / "s1")["file_count"] == 0           # par défaut : refusé
    monkeypatch.setattr(imp, "EXT", imp.EXT | {".jsonl"})
    assert imp.import_local(src, "avec", tmp_path / "s2")["file_count"] == 1           # accepté si demandé
    monkeypatch.setattr(imp, "MAX_BYTES", 10)
    assert imp.import_local(src, "petit", tmp_path / "s3")["file_count"] == 0          # plafond respecté


def test_secret_filter_catches_real_private_keys_but_not_lists_of_detection_patterns():
    body = "MIIEvQIBADANBgkqhkiG9w0BAQEFAASCBKcwggSjAgEAAoIBAQC7VJTUt9Us8cKj" * 2
    real = f"-----BEGIN RSA PRIVATE KEY-----\n{body}\n-----END RSA PRIVATE KEY-----"
    assert imp.SECRET.search(real) and imp.SECRET.search("x " + FAKE)
    assert not imp.SECRET.search("=== PATTERN: BEGIN RSA PRIVATE KEY ===\n=== PATTERN: BEGIN OPENSSH PRIVATE KEY ===")
    assert not imp.SECRET.search("la clé commence par -----BEGIN PRIVATE KEY----- puis un retour")   # marqueur seul, sans corps
