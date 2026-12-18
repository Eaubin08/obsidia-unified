"""V7 tests: Σ_IR 12 primitives round-trip, LTCU+ -> C277, Sigma F63 consultative bridge, honest Hanzi/HexaFlux."""
from __future__ import annotations

from brody.cognition.real_cognitive_join import build_pre_turn_cognitive_join, finalize_post_turn_cognitive_join
from brody.ir.os_trad_ir import (
    SIGMA_IR_12_PRIMITIVES,
    compile_os_trad_ir,
    decode_sigma_ir_to_summary,
    encode_sigma_ir_primitives,
)
from brody.orchestration import BrodyConversationalPipeline, BrodyDialogueSession
from brody.reasoning.sigma_service_bridge import (
    discover_sigma_capabilities,
    request_sigma_consultative_evaluation,
)


def test_sigma_ir_12_primitives_roundtrip_and_invariants():
    assert len(SIGMA_IR_12_PRIMITIVES) == 12
    assert set(SIGMA_IR_12_PRIMITIVES) == {
        "VALUE", "STATE", "READ", "WRITE", "FLOW", "COND",
        "LOOP", "CALL", "RETURN", "EVENT", "TIME", "ERROR",
    }
    ir = compile_os_trad_ir("Si l'état du système change à 14 h, quel moteur solliciter ?", language="fr")
    prims = ir["sigma_ir_primitives"]
    prim_names = [p["primitive"] for p in prims]
    assert prim_names[0] == "EVENT"
    assert prim_names[-1] == "RETURN"
    assert "STATE" in prim_names
    assert "TIME" in prim_names
    assert "CALL" in prim_names
    summary = decode_sigma_ir_to_summary(prims)
    assert summary == ir["sigma_ir_roundtrip_summary"]
    assert "STATE" in summary and "RETURN" in summary


def test_ltcu_plus_and_sigma_ir_flow_into_c277():
    ir = compile_os_trad_ir("Comment LTCU+ préserve-t-il le contexte ?", language="fr")
    ir["ltcu_plus"] = {"phase": "CONTEXT_CONTINUOUS", "context_drift": 0.1, "advisory_only": True, "authorizes": False}
    pre = build_pre_turn_cognitive_join(user_message="test", language="fr", os_trad_ir=ir, cognitive_packet={})
    post = finalize_post_turn_cognitive_join(
        pre_join=pre,
        candidate_response="Ok.",
        os_trad_ir=ir,
        sigma_readonly_signal={"contradictions": [], "missing_context": []},
        reverse_os_projection={"text_projection": "BRODY / NATIVE", "non_decision": True},
        monde_engine_selection={},
    )
    sym = post["final_sense_halo"]["integration_trace"]["symbolic_context"]
    assert sym["sigma_ir_roundtrip_summary"] == ir["sigma_ir_roundtrip_summary"]
    assert sym["ltcu_plus"]["phase"] == "CONTEXT_CONTINUOUS"
    assert post["final_sense_halo"]["decision_authority"] == "KX108_ONLY"


def test_sigma_bridge_unavailable_never_simulates():
    disc = discover_sigma_capabilities(service_url="http://127.0.0.1:59999", timeout_seconds=0.2)
    assert disc["status"] == "SERVICE_UNAVAILABLE"
    assert disc["simulated_evaluation"] is False
    for dom in ("bank", "trading", "ecom", "gps_defense_aviation"):
        ev = request_sigma_consultative_evaluation(dom, service_url="http://127.0.0.1:59999", timeout_seconds=0.2)
        assert ev["status"] == "SERVICE_UNAVAILABLE"
        assert ev["simulated_evaluation"] is False
        assert ev["decision_authority"] == "KX108_ONLY"


def test_honest_hanzi_and_hexaflux_and_sigma_in_pipeline():
    pipeline = BrodyConversationalPipeline()
    session = BrodyDialogueSession("test_v7_honest")

    t_hanzi = pipeline.process_turn("Comment les 50 concepts Hanzi se relient-ils à ton interlangue ?", session=session)
    assert t_hanzi.status == "SUCCESS"
    assert "50 concepts" in t_hanzi.answer_text
    assert "hanzi_is_source_of_truth=False" in t_hanzi.answer_text
    assert "Σ_IR" in t_hanzi.answer_text

    t_hex = pipeline.process_turn("Comment HexaFlux et les 64 hexagrammes sont-ils exploités dans ta cognition ?", session=session)
    assert t_hex.status == "SUCCESS"
    assert "transition" in t_hex.answer_text.lower()
    assert "placeholder" in t_hex.answer_text.lower()
