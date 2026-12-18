"""V27 end-to-end cognitive cooperation & differential contribution tests (Scenarios A..E)."""
from __future__ import annotations

from unittest.mock import patch

from brody.memory.swarm import build_candidate_swarm_snapshot, validate_and_project_swarm
from brody.monde.world_bridge import MondeWorldBridge
from brody.orchestration.session_orchestrator import (
    BrodyConversationalPipeline,
    BrodyDialogueSession,
    TURN_STATUS_CONTRADICTION_PRESERVED,
)


def _link(src: str, dst: str, link_type: str = "DIRECT", evidence: str = "EV_X") -> dict:
    return {
        "source": src,
        "target": dst,
        "type": link_type,
        "strength": "STRONG",
        "direction": "->",
        "evidence": evidence,
        "governance": "KX108_ONLY",
    }


def test_v27_scenario_a_three_paths_proof_loss_and_shared_vs_independent() -> None:
    wb = MondeWorldBridge()
    # Graphe distinct des exemples pré-indexés
    g3 = [
        _link("MEM_ALPHA", "HUB_1", evidence="EV_IND_1"),
        _link("HUB_1", "CIBLE_FINALE", evidence="EV_SHARED"),
        _link("MEM_ALPHA", "HUB_2", evidence="EV_IND_2"),
        _link("HUB_2", "CIBLE_FINALE", evidence="EV_SHARED"),
        _link("MEM_ALPHA", "HUB_3", evidence="EV_IND_3"),
        _link("HUB_3", "CIBLE_FINALE", evidence="EV_IND_3B"),
    ]
    res3 = wb.find_governed_paths("MEM_ALPHA", "CIBLE_FINALE", links=g3)
    assert res3["paths_count"] == 3
    assert "EV_SHARED" in res3["shared_proofs"]
    assert "EV_IND_1" in res3["independent_proofs"]

    # Suppression d'une preuve sur HUB_2 -> CIBLE_FINALE
    g2 = list(g3)
    g2[3] = _link("HUB_2", "CIBLE_FINALE", evidence="")
    res2 = wb.find_governed_paths("MEM_ALPHA", "CIBLE_FINALE", links=g2)
    assert res2["paths_count"] == 2
    assert res2["pruned_links_count"] == 1

    # Validation différentielle via l'orchestrateur (avec vs sans consommation graphe)
    orch = BrodyConversationalPipeline()
    q = "Quels chemins gouvernés relient MEM_ALPHA et CIBLE_FINALE ?"
    t_with = orch.process_turn(q, session=BrodyDialogueSession("v27_a1"), cognitive_graph_links=g2)
    with patch.object(orch.world_bridge, "find_governed_paths", return_value={"paths": [], "paths_count": 0}):
        t_without = orch.process_turn(q, session=BrodyDialogueSession("v27_a0"), cognitive_graph_links=g2)
    assert "2 chemin(s)" in t_with.answer_text
    assert "EV_IND_1" in t_with.answer_text
    assert "2 chemin(s)" not in t_without.answer_text


def test_v27_scenario_b_contradiction_p88_differential() -> None:
    orch = BrodyConversationalPipeline()
    contra_links = [
        _link("CAPTEUR_T1", "ETAT_ACTIF", link_type="DIRECT", evidence="EV_SRC_1"),
        _link("CAPTEUR_T1", "ETAT_ACTIF", link_type="CONFLICT", evidence="EV_SRC_2"),
    ]
    q = "Y a-t-il des relations contradictoires sur CAPTEUR_T1 ?"
    t_with = orch.process_turn(q, session=BrodyDialogueSession("v27_b1"), cognitive_graph_links=contra_links)
    assert t_with.status == TURN_STATUS_CONTRADICTION_PRESERVED
    assert "brody.reasoning.evidence_reasoner" in t_with.native_modules_invoked
    assert "EV_SRC_1" not in t_with.answer_text or "EV_SRC_2" in t_with.answer_text  # provenance conflictuelle conservée

    with patch.object(orch.world_bridge, "detect_contradictory_relations", return_value={"contradiction_detected": False, "conflicts": []}):
        t_without = orch.process_turn(q, session=BrodyDialogueSession("v27_b0"), cognitive_graph_links=contra_links)
    assert t_without.status != TURN_STATUS_CONTRADICTION_PRESERVED


def test_v27_scenario_c_21d_and_memzum_differential() -> None:
    orch = BrodyConversationalPipeline()
    q = "Quel protocole régit l'architecture de validation interne ?"
    with patch(
        "brody.memory.memzum.evaluate_memzum_activation",
        return_value={"module": "MEMZUM", "memory_required": True, "reason": "MEMORY_REQUIRED_COGNITIVE_SIGNAL", "activation_basis": {"is_adversarial": False}},
    ):
        t_on = orch.process_turn(q, session=BrodyDialogueSession("v27_c1"))
    with patch(
        "brody.memory.memzum.evaluate_memzum_activation",
        return_value={"module": "MEMZUM", "memory_required": False, "reason": "MEMORY_NOT_REQUIRED", "activation_basis": {"is_adversarial": False}},
    ):
        t_off = orch.process_turn(q, session=BrodyDialogueSession("v27_c0"))
    assert t_on.status == "SUCCESS"
    assert t_off.status == "INSUFFICIENT_EVIDENCE"


def test_v27_scenario_d_swarm_distinct_counts_no_averaging() -> None:
    snap = build_candidate_swarm_snapshot([
        {
            "relation_id": "a" * 64,
            "candidate_status": "OBSERVED_NOT_PROMOTED",
            "ant_distinct_explorers": 3,
            "bee_distinct_foragers": 4,
            "bee_distinct_observers_not_confirmed": 1,
        }
    ], evidence_events=10)
    items, refs = validate_and_project_swarm(snap)
    assert len(items) == 1 and len(refs) == 1
    assert ":3:4:1" in items[0]


def test_v27_scenario_e_five_turn_cognitive_continuity() -> None:
    orch = BrodyConversationalPipeline()
    sess = BrodyDialogueSession("v27_e_5turns")

    g_t1 = [_link("NOEUD_1", "NOEUD_2", evidence="EV_INIT_1"), _link("NOEUD_2", "NOEUD_3", evidence="EV_INIT_2")]
    g_t2 = g_t1 + [_link("NOEUD_1", "NOEUD_3", evidence="EV_NEW_3")]
    g_t3 = [_link("NOEUD_1", "NOEUD_2", evidence="EV_INIT_1"), _link("NOEUD_2", "NOEUD_3", evidence=""), _link("NOEUD_1", "NOEUD_3", evidence="EV_NEW_3")]

    t1 = orch.process_turn("Quels chemins relient NOEUD_1 et NOEUD_3 ?", session=sess, cognitive_graph_links=g_t1)
    t2 = orch.process_turn("Quels chemins relient NOEUD_1 et NOEUD_3 avec la nouvelle preuve ?", session=sess, cognitive_graph_links=g_t2)
    t3 = orch.process_turn("Quels chemins relient NOEUD_1 et NOEUD_3 après retrait de preuve ?", session=sess, cognitive_graph_links=g_t3)
    t4 = orch.process_turn("Que reste-t-il établi dans cette session ?", session=sess)
    t5 = orch.process_turn("Quels moteurs ont réellement contribué sur cette session ?", session=sess)

    assert "1 chemin(s)" in t1.answer_text
    assert "2 chemin(s)" in t2.answer_text
    assert "1 chemin(s)" in t3.answer_text
    assert "EV_INIT_1" in t4.answer_text
    assert "EV_NEW_3" in t4.answer_text
    assert "EV_INIT_2" in t4.answer_text  # dans rejected_proofs
    assert "brody.monde.world_bridge" in t3.native_modules_invoked
    assert "brody.memory.fractal" in t3.native_modules_invoked
    assert "brody.memory.memzum" in t5.answer_text
    assert "brody.memory.ars_ard" in t5.answer_text
    assert "brody.cognition.real_cognitive_join" in t5.answer_text
