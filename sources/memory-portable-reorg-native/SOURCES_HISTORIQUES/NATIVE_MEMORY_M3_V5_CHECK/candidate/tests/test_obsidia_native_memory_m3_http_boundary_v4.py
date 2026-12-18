"""Real ASGI HTTP requests over staged M3 boundary, never live Brody stack.

The fixture deliberately isolates the M3 HTTP authorization bridge from the
large Brody answer pipeline; no claim of end-to-end answer recall is made.
"""
from datetime import datetime, timedelta, timezone
from dataclasses import dataclass
import hashlib
import importlib.util
import json
from pathlib import Path
import sys
import types

from fastapi import FastAPI, Request
from fastapi.testclient import TestClient
import pytest


ROOT = Path(__file__).resolve().parents[1]


def _stage(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    sys.modules[name] = mod
    spec.loader.exec_module(mod)
    return mod


def _fixture(monkeypatch, tmp_path, mode="LOCAL_OPERATOR"):
    live = _stage("apps.obsidia_api.brody_native_memory_live_wiring_v2",
                  ROOT / "apps/obsidia_api/brody_native_memory_live_wiring_v2.py")
    store = types.ModuleType("apps.obsidia_api.brody_native_memory_store")
    @dataclass(frozen=True)
    class Grant:
        source_id: str
        path: str
        readers: tuple
        evidence: str
        capture_allowed: bool = False
    store.SourceGrant = Grant
    monkeypatch.setitem(sys.modules, store.__name__, store)
    policy = _stage("apps.obsidia_api.brody_native_memory_m3_scope_policy_v3",
                    ROOT / "apps/obsidia_api/brody_native_memory_m3_scope_policy_v3.py")
    runtime = types.ModuleType("apps.obsidia_api.brody_session_memory_runtime")
    seen = []
    def resolve_verified_native_intersession(**kwargs):
        seen.append(kwargs)
        return {"status": "M3_CONTEXT_USABLE", "memory_write": False,
                "decision_authority": "KX108_ONLY",
                "verified_session": {"session_id": kwargs["source_session_id"]}}
    runtime.resolve_verified_native_intersession = resolve_verified_native_intersession
    monkeypatch.setitem(sys.modules, runtime.__name__, runtime)

    tokens = ["L" * 40] if mode == "LOCAL_OPERATOR" else ["A" * 40, "B" * 40]
    sessions = ["local_1"] if mode == "LOCAL_OPERATOR" else ["alice_1", "bob_1"]
    entries = []
    for index, (token, session) in enumerate(zip(tokens, sessions)):
        entries.append({
            "principal": f"principal_{index}",
            "token_sha256": hashlib.sha256(token.encode()).hexdigest(),
            "expires_utc": (datetime.now(timezone.utc) + timedelta(hours=1)).isoformat(),
            "sessions": [session],
            "sources": [{"source_id": f"doc_{index}", "path": "memo.txt",
                         "evidence": "host-policy"}],
        })
    path = tmp_path / "scope.json"
    def save(entries_now):
        path.write_text(json.dumps({
            "schema": "OBSIDIA_M3_SCOPE_POLICY_V3", "mode": mode,
            "workspace_root": str(tmp_path), "database": "store.sqlite",
            "entries": entries_now,
        }), encoding="utf-8")
    save(entries)
    monkeypatch.setenv("OBSIDIA_M3_SCOPE_POLICY_FILE", str(path))

    app = FastAPI()
    app.state.m3_scope_resolver = policy.build_m3_scope_resolver_from_env()

    @app.post("/m3/authorization-probe")
    async def m3_probe(request: Request):
        # Test actual ASGI header serialization and host identity handling.
        result = live.resolve_m3_for_brody_request(
            request=request, session_id="client_supplied_id", query="native context",
            memory_required=True, point_cloud={"memory_packet_required": True})
        return result

    def client(host="127.0.0.1"):
        # Starlette versions bundled with Windows FastAPI may not accept the
        # TestClient(client=...) argument. Set the peer on the ASGI scope,
        # which is supported independently of that TestClient signature.
        class PeerAddressASGI:
            async def __call__(self, scope, receive, send):
                if scope["type"] == "http":
                    scope = {**scope, "client": (host, 50000)}
                await app(scope, receive, send)

        return TestClient(PeerAddressASGI())

    def post(c, token, source):
        return c.post("/m3/authorization-probe", headers={
            "X-Obsidia-M3-Token": token,
            "X-Obsidia-M3-Source-Session": source,
        })

    return types.SimpleNamespace(client=client, post=post, tokens=tokens,
                                 sessions=sessions, entries=entries,
                                 save=save, seen=seen)


def test_local_operator_http_authorized_and_remote_rejected(monkeypatch, tmp_path):
    f = _fixture(monkeypatch, tmp_path)
    with f.client() as c:
        allowed = f.post(c, f.tokens[0], f.sessions[0]).json()
        assert allowed["status"] == "M3_CONTEXT_USABLE"
        assert allowed["verified_session"]["session_id"] == "local_1"
        assert allowed["memory_write"] is False
        assert f.post(c, f.tokens[0], "foreign").json()["status"] == "HOLD"
        assert f.post(c, "invalid" * 8, "local_1").json()["status"] == "HOLD"
    with f.client("192.0.2.10") as c:
        assert f.post(c, f.tokens[0], "local_1").json()["status"] == "HOLD"
    assert len(f.seen) == 1


def test_multi_principal_http_cross_session_isolation(monkeypatch, tmp_path):
    f = _fixture(monkeypatch, tmp_path, "MULTI_PRINCIPAL")
    with f.client("192.0.2.10") as c:
        for i in range(2):
            own = f.post(c, f.tokens[i], f.sessions[i]).json()
            foreign = f.post(c, f.tokens[i], f.sessions[1-i]).json()
            assert own["status"] == "M3_CONTEXT_USABLE"
            assert foreign["status"] == "HOLD"
        assert {call["principal"] for call in f.seen} == {"principal_0", "principal_1"}
        assert all(call["level"] == "L1" for call in f.seen)


def test_http_revocation_on_next_request_without_restart(monkeypatch, tmp_path):
    f = _fixture(monkeypatch, tmp_path)
    with f.client() as c:
        assert f.post(c, f.tokens[0], f.sessions[0]).json()["status"] == "M3_CONTEXT_USABLE"
        f.save([{**f.entries[0], "sessions": ["other"]}])
        assert f.post(c, f.tokens[0], f.sessions[0]).json()["status"] == "HOLD"
    assert len(f.seen) == 1


def test_http_recreated_app_uses_persisted_policy(monkeypatch, tmp_path):
    f = _fixture(monkeypatch, tmp_path, "MULTI_PRINCIPAL")
    with f.client() as c:
        assert f.post(c, f.tokens[0], "alice_1").json()["status"] == "M3_CONTEXT_USABLE"
    # Recreate the ASGI app without depending on previous in-memory sessions.
    second = _fixture(monkeypatch, tmp_path, "MULTI_PRINCIPAL")
    with second.client() as c:
        assert second.post(c, second.tokens[0], "alice_1").json()["status"] == "M3_CONTEXT_USABLE"


def test_http_missing_policy_fails_closed(monkeypatch, tmp_path):
    f = _fixture(monkeypatch, tmp_path)
    f.save([])
    with f.client() as c:
        result = f.post(c, f.tokens[0], f.sessions[0]).json()
        assert result["status"] == "HOLD"
        assert result["decision_authority"] == "KX108_ONLY"
        assert result["memory_write"] is False


def test_http_no_credential_leak(monkeypatch, tmp_path):
    f = _fixture(monkeypatch, tmp_path)
    with f.client() as c:
        result = f.post(c, f.tokens[0], "forbidden")
        assert f.tokens[0] not in result.text
        assert str(tmp_path) not in result.text
