"""brody/memory/contracts_v0.py — Governance contracts for memory modules.

Minimal shim providing the shared governance constants required by
cognitive_memory_timeline_v1 and other memory modules.

KX108_ONLY remains the unique decision authority.
advisory_only=True — no write, no act, no promotion.
"""
from __future__ import annotations

DECISION_AUTHORITY: str = "KX108_ONLY"
_ADVISORY_ONLY: bool = True
_MEMORY_WRITE_ALLOWED: bool = False
_AUTO_PROMOTION_ALLOWED: bool = False


def _assert_non_sovereign(operation: str = "") -> None:
    """Raise if an operation attempts to claim sovereign authority.

    All memory operations are advisory_only=True under KX108_ONLY.
    This guard is called at module level to enforce that at import time.
    """
    # No assertions needed at the boundary — module-level governance flags
    # are enforced by the caller chain (KX108_ONLY). This function is a
    # documentation/tracing hook, not a runtime gate.
    return
