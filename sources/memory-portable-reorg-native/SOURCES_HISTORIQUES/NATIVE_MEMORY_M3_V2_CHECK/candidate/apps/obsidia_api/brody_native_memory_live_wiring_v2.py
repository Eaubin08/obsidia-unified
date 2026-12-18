"""M3 API boundary: trusted host opt-in, read-only, fail closed.

The HTTP request never supplies principal, grants, workspace, or source session.
This is an advisory response snapshot, not an input to the answer generator.
"""
from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Callable


@dataclass(frozen=True)
class M3TrustedScope:
    workspace_root: Path
    database: str | Path
    source_session_id: str
    authorized_session_ids: tuple[str, ...]
    principal: str
    grants: tuple
    level: str = "L1"


def _hold(reason: str) -> dict:
    return {
        "status": "HOLD", "reason": reason, "context_usable": False,
        "memory_write": False, "allowed_to_decide": False,
        "decision_authority": "KX108_ONLY", "response_only": True,
    }


def resolve_m3_for_brody_request(*, request, session_id: str, query: str,
                                  memory_required: bool, point_cloud: dict,
                                  resolver: Callable | None = None) -> dict:
    """Only app.state.m3_scope_resolver can authorize an intersession read.

    A bound host callback receives the server request (for its authenticated
    identity) and the current session identifier. Its result must be an exact
    M3TrustedScope, not a client-controlled mapping. The source is chosen by
    that host, never by a request field or session_id alone.
    """
    if memory_required is not True:
        return _hold("MEMZUM_NOT_REQUIRED")
    if not isinstance(query, str) or not query.strip() or not isinstance(point_cloud, dict):
        return _hold("INVALID_MEMORY_GATE_INPUT")
    if request is None or getattr(request, "app", None) is None:
        return _hold("TRUSTED_HOST_MISSING")
    if resolver is not None:
        # No ad-hoc injection: the resolver must be installed on app.state.
        if resolver is not getattr(request.app.state, "m3_scope_resolver", None):
            return _hold("TRUSTED_RESOLVER_NOT_REGISTERED")
    else:
        resolver = getattr(request.app.state, "m3_scope_resolver", None)
    if not callable(resolver):
        return _hold("TRUSTED_RESOLVER_MISSING")
    try:
        scope = resolver(request, session_id)
        if type(scope) is not M3TrustedScope:
            return _hold("HOST_SCOPE_DENIED")
        if (not isinstance(scope.authorized_session_ids, tuple)
                or scope.source_session_id not in scope.authorized_session_ids
                or not scope.principal or scope.level not in ("L0", "L1")):
            return _hold("HOST_SCOPE_DENIED")
        from apps.obsidia_api.brody_session_memory_runtime import (
            resolve_verified_native_intersession,
        )
        context = resolve_verified_native_intersession(
            workspace_root=scope.workspace_root, database=scope.database,
            source_session_id=scope.source_session_id,
            authorized_session_ids=scope.authorized_session_ids,
            principal=scope.principal, grants=scope.grants,
            query=query, point_cloud=point_cloud, level=scope.level,
        )
        if not isinstance(context, dict) or context.get("status") != "M3_CONTEXT_USABLE":
            return _hold("M3_CONTEXT_UNAVAILABLE")
        return {**context, "context_usable": True, "response_only": True}
    except Exception:
        # Do not disclose paths, principals, stored content or internal errors.
        return _hold("M3_VERIFICATION_OR_PERMISSION_FAILED")
