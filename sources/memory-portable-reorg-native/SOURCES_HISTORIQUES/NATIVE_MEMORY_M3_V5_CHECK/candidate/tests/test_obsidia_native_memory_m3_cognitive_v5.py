"""M3 V5: governed pre-generation cognitive join, no direct write."""
from __future__ import annotations

import importlib.util
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]


def _stage(name, relative):
    spec = importlib.util.spec_from_file_location(name, ROOT / relative)
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    spec.loader.exec_module(module)
    return module


bridge = _stage("apps.obsidia_api.brody_native_memory_cognitive_join_m3_v5",
                "apps/obsidia_api/brody_native_memory_cognitive_join_m3_v5.py")
compose_verified_memory_response = bridge.compose_verified_memory_response


def _usable():
    return {
        "status": "M3_CONTEXT_USABLE", "context_usable": True,
        "response_only": True, "memory_write": False,
        "allowed_to_decide": False, "decision_authority": "KX108_ONLY",
        "verified_session": {"status": "SESSION_LEDGER_VERIFIED"},
        "native_context": {
            "status": "MEMORY_USABLE", "level": "L1",
            "selected_items": [{
                "source_ref": "docs/architecture.md", "excerpt": "L'axe de mémoire est local.",
                "integrity": "VERIFIED", "source_state": "UNCHANGED",
                "candidate_status": "CANDIDATE_ONLY", "memory_write": False,
                "allowed_to_decide": False, "decision_authority": "KX108_ONLY",
                "contradiction_candidates": [],
            }],
        },
    }


def test_real_excerpt_is_causal_and_attributed():
    result = compose_verified_memory_response(_usable())
    assert "L'axe de mémoire est local" in result
    assert "docs/architecture.md" in result
    assert "non canonique" in result
    assert "KX108" in result


def test_default_denial_and_identity_or_permissions_never_inferred():
    for key, value in (("status", "HOLD"), ("context_usable", False),
                       ("memory_write", True), ("allowed_to_decide", True),
                       ("decision_authority", "BRODY")):
        item = _usable()
        item[key] = value
        assert compose_verified_memory_response(item) is None
    assert compose_verified_memory_response({"session_id": "local", "principal": "admin"}) is None
    assert compose_verified_memory_response(None) is None


def test_tampering_conflict_stale_and_l2_rejected():
    cases = [
        ("integrity", "UNVERIFIED"), ("source_state", "CHANGED"),
        ("candidate_status", "APPROVED"), ("contradiction_candidates", ["other"]),
        ("memory_write", True), ("excerpt", ""), ("source_ref", ""),
    ]
    for key, value in cases:
        item = _usable()
        item["native_context"]["selected_items"][0][key] = value
        assert compose_verified_memory_response(item) is None, key
    item = _usable()
    item["native_context"]["level"] = "L2"
    assert compose_verified_memory_response(item) is None


def test_no_raw_command_delimiter_and_bounded_material():
    item = _usable()
    item["native_context"]["selected_items"][0]["excerpt"] = "```EXEC```" + "x" * 2000
    response = compose_verified_memory_response(item, language="en")
    assert "```" not in response
    assert len(response) < 1000


def test_pipeline_pre_terminal_causal_join(monkeypatch):
    pipeline = _stage("obsidia_staged_m3_v5_pipeline",
                      "apps/obsidia_api/brody_real_response_pipeline.py")
    # Isolate only the terminal choice; all C274/C275 gates still run.
    monkeypatch.setattr(pipeline, "_TERMINAL", None)
    monkeypatch.setattr(pipeline, "_LOCAL_ENGINE", None)
    monkeypatch.setattr(pipeline, "_HYDRATION", None)
    monkeypatch.setattr(pipeline, "_load", lambda: None)
    result = pipeline.run_brody_real_response_pipeline(
        "Rappelle la mémoire", verified_m3_cognitive_context=_usable())
    assert result.get("m3_cognitive_join_used") is True
    assert result["source"] == "M3_VERIFIED_CANDIDATE_COGNITIVE_RECALL"
    assert "docs/architecture.md" in result["response_md"]


def test_pipeline_holds_absent_scope(monkeypatch):
    pipeline = _stage("obsidia_staged_m3_v5_pipeline_denial",
                      "apps/obsidia_api/brody_real_response_pipeline.py")
    monkeypatch.setattr(pipeline, "_TERMINAL", None)
    monkeypatch.setattr(pipeline, "_LOCAL_ENGINE", None)
    monkeypatch.setattr(pipeline, "_HYDRATION", None)
    monkeypatch.setattr(pipeline, "_load", lambda: None)
    result = pipeline.run_brody_real_response_pipeline(
        "Rappelle la mémoire", verified_m3_cognitive_context={"status": "HOLD"})
    assert not result.get("m3_cognitive_join_used")
    assert result["source"] != "M3_VERIFIED_CANDIDATE_COGNITIVE_RECALL"


def test_preflight_reuses_existing_memzum_without_inventing_activation():
    preflight = _stage("obsidia_staged_m3_v5_preflight",
                       "apps/obsidia_api/brody_native_memory_m3_preflight_v5.py")
    trusted = {"memzum": {"memory_required": True}, "point_cloud_21d": {"axis": 13}}
    result = preflight.prepare_m3_memory_preflight("rappel", "session", "fr", trusted)
    assert result["memzum"]["memory_required"] is True
    assert result["point_cloud_21d"]["axis"] == 13
    assert result["source"] == "V3_PREFLIGHT_REUSE"
    assert result["memzum"] is trusted["memzum"]


def test_route_is_wired_before_pipeline_and_reuses_snapshot():
    route = (ROOT / "apps/obsidia_api/routes/brody.py").read_text(encoding="utf-8")
    early = route.index("_m3_v5_preflight = prepare_m3_memory_preflight(")
    resolved = route.index("_m3_v5_live_snapshot = resolve_m3_for_brody_request(")
    pipeline = route.index("r = run_brody_real_response_pipeline(")
    assert early < resolved < pipeline
    assert "verified_m3_cognitive_context=_m3_v5_live_snapshot" in route
    assert "_m3_live_snapshot = _m3_v5_live_snapshot" in route
