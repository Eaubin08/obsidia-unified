"""Two explicit M3 read authorization modes, independent of the global API key.

No identity claim, session grant or source path from a chat JSON body is trusted.
Host policy is read afresh on every request, so removal immediately revokes a
token on the next read. No ticket creation, persistence or KX108 mutation.
"""
from __future__ import annotations

from datetime import datetime, timezone
import hashlib
import hmac
import json
import os
from pathlib import Path
import re

from apps.obsidia_api.brody_native_memory_live_wiring_v2 import M3TrustedScope
from apps.obsidia_api.brody_native_memory_store import SourceGrant


_SESSION = re.compile(r"[A-Za-z0-9_-]{1,64}\Z")
_DIGEST = re.compile(r"[a-f0-9]{64}\Z")
_SCHEMA = "OBSIDIA_M3_SCOPE_POLICY_V3"
_MODES = frozenset({"LOCAL_OPERATOR", "MULTI_PRINCIPAL"})


def _valid_str(s):
    return isinstance(s, str) and bool(s.strip())


def _scope_file(path):
    path = Path(path)
    if not path.is_absolute() or path.is_symlink() or not path.is_file():
        raise ValueError("M3_POLICY_FILE_UNAVAILABLE")
    return path


def _policy(path):
    raw = _scope_file(path).read_bytes()
    if len(raw) > 65536:
        raise ValueError("M3_POLICY_TOO_LARGE")
    cfg = json.loads(raw.decode("utf-8"))
    if (type(cfg) is not dict or set(cfg) != {
            "schema", "mode", "workspace_root", "database", "entries"}
            or cfg["schema"] != _SCHEMA or cfg["mode"] not in _MODES
            or not _valid_str(cfg["database"]) or type(cfg["entries"]) is not list
            or not cfg["entries"] or len(cfg["entries"]) > 64):
        raise ValueError("M3_POLICY_INVALID")
    root = Path(cfg["workspace_root"])
    if not root.is_absolute() or not root.is_dir() or root.is_symlink():
        raise ValueError("M3_WORKSPACE_INVALID")
    if cfg["mode"] == "LOCAL_OPERATOR" and len(cfg["entries"]) != 1:
        raise ValueError("M3_LOCAL_POLICY_MUST_HAVE_ONE_OPERATOR")
    return cfg, root


def _entry_scope(entry, root, database, source_session):
    if type(entry) is not dict or set(entry) != {
            "principal", "token_sha256", "expires_utc", "sessions", "sources"}:
        raise ValueError("M3_ENTRY_INVALID")
    if (not _valid_str(entry["principal"]) or not isinstance(entry["token_sha256"], str)
            or not _DIGEST.fullmatch(entry["token_sha256"])
            or type(entry["sessions"]) is not list or not entry["sessions"]
            or len(entry["sessions"]) > 128
            or any(not isinstance(s, str) or not _SESSION.fullmatch(s) for s in entry["sessions"])
            or len(set(entry["sessions"])) != len(entry["sessions"])
            or type(entry["sources"]) is not list or not entry["sources"]
            or len(entry["sources"]) > 128):
        raise ValueError("M3_ENTRY_CONTRACT_INVALID")
    try:
        expiry = datetime.fromisoformat(entry["expires_utc"].replace("Z", "+00:00"))
    except (ValueError, AttributeError) as exc:
        raise ValueError("M3_EXPIRY_INVALID") from exc
    if expiry.tzinfo is None or expiry.astimezone(timezone.utc) <= datetime.now(timezone.utc):
        raise ValueError("M3_GRANT_EXPIRED")
    if source_session not in entry["sessions"]:
        raise ValueError("M3_SESSION_NOT_GRANTED")
    grants = []
    ids = set()
    for item in entry["sources"]:
        if (type(item) is not dict or set(item) != {"source_id", "path", "evidence"}
                or any(not _valid_str(item.get(k)) for k in ("source_id", "path", "evidence"))
                or item["source_id"] in ids):
            raise ValueError("M3_SOURCE_GRANT_INVALID")
        ids.add(item["source_id"])
        path = Path(item["path"])
        if path.is_absolute() or ".." in path.parts:
            raise ValueError("M3_SOURCE_PATH_FORBIDDEN")
        grants.append(SourceGrant(item["source_id"], item["path"],
                                  (entry["principal"],), item["evidence"], False))
    return M3TrustedScope(workspace_root=root, database=database,
                          source_session_id=source_session,
                          authorized_session_ids=tuple(entry["sessions"]),
                          principal=entry["principal"], grants=tuple(grants), level="L1")


def build_m3_scope_resolver_from_env():
    """Return None until host explicitly opts into a separate M3 policy file."""
    policy_path = os.environ.get("OBSIDIA_M3_SCOPE_POLICY_FILE", "")
    if not policy_path:
        return None

    def resolve_scope(request, current_session_id):
        # The chat session is not proof of permission. Source session is an
        # explicit selection that MUST be in the server-side allowlist.
        headers = getattr(request, "headers", None)
        if headers is None or not isinstance(current_session_id, str):
            raise PermissionError("M3_REQUEST_INVALID")
        token = headers.get("X-Obsidia-M3-Token", "")
        source_session = headers.get("X-Obsidia-M3-Source-Session", "")
        if (not isinstance(token, str) or len(token) < 32 or len(token) > 512
                or not isinstance(source_session, str) or not _SESSION.fullmatch(source_session)):
            raise PermissionError("M3_CREDENTIAL_OR_SESSION_MISSING")
        cfg, root = _policy(policy_path)
        if cfg["mode"] == "LOCAL_OPERATOR":
            client = getattr(request, "client", None)
            if getattr(client, "host", None) not in ("127.0.0.1", "::1"):
                raise PermissionError("M3_LOCAL_ONLY")
        digest = hashlib.sha256(token.encode("utf-8")).hexdigest()
        matches = [e for e in cfg["entries"] if type(e) is dict
                   and isinstance(e.get("token_sha256"), str)
                   and hmac.compare_digest(digest, e["token_sha256"])]
        if len(matches) != 1:
            raise PermissionError("M3_TOKEN_DENIED_OR_AMBIGUOUS")
        return _entry_scope(matches[0], root, cfg["database"], source_session)

    return resolve_scope
