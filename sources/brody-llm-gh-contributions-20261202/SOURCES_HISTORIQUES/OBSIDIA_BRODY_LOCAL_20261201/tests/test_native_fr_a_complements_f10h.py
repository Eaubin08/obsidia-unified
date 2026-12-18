from __future__ import annotations

import hashlib

import pytest

from app.semantic.lattice.french_grammar import parse_utterance


def _analysis(text: str) -> dict:
    result = parse_utterance(text, language="fr").structural_analysis
    assert result is not None
    assert result["original"] == text
    assert result["provenance"]["source_sha256"] == hashlib.sha256(
        text.encode("utf-8")
    ).hexdigest()
    assert result["boundary"]["decision_authority"] == "KX108_ONLY"
    assert result["boundary"]["verified_fact"] is False
    return result


@pytest.mark.parametrize(
    ("text", "lemma", "expected_role"),
    (
        ("Karim pr\u00eate son manteau \u00e0 L\u00e9a.", "pr\u00eater", "RECIPIENT"),
        ("L\u00e9a pense \u00e0 Karim.", "penser", "INDIRECT_OBJECT"),
        ("Samira \u00e9crit \u00e0 ses parents.", "\u00e9crire", "RECIPIENT"),
    ),
)
def test_f10h_bounded_verb_specific_a_complements_are_typed(text, lemma, expected_role):
    frame = parse_utterance(text, language="fr")
    analysis = _analysis(text)
    unit = next(unit for unit in frame.units if unit.lemma == lemma)
    oblique = next(item for item in frame.oblique_arguments if item.unit == unit.id)
    pp = next(group for group in analysis["groups"]
              if group["kind"] == "PP" and group["span"] == list(oblique.span))
    child = next(group for group in analysis["groups"]
                 if group["kind"] == "NP" and group["span"] == list(oblique.argument.span))

    assert oblique.marker == "\u00e0"
    assert oblique.role == expected_role
    assert text[slice(*pp["span"])] == text[slice(*oblique.span)]
    assert text[slice(*child["span"])] == text[slice(*oblique.argument.span)]
    assert pp["function"] == "OBLIQUE"
    assert pp["syntactic_role"] == "INDIRECT_OBJECT"
    assert pp["semantic_role"] == "UNRESOLVED"
    assert pp["role_selected"] is False
    assert pp["verified_fact"] is False
    assert child["function"] == "INDIRECT_OBJECT"
    assert child["source_rule"] == "bounded_french_verb_specific_a_complement"
    if expected_role == "RECIPIENT":
        assert pp["semantic_role_candidate"] == "RECIPIENT"
    else:
        assert "semantic_role_candidate" not in pp
    assert any(dep["relation"] == "INDIRECT_OBJECT"
               and dep["predicate_ref"] == unit.id
               and dep["dependent"] == child["id"]
               and dep["source_rule"] == "bounded_french_verb_specific_a_complement"
               for dep in analysis["dependencies"])
    assert analysis["boundary"]["memory_write"] is False
    assert analysis["boundary"]["execution_authorized"] is False


@pytest.mark.parametrize(
    "text",
    (
        "Nora travaille \u00e0 Paris.",
        "Nora tient \u00e0 cette promesse.",
        "Nora \u00e9crit avec un stylo.",
        "Nora parle avec prudence.",
        "Nora \u00e9crit.",
        "Paul invite Marie.",
        "Marie parle \u00e0 Paul.",
        "Paul donne un livre \u00e0 Marie.",
        "Nora pr\u00eate \u00e0 Paul.",
    ),
)
def test_f10h_unlicensed_a_or_other_pp_roles_remain_unresolved(text):
    frame = parse_utterance(text, language="fr")
    analysis = _analysis(text)
    typed = [dep for dep in analysis["dependencies"]
             if dep["relation"] == "INDIRECT_OBJECT"]
    if text in {"Paul invite Marie.", "Nora \u00e9crit."}:
        assert not typed
        return
    assert not typed
    assert all(item.role == "UNRESOLVED" for item in frame.oblique_arguments)
    assert all(group.get("semantic_role") == "UNRESOLVED"
               for group in analysis["groups"] if group["kind"] == "PP")
