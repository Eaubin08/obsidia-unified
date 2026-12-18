"""B10 Durable Memory -- Reference runtime implementation.

Spec:  docs/architecture/B10_DURABLE_MEMORY_SPEC_V1.md (83620fe8)
RED:   tests/b10/ (916d793f)

Reference backend: SQLite (stdlib). Backend-agnostic spec contract.
MEMORY_WRITE=FALSE globally. This adapter exercises the spec in isolation.

Authorization: structural enforcement seam only at this M40 slice.
Full KX108/Binder sovereign invocation is future E2E ownership.
"""
from __future__ import annotations

import dataclasses
import hashlib
import json
import sqlite3
import types as _types
from datetime import datetime, timezone
from typing import Any, Iterator, Optional

from app.knowledge.b8.core import SupersessionTransitionBundle as _B8Bundle


def _now() -> str:
    return datetime.now(timezone.utc).isoformat()


# ---------------------------------------------------------------------------
# Internal exceptions
# ---------------------------------------------------------------------------


class _SerializationError(ValueError):
    pass


class _CorruptedReadError(RuntimeError):
    pass


class _BackendUnavailableError(RuntimeError):
    pass


# ---------------------------------------------------------------------------
# Production spec types
# ---------------------------------------------------------------------------


@dataclasses.dataclass(frozen=True)
class B10SlotRevisionEntry:
    """Per-slot durable revision record. (Spec s7.1)"""
    slot_id: str
    slot_revision: int
    committed_artifact_ids: tuple
    b10_commit_id: str
    recorded_at: Optional[str] = None

    def __post_init__(self) -> None:
        object.__setattr__(self, "committed_artifact_ids",
                           tuple(self.committed_artifact_ids))


@dataclasses.dataclass(frozen=True)
class B10DurableWriteReceipt:
    """Normative write receipt. (Spec s12)

    Distinct from B8 TransitionReceipt and KX108 action receipt.
    """
    b10_commit_id: str
    artifact_ids: tuple
    slot_id: str
    slot_revision_after: int
    authorization_ref: Any
    verdict: str
    recorded_at: str
    failure_reason: Optional[str] = None

    def __post_init__(self) -> None:
        object.__setattr__(self, "artifact_ids", tuple(self.artifact_ids))


@dataclasses.dataclass
class _RecoveredArtifact:
    """B10 storage fact wrapper. Not an epistemic B8 type."""
    artifact_id: str
    artifact_type: str
    canonical_json: str

    @property
    def record_id(self) -> str: return self.artifact_id
    @property
    def claim_id(self) -> str: return self.artifact_id
    @property
    def receipt_id(self) -> str: return self.artifact_id
    @property
    def bundle_id(self) -> str: return self.artifact_id
