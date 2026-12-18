"""V5 comparative differential & contract tests proving real dataflow between engines."""
from __future__ import annotations

from fastapi.testclient import TestClient

from brody.api_server import app
from brody.cognition.real_cognitive_join import (
    build_pre_turn_cognitive_join,
    finalize_post_turn_cognitive_join,
)
from brody.reasoning.sigma_readonly_signal import build_sigma_readonly_signal


def test_differential_balance_engine_influences_c277_calibration():
    pkt_low = {"dominant_trees": [], "balance_state": {"balances": [], "coordinator": {"hold_required": False}}, "point_cloud_21d": {"active_layers": ["authority_layer"]}}
    pkt_high = {
        "dominant_trees": [],
        "balance_state": {
            "balances": [{"balance": "balance_risque", "seuil_depasse": True}],
            "coordinator": {"hold_required": True},
        },
        "point_cloud_21d": {"active_layers": ["authority_layer", "reflex_layer"]},
    }
    pre_low = build_pre_turn_cognitive_join(user_message="test", language="fr", os_trad_ir={"intent": "question"}, cognitive_packet=pkt_low)
    pre_high = build_pre_turn_cognitive_join(user_message="test", language="fr", os_trad_ir={"intent": "question"}, cognitive_packet=pkt_high)

    sigma_clean = {"contradictions": [], "missing_context": [], "proof_status": "VERIFIED"}
    rev = {"text_projection": "BRODY / NATIVE", "non_decision": True}

    post_low = finalize_post_turn_cognitive_join(
        pre_join=pre_low, candidate_response="Réponse test.", os_trad_ir={"intent": "question"},
        sigma_readonly_signal=sigma_clean, reverse_os_projection=rev, monde_engine_selection={},
    )
    post_high = finalize_post_turn_cognitive_join(
        pre_join=pre_high, candidate_response="Réponse test.", os_trad_ir={"intent": "question"},
        sigma_readonly_signal=sigma_clean, reverse_os_projection=rev, monde_engine_selection={},
    )

    h_low = post_low["final_sense_halo"]
    h_high = post_high["final_sense_halo"]
    assert "balance_tension:balance_risque" not in h_low["calibration_result"]["risk_flags"]
    assert "balance_tension:balance_risque" in h_high["calibration_result"]["risk_flags"]
    assert "balance_hold_required" in h_high["calibration_result"]["risk_flags"]
    assert h_high["calibration_result"]["uncertainty_present"] is True
    assert h_high["node_signal"] == "FINAL_SENSE_WITH_UNCERTAINTY"
    assert h_high["decision_authority"] == "KX108_ONLY"


def test_differential_sigma_readonly_signal_influences_c277_without_deciding():
    pre = build_pre_turn_cognitive_join(user_message="test", language="fr", os_trad_ir={"intent": "question"}, cognitive_packet={})
    sig_none = build_sigma_readonly_signal("s1", contradictions=[], proof_status="VERIFIED", missing_context=[])
    sig_conflict = build_sigma_readonly_signal("s2", contradictions=["systeme:actif_vs_arrete"], proof_status="ADVISORY", missing_context=["NO_PROOF"])
    assert sig_conflict.can_decide is False
    assert sig_conflict.emits_act is False

    from dataclasses import asdict
    post_none = finalize_post_turn_cognitive_join(
        pre_join=pre, candidate_response="Ok.", os_trad_ir={}, sigma_readonly_signal=asdict(sig_none),
        reverse_os_projection={}, monde_engine_selection={},
    )
    post_conf = finalize_post_turn_cognitive_join(
        pre_join=pre, candidate_response="Ok.", os_trad_ir={}, sigma_readonly_signal=asdict(sig_conflict),
        reverse_os_projection={}, monde_engine_selection={},
    )

    assert post_none["final_sense_halo"]["calibration_result"]["contradictions"] == []
    assert "systeme:actif_vs_arrete" in post_conf["final_sense_halo"]["calibration_result"]["contradictions"]
    assert "NO_PROOF" in post_conf["final_sense_halo"]["calibration_result"]["unresolved_symbols"]
    assert post_conf["final_sense_halo"]["node_signal"] == "FINAL_SENSE_WITH_UNCERTAINTY"


def test_api_v5_consumes_reverse_os_and_point_cloud_21d_in_runtime():
    client = TestClient(app)
    r = client.post(
        "/api/brody/chat",
        json={
            "message": "Quel moteur vas-tu solliciter pour comparer les preuves entre deux sources et pourquoi ?",
            "session_id": "v5_api_test",
        },
    )
    assert r.status_code == 200
    data = r.json()
    tv = data["true_voice_snapshot"]
    assert tv["reverse_os_non_decision"] is True
    assert tv["reverse_os_text_projection"]
    assert tv["reverse_os_voice_projection_stub"]
    assert isinstance(tv["reverse_os_ui_projection"], dict)
    assert "PointCloud21D" in data["answer_text"]
    assert "brody.reasoning.evidence_reasoner" in data["answer_text"]
