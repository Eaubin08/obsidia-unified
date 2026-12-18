"""Oral clauses are linguistic evidence, never canonical preferences."""
import copy
import pytest
from dataclasses import asdict
from app.semantic.lattice.french_grammar import parse_utterance
from app.semantic.lattice.lexicon import lookup
from app.semantic.lattice.event_index import build_frame_event_index
from apps.obsidia_api.brody_user_expression_calibration import calibrate_user_expression,validate_user_expression_calibration

RAW='faut pas que sa fasse robot'
CASES=['Il ne faut pas que cela fasse robot.','Faut pas que ça fasse robot.',
       'Faut pas que sa fasse robot.','Je ne veux pas que ça fasse robot.',
       'Il faut que ça fasse naturel.','Ça fait robot.','Ça ne fait pas robot.',
       'Il ne faut pas que la réponse fasse robot.','Il faut que le robot fasse une réponse.']

def cal(text):return calibrate_user_expression(text,emitter_id='fixture-a',session_id='fixture-session',scope_id='fixture-scope')
def forms(packet):return [c for c in packet['normalization_candidates'] if c['kind']=='ORTHOGRAPHIC_SUBJECT_CANDIDATE']

@pytest.mark.parametrize('text',CASES)
def test_original_and_no_canonical_promotion(text):
    p=cal(text)
    assert p['original_expression']==text
    assert p['source_analysis']==__import__('json').loads(__import__('json').dumps(asdict(parse_utterance(text))))
    assert all(c['applied_to_source'] is False and c['semantic_selection'] is False for c in p['normalization_candidates'])
    assert p['lexical_preferences']==[] and p['boundary']['memory_write'] is False
    assert p['boundary']['decision_authority']=='KX108_ONLY'

def test_fasse_is_already_in_existing_lexicon():
    rows,_=lookup('fasse');assert any(lemma=='faire' and 'SUBJ' in feats for lemma,feats in rows)

@pytest.mark.parametrize('text',['Il ne faut pas que cela fasse robot.','Faut pas que ça fasse robot.',
                              'Il faut que ceci fasse une réponse.'])
def test_standard_subject_and_subjunctive_clause_not_false_celer(text):
    f=parse_utterance(text)
    assert not any(u.predicate=='CELER' for u in f.units)
    child=next(u for u in f.units if u.lemma=='faire');host=next(u for u in f.units if u.predicate=='NEED')
    assert child.verb_form=='FINITE' and child.embedded_under==host.id
    assert child.subject in {'cela','ça','ceci'}

def test_actual_celer_verb_not_erased_by_demonstrative_rule():
    f=parse_utterance('Il cela un secret.')
    assert any(u.lemma=='celer' for u in f.units)

@pytest.mark.parametrize('text',['Faut pas que ça fasse robot.','Il ne faut pas que la réponse fasse robot.',
                              'Il faut que le robot fasse une réponse.'])
def test_need_is_impersonal_without_invented_subject(text):
    f=parse_utterance(text);u=next(u for u in f.units if u.predicate=='NEED')
    assert u.action_agent=='IMPERSONAL'
    if text.startswith('Faut'):assert u.subject is None

@pytest.mark.parametrize('text',['Faut pas que ça fasse robot.','Il ne faut pas que cela fasse robot.',
    'Je ne veux pas que ça fasse robot.','Il ne faut pas que le robot fasse une réponse.',
    'Je veux pas que ça fasse une réponse.'])
def test_negated_governor_does_not_admit_positive_child_request(text):
    f=parse_utterance(text);host=f.units[0];child=next(u for u in f.units if u.lemma=='faire')
    assert host.polarity=='negative' and child.polarity=='positive'
    assert child.pragmatic not in {'REQUESTED','INDIRECT_REQUEST','FORBIDDEN','ASSERTED'}
    assert child.epistemic=='UNRESOLVED_GOVERNANCE' and child.embedded_under==host.id
    assert 'negated_scope_open:'+child.id in f.ambiguities and not f.closure
    assert f.constraints==()

def test_oral_negation_not_silently_promoted_to_written_prohibition():
    f=parse_utterance('Faut pas que ça fasse robot.');u=f.units[0]
    assert u.ne_omitted is True and u.negation_confirmed is False
    assert not f.constraints

@pytest.mark.parametrize('text',['Ça fait robot.','Ça ne fait pas robot.','Il faut que ça fasse naturel.','Ça fait propre.'])
def test_bare_faire_function_remains_unresolved_not_fabrication(text):
    f=parse_utterance(text);u=next(u for u in f.units if u.lemma=='faire')
    assert any(':unresolved_faire_function_of='+u.id in m for m in f.missing)
    assert u.epistemic=='UNRESOLVED_GOVERNANCE' and not f.closure
    claims=build_frame_event_index(f).events()
    assert all(e.occurrence_claim.value not in {'ASSERTED_REALIZED','ASSERTED_NOT_REALIZED'} for e in claims if e.predicate_ref==u.id)

@pytest.mark.parametrize('text,obj',[
    ('Il faut que le robot fasse une réponse.','une réponse'),('Il faut que ça fasse un robot.','un robot')])
def test_determined_object_and_actor_not_confused_with_bare_predication(text,obj):
    f=parse_utterance(text);child=next(u for u in f.units if u.lemma=='faire')
    assert [a.text for a in child.objects]==[obj]
    assert not any('unresolved_faire_function' in m for m in f.missing)
    if 'le robot fasse' in text:assert child.subject=='robot'
    assert any(r.kind=='WANTS' and r.target==child.id for r in f.relations)

def test_nonstandard_subject_normalization_is_candidate_only_with_span():
    p=cal(RAW);cs=forms(p)
    assert len(cs)==1 and cs[0]['proposed_form']=='faut pas que ça fasse robot'
    c=cs[0]
    assert p['original_expression'][c['source_span'][0]:c['source_span'][1]]=='sa'
    assert c['assumption']=='DEMONSTRATIVE_SUBJECT_NOT_ESTABLISHED'
    assert c['candidate_frame']['raw']==c['proposed_form']
    assert p['source_analysis']['missing'] and len(p['source_analysis']['units'])==1
    assert c['candidate_sens_snapshot']['status']=='OPEN'
    assert c['candidate_frame']['missing']
    assert p['contextual_interpretation_candidates']
    assert p['boundary']['verified_fact'] is False

@pytest.mark.parametrize('text',['Sa réponse reste disponible.','Il faut que sa réponse reste disponible.','Je regarde sa réponse.'])
def test_possessive_sa_not_globally_normalized(text):
    assert forms(cal(text))==[]

def test_no_automatic_ton_or_psychological_preference():
    p=cal(RAW)
    assert p['lexical_preferences']==[] and p['linguistic_observations']==[]
    assert not any(i.get('meaning') is not None for i in p['interpretations'])
    assert all(i['semantic_selection'] is False for i in p['contextual_interpretation_candidates'])

def test_candidate_tampering_fails_validation():
    p=cal(RAW)
    assert validate_user_expression_calibration(RAW,p,emitter_id='fixture-a',session_id='fixture-session',scope_id='fixture-scope')
    bad=copy.deepcopy(p);forms(bad)[0]['semantic_selection']=True
    assert not validate_user_expression_calibration(RAW,bad,emitter_id='fixture-a',session_id='fixture-session',scope_id='fixture-scope')

def test_candidate_transported_by_session_without_admission_or_memory():
    from tests.test_brody_session_calibration import sequence,run
    r=run(sequence()[:3]);row=r['turns'][-1]
    assert forms(row['calibration'])
    assert row['analysis']['raw']==RAW and row['analysis']['missing']
    assert r['status']=='SESSION_CALIBRATION_PARTIAL' and r['multiturn_understanding']=='HOLD'
    assert r['memory_write'] is False and r['canonical_write'] is False

def test_same_words_do_not_erase_question_or_condition_context():
    f=parse_utterance('Il ne faut pas que ça fasse robot ?')
    assert f.surface_act=='interrogative' and f.constraints==() and not f.closure

def test_non_retrieval_and_no_writer_from_normalization():
    p=cal(RAW)
    assert p['boundary']['allowed_to_act'] is False and p['boundary']['canonical_write'] is False
    assert all(c['applied_to_source'] is False for c in p['normalization_candidates'])


@pytest.mark.parametrize('text',[
    'Paul dit qu’il ne faut pas que ça fasse robot.',
    'Si il ne faut pas que ça fasse robot, explique.',
    'Il ne faut pas que ça fasse une réponse ?',
    'Il ne faut pas que ça ne fasse pas robot.'])
def test_embedded_negative_scope_never_cancels_or_becomes_permission(text):
    f=parse_utterance(text)
    children=[u for u in f.units if u.lemma=='faire']
    assert children
    for u in children:
        assert u.pragmatic not in {'REQUESTED','INDIRECT_REQUEST','FORBIDDEN'}
        assert u.epistemic=='UNRESOLVED_GOVERNANCE'
    assert not f.closure and not f.constraints

@pytest.mark.parametrize('subject',['Cela','Ceci','Ça'])
def test_demonstrative_slot_not_verb_celer(subject):
    f=parse_utterance(subject+' faisait une réponse.')
    assert not any(u.lemma=='celer' for u in f.units)
    assert any(u.lemma=='faire' and u.subject==subject.lower() for u in f.units)

@pytest.mark.parametrize('text',['Paul fait attention.','Paul fait confiance.','Paul fait peur.','Paul fait sens.'])
def test_unlicensed_bare_faire_idioms_remain_explicitly_open(text):
    f=parse_utterance(text)
    assert any('unresolved_faire_function' in m for m in f.missing)
    assert not f.closure

def test_causative_is_not_classified_as_bare_appearance():
    text='Il faut faire répondre le robot.'
    f=parse_utterance(text)
    assert f.raw==text and any(u.lemma=='répondre' for u in f.units)
    assert not any('unresolved_faire_function' in m for m in f.missing)

def test_source_lexical_unknowns_are_not_replaced_with_candidates():
    from periphery.language.lexical_calibrator import calibrate_lexical_with_corpus
    expected=calibrate_lexical_with_corpus(RAW,language='fr')
    p=cal(RAW)
    assert p['lexical_snapshot']==expected
    assert p['source_analysis']['raw']!=forms(p)[0]['candidate_frame']['raw']
    assert p['source_analysis']['raw']==RAW

def test_corpus_unavailable_does_not_become_success(monkeypatch):
    import periphery.language.lexical_calibrator as lexical
    monkeypatch.setattr(lexical,'calibrate_lexical_with_corpus',lambda *a,**kw:{'status':'SOURCE_UNAVAILABLE','corpus_status':'UNAVAILABLE'})
    p=cal(RAW)
    assert p['status']=='HOLD' and p['reason']=='LEXICAL_CALIBRATION_UNAVAILABLE'
    assert all(c['semantic_selection'] is False for c in p['normalization_candidates'])

def test_no_memory_preference_added_after_supplied_clarification_is_absent():
    p=cal(RAW)
    assert p['supplied_context'] is None if 'supplied_context' in p else True
    assert all(x.get('meaning') is None for x in p['interpretations'])
    assert p['boundary']['memory_status']=='MEMORY_WRITE_HOLD'

def test_next_session_does_not_retain_a_normalization_candidate():
    from apps.obsidia_api.brody_user_expression_calibration import calibrate_session_expressions
    from tests.test_brody_session_calibration import turn
    a=calibrate_session_expressions([turn(RAW)],emitter_id='speaker-a',session_id='session-a',scope_id='service')
    assert forms(a['turns'][0]['calibration'])
    b=calibrate_session_expressions([turn('Explique.',emitter_id='speaker-b',session_id='session-b')],emitter_id='speaker-b',session_id='session-b',scope_id='service')
    assert forms(b['turns'][0]['calibration'])==[]
    assert not b['provisional_preferences']


@pytest.mark.parametrize('word',['robot','Robot','ROBOT'])
def test_case_does_not_license_a_bare_faire_construction(word):
    f=parse_utterance('Ça fait '+word+'.')
    assert any('unresolved_faire_function' in m for m in f.missing)
    assert not f.closure
    assert next(u for u in f.units if u.lemma=='faire').epistemic=='UNRESOLVED_GOVERNANCE'

def test_missing_corpus_does_not_remove_local_function_guard(monkeypatch):
    import app.semantic.lattice.lexical_corpus as corpus
    def absent(*a,**kw):raise OSError('FIXTURE_CORPUS_UNAVAILABLE')
    monkeypatch.setattr(corpus,'lookup_surface_form',absent)
    f=parse_utterance('Ça fait robot.')
    assert not f.closure and any('unresolved_faire_function' in m for m in f.missing)

def test_symbolic_argument_is_not_rewritten_as_appearance():
    f=parse_utterance('Paul fait P.')
    assert any(a.head=='p' for u in f.units for a in u.objects)
    assert not any('unresolved_faire_function' in m for m in f.missing)
