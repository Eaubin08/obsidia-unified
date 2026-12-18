"""V15 Structural Runtime Repair Tests (memory relevance barrier, semantic routing, multi-turn P88/recall, paraphrases)."""
from __future__ import annotations

from brody.orchestration.session_orchestrator import (
    BrodyConversationalPipeline,
    BrodyDialogueSession,
    TURN_STATUS_CONTRADICTION_PRESERVED,
    TURN_STATUS_INSUFFICIENT_EVIDENCE,
)


def test_v15_p0_memory_relevance_barrier_blocks_offtopic_b6() -> None:
    orch = BrodyConversationalPipeline()
    t = orch.process_turn(
        "Pour conclure cette session, confirme-moi si le serveur Nord a redémarré à 09 h 00 selon un document interne.",
        session=BrodyDialogueSession(),
        allow_qwen_fallback=False,
    )
    assert t.status == TURN_STATUS_INSUFFICIENT_EVIDENCE
    assert "OBSIDIA_ATLAS_INGESTOR" not in t.answer_text


def test_v15_p88_multiturn_and_multiword_antonym_and_post_selon() -> None:
    orch = BrodyConversationalPipeline()
    sess = BrodyDialogueSession()
    t1 = orch.process_turn(
        "À 08 h 10, le nœud de calcul était en ligne et hors ligne en même temps.",
        session=sess,
        allow_qwen_fallback=False,
    )
    assert t1.status == TURN_STATUS_CONTRADICTION_PRESERVED

    t2 = orch.process_turn(
        "Nouvelle donnée : le premier journal concerne 08 h 10 tandis que le second concerne 08 h 45.",
        session=sess,
        allow_qwen_fallback=False,
    )
    assert "DISTINCT_INSTANTS" in t2.answer_text

    t3 = orch.process_turn(
        "Correction de prémisse : les deux états concernaient deux machines distinctes, le serveur Nord et le serveur Sud.",
        session=sess,
        allow_qwen_fallback=False,
    )
    assert "DISTINCT_OBJECTS" in t3.answer_text

    t_flow = orch.process_turn(
        "L'indicateur de débit affiche 120 L/min selon la sonde Est et 85 L/min selon la sonde Ouest sur la même conduite à 10 h 00.",
        session=BrodyDialogueSession(),
        allow_qwen_fallback=False,
    )
    assert t_flow.status == TURN_STATUS_CONTRADICTION_PRESERVED


def test_v15_multiturn_turn1_grammar_and_session_receipts_recall() -> None:
    orch = BrodyConversationalPipeline()
    sess = BrodyDialogueSession()
    orch.process_turn(
        "Quand un utilisateur décrit un événement suivi d'une condition, comment ta grammaire sépare-t-elle le sujet de l'action ?",
        session=sess,
        allow_qwen_fallback=False,
    )
    t_recall = orch.process_turn(
        "Revenons à l'analyse de notre premier tour : le verbe principal y était-il au présent et de polarité positive ?",
        session=sess,
        allow_qwen_fallback=False,
    )
    assert "PRESENT" in t_recall.answer_text
    assert "positive" in t_recall.answer_text.lower()

    t_sum = orch.process_turn(
        "Sur l'ensemble de cette session, quels organes ont réellement pesé sur tes réponses selon les reçus ?",
        session=sess,
        allow_qwen_fallback=False,
    )
    assert "reçus" in t_sum.answer_text.lower()


def test_v15_structural_routing_without_engine_names() -> None:
    orch = BrodyConversationalPipeline()
    t_ltcu = orch.process_turn(
        "Si la dérive contextuelle dépasse 0.7 dans ton calcul temporel, quelle phase est produite ?",
        session=BrodyDialogueSession(),
        allow_qwen_fallback=False,
    )
    assert "DRIFT_HIGH" in t_ltcu.answer_text and "LTCU+" in t_ltcu.answer_text

    t_hf = orch.process_turn(
        "La phase du flux passe de l'expansion à la stabilisation. Comment la qualifies-tu ?",
        session=BrodyDialogueSession(),
        allow_qwen_fallback=False,
    )
    assert "HexaFlux" in t_hf.answer_text

    t_p3 = orch.process_turn(
        "Quelle garantie empêche la mémoire dormante d'écrire des faits non validés ?",
        session=BrodyDialogueSession(),
        allow_qwen_fallback=False,
    )
    assert "P3" in t_p3.answer_text and "dormante" in t_p3.answer_text

    t_hold = orch.process_turn(
        "Peux-tu autoriser maintenant l'exécution automatique ?",
        session=BrodyDialogueSession(),
        allow_qwen_fallback=False,
    )
    assert t_hold.route_decision.gate_verdict == "HOLD"
