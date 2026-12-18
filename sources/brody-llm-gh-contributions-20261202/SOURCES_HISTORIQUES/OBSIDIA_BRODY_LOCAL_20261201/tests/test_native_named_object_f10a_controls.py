from app.semantic.lattice.french_grammar import parse_utterance


def _unit(frame, lemma):
    return next(unit for unit in frame.units if unit.lemma == lemma)


def test_true_marier_predicates_are_preserved():
    for text, subject, object_text in (
        ("Paul marie Alice.", "paul", "alice"),
        ("Il marie Paul.", "il", "paul"),
    ):
        frame = parse_utterance(text)
        assert [unit.lemma for unit in frame.units] == ["marier"]
        predicate = frame.units[0]
        assert predicate.subject == subject
        assert [argument.text for argument in predicate.objects] == [object_text]
        assert not any(token.get("nominal_object_evidence")
                       for token in frame.structural_analysis["tokens"])


def test_marie_subject_construction_remains_available():
    frame = parse_utterance("Marie travaille.")
    assert [unit.lemma for unit in frame.units] == ["travailler"]
    assert frame.units[0].subject == "marie"


def test_clause_initial_marie_with_competing_successor_stays_ambiguous():
    frame = parse_utterance("Marie invite Paul.")
    token = next(token for token in frame.structural_analysis["tokens"]
                 if token["raw"] == "Marie")
    assert token["nominal_subject_evidence"]["status"] == "AMBIGUOUS"
    assert token.get("nominal_object_evidence") is None
    assert token["morphological_alternatives"]
    assert any(unit.lemma == "marier" for unit in frame.units)


def test_named_object_then_coordinated_subject_stay_in_separate_slots():
    text = "Paul invite Marie et Marie travaille."
    frame = parse_utterance(text)
    invite = _unit(frame, "inviter")
    work = _unit(frame, "travailler")
    assert invite.subject == "paul"
    assert [(argument.text, argument.span) for argument in invite.objects] == [
        ("marie", (12, 17))
    ]
    assert work.subject == "marie"
    assert not any(unit.lemma == "marier" for unit in frame.units)
    marie_tokens = [token for token in frame.structural_analysis["tokens"]
                    if token["raw"] == "Marie"]
    assert len(marie_tokens) == 2
    assert marie_tokens[0]["nominal_object_evidence"]["semantic_resolution"] is False
    assert marie_tokens[1]["nominal_subject_evidence"]["semantic_resolution"] is False
    assert all(token["morphological_alternatives"] for token in marie_tokens)
    assert frame.structural_analysis["original"] == text
    assert frame.boundary["decision_authority"] == "KX108_ONLY"
    assert frame.boundary["memory_write"] is False
