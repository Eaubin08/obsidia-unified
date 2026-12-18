"""Paquet de contexte borné (CAP-CTX-01) : version ALLÉGÉE de brody/context/__init__.py.

MODIFICATION OBSIDIA_UNIFIED : l'__init__.py d'origine importe aussi sens_adapter, memory_adapter, rights_matrix et
session_followup. Cette capacité ne reprend que le cœur pur ; ces adaptateurs restent hors périmètre.
"""
from __future__ import annotations

from brody.context.capabilities import DisclosureLevel, disclose
from brody.context.context_assembly import ContextPacket, assemble_context
from brody.context.contracts import BOUNDARY, ContextBoundError, StateEntry, StateStatus, Visibility
from brody.context.instructions import DEFAULT_INSTRUCTIONS
from brody.context.registry import DuplicateStateError, WorkingStateRegistry

__all__ = ["DisclosureLevel", "disclose", "ContextPacket", "assemble_context", "BOUNDARY", "ContextBoundError",
           "StateEntry", "StateStatus", "Visibility", "DEFAULT_INSTRUCTIONS", "DuplicateStateError", "WorkingStateRegistry"]
