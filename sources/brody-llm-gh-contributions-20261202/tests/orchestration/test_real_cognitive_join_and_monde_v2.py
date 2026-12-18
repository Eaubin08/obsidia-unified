"""Tests du raccordement Real Cognitive Join C1, calibrateurs C265-C276, Monde dynamique et interfaces Studio/JarJar."""
from __future__ import annotations

from fastapi.testclient import TestClient

from brody.api_server import app
from brody.cognition.pre_action_calibrator import calibrate_pre_action
from brody.cognition.pre_reasoning_calibrator import calibrate_pre_reasoning
from brody.cognition.pre_response_calibrator import calibrate_pre_response
from brody.linguistic.lexical_calibrator import (
    calibrate_lexical_knownness,
    calibrate_lexical_with_corpus,
)
from brody.monde.world_bridge import MondeWorldBridge
from brody.orchestration import BrodyConversationalPipeline, BrodyDialogueSession


def test_lexical_and_corpus_calibrator() -> None:
    res = calibrate_lexical_knownness("Explique la mémoire et X108 sans action", language="fr")
    assert res["status"] == "CALIBRATED"
    assert res["decision_authority"] == "KX108_ONLY"
    assert isinstance(res["known_concept_ids"], list)

    res_corpus = calibrate_lexical_with_corpus("Explique la logique du système", language="fr")
    assert res_corpus["status"] == "CALIBRATED"
    assert "corpus_status" in res_corpus


def test_pre_reasoning_response_action_calibrators() -> None:
    lex = calibrate_lexical_with_corpus("Explique le principe X108", language="fr")
    c274 = calibrate_pre_reasoning(
        user_message="Explique le principe X108",
        language="fr",
        lexical_calibration=lex,
        ir_candidate={"intent": "question", "risk_flags": [], "contradictions": []},
    )
    assert c274["status"] == "PRE_REASONING_CALIBRATION_PASS"
    assert c274["stage_order"] == ["C265", "C266", "C273", "C274"]
    assert c274["decision_authority"] == "KX108_ONLY"

    c275 = calibrate_pre_response(
        candidate_response="Le principe X108 reste sous autorité KX108_ONLY.",
        pre_reasoning_calibration=c274,
        language="fr",
    )
    assert c275["status"] == "C275_PRE_RESPONSE_CALIBRATION_PASS"
    assert c275["readonly"] is True

    c276 = calibrate_pre_action(
        ir_candidate={"intent": "question", "risk_flags": [], "contradictions": []},
        pre_reasoning_calibration=c274,
        pre_response_calibration=c275,
    )
    assert c276["status"] == "C276_PRE_ACTION_CALIBRATION_PASS"
    assert c276["execution_authorized"] is False


def test_monde_discovery_used_for_engine_selection() -> None:
    bridge = MondeWorldBridge()
    caps = bridge.discover_capabilities()
    assert caps["records_count"] >= 6
    assert "EXACT_ARITHMETIC" in caps["observed_sources"]
    assert "NATIVE_MEMORY" in caps["observed_sources"]

    sel = bridge.select_engine_for_request("Combien font 12 multiplié par 4 ?", discovered_registry=caps)
    assert sel["monde_registry_consulted"] is True
    assert sel["monde_capability_id"] == "EXACT_ARITHMETIC"
    assert sel["monde_capability_state"] == "OBSERVED_SOURCE"
    assert sel["selected_engine"] == "brody.reasoning.arithmetic_engine"


def test_pipeline_and_api_real_cognitive_join_and_interfaces() -> None:
    pipeline = BrodyConversationalPipeline()
    session = BrodyDialogueSession(session_id="join_v2_test")
    turn = pipeline.process_turn("Combien font 15 multiplié par 3 ?", session=session)
    assert "45" in turn.answer_text
    assert "brody.cognition.real_cognitive_join" in turn.native_modules_invoked
    assert "brody.linguistic.lexical_calibrator" in turn.native_modules_invoked
    assert "brody.cognition.pre_reasoning_calibrator" in turn.native_modules_invoked
    assert "brody.cognition.pre_response_calibrator" in turn.native_modules_invoked
    assert "brody.cognition.pre_action_calibrator" in turn.native_modules_invoked
    assert "brody.monde.engine_selector" in turn.native_modules_invoked
    assert turn.structured_payload is not None
    assert turn.structured_payload["real_cognitive_join"]["version"] == "REAL_COGNITIVE_JOIN_C1_V1"
    assert turn.structured_payload["monde_engine_selection"]["monde_capability_id"] == "EXACT_ARITHMETIC"

    client = TestClient(app)
    iface = client.get("/api/interfaces/status")
    assert iface.status_code == 200
    assert iface.json()["studio"]["e11_contract_schema"] == "OBSIDIA_STUDIO_E11_CONSUMPTION_V1"
    assert iface.json()["jarjar"]["role"] == "CLIENT_DEVICE_HUD_VOICE"

    chat = client.post(
        "/api/brody/chat",
        json={"message": "Combien font 19 multiplié par 4 ?", "session_id": "join_v2_api"},
    )
    assert chat.status_code == 200
    data = chat.json()
    assert "76" in data["answer_text"]
    assert data["structured_signals"]["real_cognitive_join"]["version"] == "REAL_COGNITIVE_JOIN_C1_V1"
    assert data["structured_signals"]["monde_engine_selection"]["monde_capability_state"] == "OBSERVED_SOURCE"
