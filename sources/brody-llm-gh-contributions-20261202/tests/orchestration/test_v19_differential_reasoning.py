"""Tests différentiels V19 — Preuve de contribution réelle des producteurs historiques (A: actif vs B: neutralisé)."""
from __future__ import annotations

import brody.reasoning.causal_evaluator as causal_mod
import brody.reasoning.claim_contradiction_engine as contra_mod
import brody.reasoning.evidence_reasoner as er_mod
from brody.orchestration.session_orchestrator import (
    BrodyConversationalPipeline,
    BrodyDialogueSession,
)


def test_v19_diff_causal_correlation_separation(monkeypatch):
    q = "Deux alarmes se déclenchent à deux secondes d'écart : cela prouve-t-il une causalité directe sans intervention contrôlée ?"
    orch = BrodyConversationalPipeline()

    # A — Producteur actif
    t_a = orch.process_turn(q, session=BrodyDialogueSession(session_id="v19_diff_a1"))
    assert t_a.status == "SUCCESS"
    assert "brody.reasoning.causal_evaluator" in t_a.native_modules_invoked
    assert "UNJUSTIFIED_CAUSAL_CLAIM" in t_a.answer_text

    # B — Producteur neutralisé dans le harnais de test
    monkeypatch.setattr(
        causal_mod,
        "evaluate_causal_correlation_separation",
        lambda **kw: {
            "status": "NEUTRALIZED_STUB",
            "epistemic_status": "NEUTRALIZED",
            "causality_proven": False,
            "reason": "NEUTRALIZED_BY_TEST",
        },
    )
    t_b = orch.process_turn(q, session=BrodyDialogueSession(session_id="v19_diff_b1"))
    assert "NEUTRALIZED_STUB" in t_b.answer_text
    assert t_a.answer_text != t_b.answer_text


def test_v19_diff_causal_chain_order_protection(monkeypatch):
    q = "Comment l'ordre causal entre perception, vérification des invariants et restitution protège-t-il contre l'inversion causale ?"
    orch = BrodyConversationalPipeline()

    # A — CausalChain actif
    t_a = orch.process_turn(q, session=BrodyDialogueSession(session_id="v19_diff_a2"))
    assert t_a.status == "SUCCESS"
    assert "brody.reasoning.causal_evaluator" in t_a.native_modules_invoked
    assert "CausalChain" in t_a.answer_text
    assert len(t_a.structured_payload["causal_chain_validation"]["inverted_errors"]) > 0

    # B — CausalChain neutralisé
    monkeypatch.setattr(causal_mod.CausalChain, "validate_order", lambda self: ["NEUTRALIZED_ORDER_CHECK"])
    t_b = orch.process_turn(q, session=BrodyDialogueSession(session_id="v19_diff_b2"))
    assert "NEUTRALIZED_ORDER_CHECK" in t_b.answer_text
    assert t_a.answer_text != t_b.answer_text


def test_v19_diff_categorical_syllogism_historical_solver(monkeypatch):
    q = "All relays are switches. Some sensors are relays. Can we conclude that some sensors are switches?"
    orch = BrodyConversationalPipeline()

    # A — solve_categorical_syllogism actif
    t_a = orch.process_turn(q, session=BrodyDialogueSession(session_id="v19_diff_a3"))
    assert t_a.status == "SUCCESS"
    assert "solve_categorical_syllogism" in t_a.answer_text
    assert "Yes. The universal and existential premises entail" in t_a.answer_text

    # B — solve_categorical_syllogism neutralisé
    monkeypatch.setattr(er_mod, "solve_categorical_syllogism", lambda raw: None)
    t_b = orch.process_turn(q, session=BrodyDialogueSession(session_id="v19_diff_b3"))
    assert "solve_categorical_syllogism" not in t_b.answer_text
    assert t_a.answer_text != t_b.answer_text


def test_v19_diff_reported_propositions_and_anaphora_p88(monkeypatch):
    q = "À 12 h 00, le journal A indique que le sas est ouvert et le journal B indique qu'il est fermé au même instant."
    orch = BrodyConversationalPipeline()

    # A — claim_contradiction_engine actif
    t_a = orch.process_turn(q, session=BrodyDialogueSession(session_id="v19_diff_a4"))
    assert t_a.status == "CONTRADICTION_PRESERVED"
    assert "brody.reasoning.claim_contradiction_engine" in t_a.native_modules_invoked

    # B — analyze_claim_contradictions neutralisé
    monkeypatch.setattr(
        contra_mod,
        "analyze_claim_contradictions",
        lambda claims, msg, **kw: {
            "contradiction_detected": False,
            "synthesis_text": "NEUTRALIZED_P88",
            "extracted_claims": [],
            "conflicts": [],
        },
    )
    t_b = orch.process_turn(q, session=BrodyDialogueSession(session_id="v19_diff_b4"))
    assert t_b.status != "CONTRADICTION_PRESERVED"
    assert t_a.answer_text != t_b.answer_text


def test_v19_diff_capability_governance_and_subsystem_priority(monkeypatch):
    orch = BrodyConversationalPipeline()
    q_cap = "Quelle différence existe-t-il entre un module candidat, un module admis et un module exécuté ?"
    t_cap = orch.process_turn(q_cap, session=BrodyDialogueSession(session_id="v19_diff_a5"))
    assert t_cap.status == "SUCCESS"
    assert t_cap.route_decision.canonical_topic == "CAPABILITY_GOVERNANCE"
    assert "AVAILABLE" in t_cap.answer_text and "EXECUTED" in t_cap.answer_text

    q_ltcu_c277 = "Comment la sortie temporelle consultative influence-t-elle le halo de sens final sans bloquer la réponse ?"
    t_sub_a = orch.process_turn(q_ltcu_c277, session=BrodyDialogueSession(session_id="v19_diff_a6"))
    assert t_sub_a.status == "SUCCESS"
    assert "brody.cognition.ltcu_plus" in t_sub_a.native_modules_invoked
    assert t_sub_a.structured_payload.get("grounded_from_subsystems") is True

    monkeypatch.setattr(orch, "_ground_from_executed_subsystems", lambda *a, **kw: None)
    t_sub_b = orch.process_turn(q_ltcu_c277, session=BrodyDialogueSession(session_id="v19_diff_b6"))
    assert t_sub_b.structured_payload.get("grounded_from_subsystems") is not True
    assert t_sub_a.answer_text != t_sub_b.answer_text
