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


@pytest.mark.parametrize(("text", "subject", "recipient", "theme", "recipient_relation"), [
    ("Paul gave Mary a book.", "Paul", "Mary", "a book", "INDIRECT_OBJECT"),
    ("Mary gave Paul a book.", "Mary", "Paul", "a book", "INDIRECT_OBJECT"),
    ("Paul gave a book to Mary.", "Paul", "Mary", "a book", "RECIPIENT"),
])
def test_f10d_give_assigns_source_bound_recipient_and_transferred_object(
    text, subject, recipient, theme, recipient_relation
):
    analysis = _analysis(text)
    chain = analysis["verbal_chain"]
    assert analysis["status"] == "STRUCTURALLY_ANALYZED"
    assert analysis["unresolved"] == []
    assert chain["finite_verb"]["lemma_candidates"] == ["give"]
    assert chain["grammatical_subject"]["text"] == subject
    assert chain["agent"]["text"] == subject
    assert chain["recipient"]["text"] == recipient
    assert chain["transferred_object"]["text"] == theme
    assert chain["direct_object"]["text"] == theme

    recipient_group = next(group for group in analysis["groups"]
                           if group["function"] == ("INDIRECT_OBJECT" if recipient_relation == "INDIRECT_OBJECT"
                                                     else "RECIPIENT"))
    theme_group = next(group for group in analysis["groups"]
                       if group["function"] == "DIRECT_OBJECT")
    assert recipient_group["raw"] == recipient
    assert theme_group["raw"] == theme
    assert any(dep["relation"] == recipient_relation and dep["dependent"] == recipient_group["id"]
               for dep in analysis["dependencies"])
    assert any(dep["relation"] == "DIRECT_OBJECT" and dep["dependent"] == theme_group["id"]
               for dep in analysis["dependencies"])
    assert recipient_group["status"] == theme_group["status"] == "SOURCE_BOUND"


def test_f10d_non_give_active_transitive_keeps_existing_roles_without_recipient():
    analysis = _analysis("Paul closed the door.")
    chain = analysis["verbal_chain"]
    assert chain["voice"] == "ACTIVE"
    assert chain["agent"]["text"] == "Paul"
    assert chain["direct_object"]["text"] == "the door"
    assert chain.get("recipient") is None
    assert not any(group["function"] in {"RECIPIENT", "INDIRECT_OBJECT"}
                   for group in analysis["groups"])


def test_f10d_passive_by_agent_is_not_projected_as_ditransitive_recipient():
    analysis = _analysis("The door was closed by Paul.")
    chain = analysis["verbal_chain"]
    assert chain["voice"] == "PASSIVE"
    assert chain["agent"]["text"] == "Paul"
    assert chain["patient"]["text"] == "The door"
    assert chain.get("recipient") is None
    assert not any(group["function"] in {"RECIPIENT", "INDIRECT_OBJECT", "DIRECT_OBJECT"}
                   for group in analysis["groups"])
