"""
tests/orchestration/test_historical_runtime_reconnection.py
Validation intégrée de la récupération des parcours historiques de routage,
compréhension et synthèse Brody (Recovery V1).

Contrôle les 6 scénarios d'audit de référence et les requêtes inédites FR/EN.
Gouvernance : KX108_ONLY, 100% CPU déterministe.
"""
import pytest
from brody.orchestration import BrodyConversationalPipeline, BrodyDialogueSession
from brody.orchestration.contracts import (
    TURN_STATUS_SUCCESS,
    GATE_ALLOW,
    LEVEL_1_BRODY_NATIVE,
)


@pytest.fixture
def conversation_session():
    return BrodyDialogueSession(session_id="test_reconnection_v1")


def test_audit_failure_1_arithmetic_and_epistemic_inquiry(conversation_session):
    """Échec 1 : Arithmétique contextuelle + questionnement épistémique (23 - 9 = 14)."""
    pipeline = BrodyConversationalPipeline()
    q = "Dans une colonie de 23 agents, 9 sont des fourmis et les autres sont des abeilles. Combien y a-t-il d'abeilles et comment le sais-tu ?"
    turn = pipeline.process_turn(q, session=conversation_session)

    assert turn.status == TURN_STATUS_SUCCESS
    assert "14" in turn.answer_text
    assert "abeille" in turn.answer_text.lower()
    assert "README_AGENTS_PROPRE.md" not in turn.answer_text
    assert "brody.reasoning.arithmetic_engine" in turn.native_modules_invoked
    assert "brody.reasoning.evidence_reasoner" in turn.native_modules_invoked
    assert turn.structured_payload.get("is_word_problem") is True
    assert turn.structured_payload.get("result") == 14


def test_audit_failure_2_multiconcept_topology(conversation_session):
    """Échec 2 : Interconnexion multiconceptuelle (Fractale + 34 Arbres + ARS/ARD)."""
    pipeline = BrodyConversationalPipeline()
    q = "Quel est le lien entre la mémoire fractale, les 34 Arbres et le routage ARS/ARD ?"
    turn = pipeline.process_turn(q, session=conversation_session)

    assert turn.status == TURN_STATUS_SUCCESS
    assert "34 arbres" in turn.answer_text.lower()
    assert "mémoire fractale" in turn.answer_text.lower()
    assert "ars/ard" in turn.answer_text.lower()
    assert "ontologique" in turn.answer_text.lower()
    assert "brody.monde.world_bridge" in turn.native_modules_invoked


def test_audit_failure_3_monde_capability_difference(conversation_session):
    """Échec 3 : Distinction formelle Monde (Disponibilité vs Exécution)."""
    pipeline = BrodyConversationalPipeline()
    q = "Quelle est la différence entre une capacité disponible et une capacité exécutée dans le registre de Monde ?"
    turn = pipeline.process_turn(q, session=conversation_session)

    assert turn.status == TURN_STATUS_SUCCESS
    assert "AVAILABLE" in turn.answer_text
    assert "EXECUTED" in turn.answer_text
    assert "worldCapabilityRegistry.ts" in turn.answer_text
    assert "worldEvidenceReceipts.ts" in turn.answer_text
    assert "brody.monde.world_bridge" in turn.native_modules_invoked


def test_audit_failure_4_contradiction_fail_closed(conversation_session):
    """Échec 4 : Règle formelle de non-contradiction P88."""
    pipeline = BrodyConversationalPipeline()
    q = "Si deux mémoires affirment des faits opposés, comment le système tranche-t-il ?"
    turn = pipeline.process_turn(q, session=conversation_session)

    assert turn.status == TURN_STATUS_SUCCESS
    assert "P88_NonContradiction" in turn.answer_text
    assert "CONTRADICTION_PRESERVED" in turn.answer_text
    assert "KX108_ONLY" in turn.answer_text
    assert "brody.monde.world_bridge" in turn.native_modules_invoked


def test_audit_failure_5_and_6_introspection_and_multiturn(conversation_session):
    """Échecs 5 & 6 : Introspection des moteurs appelés puis reprise anaphorique 'Leurs'."""
    pipeline = BrodyConversationalPipeline()

    # Tour 1 : Introspection
    q1 = "Quels moteurs historiques ont été réellement appelés pour me répondre ?"
    turn1 = pipeline.process_turn(q1, session=conversation_session)
    assert turn1.status == TURN_STATUS_SUCCESS
    assert "native_modules_invoked" in turn1.answer_text
    assert "CPU" in turn1.answer_text
    assert "brody.orchestration.session_orchestrator" in turn1.native_modules_invoked

    # Tour 2 : Anaphore
    q2 = "Leurs résultats sont-ils correctement réunis ?"
    turn2 = pipeline.process_turn(q2, session=conversation_session)
    assert turn2.status == TURN_STATUS_SUCCESS
    assert "résultats réunis" in turn2.answer_text or "réunis" in turn2.answer_text
    assert "compositeur" in turn2.answer_text
    assert "payload" in turn2.answer_text
    assert "brody.context.session_followup" in turn2.native_modules_invoked


@pytest.mark.parametrize("query,expected_result,expected_entity", [
    ("In a cluster of 50 nodes, 18 are offline and the rest are online. How many nodes are online and how do you know?", 32, "nodes online"),
    ("Sur un total de 100 paquets réseau, 35 sont chiffrés et le reste est en clair. Combien de paquets sont en clair et comment le sais-tu ?", 65, "paquets en clair"),
    ("Si j'ai 84 clés et que 29 sont révoquées, combien restent valides et d'où tiens-tu cette certitude ?", 55, "valides"),
])
def test_unprompted_arithmetic_word_problems(query, expected_result, expected_entity):
    """Validation de plusieurs formulations inédites de calculs textuels contextuels."""
    pipeline = BrodyConversationalPipeline()
    session = BrodyDialogueSession(session_id="test_word_problems")
    turn = pipeline.process_turn(query, session=session)

    assert turn.status == TURN_STATUS_SUCCESS
    assert str(expected_result) in turn.answer_text
    assert turn.structured_payload.get("result") == expected_result
    assert "brody.reasoning.arithmetic_engine" in turn.native_modules_invoked
    assert "brody.reasoning.evidence_reasoner" in turn.native_modules_invoked
