"""Adaptateur P1 de CAP-COMP-01 : met en forme des sources et une qualification épistémique, en LECTURE SEULE.

Entrées : extraits (dont ceux de CAP-MEM-01) et paquet de contexte (CAP-CTX-01). Sortie : lignes de texte. Aucune autorité.
"""
from __future__ import annotations

import sys
from pathlib import Path
from typing import Any, Mapping, Sequence

_ROOT = Path(__file__).resolve().parent
if str(_ROOT) not in sys.path:
    sys.path.insert(0, str(_ROOT))

from brody.composition.true_voice_epistemic import (  # noqa: E402
    build_brody_full_context, format_epistemic_qualification_fr, format_exploited_sources_fr)

CAPABILITY = "CAP-COMP-01"


def compose_answer_sections(message: str, items: Sequence[Mapping[str, Any]], context_packet: Mapping[str, Any] | None = None) -> dict[str, Any]:
    items = [dict(i) for i in items if isinstance(i, Mapping)]
    sources = format_exploited_sources_fr(items)
    qualification = format_epistemic_qualification_fr(dict(context_packet) if context_packet else None, None, items, len(items), "", str(message), force_render=bool(items))
    full = build_brody_full_context(str(message), selected_items_count=len(items))
    return {"capability": CAPABILITY, "read_only": True, "authority": "NONE", "kernel_authority": "KX108_ONLY",
            "sources_lines": sources, "qualification_lines": qualification,
            "creator_authority_granted": bool(full["creator_authority_granted"])}
