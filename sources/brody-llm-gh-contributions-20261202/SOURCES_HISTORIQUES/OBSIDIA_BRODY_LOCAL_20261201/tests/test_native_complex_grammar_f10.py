"""F10 diagnostics for existing FR/EN argument and voice projections.

These tests certify only source-grounded behavior already exposed by the native
parsers. Unsupported grammatical roles remain unresolved; a passing diagnostic
does not claim that COD/COI or passive analysis is complete.
"""
from __future__ import annotations

import hashlib

import pytest

from app.semantic.lattice.french_grammar import parse_utterance


def _analysis(text: str, language: str = "fr") -> dict:
    frame = parse_utterance(text, language=language)
    assert frame.structural_analysis is not None
    result = frame.structural_analysis
    assert result["original"] == text
    assert result["provenance"]["source_sha256"] == hashlib.sha256(
        text.encode("utf-8")
    ).hexdigest()
    return result


def _groups(analysis: dict, function: str) -> list[dict]:
    return [group for group in analysis["groups"] if group.get("function") == function]


def test_f10_french_direct_object_is_source_bound_to_existing_predicate():
    text = "Paul lit un livre."
    analysis = _analysis(text)
    (predicate,) = [unit for unit in parse_utterance(text).units if unit.lemma == "lire"]
    (obj,) = _groups(analysis, "DIRECT_OBJECT")
    relation = next(dep for dep in analysis["dependencies"]
                    if dep["relation"] == "DIRECT_OBJECT")

    assert text[slice(*obj["span"])] == "un livre"
    assert relation["predicate_ref"] == predicate.id
    assert relation["source_rule"] == "existing_predicate_object"
    assert analysis["boundary"] == {
        "readonly": True, "decision_authority": "KX108_ONLY", "memory_write": False,
        "verified_fact": False, "execution_authorized": False, "semantic_resolution": False,
    }


def test_f10_french_a_complements_remain_generic_obliques_without_government_proof():
    cases = (
        ("Marie parle \u00e0 Paul.", None, "\u00e0 Paul"),
        ("Paul donne un livre \u00e0 Marie.", "un livre", "\u00e0 Marie"),
    )
    for text, expected_direct_object, expected_oblique in cases:
        analysis = _analysis(text)
        oblique = next(group for group in analysis["groups"]
                       if group.get("kind") == "PP" and group.get("function") == "OBLIQUE")
        assert text[slice(*oblique["span"])] == expected_oblique
        assert not any(dep["relation"] == "INDIRECT_OBJECT"
                       for dep in analysis["dependencies"])
        assert not any(group.get("function") in {"INDIRECT_OBJECT", "RECIPIENT"}
                       for group in analysis["groups"])
        direct_objects = _groups(analysis, "DIRECT_OBJECT")
        assert ([text[slice(*group["span"])] for group in direct_objects]
                == ([expected_direct_object] if expected_direct_object else []))


def test_f10_french_etre_participle_agreement_keeps_attribute_alternative():
    text = "Elle est partie."
    analysis = _analysis(text)
    (agreement,) = [item for item in analysis["agreements"]
                    if item["kind"] == "SUBJECT_PARTICIPLE"]
    alternative = next(item for item in analysis["alternatives"]
                       if item.get("kind") == "PARTICIPIAL_PREDICATION_OR_ATTRIBUTE")

    assert agreement["status"] == "COMPATIBLE"
    assert agreement["evidence_refs"]["subject_token"]
    assert agreement["evidence_refs"]["participle_token"]
    assert alternative["selected"] is None
    assert all(not reading["semantic_resolution"] for reading in alternative["interpretations"])


@pytest.mark.parametrize("text", (
    "Les lettres que Marie a \u00e9crites.",
    "Marie les a \u00e9crites.",
))
def test_f10_french_avoir_preposed_object_does_not_invent_agreement(text: str):
    analysis = _analysis(text)

    assert not any(item["kind"] == "SUBJECT_PARTICIPLE" for item in analysis["agreements"])
    if text.startswith("Marie les"):
        assert not any(dep["relation"] == "PREPOSED_DIRECT_OBJECT" for dep in analysis["dependencies"])
        assert not any(item["kind"] == "ANTECEDENT_PARTICIPLE" for item in analysis["agreements"])
    else:
        assert any(dep["relation"] == "PREPOSED_DIRECT_OBJECT" for dep in analysis["dependencies"])
        assert any(item["kind"] == "ANTECEDENT_PARTICIPLE" for item in analysis["agreements"])
    if text.startswith("Marie les"):
        unit = next(unit for unit in parse_utterance(text).units if unit.lemma == "\u00e9crire")
        assert unit.objects and unit.objects[0].reference == "UNRESOLVED"


def test_f10_french_passive_and_state_readings_are_not_selected_as_roles():
    passive_like = "Marie est invit\u00e9e par Paul."
    analysis = _analysis(passive_like)
    alternative = next(item for item in analysis["alternatives"]
                       if item.get("kind") == "PARTICIPIAL_PREDICATION_OR_ATTRIBUTE")
    by_phrase = next(group for group in analysis["groups"]
                     if group.get("kind") == "PP" and group.get("function") == "OBLIQUE")

    assert alternative["selected"] is None
    assert passive_like[slice(*by_phrase["span"])] == "par Paul"
    assert not any(dep["relation"] in {"AGENT", "PATIENT"}
                   for dep in analysis["dependencies"])

    state = _analysis("La porte est ouverte.")
    state_alt = next(item for item in state["alternatives"]
                     if item.get("kind") == "PARTICIPIAL_PREDICATION_OR_ATTRIBUTE")
    assert state_alt["selected"] is None


def test_f10_french_active_named_object_is_a_nominal_direct_object():
    text = "Paul invite Marie."
    analysis = _analysis(text)
    invite = next(unit for unit in parse_utterance(text).units if unit.lemma == "inviter")

    assert invite.subject == "paul"
    assert [(obj.text, obj.span) for obj in invite.objects] == [("marie", (12, 17))]
    assert not any(unit.lemma == "marier" for unit in parse_utterance(text).units)
    relation = next(dep for dep in analysis["dependencies"]
                    if dep["relation"] == "DIRECT_OBJECT"
                    and dep["predicate_ref"] == invite.id)
    group = next(group for group in analysis["groups"] if group["id"] == relation["dependent"])
    assert group["raw"] == "Marie"
    token = next(token for token in analysis["tokens"] if token["raw"] == "Marie")
    assert token["nominal_object_evidence"]["semantic_resolution"] is False
    assert token["morphological_alternatives"]


def test_f10_english_ditransitive_give_is_source_bound():
    analysis = _analysis("Paul gave Mary a book.", "en")

    assert analysis["status"] == "STRUCTURALLY_ANALYZED"
    assert analysis["unresolved"] == []
    assert any(dep["relation"] == "INDIRECT_OBJECT" for dep in analysis["dependencies"])
    assert any(dep["relation"] == "DIRECT_OBJECT" for dep in analysis["dependencies"])


def test_f10_english_progressive_control_is_not_relabelled_as_passive():
    analysis = _analysis("She is walking.", "en")
    chain = analysis["verbal_chain"]

    assert analysis["status"] == "STRUCTURALLY_ANALYZED"
    assert chain["aspect"] == "PROGRESSIVE"
    assert chain["lexical_part"]["form"] == "present_participle"
    assert any(item["kind"] == "PROGRESSIVE_OR_ADJECTIVAL_PREDICATION"
               and item["selected"] is None for item in analysis["alternatives"])
    assert analysis["boundary"]["decision_authority"] == "KX108_ONLY"
