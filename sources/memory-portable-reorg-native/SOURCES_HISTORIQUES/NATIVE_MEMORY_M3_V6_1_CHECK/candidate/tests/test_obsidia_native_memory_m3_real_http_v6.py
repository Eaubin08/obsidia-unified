"""V6: real journal + real SQLite store + full staged Brody HTTP handler.

No fake native resolver. No test endpoint. No live listener, no external model.
The original repo is not patched. All persisted fixtures live in pytest's
worktree-confined basetemp and may be removed after evidence capture.
"""
from __future__ import annotations

from datetime import datetime, timedelta, timezone
import hashlib
import importlib.util
import json
from pathlib import Path
import sys

from fastapi import FastAPI
from fastapi.testclient import TestClient


ROOT = Path(__file__).resolve().parents[1]


def _stage(monkeypatch, module_name: str, relative: str):
    spec = importlib.util.spec_from_file_location(module_name, ROOT / relative)
    mod = importlib.util.module_from_spec(spec)
    monkeypatch.setitem(sys.modules, module_name, mod)
    spec.loader.exec_module(mod)
    return mod


def _record(m3, sid: str, text: str):
    data = {
        "status": "BRODY_SESSION_MEMORY_LEDGER_READONLY_V2_RECORD",
        "session_id": sid, "sequence": 1, "previous_event_hash": "GENESIS",
        "user_input": text, "response_md": "Source session A verified",
        "user_input_sha256": m3._sha(text),
        "response_md_sha256": m3._sha("Source session A verified"),
        "memory_query": "ALPHA_AUDIT_2026", "packet_results_count": 1,
        "memory_decision": False, "allowed_to_decide": False,
        "emits_act": False, "emits_verdict": False,
        "kernel_mutation": False, "x108_mutation": False,
        "graphiti_index_write": False, "auto_triage": False,
        "readonly": True, "response_only": True,
        "no_external_model_call": True, "no_network_call": True,
        "decision_authority": "KX108_ONLY",
    }
    data["event_hash"] = m3._sha("GENESIS" + m3._canonical(data))
    return data


def _write_ledger(workspace: Path, m3, sid: str, text: str):
    record = _record(m3, sid, text)
    directory = workspace / "_local_audits" / "brody_sessions" / sid
    directory.mkdir(parents=True)
    (directory / "SESSION_LEDGER.jsonl").write_text(
        json.dumps(record, ensure_ascii=False) + "\n", encoding="utf-8")
    fields = ("sequence", "event_hash", "user_input_sha256",
              "response_md_sha256", "memory_query", "packet_results_count")
    (directory / "SESSION_INDEX.json").write_text(json.dumps({
        "session_id": sid, "record_count": 1,
        "latest_event_hash": record["event_hash"],
        "records": [{name: record[name] for name in fields}],
    }), encoding="utf-8")


def test_full_brody_real_memory_a_to_b_then_revoked(monkeypatch, tmp_path):
    # NativeMemoryStore deliberately forbids workspaces outside the worktree.
    # The verification script sets pytest --basetemp under that worktree.
    from apps.obsidia_api.brody_native_memory_store import NativeMemoryStore, SourceGrant
    from apps.obsidia_api.auth import require_api_key

    m3 = _stage(monkeypatch, "apps.obsidia_api.brody_native_memory_intersession_m3",
                "apps/obsidia_api/brody_native_memory_intersession_m3.py")
    _stage(monkeypatch, "apps.obsidia_api.brody_session_memory_runtime",
           "apps/obsidia_api/brody_session_memory_runtime.py")
    _stage(monkeypatch, "apps.obsidia_api.brody_native_memory_live_wiring_v2",
           "apps/obsidia_api/brody_native_memory_live_wiring_v2.py")
    policy = _stage(monkeypatch, "apps.obsidia_api.brody_native_memory_m3_scope_policy_v3",
                    "apps/obsidia_api/brody_native_memory_m3_scope_policy_v3.py")
    _stage(monkeypatch, "apps.obsidia_api.brody_native_memory_cognitive_join_m3_v5",
           "apps/obsidia_api/brody_native_memory_cognitive_join_m3_v5.py")
    _stage(monkeypatch, "apps.obsidia_api.brody_native_memory_m3_preflight_v5",
           "apps/obsidia_api/brody_native_memory_m3_preflight_v5.py")
    _stage(monkeypatch, "apps.obsidia_api.brody_real_response_pipeline",
           "apps/obsidia_api/brody_real_response_pipeline.py")
    route = _stage(monkeypatch, "apps.obsidia_api.routes.brody",
                   "apps/obsidia_api/routes/brody.py")

    workspace = tmp_path / "isolated_m3"
    workspace.mkdir()
    marker = "ALPHA_AUDIT_2026"
    secret_fact = "Le protocole de la session A utilise la couleur indigo-742."
    content = f"{marker}: {secret_fact}"
    source = workspace / "memory_a.txt"
    source.write_text(content, encoding="utf-8")
    store = NativeMemoryStore(workspace, "memory.sqlite")
    capture_grant = SourceGrant("source_a", "memory_a.txt", ("operator_A",),
                                "test-capture", True)
    assert store.capture(capture_grant, principal="operator_A")["status"] == "SAVED_CANDIDATE"
    _write_ledger(workspace, m3, "session_A", content)
    assert m3.verify_session_ledger(workspace, "session_A")["status"] == "SESSION_LEDGER_VERIFIED"

    token = "v6_scoped_operator_token_" + "X" * 42
    entry = {
        "principal": "operator_A", "token_sha256": hashlib.sha256(token.encode()).hexdigest(),
        "expires_utc": (datetime.now(timezone.utc) + timedelta(hours=1)).isoformat(),
        "sessions": ["session_A"],
        "sources": [{"source_id": "source_a", "path": "memory_a.txt",
                     "evidence": "test-host-policy"}],
    }
    policy_file = tmp_path / "scope_policy.json"

    def save_policy(entries):
        policy_file.write_text(json.dumps({
            "schema": "OBSIDIA_M3_SCOPE_POLICY_V3", "mode": "LOCAL_OPERATOR",
            "workspace_root": str(workspace), "database": "memory.sqlite",
            "entries": entries,
        }), encoding="utf-8")

    save_policy([entry])
    monkeypatch.setenv("OBSIDIA_M3_SCOPE_POLICY_FILE", str(policy_file))
    app = FastAPI()
    app.dependency_overrides[require_api_key] = lambda: None
    app.state.m3_scope_resolver = policy.build_m3_scope_resolver_from_env()
    app.include_router(route.router)

    # TestClient defaults to peer "testclient". A LOCAL_OPERATOR policy only
    # accepts loopback peers. Use the ASGI peer wrapper already validated by
    # the V4.1 Windows compatibility tests; no TestClient(client=...) needed.
    class LoopbackPeerASGI:
        async def __call__(self, scope, receive, send):
            if scope["type"] == "http":
                scope = {**scope, "client": ("127.0.0.1", 50000)}
            await app(scope, receive, send)

    def ask(client, secret):
        return client.post("/api/brody/chat", json={
            "message": f"Rappelle la mémoire {marker}",
            "session_id": "session_B", "language": "fr", "compact": False,
        }, headers={"X-Obsidia-M3-Token": secret,
                    "X-Obsidia-M3-Source-Session": "session_A"})

    with TestClient(LoopbackPeerASGI()) as client:
        admitted = ask(client, token)
        assert admitted.status_code == 200, admitted.text[:500]
        allowed = admitted.json()
        snapshot = allowed.get("native_memory_m3_intersession_snapshot", {})
        assert snapshot.get("status") == "M3_CONTEXT_USABLE", {
            "m3_status": snapshot.get("status"),
            "m3_reason": snapshot.get("reason"),
            "source": allowed.get("source"),
            "response_source": allowed.get("response_source"),
        }
        # Verify the observable answer, not merely the response metadata.
        assert secret_fact in allowed.get("response_md", "") or secret_fact in allowed.get("final_answer", "")
        assert "KX108_ONLY" in json.dumps(allowed, ensure_ascii=False)

        save_policy([{**entry, "sessions": ["other_session"]}])
        revoked = ask(client, token)
        assert revoked.status_code == 200
        denied = revoked.json()
        assert denied.get("native_memory_m3_intersession_snapshot", {}).get("status") == "HOLD"
        assert secret_fact not in denied.get("response_md", "")
        assert secret_fact not in denied.get("final_answer", "")
        assert token not in revoked.text

        outsider = ask(client, "invalid-" + "Y" * 40)
        assert outsider.status_code == 200
        assert outsider.json().get("native_memory_m3_intersession_snapshot", {}).get("status") == "HOLD"

    assert source.read_text(encoding="utf-8") == content
    assert m3.verify_session_ledger(workspace, "session_A")["status"] == "SESSION_LEDGER_VERIFIED"
