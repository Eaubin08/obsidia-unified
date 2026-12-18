import hashlib

import pytest

from app.semantic.lattice.french_grammar import parse_utterance


def _analysis(text):
    analysis = parse_utterance(text, language="en").structural_analysis
    assert analysis["original"] == text
    assert analysis["provenance"]["source_sha256"] == hashlib.sha256(text.encode("utf-8")).hexdigest()
    assert analysis["authority"] == "KX108_ONLY"
    assert analysis["verified_fact"] is False
    return analysis


@pytest.mark.parametrize(("text", "subject", "preposition", "phrase"), [
    ("The suitcases are waiting near the door.", "The suitcases", "near", "near the door"),
    ("Emma is waiting near the door.", "Emma", "near", "near the door"),
    ("Emma is waiting for Noah.", "Emma", "for", "for Noah"),
])
def test_f10k_progressive_chain_survives_trailing_prepositional_phrase(text, subject, preposition, phrase):
    analysis = _analysis(text)
    chain = analysis["verbal_chain"]

    assert chain["aspect"] == "PROGRESSIVE"
    assert chain["finite_auxiliary"]["lemma"] == "be"
    assert chain["lexical_part"]["surface"] == "waiting"
    assert "wait" in chain["lexical_part"]["lemma_candidates"]
    assert chain["grammatical_subject"]["text"] == subject
    assert chain["patient"] is None
    assert chain["agent"] is None
    assert not any(group.get("function") == "DIRECT_OBJECT" for group in analysis["groups"])
    pp = next(group for group in analysis["groups"]
              if group.get("kind") == "PP" and group.get("function") == "OBLIQUE")
    assert text[slice(*pp["span"])] == phrase
    marker = next(token for token in analysis["tokens"] if token["raw"].lower() == preposition)
    assert marker["selected_nature"] == "PREPOSITION"
    assert any(dep["relation"] == "OBLIQUE" and dep["dependent"] == pp["id"]
               for dep in analysis["dependencies"])
    if phrase == "for Noah":
        assert pp["status"] == "SOURCE_BOUND_UNATTESTED"
        assert pp["entity_identity"] == "UNVERIFIED"
        assert any(row["kind"] == "UNATTESTED_NOMINAL_IDENTITY"
                   and row["grammatical_role"] == "OBLIQUE_OBJECT" for row in analysis["unresolved"])


def test_f10k_progressive_without_oblique_remains_supported():
    analysis = _analysis("Emma is waiting.")
    assert analysis["verbal_chain"]["aspect"] == "PROGRESSIVE"
    assert analysis["verbal_chain"]["lexical_part"]["surface"] == "waiting"
    assert not any(group.get("kind") == "PP" for group in analysis["groups"])


def test_f10k_progressive_transitive_verb_keeps_attested_direct_object():
    text = "Emma is opening the door."
    analysis = _analysis(text)
    chain = analysis["verbal_chain"]
    assert chain["aspect"] == "PROGRESSIVE"
    assert chain["lexical_part"]["lemma_candidates"] == ["open"]
    direct_object = next(group for group in analysis["groups"]
                         if group.get("function") == "DIRECT_OBJECT")
    assert text[slice(*direct_object["span"])] == "the door"


def test_f10k_negation_and_oblique_are_preserved_in_progressive():
    text = "Emma is not waiting near the door."
    analysis = _analysis(text)
    assert analysis["verbal_chain"]["aspect"] == "PROGRESSIVE"
    assert analysis["verbal_chain"]["negative"] is True
    assert any(group.get("kind") == "PP" and group.get("function") == "OBLIQUE"
               and text[slice(*group["span"])] == "near the door" for group in analysis["groups"])
    assert not any(group.get("function") == "DIRECT_OBJECT" for group in analysis["groups"])


def test_f10k_unattested_subject_is_not_manufactured_to_complete_progressive():
    analysis = _analysis("The flarnix are waiting near the door.")
    assert analysis.get("verbal_chain") is None
    assert not any(dep["relation"] == "SUBJECT" for dep in analysis["dependencies"])
    assert not any(group.get("function") == "GRAMMATICAL_SUBJECT" for group in analysis["groups"])


def test_f10k_passive_by_phrase_is_not_reclassified_as_progressive_or_oblique():
    text = "The door is opened by Emma."
    analysis = _analysis(text)
    chain = analysis["verbal_chain"]
    assert chain["voice"] == "PASSIVE"
    assert chain["aspect"] == "SIMPLE_PASSIVE"
    assert chain["agent"]["text"] == "Emma"
    assert chain["patient"]["text"] == "The door"
    assert not any(group.get("kind") == "PP" and group.get("function") == "OBLIQUE"
                   and text[slice(*group["span"])] == "by Emma" for group in analysis["groups"])
