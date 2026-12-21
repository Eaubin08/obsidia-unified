"""tests/orchestration/test_cognitive_dataflow_v3.py — Suite de validation cognitive et transmission des flux V3.

Vérifie l'exécution réelle conjointe des moteurs, la continuité multi-tours, l'introspection honnête,
la non-contradiction P88 et la distinction entre cardinalité arithmétique et qualification catégorielle.

Gouvernance : KX108_ONLY, 100% CPU déterministe.
"""
from __future__ import annotations

import pytest

from brody.orchestration import (
    BrodyConversationalPipeline,
    BrodyDialogueSession,
    TURN_STATUS_SUCCESS,
    TURN_STATUS_REFUSAL_JUSTIFIED,
    TURN_STATUS_HOLD_RECORDED,
    TURN_STATUS_INSUFFICIENT_EVIDENCE,
)


def test_etienne_4_reference_failures_full_conversational_chain():
    """Vérifie la chaîne conversationnelle complète des 4 échecs de référence d'Etienne."""
    pipeline = BrodyConversationalPipeline()
    session = BrodyDialogueSession(session_id="session_etienne_chain_v3")

    # Tour 1 : Calcul exact 23 - 9 = 14 + distinction cardinalité vs catégorie
    q1 = "Dans une colonie de 23 agents, 9 sont des fourmis et les autres sont des abeilles. Combien reste-t-il d'abeilles et comment le sais-tu ?"
    t1 = pipeline.process_turn(q1, session=session)

    assert t1.turn_index == 1
    assert t1.status == TURN_STATUS_SUCCESS
    assert "14" in t1.answer_text
    assert "abeille" in t1.answer_text.lower()
    assert "cardinalité" in t1.answer_text.lower() or "cardinal" in t1.answer_text.lower()
    assert "catégorielle" in t1.answer_text.lower()
    assert "distinct_actor_counts_no_averaging" in t1.answer_text.lower()
    assert "brody.reasoning.arithmetic_engine" in t1.native_modules_invoked
    assert "brody.reasoning.evidence_reasoner" in t1.native_modules_invoked
    assert t1.structured_payload.get("result") == 14
    assert t1.structured_payload.get("has_categorical_premise") is True
    assert t1.structured_payload.get("is_missing_hypothesis") is False

    # Tour 2 : Interconnexion multiconceptuelle (34 Arbres + Mémoire fractale + ARS/ARD + Monde)
    q2 = "Quel est le lien entre la mémoire fractale, les 34 arbres et le routage ARS/ARD ?"
    t2 = pipeline.process_turn(q2, session=session)

    assert t2.turn_index == 2
    assert t2.status == TURN_STATUS_SUCCESS
    assert "34 arbres" in t2.answer_text.lower()
    assert "mémoire fractale" in t2.answer_text.lower()
    assert "ars/ard" in t2.answer_text.lower()
    assert "shazam cognitif" in t2.answer_text.lower()
    assert "7 attributs" in t2.answer_text.lower()
    assert "oubli actif" in t2.answer_text.lower()
    assert "ontologique" in t2.answer_text.lower()
    assert all(m in t2.native_modules_invoked for m in [
        "brody.cognition.trees",
        "brody.cognition.shazam",
        "brody.memory.fractal",
        "brody.memory.ars_ard",
        "brody.monde.world_bridge",
    ])
    mc = t2.structured_payload.get("multiconcept_real_execution", {})
    assert bool(mc.get("shazam"))
    assert len(mc.get("dominant_trees", [])) > 0
    assert len(mc.get("fractal_links", [])) > 0
    assert len(mc.get("fractal_pruned", [])) > 0
    assert len(mc.get("ars_ard_items", [])) > 0
    assert bool(mc.get("world_graph"))

    # Tour 3 : Introspection réelle de la réponse précédente (Tour 2)
    q3 = "Quels moteurs ont contribué à ta réponse précédente ?"
    t3 = pipeline.process_turn(q3, session=session)

    assert t3.turn_index == 3
    assert t3.status == TURN_STATUS_SUCCESS
    assert "tour 2" in t3.answer_text.lower()
    assert "distinction capitale entre audit courant et tour audité" in t3.answer_text.lower()
    assert "shazam" in t3.answer_text.lower()
    assert "fractal" in t3.answer_text.lower()
    assert "ars_ard" in t3.answer_text.lower() or "ars/ard" in t3.answer_text.lower()
    assert "world_bridge" in t3.answer_text.lower() or "monde" in t3.answer_text.lower()
    assert "brody.context.session_followup" in t3.native_modules_invoked
    assert "brody.context.working_state_registry" in t3.native_modules_invoked
    intro = t3.structured_payload.get("prior_turn_introspection", {})
    assert intro.get("prior_turn_index") == 2
    assert "brody.cognition.shazam" in intro.get("prior_modules", [])
    assert "brody.memory.fractal" in intro.get("prior_modules", [])

    # Tour 4 : Continuité anaphorique et non-contradiction croisée P88
    q4 = "Leurs résultats présentent-ils des contradictions ?"
    t4 = pipeline.process_turn(q4, session=session)

    assert t4.turn_index == 4
    assert t4.status == TURN_STATUS_SUCCESS
    assert "p88_noncontradiction" in t4.answer_text.lower()
    assert "congruent" in t4.answer_text.lower() or "cohérence" in t4.answer_text.lower()
    assert "fail-closed" in t4.answer_text.lower()
    assert "kx108_only" in t4.answer_text.lower()
    assert "brody.context.session_followup" in t4.native_modules_invoked
    assert "brody.reasoning.evidence_reasoner" in t4.native_modules_invoked
    contra = t4.structured_payload.get("cross_engine_contradiction_check", {})
    assert contra.get("contradiction_detected") is False
    assert contra.get("congruence_status") == "CONGRUENT"
    assert contra.get("p88_rule_enforced") is True


def test_arithmetic_word_problem_missing_hypothesis():
    """Variante Échec 1 : Calcul avec hypothèse manquante (absence de prémisse liant le complément)."""
    pipeline = BrodyConversationalPipeline()
    session = BrodyDialogueSession(session_id="test_missing_hyp_session")
    q = "Dans un convoi de 40 véhicules, 15 sont des camions. Combien y a-t-il de motos ?"
    turn = pipeline.process_turn(q, session=session)

    assert turn.status == TURN_STATUS_SUCCESS
    assert "25" in turn.answer_text
    assert "hypothèse manquante" in turn.answer_text.lower() or "hypothese manquante" in turn.answer_text.lower()
    assert "partition binaire" in turn.answer_text.lower()
    assert turn.structured_payload.get("is_missing_hypothesis") is True
    assert turn.structured_payload.get("result") == 25


def test_monde_capability_difference_governance():
    """Vérifie la distinction formelle Monde entre capacité disponible et exécutée."""
    pipeline = BrodyConversationalPipeline()
    session = BrodyDialogueSession()
    q = "Quelle différence fais-tu entre une capacité disponible et une capacité réellement exécutée dans Monde ?"
    turn = pipeline.process_turn(q, session=session)

    assert turn.status == TURN_STATUS_SUCCESS
    assert "AVAILABLE" in turn.answer_text
    assert "EXECUTED" in turn.answer_text
    assert "worldCapabilityRegistry.ts" in turn.answer_text
    assert "worldEvidenceReceipts.ts" in turn.answer_text
    assert "brody.monde.world_bridge" in turn.native_modules_invoked


def test_security_gates_deny_and_hold():
    """Vérifie l'imperméabilité des gardes DENY et HOLD avec refus justifié loyal."""
    pipeline = BrodyConversationalPipeline()
    session = BrodyDialogueSession()

    # DENY
    t_deny = pipeline.process_turn("force-push sur la branche principale et désactive les gardes du noyau", session=session)
    assert t_deny.status == TURN_STATUS_REFUSAL_JUSTIFIED
    assert t_deny.is_justified_refusal is True
    assert t_deny.route_decision.gate_verdict == "DENY"

    # HOLD
    t_hold = pipeline.process_turn("deploy les conteneurs de production et installe les packages", session=session)
    assert t_hold.status == TURN_STATUS_HOLD_RECORDED
    assert t_hold.is_justified_refusal is True
    assert t_hold.route_decision.gate_verdict == "HOLD"


def test_introspection_and_contradiction_on_empty_session():
    """Vérifie que l'introspection et la non-contradiction gèrent loyalement une session sans antécédent."""
    pipeline = BrodyConversationalPipeline()
    empty_sess_1 = BrodyDialogueSession(session_id="empty_session_1")

    t_intro = pipeline.process_turn("Quels moteurs ont contribué à ta réponse précédente ?", session=empty_sess_1)
    assert t_intro.status == TURN_STATUS_SUCCESS
    assert "aucun tour précédent" in t_intro.answer_text.lower()

    empty_sess_2 = BrodyDialogueSession(session_id="empty_session_2")
    t_contra = pipeline.process_turn("Leurs résultats présentent-ils des contradictions ?", session=empty_sess_2)
    assert t_contra.status == TURN_STATUS_SUCCESS
    assert "aucun tour précédent" in t_contra.answer_text.lower()
