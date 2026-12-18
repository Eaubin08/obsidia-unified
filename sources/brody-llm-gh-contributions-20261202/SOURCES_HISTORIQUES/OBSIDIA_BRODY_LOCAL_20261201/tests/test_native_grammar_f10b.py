import hashlib

import pytest

from app.semantic.lattice.french_grammar import parse_utterance
from app.semantic.lattice.native_grammar_correction import build_grammar_correction_advisory


def _result(text):
    frame = parse_utterance(text, language="fr")
    analysis = frame.structural_analysis
    assert analysis["original"] == text
    assert analysis["provenance"]["source_sha256"] == hashlib.sha256(text.encode("utf-8")).hexdigest()
    return frame, analysis


def _preposed_relation(analysis):
    return next(dep for dep in analysis["dependencies"]
                if dep["relation"] == "PREPOSED_DIRECT_OBJECT")


@pytest.mark.parametrize(("text", "antecedent", "participle", "gender", "number"), [
    ("Les lettres qu'elle a \u00e9crites.", "Les lettres", "\u00e9crites", "fem", "pl"),
    ("Le livre qu'elle a lu.", "Le livre", "lu", "masc", "sg"),
    ("Les lettres que Paul a \u00e9crites.", "Les lettres", "\u00e9crites", "fem", "pl"),
    ("Les lettres qu'elle n'a pas \u00e9crites.", "Les lettres", "\u00e9crites", "fem", "pl"),
])
def test_relative_cod_with_avoir_projects_attested_participle_agreement(text, antecedent, participle, gender, number):
    frame, analysis = _result(text)
    predicate = next(unit for unit in frame.units if unit.lemma == "\u00e9crire" or unit.lemma == "lire")
    relation = _preposed_relation(analysis)
    group = next(row for row in analysis["groups"] if row["id"] == relation["dependent"])
    assert relation["predicate_ref"] == predicate.id
    assert relation["source_rule"] == "existing_relative_object_gap"
    assert group["function"] == "PREPOSED_DIRECT_OBJECT"
    assert text[slice(*group["span"])] == antecedent
    (agreement,) = [row for row in analysis["agreements"] if row["kind"] == "ANTECEDENT_PARTICIPLE"]
    assert agreement["status"] == "COMPATIBLE"
    assert agreement["expected_gender_number"] == [[gender, number]]
    assert agreement["observed_gender_number"] == [[gender, number]]
    assert agreement["source_rule"] == "existing_avoir_preposed_object_participle_agreement"
    assert agreement["evidence_refs"]["antecedent_token"]
    assert agreement["evidence_refs"]["participle_token"]
    assert analysis["boundary"]["decision_authority"] == "KX108_ONLY"
    assert analysis["boundary"]["execution_authorized"] is False


def test_wrong_avoir_participle_is_incompatible_and_f8_proposes_attested_form():
    text = "Les lettres qu'elle a \u00e9crit."
    _, analysis = _result(text)
    (agreement,) = [row for row in analysis["agreements"] if row["kind"] == "ANTECEDENT_PARTICIPLE"]
    assert agreement["status"] == "INCOMPATIBLE"
    receipt = build_grammar_correction_advisory(text, language="fr")
    assert receipt["applied"] is False
    assert any(row["replacement"] == "\u00e9crites" for row in receipt["proposals"])


def test_postposed_cod_does_not_trigger_avoir_participle_agreement():
    frame, analysis = _result("Elle a \u00e9crit les lettres.")
    assert any(dep["relation"] == "DIRECT_OBJECT" for dep in analysis["dependencies"])
    assert not any(dep["relation"] == "PREPOSED_DIRECT_OBJECT" for dep in analysis["dependencies"])
    assert not any(row["kind"] == "ANTECEDENT_PARTICIPLE" for row in analysis["agreements"])


def test_indirect_clitic_does_not_become_preposed_direct_object():
    _, analysis = _result("Elle leur a \u00e9crit.")
    assert not any(dep["relation"] in {"DIRECT_OBJECT", "PREPOSED_DIRECT_OBJECT"}
                   for dep in analysis["dependencies"])
    assert not any(row["kind"] == "ANTECEDENT_PARTICIPLE" for row in analysis["agreements"])