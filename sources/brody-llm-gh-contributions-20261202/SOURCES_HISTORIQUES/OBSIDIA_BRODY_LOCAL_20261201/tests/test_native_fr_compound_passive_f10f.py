"""F10f: French compound passive chain and passive/state ambiguity."""

from app.semantic.lattice.french_grammar import parse_utterance


def _analysis(text):
    return parse_utterance(text, language="fr").structural_analysis


def _units(text):
    return parse_utterance(text, language="fr").units


def _passive_state_alternative(analysis):
    rows = [item for item in analysis["alternatives"]
            if item.get("kind") == "PASSIVE_EVENT_OR_RESULT_STATE"]
    assert len(rows) == 1
    row = rows[0]
    assert row["selected"] is None
    assert {item["kind"] for item in row["interpretations"]} == {
        "PASSIVE_EVENT_CANDIDATE", "RESULT_STATE_OR_ATTRIBUTE_CANDIDATE"
    }
    return row


def test_have_ete_closed_is_one_source_bound_lexical_passive_candidate():
    text = "Les fen\u00eatres ont \u00e9t\u00e9 ferm\u00e9es."
    frame = parse_utterance(text, language="fr")
    assert [unit.lemma for unit in frame.units] == ["fermer"]
    analysis = frame.structural_analysis
    chain = next(group["verbal_chain"] for group in analysis["groups"]
                 if group.get("verbal_chain"))
    assert chain["finite_auxiliary"]["lemma"] == "avoir"
    assert [item["lemma"] for item in chain["intermediate_auxiliaries"]] == ["\u00eatre"]
    assert chain["lexical_part"]["lemma"] == "fermer"
    alt = _passive_state_alternative(analysis)
    passive = next(item for item in alt["interpretations"]
                   if item["kind"] == "PASSIVE_EVENT_CANDIDATE")
    assert passive["patient_group_ref"]
    assert passive["agent_pp_candidate_refs"] == []
    assert frame.raw == text
    assert analysis["original"] == text
    assert analysis["boundary"]["decision_authority"] == "KX108_ONLY"
    assert analysis["boundary"]["semantic_resolution"] is False
    assert analysis["boundary"]["memory_write"] is False
    assert analysis["boundary"]["execution_authorized"] is False


def test_par_agent_phrase_is_only_an_unselected_source_bound_candidate():
    text = "Le contrat a \u00e9t\u00e9 sign\u00e9 par Marie."
    frame = parse_utterance(text, language="fr")
    assert [unit.lemma for unit in frame.units] == ["signer"]
    analysis = frame.structural_analysis
    alt = _passive_state_alternative(analysis)
    passive = next(item for item in alt["interpretations"]
                   if item["kind"] == "PASSIVE_EVENT_CANDIDATE")
    agent_refs = passive["agent_pp_candidate_refs"]
    assert len(agent_refs) == 1
    agent_pp = next(group for group in analysis["groups"] if group["id"] == agent_refs[0])
    assert agent_pp["kind"] == "PP"
    assert agent_pp["raw"] == "par Marie"
    assert agent_pp["function"] == "OBLIQUE"
    assert passive["patient_group_ref"]
    assert not any(dep["relation"] == "AGENT" for dep in analysis["dependencies"])
    assert not any(dep["relation"] == "PATIENT" for dep in analysis["dependencies"])
    assert frame.raw == text


def test_active_have_chain_keeps_subject_and_direct_object_without_passive_roles():
    text = "Marie a ferm\u00e9 les fen\u00eatres."
    frame = parse_utterance(text, language="fr")
    assert [unit.lemma for unit in frame.units] == ["fermer"]
    unit = frame.units[0]
    assert unit.subject == "marie"
    assert [obj.text for obj in unit.objects] == ["les fen\u00eatres"]
    assert not [item for item in frame.structural_analysis["alternatives"]
                if item.get("kind") == "PASSIVE_EVENT_OR_RESULT_STATE"]


def test_a_ete_copular_adjective_does_not_trigger_passive_chain_rewrite():
    text = "Le contrat a \u00e9t\u00e9 valide."
    frame = parse_utterance(text, language="fr")
    assert not [item for item in frame.structural_analysis["alternatives"]
                if item.get("kind") == "PASSIVE_EVENT_OR_RESULT_STATE"]
    assert frame.raw == text


def test_present_be_closed_keeps_existing_participle_attribute_ambiguity():
    text = "Les fen\u00eatres sont ferm\u00e9es."
    analysis = _analysis(text)
    rows = [item for item in analysis["alternatives"]
            if item.get("kind") == "PARTICIPIAL_PREDICATION_OR_ATTRIBUTE"]
    assert len(rows) == 1
    assert rows[0]["selected"] is None


def test_rester_attribute_alternative_from_r2_remains_intact():
    text = "Les fen\u00eatres restent ferm\u00e9es."
    analysis = _analysis(text)
    rows = [item for item in analysis["alternatives"]
            if item.get("kind") == "PREDICATIVE_ATTRIBUTE_OR_PARTICIPLE"]
    assert len(rows) == 1
    assert rows[0]["selected"] is None
