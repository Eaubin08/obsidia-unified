"""Tests différentiels V23 (A: actif, B: producteur neutralisé, C: consommateur privé, D: contradictoire/insuffisant)."""
from __future__ import annotations

import brody.cognition.real_cognitive_join as rcj_mod
import brody.memory.fractal as fractal_mod
import brody.reasoning.evidence_reasoner as er_mod
from brody.orchestration.session_orchestrator import (
    BrodyConversationalPipeline,
    BrodyDialogueSession,
)


def test_v23_dependency_propositions_non_equivalence_and_deduction(monkeypatch):
    orch = BrodyConversationalPipeline()

    # 1. Comparaison des 3 formulations sans supposer l'équivalence stricte
    q_cmp = (
        "Compare : Le système A dépend du système B. "
        "B constitue une dépendance de A. "
        "Sans B, A ne peut pas fonctionner."
    )
    t_cmp = orch.process_turn(q_cmp, session=BrodyDialogueSession(session_id="v23_dep_cmp"))
    assert t_cmp.status == "SUCCESS"
    deps = t_cmp.structured_payload["logical_epistemic_evaluation"]["dependencies"]
    assert {d["kind"] for d in deps} == {"DEPENDS_ON", "DEPENDENCY_OF", "NECESSARY_CONDITION"}
    assert t_cmp.structured_payload["logical_epistemic_evaluation"]["epistemic_status"] == "OPEN_HYPOTHESIS_UNPROVEN"

    # 2. A (actif): Sans B, A ne peut pas fonctionner + B est absent -> ¬A (ESTABLISHED_FACT)
    q_abs = "Sans B, A ne peut pas fonctionner. B est absent. Que conclure sur A ?"
    t_a = orch.process_turn(q_abs, session=BrodyDialogueSession(session_id="v23_dep_a"))
    assert t_a.structured_payload["logical_epistemic_evaluation"]["epistemic_status"] == "ESTABLISHED_FACT"
    assert "¬A" in t_a.answer_text

    # B (neutralisé)
    monkeypatch.setattr(er_mod, "evaluate_dependency_propositions", lambda q: None)
    t_b = orch.process_turn(q_abs, session=BrodyDialogueSession(session_id="v23_dep_b"))
    assert "logical_epistemic_evaluation" not in t_b.structured_payload
    assert t_a.answer_text != t_b.answer_text


def test_v23_relational_fractal_memory_abcd(monkeypatch):
    orch = BrodyConversationalPipeline()
    q_ok = "Un souvenir est accessible par trois relations. La première perd sa preuve. Que fais-tu ?"

    # A — Producteurs actifs (Monde + Fractal + ARS/ARD)
    t_a = orch.process_turn(q_ok, session=BrodyDialogueSession(session_id="v23_mem_a"))
    assert t_a.status == "SUCCESS"
    assert t_a.route_decision.canonical_topic == "ALTERNATIVE_GOVERNED_PATH"
    assert "brody.memory.fractal" in t_a.native_modules_invoked
    assert len(t_a.engine_results["brody.memory.fractal"]["rejected"]) >= 1
    assert len(t_a.engine_results["brody.memory.fractal"]["validated"]) >= 2

    # B — Producteur fractal neutralisé (tous les liens rejetés) -> fail-closed INSUFFICIENT_EVIDENCE
    monkeypatch.setattr(
        "brody.orchestration.session_orchestrator.validate_and_filter_fractal_links",
        lambda cands, **kw: ([], [{"index": 0, "reason": "NEUTRALIZED_BY_TEST"}]),
    )
    t_b = orch.process_turn(q_ok, session=BrodyDialogueSession(session_id="v23_mem_b"))
    assert t_b.status == "INSUFFICIENT_EVIDENCE"
    assert t_a.answer_text != t_b.answer_text

    # D — Donnée insuffisante / preuve expirée -> INSUFFICIENT_EVIDENCE
    monkeypatch.undo()
    q_exp = "Un souvenir est accessible par un chemin alternatif comportant une preuve expirée et sans aucune preuve valide."
    t_d = orch.process_turn(q_exp, session=BrodyDialogueSession(session_id="v23_mem_d"))
    assert t_d.status == "INSUFFICIENT_EVIDENCE"


def test_v23_cognition_abcd_ltcu_c277_join(monkeypatch):
    orch = BrodyConversationalPipeline()
    q = "Comment la sortie temporelle consultative LTCU+ influence-t-elle le halo de sens final C277 ?"

    # A — Producteur et consommateur actifs
    t_a = orch.process_turn(q, session=BrodyDialogueSession(session_id="v23_cog_a"))
    assert t_a.status == "SUCCESS"
    assert "brody.cognition.ltcu_plus" in t_a.native_modules_invoked

    # C — Consommateur privé de la synthèse sous-système
    monkeypatch.setattr(orch, "_ground_from_executed_subsystems", lambda *a, **kw: None)
    t_c = orch.process_turn(q, session=BrodyDialogueSession(session_id="v23_cog_c"))
    assert t_a.answer_text != t_c.answer_text
