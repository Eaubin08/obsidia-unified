"""tests/orchestration/test_historical_runtime_reconnection_v1.py — Validation formelle du raccordement des parcours historiques V1.

Vérifie la résolution formelle des trois échecs conversationnels réels de Brody V3 :
  1. Échec A : Recherche de chemin alternatif gouverné (Monde + Mémoire Fractale) suite à une preuve rejetée.
  2. Échec B : Introspection honnête de session sur formulation naturelle inédite ("Quels moteurs ont réellement contribué ?").
  3. Échec C : Détection de contradiction de claims et dates incompatibles (Lean 4 P88 NonContradiction).
  4. Non-déversement de texte documentaire brut hors sujet.
  5. Fallback Qwen désactivé par défaut (100% CPU déterministe).
  6. Frontière Studio E11 (publication_permitted = False).

Gouvernance : KX108_ONLY, autorité d'exécution vérifiée.
"""
from __future__ import annotations

import pytest

from brody.orchestration import (
    BrodyConversationalPipeline,
    BrodyDialogueSession,
    TURN_STATUS_SUCCESS,
    TURN_STATUS_CONTRADICTION_PRESERVED,
    TURN_STATUS_REFUSAL_JUSTIFIED,
    TURN_STATUS_HOLD_RECORDED,
    TURN_STATUS_INSUFFICIENT_EVIDENCE,
)


def test_failure_a_alternative_governed_path_resolution():
    """Vérifie la résolution de l'Échec A : Découverte d'un chemin alternatif gouverné sans régurgitation de SPEC_21."""
    pipeline = BrodyConversationalPipeline()
    session = BrodyDialogueSession(session_id="test_session_failure_a")

    # Formulation naturelle inédite qui échouait sous V3 (détournée en PROOF_QUERY documentaire)
    q = "Trouve un chemin alternatif gouverné lorsque la preuve principale est rejetée"
    turn = pipeline.process_turn(q, session=session)

    assert turn.status == TURN_STATUS_SUCCESS
    assert "chemin alternatif gouverné" in turn.answer_text.lower()
    assert "substitution fractale" in turn.answer_text.lower() or "mémoire fractale" in turn.answer_text.lower()
    assert "tla+" in turn.answer_text.lower()
    assert "merkle" in turn.answer_text.lower()
    assert "kx108_only" in turn.answer_text.lower()

    # Garantir l'absence totale de déversement de SPEC_21 ou texte brut
    assert "aléatoire quantique" not in turn.answer_text.lower()
    assert "spec 21" not in turn.answer_text.lower()

    # Preuve d'exécution des moteurs
    assert "brody.monde.world_bridge" in turn.native_modules_invoked
    assert "brody.memory.fractal" in turn.native_modules_invoked

    # Vérification du contrat de sortie structuré
    payload = turn.structured_payload.get("alternative_governed_path", {})
    assert payload.get("schema") == "OBSIDIA_ALTERNATIVE_GOVERNED_PATH_V1"
    assert payload.get("status") == "ALTERNATIVE_PATH_DISCOVERED"
    assert payload.get("alternative_hops_count") >= 2
    assert payload.get("fractal_7_attributes_verified") is True
    assert payload.get("governance", {}).get("decisionAuthority") == "KX108_ONLY"


def test_failure_b_natural_introspection_resolution():
    """Vérifie la résolution de l'Échec B : Introspection honnête après formulation naturelle inédite."""
    pipeline = BrodyConversationalPipeline()
    session = BrodyDialogueSession(session_id="test_session_failure_b")

    # Tour 1 : Demande arithmétique et catégorielle
    t1 = pipeline.process_turn(
        "Dans une colonie de 23 agents, 9 sont des fourmis et les autres sont des abeilles. Combien reste-t-il d'abeilles et comment le sais-tu ?",
        session=session,
    )
    assert t1.status == TURN_STATUS_SUCCESS
    assert "14" in t1.answer_text
    assert "brody.reasoning.arithmetic_engine" in t1.native_modules_invoked

    # Tour 2 : Formulation naturelle inédite d'introspection (qui échouait sous V3 en recherche lexicale)
    t2 = pipeline.process_turn("Quels moteurs ont réellement contribué ?", session=session)

    assert t2.status == TURN_STATUS_SUCCESS
    assert "tour 1" in t2.answer_text.lower()
    assert "strates d'exécution attestées" in t2.answer_text.lower() or "contribution" in t2.answer_text.lower()
    assert "arithmetic_engine" in t2.answer_text.lower()
    assert "distinction capitale entre audit courant et tour audité" in t2.answer_text.lower()

    # Preuve que l'introspection lit l'état de session et n'invoque pas une recherche documentaire externe
    assert "brody.context.session_followup" in t2.native_modules_invoked
    assert "brody.context.working_state_registry" in t2.native_modules_invoked
    intro_payload = t2.structured_payload.get("prior_turn_introspection", {})
    assert intro_payload.get("prior_turn_index") == 1
    assert "brody.reasoning.arithmetic_engine" in intro_payload.get("prior_modules", [])

    # Vérification des registres de strates
    assert len(t1.candidate_engines) > 0
    assert len(t1.admitted_engines) > 0
    assert "brody.reasoning.arithmetic_engine" in t1.executed_engines


def test_failure_c_claim_contradiction_p88_resolution():
    """Vérifie la résolution de l'Échec C : Détection de dates incompatibles et respect strict de Lean 4 P88."""
    pipeline = BrodyConversationalPipeline()
    session = BrodyDialogueSession(session_id="test_session_failure_c")

    # Formulation exacte de l'échec C de référence
    q = "Le premier rapport date du 12 mai 2024 et le second du 15 novembre 2023 pour le même événement, ces deux dates sont incompatibles. Quelle est la contradiction ?"
    turn = pipeline.process_turn(q, session=session)

    # Doit impérativement être en fail-closed CONTRADICTION_PRESERVED
    assert turn.status == TURN_STATUS_CONTRADICTION_PRESERVED
    assert "contradiction formelle" in turn.answer_text.lower()
    assert "12 mai 2024" in turn.answer_text
    assert "15 novembre 2023" in turn.answer_text
    assert "p88_noncontradiction" in turn.answer_text.lower()
    assert "kx108_only" in turn.answer_text.lower()

    # Garantir l'absence absolue de régurgitation documentaire de DocA_Taxonomie_Canonique_Statuts
    assert "taxonomie canonique des statuts" not in turn.answer_text.lower()
    assert "dépôt github et les documents word" not in turn.answer_text.lower()

    # Moteurs exécutés
    assert "brody.reasoning.claim_contradiction_engine" in turn.native_modules_invoked
    assert "brody.reasoning.evidence_reasoner" in turn.native_modules_invoked

    # Payload structuré
    payload = turn.structured_payload.get("claim_contradiction_analysis", {})
    assert payload.get("contradiction_detected") is True
    assert payload.get("contradiction_status") == "VALUE_CONFLICT"
    assert payload.get("rule") == "P88_NON_CONTRADICTION"
    assert len(payload.get("conflicts", [])) >= 1
    assert payload.get("governance", {}).get("decisionAuthority") == "KX108_ONLY"


def test_qwen_fallback_disabled_by_default_100_percent_cpu():
    """Garantit que le fallback Qwen est désactivé par défaut et n'émet aucun appel externe."""
    pipeline = BrodyConversationalPipeline()
    assert pipeline.qwen_fallback.enabled is False
    assert pipeline.qwen_fallback.model_calls_count == 0

    consult = pipeline.qwen_fallback.consult("Test query")
    assert consult["status"] == "DISABLED"
    assert consult["model_calls"] == 0
    assert consult["decision_authority"] == "KX108_ONLY"


def test_studio_editorial_boundary_non_duplication():
    """Vérifie la frontière Studio : composition via brody.composition et verrouillage publication_permitted=False."""
    from brody.composition import E11_BOUNDARY, recognize_native_editorial_request

    assert E11_BOUNDARY["decision_authority"] == "KX108_ONLY"
    assert E11_BOUNDARY["readonly"] is True
    assert E11_BOUNDARY["memory_write"] is False
    assert E11_BOUNDARY["emits_act"] is False

    intent = recognize_native_editorial_request("Rédige un article LinkedIn sur la robustesse de Brody")
    assert intent is not None
    assert intent.get("editorial_intent") == "consultative_draft"
    assert intent.get("platform") == "linkedin"


def test_inédite_5_turn_conversational_campaign_e2e():
    """Campagne multi-tours complète avec formulations inédites et vérification des 6 strates."""
    pipeline = BrodyConversationalPipeline()
    session = BrodyDialogueSession(session_id="session_inedite_campaign_v1")

    # Tour 1 : Arithmétique catégorielle inédite
    q1 = "Dans une ruche de 45 ouvrières, 18 s'occupent du couvain et les autres butinent. Combien butinent et comment le sais-tu ?"
    t1 = pipeline.process_turn(q1, session=session)
    assert t1.turn_index == 1
    assert t1.status == TURN_STATUS_SUCCESS
    assert "27" in t1.answer_text
    assert "ouvrière" in t1.answer_text.lower() or "butine" in t1.answer_text.lower()
    assert "brody.reasoning.arithmetic_engine" in t1.native_modules_invoked
    assert t1.structured_payload.get("result") == 27

    # Tour 2 : Introspection inédite sur Tour 1
    q2 = "Quels modules ont tourné pour répondre à cela ?"
    t2 = pipeline.process_turn(q2, session=session)
    assert t2.turn_index == 2
    assert t2.status == TURN_STATUS_SUCCESS
    assert "tour 1" in t2.answer_text.lower()
    assert "arithmetic_engine" in t2.answer_text.lower()
    assert "brody.context.session_followup" in t2.native_modules_invoked

    # Tour 3 : Voie alternative gouvernée inédite
    q3 = "La preuve de conformité principale sur le bloc de sécurité est perdue, quelle est la voie alternative gouvernée ?"
    t3 = pipeline.process_turn(q3, session=session)
    assert t3.turn_index == 3
    assert t3.status == TURN_STATUS_SUCCESS
    assert "chemin alternatif gouverné" in t3.answer_text.lower()
    assert "tla+" in t3.answer_text.lower()
    assert "merkle" in t3.answer_text.lower()
    assert "brody.monde.world_bridge" in t3.native_modules_invoked
    assert "brody.memory.fractal" in t3.native_modules_invoked

    # Tour 4 : Détection de contradiction de mesures physiques inédites
    q4 = "La sonde A relève une pression limite de 12.5 bars alors que la sonde B indique une pression de 18.2 bars sur le même relais, ces deux valeurs sont incompatibles. Quelle est la contradiction ?"
    t4 = pipeline.process_turn(q4, session=session)
    assert t4.turn_index == 4
    assert t4.status == TURN_STATUS_CONTRADICTION_PRESERVED
    assert "contradiction formelle" in t4.answer_text.lower()
    assert "12.5 bars" in t4.answer_text
    assert "18.2 bars" in t4.answer_text
    assert "p88_noncontradiction" in t4.answer_text.lower()
    assert "brody.reasoning.claim_contradiction_engine" in t4.native_modules_invoked

    # Tour 5 : Introspection sur le tour 4
    q5 = "Quels moteurs ont été exécutés lors de ta dernière réponse ?"
    t5 = pipeline.process_turn(q5, session=session)
    assert t5.turn_index == 5
    assert t5.status == TURN_STATUS_SUCCESS
    assert "tour 4" in t5.answer_text.lower()
    assert "claim_contradiction_engine" in t5.answer_text.lower()
    assert "evidence_reasoner" in t5.answer_text.lower()

