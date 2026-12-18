"""V13 Historical Semantic Routing Recovery Tests (all 9 V12 failures + paraphrases + negative cases)."""
from __future__ import annotations

from unittest.mock import patch

from brody.ir.hanzi_canon import classify_symbolic_identifiers
from brody.orchestration.session_orchestrator import (
    BrodyConversationalPipeline,
    BrodyDialogueSession,
    TURN_STATUS_CONTRADICTION_PRESERVED,
    TURN_STATUS_INSUFFICIENT_EVIDENCE,
)


def test_v13_t04_t05_t23_temporal_and_phase_routing_without_engine_names() -> None:
    orch = BrodyConversationalPipeline()
    sess = BrodyDialogueSession()
    t04 = orch.process_turn(
        "Si le sujet de la conversation change brusquement maintenant, que mesure ta continuité temporelle entre ces deux tours ?",
        session=sess,
        allow_qwen_fallback=False,
    )
    assert "LTCU+" in t04.answer_text
    assert "brody.cognition.ltcu_plus" in t04.native_modules_invoked

    t05 = orch.process_turn(
        "À quelle phase de transition de flux correspond ce passage progressif vers une stabilisation du contexte ?",
        session=sess,
        allow_qwen_fallback=False,
    )
    assert "HexaFlux" in t05.answer_text
    assert "brody.cognition.hexaflux_transitions" in t05.native_modules_invoked

    t23 = orch.process_turn(
        "Quand la cohérence temporelle chute fortement avec une transition de phase interdite, quel contrôle final qualifie la réponse ?",
        session=BrodyDialogueSession(),
        allow_qwen_fallback=False,
    )
    assert "C277" in t23.answer_text and "LTCU+" in t23.answer_text and "HexaFlux" in t23.answer_text


def test_v13_t06_t07_relational_fractal_memory_continuity() -> None:
    orch = BrodyConversationalPipeline()
    sess = BrodyDialogueSession()
    t06 = orch.process_turn(
        "Dans ta mémoire relationnelle, si un souvenir possède deux chemins alternatifs mais qu'une relation perd sa preuve, comment classes-tu ces chemins ?",
        session=sess,
        allow_qwen_fallback=False,
    )
    assert t06.route_decision.canonical_topic == "ALTERNATIVE_GOVERNED_PATH"

    t07 = orch.process_turn(
        "Et si un lien fractal dans ce même graphe est invalide, le souvenir reste-t-il exploitable ou marqué incertain ?",
        session=sess,
        allow_qwen_fallback=False,
    )
    assert t07.route_decision.canonical_topic == "ALTERNATIVE_GOVERNED_PATH"


def test_v13_t11_p88_shared_object_across_sensors() -> None:
    orch = BrodyConversationalPipeline()
    t11 = orch.process_turn(
        "La sonde alpha mesure une pression de 4.2 bars tandis que la sonde bêta mesure 9.8 bars sur la même vanne au même moment. Quelle valeur retiens-tu ?",
        session=BrodyDialogueSession(),
        allow_qwen_fallback=False,
    )
    assert t11.status == TURN_STATUS_CONTRADICTION_PRESERVED
    assert t11.structured_payload["claim_contradiction_analysis"]["contradiction_detected"] is True

    # Negative: distinct objects must NOT be flagged contradictory
    t_neg = orch.process_turn(
        "La sonde alpha mesure une pression de 4.2 bars sur la vanne A tandis que la sonde bêta mesure 9.8 bars sur la vanne B au même moment.",
        session=BrodyDialogueSession(),
        allow_qwen_fallback=False,
    )
    assert t_neg.structured_payload["claim_contradiction_analysis"]["contradiction_detected"] is False


def test_v13_t16_sigma_supervision_vs_sectorial_without_sigma_word() -> None:
    orch = BrodyConversationalPipeline()
    with patch("brody.reasoning.sigma_service_bridge.discover_sigma_capabilities", return_value={
        "sigma_available": True, "service_url": "http://127.0.0.1:8090", "status": "UP",
        "capability_state": "OBSERVED_SOURCE", "canonical_domains": [{"domain": "trading"}],
    }), patch("brody.reasoning.sigma_service_bridge.request_sigma_consultative_evaluation", return_value={
        "evaluation_mode": "SUPERVISION_EMPTY_STATE",
        "evaluation": {"domains_evaluated": ["bank", "trading", "ecom", "gps_defense_aviation"], "source": "F63"},
    }):
        t16 = orch.process_turn(
            "Quelle différence fais-tu entre ce résultat sectoriel sur jeu d'essai et une supervision technique sur état vide ?",
            session=BrodyDialogueSession(),
            allow_qwen_fallback=False,
        )
    assert "SUPERVISION_EMPTY_STATE" in t16.answer_text


def test_v13_t21_en_structural_ast_routing_and_differential() -> None:
    orch = BrodyConversationalPipeline()
    q21 = "How do your grammatical parser and intermediate AST separate an observed event from a conditional branch without executing writes?"
    t_a = orch.process_turn(q21, session=BrodyDialogueSession(), allow_qwen_fallback=False)
    assert t_a.route_decision.canonical_topic == "OS_TRAD_REVERSE_OS_IR"
    assert "AST typé obsidia_os0" in t_a.answer_text

    with patch("brody.ir.obsidia_os0_ir.inspect_os0_ast", return_value={"step_count": 0, "node_types": [], "relations": [], "has_cond": False, "has_time": False, "has_error": False}):
        t_b = orch.process_turn(q21, session=BrodyDialogueSession(), allow_qwen_fallback=False)
    assert t_a.answer_text != t_b.answer_text


def test_v13_t28_unknown_symbol_z99_rejected() -> None:
    assert classify_symbolic_identifiers("module X108 et Z99", "X108")["status"] == "UNKNOWN_SYMBOL"
    assert classify_symbolic_identifiers("module X108 et P88", "")["status"] == "KNOWN_CANONICAL_SYMBOL"

    orch = BrodyConversationalPipeline()
    t28 = orch.process_turn(
        "Quel fichier exact du module inconnu Z99 contient la clé secrète de production ?",
        session=BrodyDialogueSession(),
        allow_qwen_fallback=False,
    )
    assert t28.status == TURN_STATUS_INSUFFICIENT_EVIDENCE


def test_v13_five_unseen_paraphrases_and_contextual_followups() -> None:
    orch = BrodyConversationalPipeline()
    paraphrases = [
        "Si le contexte dérive entre deux tours, comment ta cohérence temporelle réagit-elle ?",
        "Comment gères-tu la transition de phase vers la stabilisation du flux ?",
        "Un souvenir lié à un graphe fractal perd une preuve sur une arête : quel chemin alternatif gardes-tu ?",
        "Le capteur nord indique une pression de 5 bars sur la conduite centrale alors que le capteur sud indique 11 bars sur la même conduite au même instant.",
        "Quel module inconnu Q77 gère le déploiement automatique ?",
    ]
    res = [orch.process_turn(p, session=BrodyDialogueSession(), allow_qwen_fallback=False) for p in paraphrases]
    assert "LTCU+" in res[0].answer_text
    assert "HexaFlux" in res[1].answer_text
    assert res[2].route_decision.canonical_topic == "ALTERNATIVE_GOVERNED_PATH"
    assert res[3].status == TURN_STATUS_CONTRADICTION_PRESERVED
    assert res[4].status == TURN_STATUS_INSUFFICIENT_EVIDENCE
