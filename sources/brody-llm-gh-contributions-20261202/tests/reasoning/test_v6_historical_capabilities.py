"""V6 tests: Sigma discovery/unavailability, Studio E11 preparation-only, LTCU+ advisory signal."""
from __future__ import annotations

from fastapi.testclient import TestClient

from brody.api_server import app
from brody.cognition.ltcu_plus import build_ltcu_plus_signal
from brody.reasoning.sigma_service_bridge import (
    discover_sigma_capabilities,
    request_sigma_consultative_evaluation,
)


def test_sigma_discovery_and_unavailable_fallback_no_simulation():
    disc = discover_sigma_capabilities(service_url="http://127.0.0.1:59999", timeout_seconds=0.2)
    assert disc["sigma_available"] is False
    assert disc["status"] == "SERVICE_UNAVAILABLE"
    assert disc["capability_state"] == "AVAILABLE_NOT_CONNECTED"
    assert disc["simulated_evaluation"] is False
    assert disc["domain_count"] == 4
    assert disc["decision_authority"] == "KX108_ONLY"
    assert disc["business_action_executed"] is False

    ev = request_sigma_consultative_evaluation("bank", {"amount": 100}, service_url="http://127.0.0.1:59999", timeout_seconds=0.2)
    assert ev["status"] == "SERVICE_UNAVAILABLE"
    assert ev["capability_state"] == "AVAILABLE_NOT_CONNECTED"
    assert ev["simulated_evaluation"] is False
    assert ev["allowed_to_decide"] is False


def test_ltcu_plus_signal_contract():
    s1 = build_ltcu_plus_signal(signal_id="s1", turn_index=1, current_topic="X108")
    assert s1.phase == "COHERENT_STABLE"
    assert s1.advisory_only is True
    assert s1.authorizes is False

    s2 = build_ltcu_plus_signal(signal_id="s2", turn_index=2, prior_topic="X108", current_topic="X108", followup_resolved=True)
    assert s2.phase == "COHERENT_STABLE"
    assert s2.context_drift == 0.1


def test_api_v6_capabilities_studio_prep_and_ltcu_plus():
    client = TestClient(app)

    caps = client.get("/api/capabilities").json()
    assert "sigma_service_bridge" in caps
    assert caps["sigma_service_bridge"]["domain_count"] == 4
    assert caps["sigma_service_bridge"]["decision_authority"] == "KX108_ONLY"

    r_studio = client.post(
        "/api/brody/chat",
        json={"message": "Rédige un article structuré sur la gouvernance KX108 d'Obsidia.", "session_id": "v6_studio_prep"},
    )
    assert r_studio.status_code == 200
    d_studio = r_studio.json()
    assert d_studio["status"] == "SUCCESS"
    assert d_studio["route_decision"]["canonical_topic"] == "EDITORIAL_STUDIO_E11"
    assert d_studio["decision_authority"] == "KX108_ONLY"
    assert d_studio["emits_act"] is False
    assert d_studio["structured_signals"]["ltcu_plus_signal"]["phase"] == "COHERENT_STABLE"

    r_sigma = client.post(
        "/api/brody/chat",
        json={"message": "Quel est l'état du service Sigma pour le domaine banque ?", "session_id": "v6_studio_prep"},
    )
    assert r_sigma.status_code == 200
    d_sigma = r_sigma.json()
    assert d_sigma["structured_signals"]["sigma_service_bridge"]["capability_state"] in ("AVAILABLE_NOT_CONNECTED", "OBSERVED_SOURCE")
    assert d_sigma["structured_signals"]["sigma_service_bridge"]["simulated_evaluation"] is False
