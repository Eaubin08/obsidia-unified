"""Adaptateur P1 de CAP-LEAN-01 : contrôle TEXTUEL des preuves Lean du noyau, en LECTURE SEULE, sans autorité.

Compte les modules et cherche `sorry`, `admit` et `axiom` hors commentaires. Ce n'est PAS une compilation :
la compilation (`lake build`) se fait au labo (tests/test_lean_proofs.py), pas dans l'interface.
"""
from __future__ import annotations

import re
from pathlib import Path
from typing import Any

_ROOT = Path(__file__).resolve().parent
CAPABILITY = "CAP-LEAN-01"
_BLOCK = re.compile(r"/-.*?-/", re.S)
_LINE = re.compile(r"--[^\n]*")
_BAD = re.compile(r"\b(sorry|admit|axiom)\b")
_THEOREM = re.compile(r"^\s*(?:@\[[^\]]*\]\s*)?(?:private\s+|protected\s+)?(?:theorem|lemma)\b", re.M)


def _envelope(**values: Any) -> dict[str, Any]:
    return {"capability": CAPABILITY, "read_only": True, "authority": "NONE", "kernel_authority": "KX108_ONLY", **values}


def proof_status() -> dict[str, Any]:
    base = _ROOT / "proofs" / "lean" / "Obsidia"
    files = sorted(base.rglob("*.lean")) if base.is_dir() else []
    if not files:
        return _envelope(ok=False, reason="NO_LEAN_FILES")
    theorems = 0
    flagged: list[dict[str, Any]] = []
    for path in files:
        text = path.read_text(encoding="utf-8", errors="replace")
        code = _LINE.sub("", _BLOCK.sub("", text))
        theorems += len(_THEOREM.findall(code))
        hits = sorted(set(_BAD.findall(code)))
        if hits:
            flagged.append({"file": path.relative_to(base).as_posix(), "found": hits})
    return _envelope(ok=True, modules=len(files), theorems=theorems, flagged_files=flagged[:20], flagged_count=len(flagged),
                     clean=not flagged, method="TEXT_SCAN_NOT_A_COMPILATION",
                     note="Analyse du texte seulement. La compilation (lake build) se fait au labo, pas ici.")
