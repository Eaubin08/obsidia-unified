"""V11 Cognitive Dataflow Reconnection Tests (differential A/B, negative, multi-turn, P88/Sigma)."""
from __future__ import annotations

from unittest.mock import patch

from brody.cognition.final_sense_halo import build_final_sense_halo
from brody.cognition.hexaflux_transitions import HexaFluxTransition, map_hexaflux_transition
from brody.cognition.ltcu_plus import LTCUPlusSignal, compute_ltcu_plus
from brody.cognition.pre_reasoning_calibrator import calibrate_pre_reasoning
from brody.ir.obsidia_os0_ir import inspect_os0_ast, utterance_to_os0_flow
from brody.ir.os_trad_ir import compile_os_trad_ir
from brody.orchestration.session_orchestrator import (
    BrodyConversationalPipeline,
    BrodyDialogueSession,
    TURN_STATUS_CONTRADICTION_PRESERVED,
)


def test_v11_hanzi_natural_paraphrase_differential_and_negative() -> None:
    orch = BrodyConversationalPipeline()
    q_para = "Explique comment la balance fractale et x108 sont encodés dans ton accélérateur symbolique."
    turn_a = orch.process_turn(q_para, session=BrodyDialogueSession(), allow_qwen_fallback=False)
    assert "hanzi_is_source_of_truth=False" in turn_a.answer_text
    assert "balance_fractale" in turn_a.answer_text

    with patch("brody.ir.hanzi_canon.lookup_hanzi_concepts", return_value=[]):
        turn_b = orch.process_turn(q_para, session=BrodyDialogueSession(), allow_qwen_fallback=False)
    assert turn_a.answer_text != turn_b.answer_text
    assert "balance_fractale" not in turn_b.answer_text

    # Negative test: out-of-domain should not invoke Hanzi
    turn_neg = orch.process_turn(
        "Donne-moi la recette exacte de la tarte aux pommes normande.",
        session=BrodyDialogueSession(),
        allow_qwen_fallback=False,
    )
    assert turn_neg.structured_payload["os_trad_ir"]["hanzi_concepts"] == []
    assert "brody.ir.hanzi_canon" not in turn_neg.native_modules_invoked


def test_v11_sigma_ir_os0_ast_consumed_in_pre_reasoning_and_cas65() -> None:
    ir = compile_os_trad_ir("Si le moteur Sigma écrit ou appelle, quelle contrainte temporelle s'applique ?")
    ast_sum = ir["obsidia_os0_ast_summary"]
    assert ast_sum["execution_authorized"] is False
    assert ast_sum["decision_authority"] == "KX108_ONLY"
    assert "COND" in ast_sum["node_types"]

    cal = calibrate_pre_reasoning(user_message="test", language="fr", ir_candidate=ir)
    assert cal["stages"]["C265"]["os0_ast_step_count"] == ast_sum["step_count"]
    assert cal["stages"]["C265"]["hanzi_is_source_of_truth"] is False

    orch = BrodyConversationalPipeline()
    q_ir = "À quoi servent les 12 primitives de ton alphabet intermédiaire ?"
    t_a = orch.process_turn(q_ir, session=BrodyDialogueSession(), allow_qwen_fallback=False)
    assert "AST typé obsidia_os0" in t_a.answer_text

    with patch("brody.ir.obsidia_os0_ir.inspect_os0_ast", return_value={"step_count": 0, "node_types": [], "relations": [], "has_cond": False, "has_time": False, "has_error": False}), \
         patch("brody.ir.os_trad_ir.encode_sigma_ir_primitives", return_value=[]):
        t_b = orch.process_turn(q_ir, session=BrodyDialogueSession(), allow_qwen_fallback=False)
    assert t_a.answer_text != t_b.answer_text


def test_v11_ltcu_and_hexaflux_consumed_by_c277_and_combined_query() -> None:
    drift_sig = compute_ltcu_plus("s_drift", context_drift=0.85, temporal_coherence=0.9, elapsed_steps=1).to_dict()
    bad_hf = map_hexaflux_transition("hf_bad", "LATENT", "DISSOLUTION").to_dict()
    halo = build_final_sense_halo(
        calibration_context={"pre_reasoning": {}, "pre_response": {}, "pre_action": {}},
        symbolic_context={"ltcu_plus": drift_sig, "hexaflux_transition": bad_hf},
    )
    flags = halo["calibration_result"]["calibration_flags"]
    assert "LTCU_CONTEXT_DRIFT" in flags
    assert "HEXAFLUX_INVALID_TRANSITION" in flags
    assert halo["calibration_result"]["uncertainty_present"] is True

    orch = BrodyConversationalPipeline()
    t_comb = orch.process_turn(
        "En combinant LTCU+ et HexaFlux, que produis-tu si le contexte dérive ?",
        session=BrodyDialogueSession(),
        allow_qwen_fallback=False,
    )
    assert "LTCU+ exécuté sur ce tour" in t_comb.answer_text
    assert "HexaFlux exécuté sur ce tour" in t_comb.answer_text
    assert "turn_index=2" not in t_comb.answer_text  # uses real turn signal, not hardcoded


def test_v11_p88_beats_sigma_probe_on_contradiction_mentioning_sigma() -> None:
    orch = BrodyConversationalPipeline()
    t = orch.process_turn(
        "À 14 h 00, le service Sigma était actif et arrêté en même temps. Que conclus-tu ?",
        session=BrodyDialogueSession(),
        allow_qwen_fallback=False,
    )
    assert t.status == TURN_STATUS_CONTRADICTION_PRESERVED
    assert "brody.reasoning.claim_contradiction_engine" in t.native_modules_invoked
    assert t.structured_payload["claim_contradiction_analysis"]["contradiction_detected"] is True
    assert "CONTRADICTION" in t.answer_text.upper()


def test_v11_sigma_f63_sectorial_fixture_vs_supervision_live_safe() -> None:
    orch = BrodyConversationalPipeline()
    # Mock discovery/evaluation so unit test is self-contained even without :8090
    with patch("brody.reasoning.sigma_service_bridge.discover_sigma_capabilities", return_value={
        "sigma_available": True, "service_url": "http://127.0.0.1:8090", "status": "UP",
        "capability_state": "OBSERVED_SOURCE", "canonical_domains": [{"domain": "bank"}],
    }), patch("brody.reasoning.sigma_service_bridge.request_sigma_consultative_evaluation", return_value={
        "evaluation_mode": "SECTORIAL_FIXTURE_EVALUATION",
        "evaluation": {"domain": "bank", "market_verdict": "ANALYZE", "severity": "S2", "confidence": 0.5, "source": "SIGMA_EVALUATE_FIXTURE_V9"},
    }):
        t_fx = orch.process_turn(
            "Évalue le domaine bank avec Sigma sur un jeu d'essai non productif.",
            session=BrodyDialogueSession(),
            allow_qwen_fallback=False,
        )
    assert "SECTORIAL_FIXTURE_EVALUATION" in t_fx.answer_text
    assert "TEST_FIXTURE_NON_PRODUCTIVE" in t_fx.answer_text
    assert "severity=S2" in t_fx.answer_text
