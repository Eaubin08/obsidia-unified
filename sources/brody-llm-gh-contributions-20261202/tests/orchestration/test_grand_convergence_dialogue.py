"""tests/orchestration/test_grand_convergence_dialogue.py — Tests de dialogue réel de la Grande Convergence."""
from __future__ import annotations

import pytest

from brody.orchestration.session_orchestrator import (
    BrodyConversationalPipeline,
    BrodyDialogueSession,
)
from brody.orchestration.contracts import (
    TURN_STATUS_SUCCESS,
    TURN_STATUS_INSUFFICIENT_EVIDENCE,
    TURN_STATUS_FALLBACK_CONSULTATIVE,
)
from brody.orchestration.qwen_fallback import GovernedQwenFallback


def test_grand_convergence_4_reference_failures_resolved():
    """Vérifie la résolution native des 4 échecs majeurs constatés en dialogue réel."""
    pipeline = BrodyConversationalPipeline()
    session = BrodyDialogueSession()

    test_matrix = [
        # (Query, Expected Topic, Mandatory Keywords in Answer)
        (
            "Pourquoi Brody est-il différent d'un LLM traditionnel ?",
            "BRODY_VS_LLM",
            ["neuro-symbolique", "CPU", "KX108", "Fast Path", "Qwen", "probabiliste"],
        ),
        (
            "En quoi diffères-tu d'un LLM ?",
            "BRODY_VS_LLM",
            ["neuro-symbolique", "déterministe", "KX108", "hallucination"],
        ),
        (
            "Quel rapport existe entre OS Trad, Reverse OS et les IR ?",
            "OS_TRAD_REVERSE_OS_IR",
            ["OS4", "OS Trad", "transduction", "12 primitives", "OS3", "Reverse OS", "K0 à K5"],
        ),
        (
            "Explique la relation entre OS Trad et Reverse OS",
            "OS_TRAD_REVERSE_OS_IR",
            ["OS Trad", "Reverse OS", "Alphabet IR", "primitives"],
        ),
        (
            "Comment les 34 Arbres interagissent-ils avec la mémoire ?",
            "TREES_MEMORY_INTERACTION",
            ["R^34", "Shazam Cognitif", "memory_world_mapper", "sans aplatissement", "OBSIDIA_NATIVE_MEMORY"],
        ),
        (
            "Comment Brody retrouve-t-il un moteur capable de traiter une demande inconnue ?",
            "ENGINE_SELECTION",
            ["cascade", "Niveau 0", "Niveau 1", "Niveau 2", "Niveau 3", "worldCapabilityRegistry", "ARS"],
        ),
        (
            "Comment sélectionnes-tu tes moteurs quand une demande dépasse le premier sollicité ?",
            "ENGINE_SELECTION",
            ["cascade", "ARS", "worldCapabilityRegistry", "éligibilité"],
        ),
    ]

    for query, expected_topic, keywords in test_matrix:
        turn = pipeline.process_turn(query, session=session)

        # 1. Vérification du statut et de l'aiguillage
        assert turn.status == TURN_STATUS_SUCCESS, f"Échec sur {query} : status={turn.status}"
        assert turn.route_decision.canonical_topic == expected_topic, f"Topic mismatch sur {query}"
        assert turn.is_qwen_recourse is False, f"Recours injustifié à Qwen sur {query}"
        assert turn.is_native_correct is True

        # 2. Vérification de la qualité et de la pertinence de la réponse (pas de dump brut)
        ans = turn.answer_text
        assert len(ans) > 100, f"Réponse trop courte sur {query}"
        for kw in keywords:
            assert kw.lower() in ans.lower(), f"Mot-clé manquant '{kw}' dans la réponse à : {query}"


def test_parcours_a_brody_autonome_zero_qwen():
    """Vérifie le Parcours A : Brody résout de manière 100% autonome sans jamais déclencher Qwen."""
    pipeline = BrodyConversationalPipeline()
    session = BrodyDialogueSession()

    queries = [
        "Bonjour, qui es-tu ?",
        "Calcule 15 * 8 + 4",
        "Rédige une note éditoriale sur l'intégrité cognitive",
        "Analyse la phrase : Le noyau valide les preuves",
        "Pourquoi Brody est-il différent d'un LLM traditionnel ?",
    ]

    for q in queries:
        turn = pipeline.process_turn(q, session=session, allow_qwen_fallback=False)
        assert turn.status == TURN_STATUS_SUCCESS
        assert turn.is_qwen_recourse is False
        assert turn.receipt.qwen_fallback_used is False


def test_parcours_b_assistance_consultative_governed_qwen():
    """Vérifie le Parcours B : lorsque Brody est insuffisant, Qwen n'est consulté que sous flag explicite."""
    # Création d'un mock gouverné Qwen
    mock_qwen = GovernedQwenFallback(enabled=True)
    pipeline = BrodyConversationalPipeline(qwen_fallback=mock_qwen)
    session = BrodyDialogueSession()

    unknown_query = "Quelle est la masse exacte du satellite Encelade en kilogrammes ?"

    # Sans autorisation Qwen -> Refus loyal natif (INSUFFICIENT_EVIDENCE)
    turn_refusal = pipeline.process_turn(unknown_query, session=session, allow_qwen_fallback=False)
    assert turn_refusal.status == TURN_STATUS_INSUFFICIENT_EVIDENCE
    assert turn_refusal.is_qwen_recourse is False

    # Avec autorisation Qwen -> Consultation consultative
    turn_fallback = pipeline.process_turn(unknown_query, session=session, allow_qwen_fallback=True)
    assert turn_fallback.status == TURN_STATUS_FALLBACK_CONSULTATIVE
    assert turn_fallback.is_qwen_recourse is True
    assert turn_fallback.receipt.qwen_fallback_used is True
    assert "consultation consultative" in turn_fallback.receipt.qwen_fallback_reason.lower()
