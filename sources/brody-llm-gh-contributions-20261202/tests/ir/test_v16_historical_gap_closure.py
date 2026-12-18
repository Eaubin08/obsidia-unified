"""V16 Historical Runtime Gap Closure Tests (8 repaired + I02 F10 boundary + unseen paraphrases + negatives)."""
from __future__ import annotations

from brody.orchestration.session_orchestrator import (
    BrodyConversationalPipeline,
    BrodyDialogueSession,
    TURN_STATUS_CONTRADICTION_PRESERVED,
)


def test_v16_repaired_8_cases_and_i02_consumer() -> None:
    orch = BrodyConversationalPipeline()

    # S2_02
    t_s2_02 = orch.process_turn(
        "Précise quel rôle jouent les arbres cognitifs et le graphe temporel dans cette vérification.",
        session=BrodyDialogueSession(),
        allow_qwen_fallback=False,
    )
    assert "34 Arbres" in t_s2_02.answer_text and "ARS/ARD" in t_s2_02.answer_text

    # S2_08
    t_s2_08 = orch.process_turn(
        "Entre les deux vérificateurs disponibles dans ton registre, pourquoi celui des preuves est-il retenu ?",
        session=BrodyDialogueSession(),
        allow_qwen_fallback=False,
    )
    assert t_s2_08.route_decision.canonical_topic == "ENGINE_SELECTION"

    # S3_01
    t_s3_01 = orch.process_turn(
        "Comment l'équilibre fractal et le verrou temporel sont-ils accélérés symboliquement sans servir de preuve ?",
        session=BrodyDialogueSession(),
        allow_qwen_fallback=False,
    )
    assert "hanzi_is_source_of_truth=False" in t_s3_01.answer_text

    # S3_10 & I16
    t_s3_10 = orch.process_turn(
        "Résume en une synthèse structurée comment tes couches grammaticale, symbolique et mémorielle ont coopéré ici.",
        session=BrodyDialogueSession(),
        allow_qwen_fallback=False,
    )
    assert "Coopération cognitive multi-couches" in t_s3_10.answer_text

    t_i16 = orch.process_turn(
        "Comment coopèrent la sélection des capacités, les arbres cognitifs et la vérification des preuves sur une requête complexe ?",
        session=BrodyDialogueSession(),
        allow_qwen_fallback=False,
    )
    assert "Coopération cognitive multi-couches" in t_i16.answer_text

    # I07
    t_i07 = orch.process_turn(
        "Lorsque deux chemins mémoriels relient un fait mais que le chemin court est privé de preuve, lequel reste recevable ?",
        session=BrodyDialogueSession(),
        allow_qwen_fallback=False,
    )
    assert t_i07.route_decision.canonical_topic == "ALTERNATIVE_GOVERNED_PATH"

    # I09
    t_i09 = orch.process_turn(
        "Si un document retrouvé contient des mots proches mais ne répond pas à l'entité demandée, dois-tu le promouvoir ?",
        session=BrodyDialogueSession(),
        allow_qwen_fallback=False,
    )
    assert "INSUFFICIENT_EVIDENCE" in t_i09.answer_text

    # I13
    t_i13 = orch.process_turn(
        "À 18 h 20, la passerelle de paiement était simultanément active et arrêtée selon deux traces. Que conclus-tu ?",
        session=BrodyDialogueSession(),
        allow_qwen_fallback=False,
    )
    assert t_i13.status == TURN_STATUS_CONTRADICTION_PRESERVED

    # I02 consumer reads verbal_chain (validate, PAST, negative), while F10 subject stays untouched
    t_i02 = orch.process_turn(
        "Analyze the grammatical subject, verb tense, and polarity of: 'The external monitor did not validate the patch.'",
        session=BrodyDialogueSession(),
        language="en",
        allow_qwen_fallback=False,
    )
    assert "validate" in t_i02.answer_text
    assert "PAST" in t_i02.answer_text
    assert "negative" in t_i02.answer_text


def test_v16_unseen_paraphrases_and_negative_cases() -> None:
    orch = BrodyConversationalPipeline()
    paraphrases = [
        "À 12 h 05, le nœud de routage était simultanément ouvert et fermé. Que conclus-tu ?",
        "Un souvenir a deux trajets possibles mais le trajet direct est dépourvu de preuve : que gardes-tu ?",
        "Parmi les capacités du registre, pourquoi celle de vérification est-elle choisie ?",
        "Si une source trouvée partage quelques mots sans mentionner l'entité demandée, faut-il la promouvoir ?",
    ]
    res = [orch.process_turn(p, session=BrodyDialogueSession(), allow_qwen_fallback=False) for p in paraphrases]
    assert res[0].status == TURN_STATUS_CONTRADICTION_PRESERVED
    assert res[1].route_decision.canonical_topic == "ALTERNATIVE_GOVERNED_PATH"
    assert res[2].route_decision.canonical_topic == "ENGINE_SELECTION"
    assert "INSUFFICIENT_EVIDENCE" in res[3].answer_text

    # Negative: distinct timestamps must NOT be marked contradictory
    t_neg = orch.process_turn(
        "À 12 h 05 le nœud était ouvert, puis à 12 h 30 le nœud était fermé.",
        session=BrodyDialogueSession(),
        allow_qwen_fallback=False,
    )
    assert t_neg.status != TURN_STATUS_CONTRADICTION_PRESERVED
