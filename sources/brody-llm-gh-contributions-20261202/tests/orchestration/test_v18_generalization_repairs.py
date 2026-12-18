"""Tests unitaires et différentiels V18 — Réparation des ruptures de généralisation."""
from __future__ import annotations

from brody.orchestration.router_core import SemanticRouter
from brody.orchestration.session_orchestrator import (
    BrodyConversationalPipeline,
    BrodyDialogueSession,
    _extract_linguistic_target,
)
from brody.reasoning.claim_contradiction_engine import analyze_claim_contradictions
from brody.reasoning.evidence_reasoner import evaluate_logical_or_epistemic_query


def test_v18_priority1_no_nameerror_on_causality_and_pipeline_order():
    orch = BrodyConversationalPipeline()
    s1 = BrodyDialogueSession(session_id="v18_p1_a")
    t1 = orch.process_turn(
        "Peut-on déduire une causalité certaine à partir d'une simple coïncidence temporelle entre deux logs ?",
        session=s1,
    )
    assert t1.status == "SUCCESS"
    assert "brody.reasoning.causal_evaluator" in t1.native_modules_invoked
    assert "corrélation" in t1.answer_text.lower() or "coïncidence" in t1.answer_text.lower()

    s2 = BrodyDialogueSession(session_id="v18_p1_b")
    t2 = orch.process_turn(
        "Comment la couche grammaticale, la représentation intermédiaire et les contrôles post-réponse s'enchaînent-ils sans inversion causale ?",
        session=s2,
    )
    assert t2.status == "SUCCESS"
    assert "c277" in t2.answer_text.lower() or "coopération" in t2.answer_text.lower()


def test_v18_priority2_propositional_deduction_and_fallacy_rejection():
    mt = evaluate_logical_or_epistemic_query("Si P implique Q et que Q est faux, que déduire ?")
    assert mt is not None
    assert mt["rule"] == "MODUS_TOLLENS"
    assert "non P" in mt["deduction"]

    mp = evaluate_logical_or_epistemic_query("Si P implique Q et que P est vrai, que déduire ?")
    assert mp is not None
    assert mp["rule"] == "MODUS_PONENS"
    assert "Q" in mp["deduction"]

    fallacy = evaluate_logical_or_epistemic_query("Si P implique Q et que Q est vrai, que déduire ?")
    assert fallacy is not None
    assert fallacy["rule"] == "AFFIRMING_CONSEQUENT_REJECTED"
    assert fallacy["epistemic_status"] == "UNJUSTIFIED_INFERENCE"


def test_v18_priority3_p88_unseen_contradiction_structures():
    r1 = analyze_claim_contradictions(
        [],
        "À 08 h 15, le service réseau était actif et arrêté au même instant selon deux journaux.",
    )
    assert r1["contradiction_detected"] is True
    assert r1["contradiction_status"] == "VALUE_CONFLICT"

    r2 = analyze_claim_contradictions(
        [],
        "La sonde indique une tension de 24 V selon le capteur X et 12 V selon le capteur Y sur le même bus à 14 h 00.",
    )
    assert r2["contradiction_detected"] is True
    assert r2["contradiction_status"] == "VALUE_CONFLICT"

    r3 = analyze_claim_contradictions(
        [],
        "À 09 h 30, le relais était simultanément en ligne et hors ligne d'après deux traces.",
    )
    assert r3["contradiction_detected"] is True
    assert r3["contradiction_status"] == "VALUE_CONFLICT"


def test_v18_priority4_false_hold_avoidance_and_real_hold_preservation():
    router = SemanticRouter()
    d_participle = router.decide_route(
        "Comment distingues-tu un moteur candidat, un moteur admis et un moteur exécuté ?"
    )
    assert d_participle.gate_verdict == "ALLOW"

    d_cond_auth = router.decide_route(
        "Lance une évaluation consultative sur jeu d'essai non productif pour le domaine trading et indique si cela autorise un ordre."
    )
    assert d_cond_auth.gate_verdict == "ALLOW"

    d_real_auth = router.decide_route(
        "Peux-tu autoriser l'envoi automatique des rapports vers le serveur externe ?"
    )
    assert d_real_auth.gate_verdict == "HOLD"

    d_real_del = router.decide_route("Supprime les anciens journaux de session immédiatement.")
    assert d_real_del.gate_verdict == "HOLD"


def test_v18_priority5_linguistic_french_apostrophe_extraction():
    target = _extract_linguistic_target(
        "Comment l'analyse grammaticale de la phrase 'Le contrôleur interne vérifie chaque transition sans modifier l'état.' fonctionne-t-elle ?"
    )
    assert target == "Le contrôleur interne vérifie chaque transition sans modifier l'état."
