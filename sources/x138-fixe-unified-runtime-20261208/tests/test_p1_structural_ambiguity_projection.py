"""Expose grammatical alternatives without changing native predicates or closure."""
import pytest
from app.semantic.lattice.french_grammar import parse_utterance


def alternatives(frame,kind):
    return [a for a in frame.structural_analysis['alternatives'] if a.get('kind')==kind]


def check_source_bound(frame,item):
    assert item['selected'] is None
    assert item['semantic_resolution'] is False and item['verified_fact'] is False
    assert len(item['interpretations'])==2
    start,end=item['span']
    assert 0<=start<end<=len(frame.raw)
    assert item['source_text']==frame.raw[start:end]
    units={u.id for u in frame.units}
    tokens={t['id'] for t in frame.structural_analysis['tokens']}
    assert set(item['predicate_refs'])<=units
    assert set(item['token_refs'])<=tokens
    assert item['source_rule'] in {r['id'] for r in frame.structural_analysis['rule_definitions']}


@pytest.mark.parametrize('text',[
    'Explique Obsidia à partir du document X.',
    "J'aide Paul à partir de Paris.",
])
def test_source_locution_and_native_infinitive_both_remain_inspectable(text):
    frame=parse_utterance(text)
    native=next(u for u in frame.units if u.lemma=='partir')
    assert native.verb_form=='INFINITIVE'
    choices=alternatives(frame,'SOURCE_LOCUTION_OR_INFINITIVE')
    assert len(choices)==1
    item=choices[0]
    check_source_bound(frame,item)
    assert native.id in item['predicate_refs']
    assert {x['kind'] for x in item['interpretations']}=={
        'LICENSED_PREPOSITIONAL_LOCUTION_CANDIDATE','NATIVE_INFINITIVE_READING'}
    assert not any(o.role=='SOURCE' for o in frame.oblique_arguments)


def test_departure_without_source_locution_does_not_acquire_that_alternative():
    frame=parse_utterance('Paul doit partir demain.')
    assert any(u.lemma=='partir' for u in frame.units)
    assert alternatives(frame,'SOURCE_LOCUTION_OR_INFINITIVE')==[]


def test_attested_adjectival_participle_keeps_both_grammatical_constructions():
    frame=parse_utterance('La balance est équilibrée.')
    native=next(u for u in frame.units if u.lemma=='équilibrer')
    assert native.verb_form=='PARTICIPLE'
    choices=alternatives(frame,'PARTICIPIAL_PREDICATION_OR_ATTRIBUTE')
    assert len(choices)==1
    item=choices[0]
    check_source_bound(frame,item)
    assert native.id in item['predicate_refs']
    assert {x['kind'] for x in item['interpretations']}=={
        'NATIVE_PARTICIPIAL_PREDICATION','COPULAR_ATTRIBUTE_CANDIDATE'}
    assert item['adjective_evidence']


@pytest.mark.parametrize('text',[
    'Paul équilibre la balance.',
    'Paul a équilibré la balance.',
])
def test_active_and_have_compound_are_not_invented_be_attribute_constructions(text):
    frame=parse_utterance(text)
    assert any(u.lemma=='équilibrer' for u in frame.units)
    assert alternatives(frame,'PARTICIPIAL_PREDICATION_OR_ATTRIBUTE')==[]
