"""Tests for Brody Historical Recovery R1 (cognitive continuity) + R2 (native response construction)."""
from __future__ import annotations

from fastapi.testclient import TestClient

from brody.api_server import app
from brody.cognition.action_meaning_validator import validate_action_meaning
from brody.cognition.final_sense_halo import build_final_sense_halo
from brody.composition.true_voice_epistemic import (
    build_brody_full_context,
    format_epistemic_qualification_fr,
    format_exploited_sources_fr,
)
from brody.context.session_followup import resolve_session_followup
from brody.orchestration import BrodyConversationalPipeline, BrodyDialogueSession
from brody.orchestration.session_orchestrator import RouteDecision, TurnRecord


def test_c277_final_sense_halo_and_c278_action_meaning_validator():
    halo = build_final_sense_halo(
        calibration_context={
            "pre_reasoning": {"stage": "C265_C274", "unknowns": ["ambiguous_ref"], "contradictions": [], "readiness": "READY_WITH_UNCERTAINTY"},
            "pre_response": {"stage": "C275", "calibration_flags": ["PRESERVE_UNCERTAINTY"], "response_readiness": "READY_WITH_UNCERTAINTY"},
            "pre_action": {"stage": "C276", "unresolved_symbols": [], "action_candidate_readiness": "REQUIRES_REVIEW"},
        },
        symbolic_context={"intent": "explain_architecture", "source_objective": "Explain Obsidia"},
    )
    assert halo["status"] == "C277_FINAL_SENSE_HALO_PASS"
    assert halo["stage"] == "C277"
    assert halo["node_signal"] == "FINAL_SENSE_WITH_UNCERTAINTY"
    assert halo["decision_authority"] == "KX108_ONLY"
    assert halo["readonly"] is True
    assert halo["emits_act"] is False

    meaning = validate_action_meaning(
        calibration_context={"final_sense_halo": halo, "action_projection": None},
        symbolic_context={"intent": "explain_architecture", "source_objective": "Explain Obsidia"},
    )
    assert meaning["status"] == "C278_ACTION_MEANING_VALIDATOR_PASS"
    assert meaning["stage"] == "C278"
    assert meaning["node_signal"] == "NO_ACTION_MEANING_TO_VALIDATE"
    assert meaning["decision_authority"] == "KX108_ONLY"
    assert meaning["memory_write"] is False


def test_true_voice_epistemic_formatting_and_full_context():
    items = [
        {
            "id": "DOC-1",
            "title": "Architecture 5 OS",
            "source_ref": "obsidia://docs/five_os",
            "excerpt": "Les 5 OS structurent le noyau deterministe et la memoire cognitive.",
        }
    ]
    sources = format_exploited_sources_fr(items)
    joined_sources = "\n".join(sources)
    assert "Sources récupérées et exploitées" in joined_sources
    assert "[DOC-1] Architecture 5 OS" in joined_sources
    assert "obsidia://docs/five_os" in joined_sources

    epistemic = format_epistemic_qualification_fr(
        {"unknowns": ["detail_non_specifie"], "state": []},
        None,
        items,
        1,
        "FIVE_OS",
        "Explique les 5 OS",
    )
    joined_epi = "\n".join(epistemic)
    assert "KNOWN" in joined_epi
    assert "B7" in joined_epi
    assert "SENS" in joined_epi

    full_ctx = build_brody_full_context(
        "Explique les 5 OS",
        session_id="test_r1",
        turn_index=1,
        native_memory_active=True,
        selected_items_count=1,
    )
    assert full_ctx["status"] == "BRODY_FULL_RUNTIME_RECONNECT_PASS"
    assert full_ctx["decision_authority"] == "KX108_ONLY"
    assert full_ctx["contextual_material_status"] == "HAS_PROJECT_MEMORY"


def test_session_followup_short_anaphora_propagation():
    prior_turn = TurnRecord(
        turn_index=1,
        query="Explique le Reverse OS d'Obsidia.",
        route_decision=RouteDecision(
            route_id="route_test_1",
            raw_query="Explique le Reverse OS d'Obsidia.",
            normalized_query="explique le reverse os d'obsidia.",
            route_class="CANONICAL",
            canonical_topic="REVERSE_OS",
            intent_type="EXPLANATION",
            target_layer="CONCEPTUAL",
            gate_verdict="GATE_ALLOW",
            gate_reason="canonical_match",
            inference_level=0,
        ),
        answer_text="Reverse OS projette les invariants.",
        status="SUCCESS",
        native_modules_invoked=["brody.ir.reverse_os"],
        structured_payload={"canonical_topic": "REVERSE_OS"},
    )
    res = resolve_session_followup("Et ses contraintes principales ?", [prior_turn])
    assert res["is_followup"] is True
    assert res["followup_type"] == "ANAPHORA_RESOLVED"
    assert res["anaphoric_reference"] == "ses"
    assert "reverse os" in res["propagated_query_terms"].lower()


def test_pipeline_r1_r2_integration_and_honest_unknown():
    pipeline = BrodyConversationalPipeline()
    session = BrodyDialogueSession(session_id="test_r1_r2_pipeline")

    t1 = pipeline.process_turn("Explique l'architecture native de Brody.", session=session)
    assert t1.status == "SUCCESS"
    assert "brody.cognition.final_sense_halo" in t1.native_modules_invoked
    assert "brody.cognition.action_meaning_validator" in t1.native_modules_invoked
    assert (t1.structured_payload or {}).get("final_sense_halo", {}).get("status") == "C277_FINAL_SENSE_HALO_PASS"
    assert (t1.structured_payload or {}).get("action_meaning_validator", {}).get("status") == "C278_ACTION_MEANING_VALIDATOR_PASS"

    t_unknown = pipeline.process_turn(
        "Quelle est la couleur du chapeau de Napoleon sur Jupiter en 3042 ?",
        session=session,
    )
    assert t_unknown.status == "INSUFFICIENT_EVIDENCE"


def test_api_chat_exposes_memory_response_chain_snapshot_and_c277_c278():
    client = TestClient(app)
    resp = client.post(
        "/api/brody/chat",
        json={"message": "Explique les 5 OS d'Obsidia.", "session_id": "test_api_r1_r2"},
    )
    assert resp.status_code == 200
    data = resp.json()
    assert data["decision_authority"] == "KX108_ONLY"
    mrc = data.get("memory_response_chain_snapshot") or {}
    assert mrc.get("source_mode") in ("OBSIDIA_NATIVE_MEMORY", "MEMORY_NOT_REQUIRED")
    assert mrc.get("source_mode") != "UNKNOWN"
    assert (data.get("true_voice_snapshot") or {}).get("c277_status") == "C277_FINAL_SENSE_HALO_PASS"
    assert (data.get("true_voice_snapshot") or {}).get("c278_status") == "C278_ACTION_MEANING_VALIDATOR_PASS"
    assert (data.get("authority_snapshot") or {}).get("decision_authority") == "KX108_ONLY"
    assert (data.get("brody_full_context") or {}).get("status") == "BRODY_FULL_RUNTIME_RECONNECT_PASS"
    rcj = (data.get("structured_signals") or {}).get("real_cognitive_join") or {}
    assert rcj.get("c277_final_sense_halo_status") == "C277_FINAL_SENSE_HALO_PASS"
    assert rcj.get("c278_action_meaning_status") == "C278_ACTION_MEANING_VALIDATOR_PASS"
