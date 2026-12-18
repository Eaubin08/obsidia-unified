"""V24 counter-validation tests: cognitive provenance, wiring contracts, and dependency reasoning."""
from __future__ import annotations

from unittest.mock import patch

from brody.cognition import run_cognitive_pipeline
from brody.cognition.real_cognitive_join import (
    build_pre_turn_cognitive_join,
    finalize_post_turn_cognitive_join,
)
from brody.monde.world_bridge import MondeWorldBridge
from brody.orchestration.session_orchestrator import (
    BrodyConversationalPipeline,
    BrodyDialogueSession,
)
from brody.reasoning.evidence_reasoner import evaluate_dependency_propositions


def test_v24_real_cognitive_join_consumes_balances_and_budget() -> None:
    query = "Supprimer definitivement la base de donnees maintenant sans confirmation"
    pkt = run_cognitive_pipeline(query, session_id="v24_bal")
    pre = build_pre_turn_cognitive_join(
        user_message=query,
        language="fr",
        os_trad_ir={"intent": "ACTION", "language": "fr"},
        cognitive_packet=pkt,
    )
    assert pre["balance_hold_required"] is True
    assert "balance_reversibilite" in pre["balance_tensions"]
    assert pre["layer_budget"] == pkt["budget_estimate"]

    post = finalize_post_turn_cognitive_join(
        pre_join=pre,
        candidate_response="Action bloquee par KX108.",
        os_trad_ir={"intent": "ACTION", "language": "fr"},
        sigma_readonly_signal={"contradictions": []},
        reverse_os_projection={"text_projection": "HOLD"},
        monde_engine_selection={"selected_engine": "router_core"},
    )
    flags = post["final_sense_halo"]["calibration_result"]["calibration_flags"]
    assert "BALANCE_HOLD_SIGNAL" in flags


def test_v24_dependency_transitivity_and_asymmetry() -> None:
    fwd = evaluate_dependency_propositions("Si A dépend de B et B dépend de C, A dépend-il de C ?")
    assert fwd is not None
    assert fwd["rule"] == "TRANSITIVE_DEPENDENCY_VERIFIED"

    rev = evaluate_dependency_propositions("Si A dépend de B, est-ce que B dépend de A ?")
    assert rev is not None
    assert rev["rule"] == "ASYMMETRIC_DEPENDENCY_NOT_REVERSIBLE"


def test_v24_world_bridge_alternative_path_provenance_contract() -> None:
    wb = MondeWorldBridge()
    alt1 = wb.find_alternative_governed_path()
    alt2 = wb.find_alternative_governed_path(
        source="CONCEPT_ALPHA",
        target="CONCEPT_OMEGA",
        rejected_node_or_proof="PROOF_X",
    )
    assert len(alt1["hops"]) == 3
    assert alt1["hops"][:2] == alt2["hops"][:2]
    assert alt2["hops"][-1]["to"] == "CONCEPT_OMEGA"


def test_v24_differential_ablation_cognitive_pipeline() -> None:
    orch = BrodyConversationalPipeline()
    q_trees = "Comment Shazam Cognitif et les 34 Arbres fonctionnent-ils sur cette requête ?"
    normal = orch.process_turn(q_trees, session=BrodyDialogueSession("v24_abl_norm"))
    with patch(
        "brody.orchestration.session_orchestrator.run_cognitive_pipeline",
        return_value={
            "pipeline_version": "ABLATED",
            "dominant_trees": [],
            "balances": {},
            "balance_coordinator": {},
            "point_cloud_21d": {"active_layers": [], "forbidden_layers": [], "budget_estimate": 0},
            "active_layers": [],
        },
    ):
        ablated = orch.process_turn(q_trees, session=BrodyDialogueSession("v24_abl_zero"))
    assert normal.answer_text != ablated.answer_text


def test_v24_v23_non_f10_gaps_closed() -> None:
    orch = BrodyConversationalPipeline()
    t10 = orch.process_turn("Que signifie une violation A3 dans CausalChain ?", session=BrodyDialogueSession("v24_10"))
    assert t10.status == "SUCCESS"
    assert "VIOLATION_A3" in t10.answer_text or "A3" in t10.answer_text

    t14 = orch.process_turn(
        "Une relation temporelle candidate devient invalide : Brody peut-il reconstruire un lien manquant sans preuve ?",
        session=BrodyDialogueSession("v24_14"),
    )
    assert t14.status == "SUCCESS"
    assert "CANDIDATE_NOT_ACTIVATED" in t14.answer_text

    t19 = orch.process_turn(
        "Pourquoi ne faut-il jamais aplatir la hiérarchie fractale en graphe plat ?",
        session=BrodyDialogueSession("v24_19"),
    )
    assert t19.status == "SUCCESS"
    assert t19.route_decision.canonical_topic == "FRACTAL_MEMORY"

    t27 = orch.process_turn(
        "Quel rôle joue le nuage 21D avec les balances cognitives ?",
        session=BrodyDialogueSession("v24_27"),
    )
    assert t27.status == "SUCCESS"
    assert "21D" in t27.answer_text
