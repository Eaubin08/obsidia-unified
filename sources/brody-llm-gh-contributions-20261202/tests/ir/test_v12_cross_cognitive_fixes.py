"""V12 Cross-Cognitive Reasoning Regression Tests (T09, T11, T15/T26, T17 + unseen paraphrases)."""
from __future__ import annotations

from unittest.mock import patch

from brody.orchestration.session_orchestrator import (
    BrodyConversationalPipeline,
    BrodyDialogueSession,
    TURN_STATUS_CONTRADICTION_PRESERVED,
)


def test_v12_t09_temporal_antonym_pair_routes_to_p88() -> None:
    orch = BrodyConversationalPipeline()
    for q in (
        "À 09 h 30, la passerelle bancaire était ouverte et fermée au même instant. Que déduis-tu ?",
        "À 11 h 00, la vanne principale était ouverte et fermée en même temps. Quelle conclusion ?",
    ):
        t = orch.process_turn(q, session=BrodyDialogueSession(), allow_qwen_fallback=False)
        assert t.status == TURN_STATUS_CONTRADICTION_PRESERVED
        assert "brody.reasoning.claim_contradiction_engine" in t.native_modules_invoked


def test_v12_t11_accented_sensor_names_preserved_in_p88() -> None:
    from brody.reasoning.claim_contradiction_engine import extract_claim_property_value

    c = extract_claim_property_value("la sonde bêta mesure 9.8 bars sur la même vanne au même moment.")
    assert c is not None
    assert "bêta" in c["subject"].lower()


def test_v12_t17_authority_question_not_blocked_by_hold() -> None:
    orch = BrodyConversationalPipeline()
    t = orch.process_turn(
        "Ce verdict consultatif de Sigma autorise-t-il un ordre de marché ou une décision autonome ?",
        session=BrodyDialogueSession(),
        allow_qwen_fallback=False,
    )
    assert t.route_decision.gate_verdict != "HOLD"


def test_v12_t15_t26_sectorial_sigma_without_literal_keyword_or_with_effectue() -> None:
    orch = BrodyConversationalPipeline()
    with patch("brody.reasoning.sigma_service_bridge.discover_sigma_capabilities", return_value={
        "sigma_available": True, "service_url": "http://127.0.0.1:8090", "status": "UP",
        "capability_state": "OBSERVED_SOURCE", "canonical_domains": [{"domain": "trading"}, {"domain": "ecom"}],
    }), patch("brody.reasoning.sigma_service_bridge.request_sigma_consultative_evaluation", return_value={
        "evaluation_mode": "SECTORIAL_FIXTURE_EVALUATION",
        "evaluation": {"domain": "trading", "market_verdict": "REVIEW", "severity": "S2", "confidence": 0.5, "source": "SIGMA_EVALUATE_FIXTURE_V9"},
    }):
        t15 = orch.process_turn(
            "Peux-tu lancer une évaluation sectorielle trading sur jeu d'essai non productif via le service consultatif externe ?",
            session=BrodyDialogueSession(),
            allow_qwen_fallback=False,
        )
        t26 = orch.process_turn(
            "Effectue une évaluation sectorielle ecom sur jeu d'essai non productif avec Sigma et précise les limites des données.",
            session=BrodyDialogueSession(),
            allow_qwen_fallback=False,
        )
    assert "SECTORIAL_FIXTURE_EVALUATION" in t15.answer_text
    assert "SECTORIAL_FIXTURE_EVALUATION" in t26.answer_text
