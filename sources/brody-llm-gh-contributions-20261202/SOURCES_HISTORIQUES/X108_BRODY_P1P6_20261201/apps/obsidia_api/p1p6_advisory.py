"""Optional, read-only P1/P6 linguistic advisory for the HTTP Brody route."""
from __future__ import annotations

import hashlib
import os
import re
from pathlib import Path
from typing import Any, Literal

from pydantic import BaseModel, ConfigDict, Field


_EXPECTED_SHA256 = "de9eb6e5756d994bca9bdb2a91bfc2bb8d8822d3387f5a3b586acc8d42133114"
_EXPECTED_BYTES = 2_691_924
_SOURCE = {
    "id": "freedict_fra_eng",
    "lang": "fr",
    "url": "https://raw.githubusercontent.com/freedict/fd-dictionaries/master/fra-eng/fra-eng.tei",
    "filename": "freedict_fra_eng.tei",
    "license": "GPL v2+",
    "source": "FreeDict Project",
    "bytes": _EXPECTED_BYTES,
    "sha256": _EXPECTED_SHA256,
}
_TRUE_VALUES = {"1", "true", "yes", "on"}
_MAX_TEXT_CHARS = 2048
_MAX_WHITESPACE_TOKENS = 80


def _unresolved(reason: str) -> dict[str, Any]:
    return {
        "schema_version": "BRODY_P1P6_ADVISORY_V0",
        "status": "UNRESOLVED",
        "source": {
            "source_id": _SOURCE["id"],
            "source_version": "0.4.1",
            "source_sha256": _EXPECTED_SHA256,
            "license": _SOURCE["license"],
        },
        "reason": reason,
        "uncertainties": [reason],
    }


def _sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def build_linguistic_advisory(text: str, language: str) -> dict[str, Any] | None:
    """Return an explicitly consultative payload; disabled unless opted in."""
    if os.getenv("BRODY_P1P6_ADVISORY_ENABLED", "").strip().casefold() not in _TRUE_VALUES:
        return None

    if not isinstance(text, str) or not text.strip():
        return _unresolved("EMPTY_INPUT")
    if len(text) > _MAX_TEXT_CHARS or len(re.findall(r"\S+", text)) > _MAX_WHITESPACE_TOKENS:
        return _unresolved("INPUT_LIMIT_EXCEEDED")
    if not isinstance(language, str) or not language.strip().casefold().startswith("fr"):
        return _unresolved("UNSUPPORTED_LANGUAGE")

    configured_path = os.getenv("BRODY_FREEDICT_TEI_PATH", "").strip()
    if not configured_path:
        return _unresolved("RESOURCE_PATH_UNCONFIGURED")

    try:
        resource_path = Path(configured_path).expanduser().resolve(strict=True)
        if not resource_path.is_file():
            return _unresolved("RESOURCE_NOT_A_FILE")
        if resource_path.stat().st_size != _EXPECTED_BYTES:
            return _unresolved("RESOURCE_SIZE_MISMATCH")
        observed_sha = _sha256(resource_path)
        if observed_sha != _EXPECTED_SHA256:
            return _unresolved("RESOURCE_SHA256_MISMATCH")

        from app.semantic.lattice.freedict_phonetics import extract_freedict_pronunciations
        from app.semantic.lattice.lexical_grounding import analyze_text_with_lexical_grounding
        from periphery.language.lexical_corpus import corpus_identity

        extraction = extract_freedict_pronunciations(str(resource_path), dict(_SOURCE))
        if extraction.get("integrity_status") != "SOURCE_SHA256_VERIFIED":
            return _unresolved("RESOURCE_VERIFICATION_FAILED")
        analysis = analyze_text_with_lexical_grounding(text, extraction)
        grounding = analysis.get("lexical_grounding", {})
        if not isinstance(grounding, dict):
            return _unresolved("GROUNDING_OUTPUT_INVALID")

        tokens = grounding.get("tokens", [])
        if not isinstance(tokens, list):
            return _unresolved("GROUNDING_TOKENS_INVALID")
        ambiguous = any(
            isinstance(candidate, dict)
            and candidate.get("binding_status") in {"AMBIGUOUS_BINDING", "MORPHOLOGICAL_ALTERNATIVE"}
            for token in tokens if isinstance(token, dict)
            for candidate in token.get("lexical_candidates", [])
        )
        candidate_count = sum(
            len(token.get("lexical_candidates", []))
            for token in tokens if isinstance(token, dict)
        )
        uncertainties = list(analysis.get("uncertainty", []))
        identity = corpus_identity()
        corpus_ready = identity.get("status") == "READY"
        if not corpus_ready:
            uncertainties.append("P1_LEXICAL_CORPUS_UNAVAILABLE")
        status = (
            "HOLD" if not corpus_ready
            else "AMBIGUOUS" if ambiguous
            else "CANDIDATE" if candidate_count
            else "UNRESOLVED"
        )

        return {
            "schema_version": "BRODY_P1P6_ADVISORY_V0",
            "status": status,
            "reason": None if corpus_ready else "P1_LEXICAL_CORPUS_UNAVAILABLE",
            "source": {
                "source_id": extraction.get("source", {}).get("id", _SOURCE["id"]),
                "source_version": extraction.get("source", {}).get("version", "0.4.1"),
                "source_sha256": extraction.get("source", {}).get("sha256_observed", observed_sha),
                "source_url": _SOURCE["url"],
                "license": _SOURCE["license"],
            },
            "summary": {
                "p1_status": analysis.get("p1", {}).get("status"),
                "p1_structure_sha256": analysis.get("p1", {}).get("structure_sha256"),
                "token_count": len(tokens),
                "lexical_candidate_count": candidate_count,
                "p6e_status": analysis.get("p6e", {}).get("status"),
                "p6f_status": analysis.get("p6f", {}).get("status"),
                "p6g_status": analysis.get("p6g", {}).get("status"),
                "p1_corpus": {
                    "status": "READY" if corpus_ready else "HOLD",
                    "database_sha256": identity.get("database_sha256") if corpus_ready else None,
                    "pin_sha256": identity.get("pin_sha256") if corpus_ready else None,
                    "verified_fact": False,
                },
            },
            # Preserve every candidate, pronunciation variant, source reference,
            # and uncertainty emitted by P1/P6. The raw input field is omitted.
            "lexical_grounding": grounding,
            "p6": {
                "p6e": analysis.get("p6e", {}),
                "p6f": analysis.get("p6f", {}),
                "p6g": analysis.get("p6g", {}),
                "p6h": analysis.get("p6h", {}),
                "p6h3": analysis.get("p6h3", {}),
            },
            "uncertainties": sorted(set(str(item) for item in uncertainties)),
        }
    except (OSError, ValueError, TypeError, KeyError, ImportError):
        return _unresolved("RESOURCE_OR_ANALYSIS_UNAVAILABLE")
    except Exception:
        return _unresolved("ANALYSIS_FAILED_CLOSED")


class LinguisticAdvisorySchema(BaseModel):
    schema_version: str
    status: Literal["SUPPORTED", "CANDIDATE", "AMBIGUOUS", "UNRESOLVED", "HOLD"]
    source: dict[str, Any]
    summary: dict[str, Any] | None = None
    lexical_grounding: dict[str, Any] | None = None
    p6: dict[str, Any] | None = None
    uncertainties: list[str] = Field(default_factory=list)
    reason: str | None = None


class BrodyChatResponseWithLinguisticAdvisory(BaseModel):
    """OpenAPI extension schema; the route still returns its existing payload dict."""

    model_config = ConfigDict(extra="allow")
    linguistic_advisory: LinguisticAdvisorySchema | None = None
