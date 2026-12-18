import hashlib

import pytest

from app.semantic.lattice.french_grammar import parse_utterance


def _analysis(text):
    frame = parse_utterance(text, language="en")
    analysis = frame.structural_analysis
    assert analysis["original"] == text
    assert analysis["provenance"]["source_sha256"] == hashlib.sha256(text.encode("utf-8")).hexdigest()
    assert analysis["authority"] == "KX108_ONLY"
    assert analysis["verified_fact"] is False
    return analysis


@pytest.mark.parametrize(("text", "subject", "agent", "tense", "aspect"), [
    ("The door was closed by Paul.", "The door", "Paul", "PAST", "SIMPLE_PASSIVE"),
    ("The doors were closed by Paul.", "The doors", "Paul", "PAST", "SIMPLE_PASSIVE"),
    ("The door has been closed by Paul.", "The door", "Paul", "PRESENT", "PERFECT_PASSIVE"),
    ("The door was being closed by Paul.", "The door", "Paul", "PAST", "PROGRESSIVE_PASSIVE"),
])
def test_f10c_explicit_by_phrase_is_passive_with_source_bound_agent(text, subject, agent, tense, aspect):
    analysis = _analysis(text)
    chain = analysis["verbal_chain"]
    assert chain["voice"] == "PASSIVE"
    assert chain["tense"] == tense
    assert chain["aspect"] == aspect
    assert chain["grammatical_subject"]["text"] == subject
    assert chain["patient"]["text"] == subject
    assert chain["agent"]["text"] == agent
    assert chain["agent"]["span"]
    assert not any(row.get("selected") is not None for row in analysis["alternatives"])
    agent_marker = next(token for token in analysis["tokens"] if token["raw"].lower() == "by")
    assert agent_marker["selected_nature"] == "PREPOSITION"
    assert "AGENT_MARKER" in agent_marker["functions"]
    assert analysis["boundary"]["decision_authority"] == "KX108_ONLY"


def test_f10c_passive_without_by_preserves_event_state_ambiguity():
    text = "The door was closed."
    analysis = _analysis(text)
    chain = analysis["verbal_chain"]
    assert chain["voice"] == "AMBIGUOUS"
    alternative = next(row for row in analysis["alternatives"]
                       if row["kind"] == "PASSIVE_EVENT_OR_RESULT_STATE")
    assert alternative["selected"] is None
    assert {row["voice"] for row in alternative["candidates"]} == {"PASSIVE", "COPULAR"}
    assert chain["agent"] is None
    assert chain["patient"] is None
    assert alternative["candidates"][0]["patient_candidate"]["text"] == "The door"


def test_f10c_present_participle_adjective_keeps_event_state_unresolved():
    analysis = _analysis("The door is closed.")
    chain = analysis["verbal_chain"]
    assert chain["voice"] == "AMBIGUOUS"
    assert chain["aspect"] == "AMBIGUOUS"
    assert chain["agent"] is None
    assert chain["patient"] is None
    alternative = next(row for row in analysis["alternatives"]
                       if row["kind"] == "PASSIVE_EVENT_OR_RESULT_STATE")
    assert alternative["selected"] is None
    assert {row["voice"] for row in alternative["candidates"]} == {"PASSIVE", "COPULAR"}
    assert analysis["boundary"]["decision_authority"] == "KX108_ONLY"


def test_f10c_active_transitive_keeps_subject_agent_and_object_patient():
    text = "Paul closed the door."
    chain = _analysis(text)["verbal_chain"]
    assert chain["voice"] == "ACTIVE"
    assert chain["grammatical_subject"]["text"] == "Paul"
    assert chain["agent"]["text"] == "Paul"
    assert chain["patient"]["text"] == "the door"


def test_f10c_copular_adjective_is_not_passive():
    chain = _analysis("The door is red.")["verbal_chain"]
    assert chain["voice"] == "COPULAR"
    assert chain["aspect"] == "COPULAR"
    assert chain["agent"] is None
    assert chain["patient"] is None


def test_f10c_intransitive_active_is_not_passive():
    chain = _analysis("The door closed.")["verbal_chain"]
    assert chain["voice"] == "ACTIVE"
    assert chain["aspect"] == "SIMPLE"
    assert chain["grammatical_subject"]["text"] == "The door"
    assert chain["agent"] is None
    assert chain["patient"] is None
