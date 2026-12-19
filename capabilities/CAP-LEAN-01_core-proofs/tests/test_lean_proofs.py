"""Vérification réelle des preuves Lean du noyau (CAP-LEAN-01). Écrit dans OBSIDIA_UNIFIED ; nécessite `lake` (elan).

La compilation se fait dans une COPIE jetable : rien n'est écrit dans le dépôt. Les tests sautent proprement si `lake` est absent.
"""
from __future__ import annotations

import re
import shutil
import subprocess
from pathlib import Path

import pytest

LEAN = Path(__file__).resolve().parents[1] / "proofs" / "lean"
LAKE = shutil.which("lake") or str(Path.home() / ".elan" / "bin" / ("lake.exe" if Path.home().joinpath(".elan/bin/lake.exe").exists() else "lake"))
pytestmark = pytest.mark.skipif(not Path(LAKE).exists() and not shutil.which("lake"), reason="lake (elan) absent")
AUDIT_FILES = {"Obsidia/Audit.lean", "Obsidia/AuditRoots.lean", "Obsidia/AuditSystemRoots.lean", "Obsidia/AuditX108Roots.lean"}


def _copy(tmp_path: Path) -> Path:
    lab = tmp_path / "lean"
    shutil.copytree(LEAN, lab)
    for p in lab.rglob("*"):
        if p.is_file():
            p.chmod(0o666)
    return lab


def _build(lab: Path, timeout: int = 1500) -> subprocess.CompletedProcess:
    return subprocess.run([LAKE, "build", "Obsidia"], cwd=lab, capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=timeout)


def _strip_comments(src: str) -> str:
    out, i, depth = [], 0, 0
    while i < len(src):
        if src.startswith("/-", i):
            depth += 1; i += 2
        elif depth and src.startswith("-/", i):
            depth -= 1; i += 2
        elif not depth and src.startswith("--", i):
            while i < len(src) and src[i] != "\n":
                i += 1
        elif not depth:
            out.append(src[i]); i += 1
        else:
            i += 1
    return "".join(out)


def test_no_sorry_admit_or_axiom_in_code_outside_comments():
    found = []
    for f in LEAN.rglob("*.lean"):
        code = _strip_comments(f.read_text(encoding="utf-8", errors="replace"))
        for word in re.findall(r"\b(sorry|admit|axiom)\b", code):
            found.append((f.relative_to(LEAN).as_posix(), word))
    assert found == [], found


def test_core_library_compiles_with_the_original_lakefile(tmp_path):
    done = _build(_copy(tmp_path))
    assert done.returncode == 0, (done.stdout + done.stderr)[-800:]
    assert "Build completed successfully" in done.stdout + done.stderr
    assert "uses 'sorry'" not in done.stdout + done.stderr


def test_all_modules_compile_except_the_four_stale_audit_files(tmp_path):
    """LIMITE MESURÉE : 110 modules sur 114 compilent ; les 4 fichiers d'audit demandent les axiomes de constantes qui n'existent plus."""
    lab = _copy(tmp_path)
    (lab / "lakefile.lean").write_text('import Lake\nopen Lake DSL\n\npackage "obsidia-all" where\n\nlean_lib Obsidia where\n  globs := #[.submodules `Obsidia]\n', encoding="utf-8")
    done = _build(lab)
    out = done.stdout + done.stderr
    failing = set(re.findall(r"^error: (Obsidia/[A-Za-z0-9_/]+\.lean):", out, re.M))
    assert failing == AUDIT_FILES, failing
    assert "uses 'sorry'" not in out
