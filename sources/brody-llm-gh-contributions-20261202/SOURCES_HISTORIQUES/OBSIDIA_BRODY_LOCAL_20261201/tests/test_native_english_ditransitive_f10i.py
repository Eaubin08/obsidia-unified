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
    boundary = analysis.get("boundary", {})
    assert boundary.get("memory_write", False) is False
    assert boundary.get("emits_act", False) is False
    return analysis


@pytest.mark.parametrize(("text", "lemma", "subject", "theme", "recipient", "recipient_function"), [
    ("Noah showed Emma a drawing.", "show", "Noah", "a drawing", "Emma", "INDIRECT_OBJECT"),
    ("Emma offered Noah a ticket.", "offer", "Emma", "a ticket", "Noah", "INDIRECT_OBJECT"),
    ("Noah showed a drawing to Emma.", "show", "Noah", "a drawing", "Emma", "RECIPIENT"),
    ("Emma offered a ticket to Noah.", "offer", "Emma", "a ticket", "Noah", "RECIPIENT"),
])
def test_show_offer_ditransitive_constructions_keep_source_bound_roles(
    text, lemma, subject, theme, recipient, recipient_function
):
    analysis = _analysis(text)
    chain = analysis["verbal_chain"]
    assert chain["finite_verb"]["lemma_candidates"] == [lemma]
    lexical_rows = chain["lexical_part"]["morphological_analyses"]
    assert any(row["lemma"] == lemma and row["pos"].lower() == "verb"
               and row["source_id"] == "unimorph_eng" for row in lexical_rows)
    rules = [rule for rule in analysis["rule_definitions"]
             if rule["id"] == "english_show_offer_ditransitive_frames"]
    assert len(rules) == 1
    assert "no corpus valency claim" in rules[0]["conditions"]
    assert chain["grammatical_subject"]["text"] == subject
    assert chain["direct_object"]["text"] == theme
    assert chain["recipient"]["text"] == recipient
    assert chain["recipient_function"] == recipient_function
    groups = analysis["groups"]
    theme_group = next(g for g in groups if g["function"] == "DIRECT_OBJECT")
    recipient_group = next(g for g in groups if g["function"] == recipient_function)
    assert theme_group["raw"] == theme
    assert recipient_group["raw"] == recipient
    for group in (theme_group, recipient_group):
        start, end = group["span"]
        assert text[start:end] == group["raw"]
    if recipient_function == "RECIPIENT":
        marker_start, marker_end = chain["recipient_marker_span"]
        assert text[marker_start:marker_end] == "to"
    assert theme_group["status"].startswith("SOURCE_BOUND")
    assert recipient_group["status"].startswith("SOURCE_BOUND")
    assert chain["recipient_role_selected"] is False
    assert chain["recipient_semantic_resolution"] is False
    if recipient == "Noah":
        assert recipient_group["lexical_status"] == "UNATTESTED"
        assert recipient_group["entity_identity"] == "UNVERIFIED"
        recipient_token = next(t for t in analysis["tokens"] if t["raw"] == "Noah")
        assert recipient_token["selected_nature"] == "UNKNOWN"
        assert "UNATTESTED_NOMINAL_HEAD_CANDIDATE" in recipient_token["functions"]
        assert any(item["kind"] == "UNATTESTED_NOMINAL_IDENTITY"
                   and item["grammatical_role"] == "RECIPIENT" for item in analysis["unresolved"])
    if subject == "Noah":
        subject_group = next(g for g in groups if g["function"] == "GRAMMATICAL_SUBJECT")
        assert subject_group["status"] == "SOURCE_BOUND_UNATTESTED"
        assert subject_group["lexical_status"] == "UNATTESTED"
        subject_token = next(t for t in analysis["tokens"] if t["raw"] == "Noah")
        assert subject_token["selected_nature"] == "UNKNOWN"
        assert "UNATTESTED_NOMINAL_HEAD_CANDIDATE" in subject_token["functions"]
        assert any(item["kind"] == "UNATTESTED_NOMINAL_IDENTITY"
                   and item["grammatical_role"] == "SUBJECT" for item in analysis["unresolved"])
    assert any(d["relation"] == "DIRECT_OBJECT" and d["dependent"] == theme_group["id"]
               for d in analysis["dependencies"])
    assert any(d["relation"] == recipient_function and d["dependent"] == recipient_group["id"]
               for d in analysis["dependencies"])
    assert analysis["status"] in {"STRUCTURALLY_ANALYZED", "PARTIAL"}


def test_single_show_object_is_theme_without_invented_recipient():
    analysis = _analysis("Noah showed a drawing.")
    chain = analysis["verbal_chain"]
    assert chain["finite_verb"]["lemma_candidates"] == ["show"]
    assert chain["direct_object"]["text"] == "a drawing"
    assert chain.get("recipient") is None


def test_single_offer_object_is_direct_object_without_invented_recipient():
    analysis = _analysis("Emma offered a ticket.")
    chain = analysis["verbal_chain"]
    assert chain["finite_verb"]["lemma_candidates"] == ["offer"]
    assert chain["direct_object"]["text"] == "a ticket"
    assert chain.get("recipient") is None


def test_show_up_is_not_a_ditransitive_or_direct_object_construction():
    analysis = _analysis("Noah showed up.")
    chain = analysis.get("verbal_chain")
    assert chain is None or chain.get("recipient") is None
    assert chain is None or chain.get("direct_object") is None
    if chain is not None:
        assert any(item["kind"] == "SHOW_PARTICLE_OR_COMPLEMENT_UNRESOLVED"
                   for item in analysis["unresolved"])
        assert not any(item["kind"] == "NOMINAL_ARGUMENT_UNRESOLVED"
                       for item in analysis["unresolved"])


def test_offer_to_infinitive_is_not_promoted_to_a_recipient():
    analysis = _analysis("Emma offered to help.")
    chain = analysis["verbal_chain"]
    assert chain["finite_verb"]["lemma_candidates"] == ["offer"]
    assert chain.get("recipient") is None
    assert chain.get("direct_object") is None
    assert any(item["kind"] == "INFINITIVE_COMPLEMENT_UNRESOLVED"
               for item in analysis["unresolved"])
