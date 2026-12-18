"""Adaptateur P1 de CAP-ORCH-01 : classe l'intention d'un message, en LECTURE SEULE, sans autorité.

Rend la catégorie et la règle de prudence associée. N'exécute rien. KX108 reste seul décideur.
"""
from __future__ import annotations

import sys
from pathlib import Path
from typing import Any

_ROOT = Path(__file__).resolve().parent
if str(_ROOT) not in sys.path:
    sys.path.insert(0, str(_ROOT))

from brody.orchestration.readonly_intent_guard import classify_structural_intent  # noqa: E402

CAPABILITY = "CAP-ORCH-01"
_NEEDS_HUMAN = {"ACTION_REQUEST", "AUTHORIZATION_REQUEST"}


def classify_message(message: str) -> dict[str, Any]:
    """Catégorie d'intention + drapeau `needs_human_confirmation` (vrai pour toute action ou demande d'autorisation, ou contournement)."""
    r = classify_structural_intent(str(message))
    needs = r["intent_category"] in _NEEDS_HUMAN or bool(r["is_action_command"] or r["is_authorization_request"] or r["is_protected_override"])
    return {"capability": CAPABILITY, "read_only": True, "authority": "NONE", "kernel_authority": "KX108_ONLY",
            "intent_category": r["intent_category"], "needs_human_confirmation": needs,
            "is_protected_override": r["is_protected_override"]}
