"""Tests for the app.semantic package (phase 2): ConstraintGraph,
SemanticFrame signature, ClosureCertificate, SemanticCandidateValidator
and the bounded human-needs domain."""
from __future__ import annotations

import json
import pytest

from app.semantic.constraints import ConstraintGraph, ContradictionError
from app.semantic.frame import (SemanticEntity, SemanticQuantity,
                                 SemanticConstraint, SemanticFrame,
                                 semantic_signature)
from app.semantic.closure import build_closure_certificate
from app.semantic.validation import validate_candidate
from app.semantic.human_needs import classify_observation, identify_needs


# ── ConstraintGraph ──────────────────────────────────────────────────────────

def _pets_graph():
    g = ConstraintGraph()
    for n in ("sam", "jo", "lee"):
        g.add_entity(n)
    for it in ("cat", "dog", "bird"):
        g.add_domain(it)
    g.add_constraint("ASSIGN", "jo", "dog")
    g.add_constraint("EXCLUDE", "sam", "bird")
    g.add_constraint("ALL_DIFFERENT", "sam", "jo", "lee")
    return g


def test_graph_unique_solution():
    assert _pets_graph().solve_unique() == {"sam": "cat", "jo": "dog", "lee": "bird"}


def test_graph_multiple_solutions_abstain():
    g = ConstraintGraph()
    for n in ("a", "b", "c"):
        g.add_entity(n)
    for it in ("x", "y", "z"):
        g.add_domain(it)
    g.add_constraint("EXCLUDE", "a", "z")  # underconstrained
    assert g.solve_unique() is None


def test_graph_contradiction_abstain():
    g = ConstraintGraph()
    for n in ("a", "b"):
        g.add_entity(n)
    for it in ("x", "y"):
        g.add_domain(it)
    g.add_constraint("ASSIGN", "a", "x")
    g.add_constraint("EXCLUDE", "a", "x")
    assert g.solve_unique() is None
    assert any("contradiction" in s for s in g.derivation)


def test_graph_entity_bound_enforced():
    g = ConstraintGraph()
    for i in range(6):
        g.add_entity(f"e{i}")
    with pytest.raises(ValueError):
        g.add_entity("e6")


def test_graph_unsupported_kind_rejected():
    g = ConstraintGraph()
    with pytest.raises(ValueError):
        g.add_constraint("MAGIC", "a", "b")


def test_graph_derivation_available():
    g = _pets_graph()
    g.solve_unique()
    assert any("unique solution" in s for s in g.derivation)


# ── Semantic signature stability ─────────────────────────────────────────────

def _math_frame(value=240):
    return SemanticFrame(
        intent="MATH_REMAINING",
        quantities=(
            SemanticQuantity(value, None, "initial"),
            SemanticQuantity(15, "%", "percent_decrease"),
            SemanticQuantity(60, None, "fixed_decrease"),
        ),
    )


def test_signature_stable_under_value_change():
    assert semantic_signature(_math_frame(240)) == semantic_signature(_math_frame(500))


def test_signature_changes_with_structure():
    f2 = SemanticFrame(
        intent="MATH_REMAINING",
        quantities=(SemanticQuantity(240, None, "initial"),
                    SemanticQuantity(10, None, "fixed_increase")),
    )
    assert semantic_signature(_math_frame()) != semantic_signature(f2)


def test_signature_stable_under_entity_rename():
    f1 = SemanticFrame(intent="LOGIC", entities=(
        SemanticEntity("Sam", "sam", "PERSON"),))
    f2 = SemanticFrame(intent="LOGIC", entities=(
        SemanticEntity("Ana", "ana", "PERSON"),))
    assert semantic_signature(f1) == semantic_signature(f2)


# ── ClosureCertificate ───────────────────────────────────────────────────────

def test_certificate_serializable_and_safe():
    cert = build_closure_certificate(
        "bounded_math", "MATH_REMAINING|-|-|initial.percent_decrease|-",
        ["36 = 15% of 240", "240-36-60=144"], ["integer_result"])
    json.dumps(cert, sort_keys=True)
    assert cert["closure_safe"] is True


def test_certificate_unsafe_with_contradictions():
    cert = build_closure_certificate(
        "x", "sig", [], [], contradictions=["a vs b"])
    assert cert["closure_safe"] is False


# ── SemanticCandidateValidator ───────────────────────────────────────────────

def test_validator_rejects_empty():
    assert validate_candidate("").closure_safe is False


def test_validator_rejects_french():
    r = validate_candidate("La réponse est quarante-deux.")
    assert r.english_pass is False and r.closure_safe is False


def test_validator_enforces_sentence_count():
    r = validate_candidate("One. Two.", sentence_count=1)
    assert r.instruction_pass is False


def test_validator_enforces_label_set():
    r = validate_candidate("mixed - both.", allowed_labels=("positive", "negative", "neutral"))
    assert r.instruction_pass is False


def test_validator_passes_clean_candidate():
    r = validate_candidate("positive - upbeat language.",
                           allowed_labels=("positive", "negative", "neutral"))
    assert r.closure_safe is True


# ── Human needs (bounded, non-sovereign) ─────────────────────────────────────

def test_needs_alias_normalization_fr_en():
    assert identify_needs("He suffers from la faim every day") == ["physiological"]
    assert identify_needs("She feels lonely and isolated") == ["belonging"]


def test_needs_unsatisfied_classification():
    st = classify_observation("The patient is hungry and exhausted, needs help to eat.")
    assert st is not None
    assert st.need_id == "physiological"
    assert st.satisfaction == "unsatisfied"
    assert st.dependency == "partial"


def test_needs_contradiction_detected():
    st = classify_observation(
        "He says his hunger is satisfied but he is still deprived of food, hungry.")
    assert st is not None and st.contradictions


def test_needs_ambiguous_multi_need_abstains():
    assert classify_observation(
        "He is hungry and also feels isolated from his friends.") is None


def test_needs_out_of_domain_abstains():
    assert classify_observation("Compile the project and run the tests.") is None


def test_needs_never_prescribes():
    st = classify_observation("She is hungry and needs help to eat.")
    text = json.dumps(st.__dict__ if st else {})
    for banned in ("prescri", "diagnos", "treatment", "medication"):
        assert banned not in text.lower()
