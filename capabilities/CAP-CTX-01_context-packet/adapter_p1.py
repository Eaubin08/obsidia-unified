"""Adaptateur P1 de CAP-CTX-01 : assemble un paquet de contexte borné, en LECTURE SEULE, sans autorité.

Reçoit des états sous forme de dictionnaires simples, les valide, rend le paquet ou un refus motivé.
Ne lit aucun fichier, n'écrit rien, n'appelle aucun réseau. KX108 reste seul décideur.
"""
from __future__ import annotations

import sys
from pathlib import Path
from typing import Any, Iterable, Mapping

_ROOT = Path(__file__).resolve().parent
if str(_ROOT) not in sys.path:
    sys.path.insert(0, str(_ROOT))

from brody.context import ContextBoundError, DuplicateStateError, StateEntry, WorkingStateRegistry, assemble_context  # noqa: E402
from brody.context.contracts import MAX_STATE_ENTRIES  # noqa: E402

CAPABILITY = "CAP-CTX-01"
_FIELDS = {"state_id", "state_type", "source_ref", "payload", "provenance", "uncertainty", "status", "visibility", "tags", "summary", "observed_at"}


def _envelope(**values: Any) -> dict[str, Any]:
    return {"capability": CAPABILITY, "read_only": True, "authority": "NONE", "kernel_authority": "KX108_ONLY", **values}


def build_context_packet(query: str, states: Iterable[Mapping[str, Any]], capability_matrix: Mapping[str, Any]) -> dict[str, Any]:
    """Assemble le paquet. Refus motivé (jamais d'exception) si la requête, un état ou un doublon sort des bornes."""
    registry = WorkingStateRegistry()
    try:
        items = list(states)
        if len(items) > 10 * MAX_STATE_ENTRIES:
            return _envelope(ok=False, reason="TOO_MANY_STATES")
        for raw in items:
            unknown = set(raw) - _FIELDS
            if unknown:
                return _envelope(ok=False, reason="UNKNOWN_STATE_FIELD", fields=sorted(unknown))
            registry.register(StateEntry(**{k: (tuple(v) if k in ("provenance", "uncertainty", "tags") else v) for k, v in raw.items()}))
        packet = assemble_context(str(query), registry, capability_matrix=capability_matrix)
    except DuplicateStateError:
        return _envelope(ok=False, reason="DUPLICATE_STATE_ID")
    except ContextBoundError:
        return _envelope(ok=False, reason="CONTEXT_BOUND_EXCEEDED")
    except (TypeError, ValueError, KeyError):
        return _envelope(ok=False, reason="INVALID_STATE")
    return _envelope(ok=True, packet=packet.to_dict())
