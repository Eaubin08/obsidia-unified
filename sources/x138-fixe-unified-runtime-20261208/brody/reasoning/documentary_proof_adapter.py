"""Recovered Documentary Proof Adapter (readonly, KX108_ONLY).

Source: obsidia-brody/apps/obsidia_api/brody_documentary_proof_adapter.py
Performs SHA-256 integrity verification, allowed-root path containment, and
exact statement corroboration without creating sovereign verification verdicts.
"""
from __future__ import annotations

import hashlib
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Sequence


@dataclass(frozen=True)
class DocumentaryCorroborationResult:
    status: str
    verified: bool
    sha256: str | None
    document_path: str
    matched_excerpt: str | None
    decision_authority: str = "KX108_ONLY"
    readonly: bool = True
    memory_write: bool = False


def compute_file_sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def verify_documentary_claim(
    claim_text: str,
    document_path: Path | str,
    *,
    allowed_roots: Sequence[Path | str],
    expected_sha256: str | None = None,
) -> DocumentaryCorroborationResult:
    """Verify SHA-256 and exact textual presence inside an allowed root."""
    target = Path(document_path).resolve()
    roots = [Path(r).resolve() for r in allowed_roots]
    if not any(target.is_relative_to(root) for root in roots):
        return DocumentaryCorroborationResult(
            status="DOCUMENT_PATH_REFUSED",
            verified=False,
            sha256=None,
            document_path=str(target),
            matched_excerpt=None,
        )
    if not target.is_file():
        return DocumentaryCorroborationResult(
            status="DOCUMENT_NOT_FOUND",
            verified=False,
            sha256=None,
            document_path=str(target),
            matched_excerpt=None,
        )

    actual_sha = compute_file_sha256(target)
    if expected_sha256 and actual_sha.lower() != expected_sha256.strip().lower():
        return DocumentaryCorroborationResult(
            status="DOCUMENT_HASH_MISMATCH",
            verified=False,
            sha256=actual_sha,
            document_path=str(target),
            matched_excerpt=None,
        )

    text = target.read_text(encoding="utf-8", errors="replace")
    needle = str(claim_text or "").strip()
    if needle and needle.lower() in text.lower():
        idx = text.lower().find(needle.lower())
        start = max(0, idx - 60)
        end = min(len(text), idx + len(needle) + 60)
        return DocumentaryCorroborationResult(
            status="DOCUMENT_CORROBORATED",
            verified=True,
            sha256=actual_sha,
            document_path=str(target),
            matched_excerpt=text[start:end].strip(),
        )

    return DocumentaryCorroborationResult(
        status="DOCUMENT_CLAIM_NOT_FOUND",
        verified=False,
        sha256=actual_sha,
        document_path=str(target),
        matched_excerpt=None,
    )


__all__ = [
    "DocumentaryCorroborationResult",
    "compute_file_sha256",
    "verify_documentary_claim",
]
