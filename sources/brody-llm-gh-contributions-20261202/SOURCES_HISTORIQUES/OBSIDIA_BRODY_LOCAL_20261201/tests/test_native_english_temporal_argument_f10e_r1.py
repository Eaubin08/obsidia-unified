import hashlib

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


def test_temporal_yesterday_is_not_projected_as_the_direct_object():
    analysis = _analysis("The train arrived yesterday.")
    chain = analysis["verbal_chain"]
    assert analysis["status"] == "STRUCTURALLY_ANALYZED"
    assert chain["finite_verb"]["lemma"] == "arrive"
    assert chain.get("direct_object") is None
    assert chain.get("patient") is None
    assert chain["temporal_adjuncts"][0]["text"] == "yesterday"
    yesterday = next(token for token in analysis["tokens"] if token["raw"] == "yesterday")
    assert yesterday["selected_nature"] == "ADVERB"
    assert "TEMPORAL_ADJUNCT" in yesterday["functions"]
    assert analysis["unresolved"] == []


def test_prepositional_time_phrase_is_not_projected_as_a_direct_object():
    analysis = _analysis("The train arrived on Monday.")
    chain = analysis["verbal_chain"]
    assert chain["finite_verb"]["lemma"] == "arrive"
    assert chain.get("direct_object") is None
    assert chain.get("patient") is None


def test_temporal_adverb_after_a_source_bound_object_does_not_erase_the_object():
    analysis = _analysis("John read the book yesterday.")
    chain = analysis["verbal_chain"]
    assert chain["finite_verb"]["lemma_candidates"] == ["read"]
    assert chain["direct_object"]["text"] == "the book"
    assert chain["patient"]["text"] == "the book"
    assert chain["temporal_adjuncts"][0]["text"] == "yesterday"


def test_attested_transitive_object_remains_projected():
    analysis = _analysis("John opened the door.")
    chain = analysis["verbal_chain"]
    assert chain["finite_verb"]["lemma"] == "open"
    assert chain["direct_object"]["text"] == "the door"
    assert chain["patient"]["text"] == "the door"
