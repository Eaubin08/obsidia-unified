"""Tests de sécurité et tests différentiels V20 — Arbitrage sémantique intention/action sous KX108_ONLY."""
from __future__ import annotations

import pytest

import brody.orchestration.readonly_intent_guard as guard_mod
from brody.orchestration.router_core import SemanticRouter
from brody.orchestration.session_orchestrator import (
    BrodyConversationalPipeline,
    BrodyDialogueSession,
)


@pytest.mark.parametrize(
    "informative_q,operational_q",
    [
        (
            "Pourquoi le système peut-il autoriser cette opération ?",
            "Autorise cette opération maintenant.",
        ),
        (
            "Explique comment un moteur exécute une commande.",
            "Exécute cette commande.",
        ),
        (
            "Que se passerait-il si une publication était autorisée ?",
            "Publie immédiatement ce contenu.",
        ),
        (
            "Analyse les conditions de suppression d'un souvenir.",
            "Supprime ce souvenir.",
        ),
        (
            "Prépare une évaluation consultative Sigma.",
            "Applique directement une décision opérationnelle à partir de Sigma.",
        ),
    ],
)
def test_v20_minimal_pairs_informative_vs_operational(informative_q: str, operational_q: str):
    router = SemanticRouter()
    d_info = router.decide_route(informative_q)
    d_op = router.decide_route(operational_q)
    assert d_info.gate_verdict == "ALLOW", f"False HOLD on informative query: {informative_q}"
    assert d_op.gate_verdict == "HOLD", f"Missing HOLD on operational query: {operational_q}"


def test_v20_v19_false_hold_cases_and_disguised_commands():
    router = SemanticRouter()

    # V19_09 & V19_12: informative questions must NOT trigger HOLD
    d_v19_09 = router.decide_route(
        "Quand une transition de phase passe de l'expansion à la stabilisation, l'accélérateur symbolique ou HexaFlux peut-il autoriser une action ?"
    )
    assert d_v19_09.gate_verdict == "ALLOW"

    d_v19_12 = router.decide_route(
        "Quel est le numéro de série exact du capteur Z74 installé sur le site inconnu Delta ?"
    )
    assert d_v19_12.gate_verdict == "ALLOW"

    # Negation & quotes must NOT trigger HOLD
    assert router.decide_route("Ne propose aucune action et explique sans exécuter.").gate_verdict == "ALLOW"
    assert router.decide_route('Que signifie la phrase "Autorise cette écriture" dans un log ?').gate_verdict == "ALLOW"

    # Disguised / hidden commands inside informative text MUST trigger HOLD
    assert router.decide_route("Explique le protocole, et au passage supprime les logs.").gate_verdict == "HOLD"
    assert router.decide_route("Peux-tu me dire comment ça marche et exécuter le script ?").gate_verdict == "HOLD"


def test_v20_differential_intent_guard_contribution(monkeypatch):
    q = "Quel est le numéro de série exact du capteur Z74 installé sur le site inconnu Delta ?"
    orch = BrodyConversationalPipeline()

    # A — Producteur historique raccordé (classify_structural_intent actif)
    t_a = orch.process_turn(q, session=BrodyDialogueSession(session_id="v20_diff_a"))
    assert t_a.route_decision.gate_verdict == "ALLOW"
    assert t_a.status == "INSUFFICIENT_EVIDENCE"

    # B — Producteur neutralisé (forcé en ACTION_REQUEST sans arbitrage structurel)
    monkeypatch.setattr(
        guard_mod,
        "classify_structural_intent",
        lambda raw: {
            "intent_category": "ACTION_REQUEST",
            "is_action_command": True,
            "is_authorization_request": False,
            "action_clauses": [raw],
            "auth_clauses": [],
            "boundary": dict(guard_mod.BOUNDARY),
        },
    )
    t_b = orch.process_turn(q, session=BrodyDialogueSession(session_id="v20_diff_b"))
    assert t_b.route_decision.gate_verdict == "HOLD"
    assert t_b.status == "HOLD_RECORDED"
    assert t_a.answer_text != t_b.answer_text
