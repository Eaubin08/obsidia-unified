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


@pytest.mark.parametrize(("text", "subject", "object_text", "negative", "aspect"), [
    ("Mary has mailed the parcels.", "Mary", "the parcels", False, "PERFECT"),
    ("John did not mail the parcel.", "John", "the parcel", True, "SIMPLE"),
])
def test_f10e_active_auxiliary_chain_projects_one_source_bound_direct_object(
    text, subject, object_text, negative, aspect
):
    analysis = _analysis(text)
    chain = analysis["verbal_chain"]
    assert analysis["status"] == "STRUCTURALLY_ANALYZED"
    assert chain["aspect"] == aspect
    assert chain["voice"] == "ACTIVE"
    assert chain["grammatical_subject"]["text"] == subject
    assert chain["negative"] is negative
    assert chain["direct_object"]["text"] == object_text
    assert chain["patient"]["text"] == object_text
    object_group = next(group for group in analysis["groups"]
                        if group.get("function") == "DIRECT_OBJECT")
    assert object_group["raw"] == object_text
    assert any(dep["relation"] == "DIRECT_OBJECT" and dep["dependent"] == object_group["id"]
               for dep in analysis["dependencies"])


def test_f10e_auxiliary_passive_does_not_receive_an_active_direct_object():
    analysis = _analysis("The parcel has been mailed by John.")
    chain = analysis["verbal_chain"]
    assert chain["voice"] == "PASSIVE"
    assert chain["agent"]["text"] == "John"
    assert chain["patient"]["text"] == "The parcel"
    assert chain.get("direct_object") is None
    assert not any(group.get("function") == "DIRECT_OBJECT" for group in analysis["groups"])


def test_f10e_does_not_generalize_give_recipient_frame_to_send():
    analysis = _analysis("John sent Mary a parcel.")
    chain = analysis["verbal_chain"]
    assert analysis["status"] == "PARTIAL"
    assert chain.get("recipient") is None
    assert chain.get("direct_object") is None
    assert any(item["kind"] == "NOMINAL_ARGUMENT_UNRESOLVED" for item in analysis["unresolved"])
