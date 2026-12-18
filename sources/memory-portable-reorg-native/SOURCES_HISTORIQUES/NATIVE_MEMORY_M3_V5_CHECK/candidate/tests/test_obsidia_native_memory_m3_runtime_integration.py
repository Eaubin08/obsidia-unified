"""Exercise the exact staged Foundation B runtime without applying it to the repo."""
import importlib.util
from pathlib import Path
import sys
import types

import pytest


ROOT = Path(__file__).resolve().parents[1]


def _module(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def test_m3_optin_dispatch_and_existing_api_unchanged(monkeypatch, tmp_path):
    # Stub only dependency injection; the staged runtime function is real.
    adapter = types.ModuleType("apps.obsidia_api.brody_session_memory_adapter")
    adapter.build_session_memory_snapshot = lambda **_kw: {
        "session_ledger_v2_found": False, "followup_supported": False,
        "decision_authority": "KX108_ONLY"}
    adapter.record_volatile_session_turn = lambda **_kw: None
    adapter._detect_followup_request = lambda *_args: False
    storemod = types.ModuleType("apps.obsidia_api.brody_native_memory_store")
    class FakeStore:
        def __init__(self, workspace, database):
            self.workspace, self.database = workspace, database
    storemod.NativeMemoryStore = FakeStore
    m3mod = types.ModuleType("apps.obsidia_api.brody_native_memory_intersession_m3")
    calls = []
    def bridge(**kw):
        calls.append(kw)
        return {"status": "M3_CONTEXT_USABLE", "decision_authority": "KX108_ONLY"}
    m3mod.build_m3_intersession_context = bridge
    for name, module in (
        (adapter.__name__, adapter), (storemod.__name__, storemod),
        (m3mod.__name__, m3mod),
    ):
        monkeypatch.setitem(sys.modules, name, module)
    runtime = _module(ROOT / "apps/obsidia_api/brody_session_memory_runtime.py",
                      "m3_staged_foundation_b_runtime")
    baseline = runtime.build_session_memory_snapshot(workspace_root=tmp_path)
    assert baseline["status"] == "FOUNDATION_B_PARTIAL"
    assert baseline["memory_write"] is False
    result = runtime.resolve_verified_native_intersession(
        workspace_root=tmp_path, database="memory.sqlite", source_session_id="s1",
        authorized_session_ids=("s1",), principal="operator", grants=(),
        query="alpha", point_cloud={"memory_packet_required": True})
    assert result["status"] == "M3_CONTEXT_USABLE"
    assert len(calls) == 1
    assert isinstance(calls[0]["native_store"], FakeStore)
    assert calls[0]["authorized_session_ids"] == ("s1",)
    assert calls[0]["principal"] == "operator"
