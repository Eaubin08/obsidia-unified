import hashlib

import pytest

from app.semantic.lattice.french_grammar import parse_utterance


CORPUS_SHA256 = "a9583d24334169b518521394efb72f1524267b5b4a79c17fb27ce67cd38e04dd"


def _analysis(text):
    analysis = parse_utterance(text, language="en").structural_analysis
    assert analysis["original"] == text
    assert analysis["provenance"]["source_sha256"] == hashlib.sha256(text.encode("utf-8")).hexdigest()
    assert analysis["provenance"]["corpus_identity"]["database_sha256"] == CORPUS_SHA256
    assert analysis["authority"] == "KX108_ONLY"
    assert analysis["verified_fact"] is False
    return analysis


def test_f10e_auxiliary_resolves_only_the_plural_number_needed_by_agreement():
    text = "The letters were copied by Mary."
    analysis = _analysis(text)
    chain = analysis["verbal_chain"]

    assert analysis["status"] == "STRUCTURALLY_ANALYZED"
    assert chain["grammatical_subject"]["text"] == "The letters"
    assert chain["grammatical_subject"]["number"] == "pl"
    assert chain["voice"] == "PASSIVE"
    assert chain["patient"]["text"] == "The letters"
    assert chain["agent"]["text"] == "Mary"
    assert chain["lexical_part"]["lemma"] == "copy"


def test_f10e_missing_subject_noun_does_not_promote_auxiliary_to_subject():
    text = "The books were being carried by John."
    analysis = _analysis(text)

    assert analysis["status"] in {"PARTIAL", "UNKNOWN", "UNPARSED"}
    assert analysis.get("verbal_chain") is None or analysis["verbal_chain"].get("grammatical_subject", {}).get("text") != "were"
    assert "english_subject_not_recognized" in analysis.get("missing", []) or analysis.get("verbal_chain") is None


def test_f10e_noun_after_determiner_is_not_promoted_to_unsupported_finite_predicate():
    text = "Mary painted a wall."
    analysis = _analysis(text)

    chain = analysis.get("verbal_chain")
    assert analysis["status"] in {"PARTIAL", "UNKNOWN", "UNPARSED"}
    assert chain is None or chain.get("finite_verb", {}).get("surface") != "wall"


def test_f10e_preposition_in_by_phrase_is_not_fallback_subject_or_predicate():
    text = "The windows are closed by Sam."
    analysis = _analysis(text)
    chain = analysis.get("verbal_chain")

    assert analysis["status"] == "PARTIAL"
    assert chain is None or chain.get("grammatical_subject", {}).get("text") != "by"
    assert chain is None or chain.get("finite_verb", {}).get("surface") != "Sam"
    assert "SUBJECT_UNRESOLVED" in [row["kind"] for row in analysis["unresolved"]]
