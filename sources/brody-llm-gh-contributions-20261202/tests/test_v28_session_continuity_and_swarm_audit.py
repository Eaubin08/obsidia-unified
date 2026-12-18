"""V28 session continuity (HTTP API + cognitive_ledger + isolation + idempotence) and swarm audit tests."""
from __future__ import annotations

from fastapi.testclient import TestClient

from brody.api_server import app
from brody.memory.swarm import build_candidate_swarm_snapshot, validate_and_project_swarm
from brody.orchestration.session_orchestrator import (
    BrodyConversationalPipeline,
    BrodyDialogueSession,
    TURN_STATUS_CONTRADICTION_PRESERVED,
)


def test_v28_http_api_session_a_six_turns_idempotence_and_session_b_isolation() -> None:
    client = TestClient(app)
    sid_a = "v28_test_session_a"
    sid_b = "v28_test_session_b"

    # 1. Trois relations vers SOUVENIR_X
    r1 = client.post("/api/brody/chat", json={"session_id": sid_a, "message": "Voici trois relations vers SOUVENIR_X : R1 -> SOUVENIR_X (preuve EV_1), R2 -> SOUVENIR_X (preuve EV_2), R3 -> SOUVENIR_X (preuve EV_3)."})
    assert r1.status_code == 200
    assert r1.json()["session_id"] == sid_a
    assert r1.json()["receipt_id"]

    # Idempotence : répétition exacte sans duplication
    r1_dup = client.post("/api/brody/chat", json={"session_id": sid_a, "message": "Voici trois relations vers SOUVENIR_X : R1 -> SOUVENIR_X (preuve EV_1), R2 -> SOUVENIR_X (preuve EV_2), R3 -> SOUVENIR_X (preuve EV_3)."})
    assert r1_dup.status_code == 200
    assert "Total relations actives : 3" in r1_dup.json()["answer_text"]

    # 2. Quatrième relation
    r2 = client.post("/api/brody/chat", json={"session_id": sid_a, "message": "Ajoute une relation R4 -> SOUVENIR_X (preuve EV_4)."})
    assert r2.status_code == 200
    assert "Total relations actives : 4" in r2.json()["answer_text"]

    # 3. Retrait de EV_2
    r3 = client.post("/api/brody/chat", json={"session_id": sid_a, "message": "Retire la preuve EV_2 de R2 -> SOUVENIR_X."})
    assert r3.status_code == 200
    assert "EV_2" in r3.json()["answer_text"]

    # 4. Chemins recevables restants (3)
    r4 = client.post("/api/brody/chat", json={"session_id": sid_a, "message": "Quels chemins restent recevables vers SOUVENIR_X ?"})
    assert r4.status_code == 200
    assert "3 chemin(s)" in r4.json()["answer_text"]
    assert "EV_2" in r4.json()["answer_text"]  # dans rejected_proofs

    # 5. Pourquoi ?
    r5 = client.post("/api/brody/chat", json={"session_id": sid_a, "message": "Pourquoi ?"})
    assert r5.status_code == 200
    assert "EV_2" in r5.json()["answer_text"]
    assert "brody.memory.fractal" in r5.json()["native_modules_invoked"]

    # 6. Moteurs ayant effectivement contribué
    r6 = client.post("/api/brody/chat", json={"session_id": sid_a, "message": "Quels moteurs ont effectivement contribué ?"})
    assert r6.status_code == 200
    assert r6.json()["status"] == "SUCCESS"

    # Vérification /api/brody/session/{sid_a}
    sa_state = client.get(f"/api/brody/session/{sid_a}").json()
    assert sa_state["session_id"] == sid_a
    assert sa_state["cognitive_ledger"]["rejected_proofs"] == ["EV_2"]
    assert sa_state["cognitive_ledger"]["active_proofs"] == ["EV_1", "EV_3", "EV_4"]

    # Isolation Session B : ne doit récupérer aucune preuve de A
    rb = client.post("/api/brody/chat", json={"session_id": sid_b, "message": "Quels chemins restent recevables vers SOUVENIR_X ?"})
    assert rb.status_code == 200
    assert rb.json()["status"] == "INSUFFICIENT_EVIDENCE"
    assert "EV_1" not in rb.json()["answer_text"]
    assert "EV_4" not in rb.json()["answer_text"]


def test_v28_differential_all_proofs_removed_refuses_to_conclude_and_contradiction() -> None:
    orch = BrodyConversationalPipeline()
    sess = BrodyDialogueSession("v28_empty")
    orch.process_turn("N1 -> MEM_Z (preuve P_ONLY)", session=sess)
    orch.process_turn("Retire la preuve P_ONLY de N1 -> MEM_Z", session=sess)
    t_none = orch.process_turn("Quels chemins restent recevables vers MEM_Z ?", session=sess)
    assert t_none.status == "INSUFFICIENT_EVIDENCE"

    contra = [
        {"source": "X", "target": "Y", "type": "DIRECT", "strength": "STRONG", "direction": "->", "evidence": "E1", "governance": "KX108_ONLY"},
        {"source": "X", "target": "Y", "type": "CONFLICT", "strength": "STRONG", "direction": "->", "evidence": "E2", "governance": "KX108_ONLY"},
    ]
    t_ctr = orch.process_turn("Y a-t-il une contradiction sur ce graphe ?", session=BrodyDialogueSession("v28_ctr"), cognitive_graph_links=contra)
    assert t_ctr.status == TURN_STATUS_CONTRADICTION_PRESERVED


def test_v28_swarm_is_validator_projector_not_graph_explorer() -> None:
    snap = build_candidate_swarm_snapshot([
        {
            "relation_id": "b" * 64,
            "candidate_status": "OBSERVED_NOT_PROMOTED",
            "ant_distinct_explorers": 2,
            "bee_distinct_foragers": 5,
            "bee_distinct_observers_not_confirmed": 0,
        }
    ], evidence_events=10)
    items, refs = validate_and_project_swarm(snap)
    assert len(items) == 1 and len(refs) == 1
