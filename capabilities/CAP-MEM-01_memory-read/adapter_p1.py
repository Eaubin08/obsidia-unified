"""Adaptateur P1 de CAP-MEM-01 : mémoire native en LECTURE SEULE, sans autorité.

Ce que cet adaptateur fait : charger l'index de mémoire native, le résumer, et répondre à une recherche.
Ce qu'il ne fait jamais : écrire, décider, agir, appeler le réseau, ni lire hors de l'index donné.
KX108 reste seul décideur ; rien ici n'ouvre un droit.
"""
from __future__ import annotations

import sys
from pathlib import Path
from typing import Any

_ROOT = Path(__file__).resolve().parent
if str(_ROOT) not in sys.path:
    sys.path.insert(0, str(_ROOT))

from apps.obsidia_api.brody_obsidia_native_memory import load_native_memory_index, query_native_memory  # noqa: E402

CAPABILITY = "CAP-MEM-01"
AUTHORITY_FLAGS = ("allowed_to_act", "allowed_to_decide", "auto_promotion", "emits_act", "emits_verdict", "kernel_mutation")
MAX_EXCERPT = 300


def _envelope(**values: Any) -> dict[str, Any]:
    return {"capability": CAPABILITY, "read_only": True, "authority": "NONE", "kernel_authority": "KX108_ONLY", **values}


def memory_status(index_path: str | Path | None = None) -> dict[str, Any]:
    """Résumé de l'index : présent ou non, nombre de fiches, et preuve qu'aucune fiche ne porte de pouvoir."""
    try:
        records = load_native_memory_index(index_path)
    except (FileNotFoundError, ValueError) as exc:
        return _envelope(index_found=False, record_count=0, error=str(exc).split(":")[0])
    with_power = sum(1 for r in records if any(r.get(flag) is True for flag in AUTHORITY_FLAGS))
    return _envelope(index_found=True, record_count=len(records), records_with_authority=with_power,
                     all_records_non_authoritative=with_power == 0)


def search_memory(query: str, limit: int = 5, index_path: str | Path | None = None) -> dict[str, Any]:
    """Recherche en lecture seule. Les extraits sont tronqués ; une requête vide est refusée, pas exécutée."""
    query = (query or "").strip()
    if not query:
        return _envelope(ok=False, reason="QUERY_REQUIRED", results=[])
    limit = max(1, min(int(limit), 20))
    try:
        records = load_native_memory_index(index_path)
    except (FileNotFoundError, ValueError) as exc:
        return _envelope(ok=False, reason=str(exc).split(":")[0], results=[])
    found = query_native_memory(query, records, limit=limit)
    results = [{"title": str(r.get("title") or ""), "source_ref": str(r.get("source_ref") or ""), "score": r.get("score"),
                "excerpt": str(r.get("excerpt") or "")[:MAX_EXCERPT]} for r in found]
    return _envelope(ok=True, query=query, count=len(results), results=results)
