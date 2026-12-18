"""Generic degree/NP attachment: no domain-specific sentence repair."""
import pytest
from app.semantic.lattice.french_grammar import parse_utterance
from app.semantic.lattice.event_index import build_frame_event_index
from app.semantic.lattice.ir_projection import governable_summary

T2='Je veux surtout que les clients comprennent mieux les réponses.'

def understand(frame):return next(u for u in frame.units if u.lemma=='comprendre')
def objects(unit):return [a.text for a in unit.objects]
def degree(frame):return [m for m in frame.manner_modifiers if m.cue=='mieux']

@pytest.mark.parametrize('text',[
    'Les clients comprennent les réponses.',
    'Les clients comprennent mieux les réponses.',
    'Les clients comprennent rapidement les réponses.',
    'Je veux que les clients comprennent les réponses.',T2])
def test_subject_predicate_object_contrast(text):
    f=parse_utterance(text);u=understand(f)
    assert u.subject=='clients' and objects(u)==['les réponses']
    assert not f.missing and f.closure
    assert f.raw==text

@pytest.mark.parametrize('text',['Les clients comprennent mieux les réponses.',T2,
    'Les clients comprennent les réponses mieux.','Je veux que les clients comprennent mieux.'])
def test_comparative_degree_carried_no_metric_no_factual_result(text):
    f=parse_utterance(text);u=understand(f);mods=degree(f)
    assert len(mods)==1
    m=mods[0]
    assert (m.unit,m.kind,m.value)==(u.id,'COMPARATIVE_DEGREE','BETTER_UNSPECIFIED_STANDARD')
    assert f.raw[m.span[0]:m.span[1]]=='mieux'
    assert all(a.text!='mieux' and 'mieux' not in a.head for a in u.objects)
    assert f.boundary['memory_write'] is False and f.boundary['decision_authority']=='KX108_ONLY'

def test_without_object_does_not_invent_one():
    f=parse_utterance('Je veux que les clients comprennent mieux.')
    assert objects(understand(f))==[] and degree(f)

def test_possessive_object_preserved():
    f=parse_utterance('Les clients comprennent mieux leurs demandes.')
    assert objects(understand(f))==['leurs demandes'] and degree(f)

def test_surtout_is_not_better_not_rate_nor_a_selected_criterion():
    f=parse_utterance(T2)
    want=next(u for u in f.units if u.predicate=='WANT');u=understand(f)
    assert u.embedded_under==want.id
    assert any(r.kind=='WANTS' and r.source==want.id and r.target==u.id for r in f.relations)
    assert [m.unit for m in f.manner_modifiers]==[u.id]
    assert 'surtout' in f.raw and not any(m.cue=='surtout' for m in f.manner_modifiers)
    assert u.epistemic=='NOT_APPLICABLE' and u.pragmatic=='REQUESTED'

def test_rapidement_remains_rate_not_comparative_degree():
    f=parse_utterance('Les clients comprennent rapidement les réponses.')
    assert [(m.kind,m.value) for m in f.manner_modifiers]==[('RATE','FAST')]

@pytest.mark.parametrize('tail',['que les employés.','que les collaborateurs.','que Paul.'])
def test_nominal_or_elliptical_standard_stays_open_not_an_asserted_action(tail):
    text='Les clients comprennent les réponses mieux '+tail
    f=parse_utterance(text)
    assert objects(understand(f))==['les réponses'] and degree(f)
    assert not f.closure and f.closure_blockers
    assert not any(u.predicate in {'EMPLOYER','COLLABORER'} for u in f.units)
    assert f.raw==text

def test_finite_comparative_clause_remains_distinct_from_object():
    text='Les clients comprennent mieux que Paul comprend les réponses.'
    f=parse_utterance(text);first=f.units[0]
    assert objects(first)==[] and len(degree(f))==1
    assert degree(f)[0].unit==first.id
    assert any(r.evidence=='comparative' for r in f.relations)
    assert len([u for u in f.units if u.lemma=='comprendre'])==2

@pytest.mark.parametrize('text',['Les clients ne comprennent pas mieux les réponses.',
    'Ne comprends pas mieux les réponses.'])
def test_negated_degree_scope_stays_open(text):
    f=parse_utterance(text);u=understand(f)
    assert degree(f) and not f.closure
    assert 'negated_scope_open:'+u.id in f.ambiguities
    assert u.polarity=='negative' and u.negation_confirmed is False
    assert f.constraints==()

def test_nominal_le_mieux_is_preserved():
    f=parse_utterance('Je veux le mieux.')
    assert objects(f.units[0])==['le mieux'] and not degree(f)

def test_relative_object_and_antecedent_not_swapped():
    f=parse_utterance('Le client qui comprend mieux les réponses demande une précision.')
    u=understand(f)
    assert objects(u)==['les réponses'] and u.subject_ref.text=='le client'
    main=next(u for u in f.units if u.lemma=='demander')
    assert main.subject=='client' and objects(main)==['une précision']
    assert degree(f)[0].unit==u.id

@pytest.mark.parametrize('text',[
    'Les clients comprennent mieux les réponses.',T2,
    'Paul teste mieux le script.','Explique mieux le mécanisme.'])
def test_degree_adds_no_occurrence_permission_or_action(text):
    f=parse_utterance(text);bare=parse_utterance(text.replace('mieux ',''))
    assert len(degree(f))==1
    assert governable_summary(f)==governable_summary(bare)
    claims=lambda g:[(e.predicate_ref,e.occurrence_claim) for e in build_frame_event_index(g).events()]
    assert claims(f)==claims(bare)

@pytest.mark.parametrize('text',['Paul teste moins le script.','Paul teste soigneusement le script.'])
def test_unhandled_modifier_not_silently_converted_to_known_degree(text):
    f=parse_utterance(text)
    assert not any(m.kind=='COMPARATIVE_DEGREE' for m in f.manner_modifiers)
    assert f.raw==text


@pytest.mark.parametrize('text',[
    'Les clients comprennent mieux que Paul a compris les réponses.',
    'Les clients comprennent mieux que les employés comprennent les réponses.'])
def test_finite_comparative_standard_not_rejected_as_verbless(text):
    f=parse_utterance(text)
    assert degree(f) and len([u for u in f.units if u.lemma=='comprendre'])==2
    assert not any('comparative_nominal_or_ellipsis' in m for m in f.missing)

@pytest.mark.parametrize('text',[
    'Les clients comprennent mieux les réponses ?','Comprends mieux les réponses !'])
def test_question_and_request_keep_their_force(text):
    f=parse_utterance(text);bare=parse_utterance(text.replace('mieux ',''))
    assert degree(f)
    assert [(u.pragmatic,u.epistemic) for u in f.units]==[(u.pragmatic,u.epistemic) for u in bare.units]
    assert f.boundary==bare.boundary

def test_case_and_punctuation_do_not_depend_on_reference_sentence():
    f=parse_utterance('je veux surtout que les clients comprennent mieux les réponses')
    u=understand(f)
    assert objects(u)==['les réponses'] and degree(f) and f.closure

def test_factual_verification_is_still_distinct_from_syntactic_degree():
    f=parse_utterance('Les clients comprennent mieux les réponses.')
    # evidence_needs is not a generic truth-verification field for all verbs.
    from app.semantic.lattice.native_realization import realize_semantic_relation
    native=realize_semantic_relation(subject='Une proposition',verb_lemma='pouvoir',
        obj='porter sur « comprendre mieux les réponses »',mood='conditional',polarity='affirmative')
    assert native['text'] and native['is_world_fact_established'] is False
    assert f.boundary['readonly'] is True and f.boundary['memory_write'] is False
