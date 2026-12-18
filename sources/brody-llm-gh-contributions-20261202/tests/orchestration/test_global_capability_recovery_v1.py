"""Tests de récupération et raccordement global des capacités Brody (V1)."""
from __future__ import annotations

from fastapi.testclient import TestClient

from brody.api_server import app
from brody.ir import compile_os_trad_ir, project as project_reverse_os
from brody.monde.world_bridge import MondeWorldBridge
from brody.orchestration import BrodyConversationalPipeline, BrodyDialogueSession
from brody.reasoning.sigma_readonly_signal import build_sigma_readonly_signal


def test_os_trad_ir_readonly_and_intent() -> None:
    ir = compile_os_trad_ir("Explique-moi le Reverse OS sans action.")
    assert ir["language"] == "fr"
    assert ir["intent"] == "question"
    assert "action_request" not in ir["risk_flags"]
    assert ir["boundary"]["decision_authority"] == "KX108_ONLY"
    assert ir["boundary"]["readonly"] is True


def test_reverse_os_project_contract() -> None:
    proj = project_reverse_os(
        {
            "agent_name": "BRODY_CONVERGENCE",
            "reason_code": "NATIVE_ANSWER",
            "merkle_root": "rcpt_1234",
            "verdict": "ALLOW",
            "tree_vector": {"MEMOIRE": 0.9, "LOGIQUE": 0.7},
        }
    )
    assert proj["qui"] == "BRODY_CONVERGENCE"
    assert proj["pourquoi"] == "NATIVE_ANSWER"
    assert proj["non_decision"] is True
    assert proj["dominant_trees"][0][0] == "MEMOIRE"


def test_sigma_readonly_signal_contract() -> None:
    sig = build_sigma_readonly_signal(
        signal_id="sig_test_1",
        contradictions=["C1"],
        proof_status="VERIFIED",
        missing_context=[],
    )
    assert sig.readonly is True
    assert sig.can_decide is False
    assert sig.decision_authority == "KX108_ONLY"
    assert sig.contradictions == ["C1"]


def test_monde_discover_capabilities() -> None:
    bridge = MondeWorldBridge()
    caps = bridge.discover_capabilities()
    assert caps["schema"] == "OBSIDIA_CAPABILITY_REGISTRY_V0"
    assert caps["records_count"] > 0
    assert caps["governance"]["decisionAuthority"] == "KX108_ONLY"


def test_pipeline_wires_recovered_modules_and_ars_ard() -> None:
    pipeline = BrodyConversationalPipeline()
    session = BrodyDialogueSession(session_id="test_recovery_session")

    t1 = pipeline.process_turn("Combien font 125 multiplié par 48 ?", session=session)
    assert "6000" in t1.answer_text
    assert "brody.ir.os_trad_ir" in t1.native_modules_invoked
    assert "brody.ir.reverse_os" in t1.native_modules_invoked
    assert "brody.memory.srl" in t1.native_modules_invoked
    assert "brody.reasoning.sigma_readonly_signal" in t1.native_modules_invoked
    assert "brody.monde.capability_registry" in t1.native_modules_invoked
    assert t1.structured_payload is not None
    assert "os_trad_ir" in t1.structured_payload
    assert "reverse_os_projection" in t1.structured_payload
    assert "sigma_readonly_signal" in t1.structured_payload
    assert t1.structured_payload["reverse_os_projection"]["non_decision"] is True

    # Tour 2 : doit activer ars_ard
    t2 = pipeline.process_turn("De quoi avons-nous parlé au tour précédent ?", session=session)
    assert "brody.memory.ars_ard" in t2.native_modules_invoked
    assert t2.structured_payload is not None
    assert t2.structured_payload.get("ars_ard_active") is True


def test_api_capabilities_and_chat_recovered_signals() -> None:
    client = TestClient(app)
    cap_resp = client.get("/api/capabilities")
    assert cap_resp.status_code == 200
    cap_data = cap_resp.json()
    assert cap_data["decision_authority"] == "KX108_ONLY"
    assert cap_data["monde_capability_registry"]["records_count"] > 0

    chat_resp = client.post(
        "/api/brody/chat",
        json={"message": "Combien font 14 multiplié par 6 ?", "session_id": "api_rec_1"},
    )
    assert chat_resp.status_code == 200
    chat_data = chat_resp.json()
    assert "84" in chat_data["answer_text"]
    assert "brody.ir.os_trad_ir" in chat_data["native_modules_invoked"]
    assert "brody.ir.reverse_os" in chat_data["native_modules_invoked"]
    assert chat_data["structured_signals"]["reverse_os_projection"]["non_decision"] is True
