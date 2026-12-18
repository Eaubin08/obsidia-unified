"""Offline server authorization contract tests, no credentials or repo writes."""
import ast
from dataclasses import dataclass
from datetime import datetime, timedelta, timezone
import hashlib
import importlib.util
import json
from pathlib import Path
import sys
from types import ModuleType, SimpleNamespace

import pytest


ROOT = Path(__file__).resolve().parents[1]


def _load(monkeypatch):
    live = ModuleType("apps.obsidia_api.brody_native_memory_live_wiring_v2")
    @dataclass(frozen=True)
    class Scope:
        workspace_root: Path
        database: str
        source_session_id: str
        authorized_session_ids: tuple
        principal: str
        grants: tuple
        level: str = "L1"
    live.M3TrustedScope = Scope
    store = ModuleType("apps.obsidia_api.brody_native_memory_store")
    @dataclass(frozen=True)
    class Grant:
        source_id: str
        path: str
        readers: tuple
        evidence: str
        capture_allowed: bool = False
    store.SourceGrant = Grant
    monkeypatch.setitem(sys.modules, live.__name__, live)
    monkeypatch.setitem(sys.modules, store.__name__, store)
    name = "m3_v3_staged_scope_policy"
    spec = importlib.util.spec_from_file_location(
        name, ROOT / "apps/obsidia_api/brody_native_memory_m3_scope_policy_v3.py")
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    spec.loader.exec_module(module)
    return module


def _entry(token, principal, sessions):
    return {
        "principal": principal,
        "token_sha256": hashlib.sha256(token.encode()).hexdigest(),
        "expires_utc": (datetime.now(timezone.utc) + timedelta(hours=1)).isoformat(),
        "sessions": sessions,
        "sources": [{"source_id": "file1", "path": "memory.txt", "evidence": "host-policy"}],
    }


def _policy(tmp_path, mode, entries):
    p = tmp_path / "policy.json"
    p.write_text(json.dumps({"schema": "OBSIDIA_M3_SCOPE_POLICY_V3", "mode": mode,
                             "workspace_root": str(tmp_path), "database": "memory.sqlite",
                             "entries": entries}), encoding="utf-8")
    return p


def _request(token, source="session_a", host="127.0.0.1"):
    return SimpleNamespace(headers={"X-Obsidia-M3-Token": token,
                                    "X-Obsidia-M3-Source-Session": source},
                           client=SimpleNamespace(host=host))


def test_no_env_optin_is_disabled(monkeypatch):
    mod = _load(monkeypatch)
    monkeypatch.delenv("OBSIDIA_M3_SCOPE_POLICY_FILE", raising=False)
    assert mod.build_m3_scope_resolver_from_env() is None


def test_local_operator_only_loopback_and_exact_session(monkeypatch, tmp_path):
    mod = _load(monkeypatch)
    token = "a" * 40
    p = _policy(tmp_path, "LOCAL_OPERATOR", [_entry(token, "owner", ["session_a"])])
    monkeypatch.setenv("OBSIDIA_M3_SCOPE_POLICY_FILE", str(p))
    resolver = mod.build_m3_scope_resolver_from_env()
    scope = resolver(_request(token), "client_supplied_session")
    assert scope.principal == "owner"
    assert scope.source_session_id == "session_a"
    assert scope.grants[0].readers == ("owner",)
    assert scope.grants[0].capture_allowed is False
    with pytest.raises(PermissionError, match="M3_LOCAL_ONLY"):
        resolver(_request(token, host="8.8.8.8"), "client")
    with pytest.raises(ValueError, match="M3_SESSION_NOT_GRANTED"):
        resolver(_request(token, source="foreign"), "client")


def test_multi_principal_token_scopes_are_isolated(monkeypatch, tmp_path):
    mod = _load(monkeypatch)
    token_a, token_b = "A" * 40, "B" * 40
    p = _policy(tmp_path, "MULTI_PRINCIPAL", [
        _entry(token_a, "alice", ["alice_1"]),
        _entry(token_b, "bob", ["bob_1"]),
    ])
    monkeypatch.setenv("OBSIDIA_M3_SCOPE_POLICY_FILE", str(p))
    resolver = mod.build_m3_scope_resolver_from_env()
    assert resolver(_request(token_a, "alice_1", host="8.8.8.8"), "x").principal == "alice"
    assert resolver(_request(token_b, "bob_1", host="8.8.8.8"), "x").principal == "bob"
    with pytest.raises(ValueError, match="M3_SESSION_NOT_GRANTED"):
        resolver(_request(token_a, "bob_1"), "x")
    with pytest.raises(PermissionError, match="M3_TOKEN_DENIED"):
        resolver(_request("C" * 40), "x")


def test_reload_revocation_without_restart(monkeypatch, tmp_path):
    mod = _load(monkeypatch)
    token = "x" * 40
    p = _policy(tmp_path, "LOCAL_OPERATOR", [_entry(token, "owner", ["session_a"])])
    monkeypatch.setenv("OBSIDIA_M3_SCOPE_POLICY_FILE", str(p))
    resolver = mod.build_m3_scope_resolver_from_env()
    resolver(_request(token), "x")
    _policy(tmp_path, "LOCAL_OPERATOR", [_entry("y" * 40, "owner", ["session_a"])])
    with pytest.raises(PermissionError, match="M3_TOKEN_DENIED"):
        resolver(_request(token), "x")


def test_expired_source_path_and_duplicate_sessions_rejected(monkeypatch, tmp_path):
    mod = _load(monkeypatch)
    token = "s" * 40
    entry = _entry(token, "owner", ["session_a"])
    entry["expires_utc"] = "2020-01-01T00:00:00Z"
    p = _policy(tmp_path, "LOCAL_OPERATOR", [entry])
    monkeypatch.setenv("OBSIDIA_M3_SCOPE_POLICY_FILE", str(p))
    resolver = mod.build_m3_scope_resolver_from_env()
    with pytest.raises(ValueError, match="M3_GRANT_EXPIRED"):
        resolver(_request(token), "x")
    entry = _entry(token, "owner", ["session_a"])
    entry["sources"][0]["path"] = "../private.txt"
    _policy(tmp_path, "LOCAL_OPERATOR", [entry])
    with pytest.raises(ValueError, match="M3_SOURCE_PATH_FORBIDDEN"):
        resolver(_request(token), "x")
    entry = _entry(token, "owner", ["session_a", "session_a"])
    _policy(tmp_path, "LOCAL_OPERATOR", [entry])
    with pytest.raises(ValueError, match="M3_ENTRY_CONTRACT_INVALID"):
        resolver(_request(token), "x")


def test_invalid_config_and_client_scope_claims_denied(monkeypatch, tmp_path):
    mod = _load(monkeypatch)
    token = "f" * 40
    p = _policy(tmp_path, "LOCAL_OPERATOR", [_entry(token, "owner", ["session_a"])])
    monkeypatch.setenv("OBSIDIA_M3_SCOPE_POLICY_FILE", str(p))
    resolver = mod.build_m3_scope_resolver_from_env()
    req = _request(token)
    req.headers["principal"] = "admin"
    req.headers["authorized_session_ids"] = "foreign"
    assert resolver(req, "x").principal == "owner"
    p.write_text("{}", encoding="utf-8")
    with pytest.raises(ValueError, match="M3_POLICY_INVALID"):
        resolver(req, "x")


def test_symlink_policy_denied(monkeypatch, tmp_path):
    mod = _load(monkeypatch)
    token = "z" * 40
    real = _policy(tmp_path, "LOCAL_OPERATOR", [_entry(token, "owner", ["session_a"])])
    link = tmp_path / "link.json"
    try:
        link.symlink_to(real)
    except OSError:
        pytest.skip("Windows symlink privilege unavailable")
    monkeypatch.setenv("OBSIDIA_M3_SCOPE_POLICY_FILE", str(link))
    with pytest.raises(ValueError, match="M3_POLICY_FILE_UNAVAILABLE"):
        mod.build_m3_scope_resolver_from_env()(_request(token), "x")


def test_existing_main_registers_only_optin_server_resolver():
    source = (ROOT / "apps/obsidia_api/main.py").read_text(encoding="utf-8")
    ast.parse(source)
    assert source.count("app.state.m3_scope_resolver = build_m3_scope_resolver_from_env()") == 1
