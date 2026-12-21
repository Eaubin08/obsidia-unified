"""Adaptateur P1 de CAP-BRD-06 : routage sémantique d'une phrase (quel sujet, quelles requêtes de mémoire), en LECTURE SEULE.

Rien n'est exécuté ni écrit : on rend seulement le sujet reconnu et les requêtes que Brody utiliserait. KX108 reste seul décideur.
"""
from __future__ import annotations

import sys
from pathlib import Path
from typing import Any

_ROOT = Path(__file__).resolve().parent
if str(_ROOT) not in sys.path:
    sys.path.insert(0, str(_ROOT))

from brody.orchestration.semantic_query_router import build_semantic_query  # noqa: E402

CAPABILITY = "CAP-BRD-06"
KEEP = ("topic", "semantic_query", "primary_query", "fallback_queries", "route", "matched_trigger", "is_canonical", "has_focal_period", "focal_subperiod")


def route_message(message: str) -> dict[str, Any]:
    """Sujet reconnu et requêtes de mémoire associées pour une phrase. Ne lance aucune recherche."""
    base = {"capability": CAPABILITY, "read_only": True, "authority": "NONE", "kernel_authority": "KX108_ONLY"}
    text = str(message or "").strip()[:2000]
    if not text:
        return {**base, "ok": False, "reason": "MESSAGE_REQUIRED"}
    try:
        r = build_semantic_query(text)
    except Exception as exc:  # noqa: BLE001 - la capacité ne doit jamais faire tomber l'appelant
        return {**base, "ok": False, "reason": f"ROUTER_ERROR:{exc.__class__.__name__}"}
    return {**base, "ok": True, **{k: r.get(k) for k in KEEP}}
