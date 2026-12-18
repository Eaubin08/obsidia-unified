"""F10a RED: a corpus noun/verb homograph in the object slot."""
from __future__ import annotations

import hashlib

from app.semantic.lattice.french_grammar import parse_utterance


def test_f10a_paul_invite_marie_is_one_predicate_with_named_direct_object():
    text = "Paul invite Marie."
    frame = parse_utterance(text)
    analysis = frame.structural_analysis

    assert analysis is not None
    assert analysis["original"] == text
    assert analysis["provenance"]["source_sha256"] == hashlib.sha256(
        text.encode("utf-8")
    ).hexdigest()

    assert [unit.lemma for unit in frame.units] == ["inviter"]
    predicate = frame.units[0]
    assert predicate.lemma == "inviter"
    assert predicate.subject == "paul"
    (obj,) = predicate.objects
    assert obj.text == "marie"
    assert obj.span is not None and text[slice(*obj.span)] == "Marie"

    relation = next(dep for dep in analysis["dependencies"]
                    if dep["relation"] == "DIRECT_OBJECT"
                    and dep["predicate_ref"] == predicate.id)
    object_group = next(group for group in analysis["groups"]
                        if group["id"] == relation["dependent"])
    assert object_group["raw"] == "Marie"
