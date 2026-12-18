"""F10e-R2: French predicative adjective after rester is not a second event."""

from app.semantic.lattice.french_grammar import parse_utterance


def _analysis(text):
    return parse_utterance(text, language="fr").structural_analysis


def _lemmas(text):
    return [unit.lemma for unit in parse_utterance(text, language="fr").units]


def _rester_complement_evidence(analysis):
    candidates = [item for item in analysis["alternatives"]
                  if item.get("kind") == "PREDICATIVE_ATTRIBUTE_OR_PARTICIPLE"]
    assert len(candidates) == 1
    candidate = candidates[0]
    assert candidate["selected"] is None
    assert {item["kind"] for item in candidate["interpretations"]} == {
        "ADJECTIVAL_PREDICATIVE_COMPLEMENT_CANDIDATE", "VERBAL_PARTICIPLE_CANDIDATE"
    }
    token = next(item for item in analysis["tokens"] if item["id"] == candidate["token_ref"])
    evidence = token["predicative_complement_evidence"]
    assert evidence["rule"] == "CORPUS_BACKED_RESTER_PREDICATIVE_COMPLEMENT"
    assert evidence["corpus"]["status"] == "READY"
    assert evidence["corpus"]["database_sha256"] == (
        "a9583d24334169b518521394efb72f1524267b5b4a79c17fb27ce67cd38e04dd"
    )
    assert evidence["semantic_resolution"] is False
    assert evidence["verified_fact"] is False
    assert evidence["authority"] == "KX108_ONLY"
    assert evidence["adjective_evidence"]
    assert evidence["verbal_participle_alternatives"]


def test_rester_compound_does_not_promote_agreeing_attribute_to_event():
    text = "Les fen\u00eatres sont rest\u00e9es ferm\u00e9es."
    frame = parse_utterance(text, language="fr")
    assert _lemmas(text) == ["rester"]
    assert frame.raw == text
    assert frame.structural_analysis["original"] == text
    assert frame.structural_analysis["boundary"]["decision_authority"] == "KX108_ONLY"
    assert frame.structural_analysis["boundary"]["semantic_resolution"] is False
    _rester_complement_evidence(frame.structural_analysis)


def test_finite_rester_does_not_promote_agreeing_attribute_to_event():
    text = "Les fen\u00eatres restent ferm\u00e9es."
    frame = parse_utterance(text, language="fr")
    assert _lemmas(text) == ["rester"]
    assert frame.raw == text
    _rester_complement_evidence(frame.structural_analysis)


def test_etre_closed_keeps_existing_unselected_participle_attribute_alternative():
    text = "Les fen\u00eatres sont ferm\u00e9es."
    analysis = _analysis(text)
    alternatives = [a for a in analysis["alternatives"]
                    if a.get("kind") == "PARTICIPIAL_PREDICATION_OR_ATTRIBUTE"]
    assert _lemmas(text) == ["fermer"]
    assert len(alternatives) == 1
    assert alternatives[0]["selected"] is None
    assert {item["kind"] for item in alternatives[0]["interpretations"]} == {
        "NATIVE_PARTICIPIAL_PREDICATION", "COPULAR_ATTRIBUTE_CANDIDATE"
    }


def test_avoir_ete_closed_uses_f10f_nested_chain_without_selecting_voice():
    text = "Les fen\u00eatres ont \u00e9t\u00e9 ferm\u00e9es."
    frame = parse_utterance(text, language="fr")
    assert _lemmas(text) == ["fermer"]
    assert frame.raw == text
    chain = next(g["verbal_chain"] for g in frame.structural_analysis["groups"]
                 if g.get("verbal_chain"))
    assert chain["finite_auxiliary"]["lemma"] == "avoir"
    assert [item["lemma"] for item in chain["intermediate_auxiliaries"]] == ["\u00eatre"]
    assert chain["lexical_part"]["lemma"] == "fermer"
    passive_state = [item for item in frame.structural_analysis["alternatives"]
                     if item.get("kind") == "PASSIVE_EVENT_OR_RESULT_STATE"]
    assert len(passive_state) == 1
    assert passive_state[0]["selected"] is None
