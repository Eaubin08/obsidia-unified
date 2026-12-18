"""tests/orchestration/test_native_routing_convergence.py — Tests de convergence du routage natif."""
from __future__ import annotations

from brody.orchestration import BrodyConversationalPipeline, BrodyDialogueSession
from brody.orchestration.semantic_query_router import build_semantic_query, build_memory_retrieval_queries
from brody.reasoning.arithmetic_engine import extract_arithmetic_expression, solve_arithmetic_query


def test_verbal_arithmetic_fr_and_en():
    assert extract_arithmetic_expression("Combien font 125 multiplié par 48 ?") == "125 * 48"
    assert extract_arithmetic_expression("What is 144 divided by 12 ?") == "144 / 12"
    assert extract_arithmetic_expression("Calcule 5 au carré") == "5 ** 2"

    res_fr = solve_arithmetic_query("Combien font 125 multiplié par 48 ?")
    assert res_fr.status == "SUCCESS"
    assert "6000" in res_fr.result_text

    res_en = solve_arithmetic_query("What is 144 divided by 12 ?")
    assert res_en.status == "SUCCESS"
    assert "12" in res_en.result_text


def test_historical_semantic_query_router_reused():
    sem = build_semantic_query("Que sais-tu du Reverse OS ?")
    assert sem["is_canonical"] is True
    assert sem["topic"] == "FIVE_OS"
    assert sem["matched_trigger"] == "reverse os"
    candidates = build_memory_retrieval_queries("Que sais-tu du Reverse OS ?")
    assert len(candidates) >= 1


def test_pipeline_handles_reverse_os_and_34_trees_and_verbal_math():
    pipeline = BrodyConversationalPipeline()
    session = BrodyDialogueSession(session_id="test_conv_routing")

    t1 = pipeline.process_turn("Combien font 125 multiplié par 48 ?", session=session)
    assert t1.status == "SUCCESS"
    assert "6000" in t1.answer_text
    assert t1.is_qwen_recourse is False

    t2 = pipeline.process_turn("Que sais-tu du Reverse OS ?", session=session)
    assert t2.status == "SUCCESS"
    assert "brody.orchestration.semantic_query_router" in t2.native_modules_invoked
    assert "brody.composition.local_response_engine" in t2.native_modules_invoked
    assert "Reverse OS" in t2.answer_text or "OS Trad" in t2.answer_text
    assert t2.is_qwen_recourse is False

    t3 = pipeline.process_turn("Explique-moi ce que sont les 34 Arbres cognitifs.", session=session)
    assert t3.status == "SUCCESS"
    assert "brody.cognition.trees.tree_registry" in t3.native_modules_invoked
    assert "brody.composition.local_response_engine" in t3.native_modules_invoked
    assert "34 arbres canoniques" in t3.answer_text
    assert t3.is_qwen_recourse is False

    t4 = pipeline.process_turn("Explain the 34 trees.", session=session, language="en")
    assert t4.status == "SUCCESS"
    assert t4.route_decision.canonical_topic == "34_ARBRES"
    assert t4.is_qwen_recourse is False

    t5 = pipeline.process_turn("Quelle est la capitale de la planète Kepler-186f ?", session=session)
    assert t5.status == "INSUFFICIENT_EVIDENCE"
    assert t5.is_qwen_recourse is False
