"""Staged M3 V2 boundary tests: no repository apply or real memory writes."""
from pathlib import Path
import ast
import importlib.util
import sys
import types

import pytest


ROOT = Path(__file__).resolve().parents[1]


def _load():
    path = ROOT / "apps/obsidia_api/brody_native_memory_live_wiring_v2.py"
    spec = importlib.util.spec_from_file_location("m3_v2_staged_boundary", path)
    mod = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = mod
    spec.loader.exec_module(mod)
    return mod


class FakeRequest:
    def __init__(self, resolver=None):
        self.app = types.SimpleNamespace(state=types.SimpleNamespace(m3_scope_resolver=resolver))


def _call(mod, request, **kw):
    return mod.resolve_m3_for_brody_request(
        request=request, session_id=kw.get("session_id", "client_session"),
        query=kw.get("query", "memory alpha"),
        memory_required=kw.get("memory_required", True),
        point_cloud=kw.get("point_cloud", {"memory_packet_required": True}),
        **({"resolver": kw["resolver"]} if "resolver" in kw else {}),
    )


@pytest.mark.parametrize("host_request,reason", [
    (None, "TRUSTED_HOST_MISSING"),
    (FakeRequest(), "TRUSTED_RESOLVER_MISSING"),
])
def test_host_absence_is_hold(host_request, reason):
    mod = _load()
    result = _call(mod, host_request)
    assert result["reason"] == reason
    assert result["memory_write"] is False
    assert result["allowed_to_decide"] is False


def test_memzum_denial_before_any_resolver():
    mod = _load()
    calls = []
    request = FakeRequest(lambda *args: calls.append(args))
    assert _call(mod, request, memory_required=False)["reason"] == "MEMZUM_NOT_REQUIRED"
    assert not calls


def test_client_dict_and_unauthorized_session_fail_closed():
    mod = _load()
    request = FakeRequest(lambda *_: {"principal": "admin", "source_session_id": "foreign"})
    assert _call(mod, request)["reason"] == "HOST_SCOPE_DENIED"
    request.app.state.m3_scope_resolver = lambda *_: mod.M3TrustedScope(
        Path("/tmp"), "store.db", "foreign", ("own",), "operator", (), "L1")
    assert _call(mod, request)["reason"] == "HOST_SCOPE_DENIED"


def test_registered_host_authorizes_existing_optin(monkeypatch):
    mod = _load()
    observed = []
    runtime = types.ModuleType("apps.obsidia_api.brody_session_memory_runtime")
    def fake_resolve(**kwargs):
        observed.append(kwargs)
        return {"status": "M3_CONTEXT_USABLE", "memory_write": False,
                "decision_authority": "KX108_ONLY"}
    runtime.resolve_verified_native_intersession = fake_resolve
    monkeypatch.setitem(sys.modules, runtime.__name__, runtime)
    scope = mod.M3TrustedScope(Path("/tmp"), "store.db", "host_session",
                                ("host_session",), "operator", (), "L1")
    request = FakeRequest(lambda _request, _client: scope)
    result = _call(mod, request, session_id="untrusted_client_session")
    assert result["status"] == "M3_CONTEXT_USABLE"
    assert result["context_usable"] is True
    assert observed[0]["source_session_id"] == "host_session"
    assert observed[0]["principal"] == "operator"
    assert observed[0]["level"] == "L1"


def test_wrong_registered_resolver_and_exception_are_hold():
    mod = _load()
    request = FakeRequest(lambda *_: None)
    assert _call(mod, request, resolver=lambda *_: None)["reason"] == "TRUSTED_RESOLVER_NOT_REGISTERED"
    def boom(*_args):
        raise RuntimeError("sensitive C:/secrets/path")
    request.app.state.m3_scope_resolver = boom
    result = _call(mod, request)
    assert result["reason"] == "M3_VERIFICATION_OR_PERMISSION_FAILED"
    assert "secrets" not in str(result)


def test_l2_cannot_be_activated_by_trusted_scope():
    mod = _load()
    request = FakeRequest(lambda *_: mod.M3TrustedScope(
        Path("/tmp"), "store.db", "own", ("own",), "operator", (), "L2"))
    assert _call(mod, request)["reason"] == "HOST_SCOPE_DENIED"


def test_actual_route_has_nonmutating_live_wiring_and_no_client_grants():
    source = (ROOT / "apps/obsidia_api/routes/brody.py").read_text(encoding="utf-8")
    tree = ast.parse(source)
    assert source.count("resolve_m3_for_brody_request(") == 1
    assert source.count('"native_memory_m3_intersession_snapshot": _m3_live_snapshot') == 1
    model = next(n for n in tree.body if isinstance(n, ast.ClassDef) and n.name == "BrodyChatRequest")
    fields = {target.id for n in model.body if isinstance(n, ast.AnnAssign)
              for target in [n.target] if isinstance(target, ast.Name)}
    assert not fields.intersection({"principal", "grants", "authorized_session_ids",
                                    "source_session_id", "workspace_root", "database"})
