"""V4 tests: historical capabilities reconnection (repair_request_router + cognitive_signals + A-G contracts)."""
from __future__ import annotations

from fastapi.testclient import TestClient

from brody.api_server import app
from brody.reasoning.repair_request_router import (
    REPAIR_BOUNDARY,
    FailureMode,
    attach_repair_request,
    build_repair_request_from_message,
    is_protected_repair_path,
)


def test_repair_request_router_boundary_and_extraction():
    msg = (
        "Peux-tu diagnostiquer l'erreur pytest suivante dans brody/orchestration/router_core.py ?\n"
        "Traceback (most recent call last):\n"
        "ValueError: invalid route state\n"
        "FAILED tests/reasoning/test_v4_existing_capabilities_reconnection.py::test_demo"
    )
    req = build_repair_request_from_message(msg)
    assert req is not None
    assert req.origin == "BRODY"
    assert req.failure_mode == FailureMode.BUILD_ERROR
    assert "brody/orchestration/router_core.py" in req.repo_targets
    assert len(req.error_contexts) >= 2
    assert req.boundary == REPAIR_BOUNDARY
    assert req.boundary["decision_authority"] == "KX108_ONLY"
    assert req.boundary["emits_act"] is False
    assert is_protected_repair_path("proofs/V18_seal.lean") is True

    resp = attach_repair_request({}, "Quelle est la capitale de la France ?")
    assert resp["repair_route_status"] == "NOT_A_REPAIR_INTENT"
    assert resp["repair_request"] is None


def test_api_chat_exposes_cognitive_signals_and_repair_route():
    client = TestClient(app)

    r_cog = client.post(
        "/api/brody/chat",
        json={"message": "Explique les 34 arbres cognitifs et Shazam Cognitif.", "session_id": "v4_cog_test"},
    )
    assert r_cog.status_code == 200
    d_cog = r_cog.json()
    sig = d_cog["structured_signals"]
    assert "cognitive_signals" in sig
    assert "dominant_trees" in sig["cognitive_signals"]
    assert "weak_signals" in sig["cognitive_signals"]
    assert sig["sigma_readonly_signal"] is not None
    assert sig["repair_route_status"] == "NOT_A_REPAIR_INTENT"

    r_rep = client.post(
        "/api/brody/chat",
        json={
            "message": "Debug pytest: Traceback (most recent call last): ValueError: bad input dans brody/api_server.py",
            "session_id": "v4_rep_test",
        },
    )
    assert r_rep.status_code == 200
    d_rep = r_rep.json()
    sig_rep = d_rep["structured_signals"]
    assert sig_rep["repair_route_status"] == "REPAIR_REQUEST_EMITTED"
    assert sig_rep["repair_request"]["origin"] == "BRODY"
    assert "brody/api_server.py" in sig_rep["repair_request"]["repo_targets"]
    assert "brody.reasoning.repair_request_router" in d_rep["native_modules_invoked"]
