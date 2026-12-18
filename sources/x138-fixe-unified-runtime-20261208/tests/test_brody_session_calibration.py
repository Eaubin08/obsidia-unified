"""Offline session declarations; simulated speakers, never personal profiles."""
import copy,json,os
from pathlib import Path
import pytest
from apps.obsidia_api import brody_user_expression_calibration as calibration
from apps.obsidia_api import brody_editorial_composition as composer
from tests.test_brody_user_expression_calibration import event,packet
from tests.test_brody_exploratory_dimensions import RAW_SERVICE

RAW=["améliore le service client", "je veux surtout que les clients comprennent mieux les réponses",
     "faut pas que sa fasse robot", "non, je parle pas du ton, je parle du fait qu'une personne doit pouvoir reprendre la conversation",
     "maintenant explique comment l'IA peut aider sans remplacer la personne"]

def turn(text,key='t1',**updates):
    result={'id':key,'text':text,'emitter_id':'speaker-a','session_id':'session-a',
            'scope_id':'service','perspective_id':None,'role':'user','source_ref':'fixture:'+key,'declarations':[]}
    result.update(updates);return result

def run(turns,**kw):
    args={'emitter_id':'speaker-a','session_id':'session-a','scope_id':'service'};args.update(kw)
    return calibration.calibrate_session_expressions(turns,**args)

def sequence():return [turn(t,'t'+str(i+1)) for i,t in enumerate(RAW)]

def test_ambiguous_goal_does_not_invent_metric_or_preference():
    r=run([turn(RAW[0])])
    assert r['original_expressions']==[RAW[0]] and r['provisional_preferences']==[]
    assert r['selected_criterion'] is None and r['operational_plan_status']=='HOLD'
    assert 'GOAL_MEANING_OPEN' in r['uncertainties']

def test_raw_five_turns_keep_parser_gaps_and_no_fake_correction():
    r=run(sequence())
    assert r['status']=='SESSION_CALIBRATION_PARTIAL'
    assert r['original_expressions']==RAW
    assert all(x['text']==RAW[i] for i,x in enumerate(r['turns']))
    # T2 now has an explicit object and a separately represented degree.
    assert not r['turns'][1]['analysis']['missing']
    unit=next(u for u in r['turns'][1]['analysis']['units'] if u['lemma']=='comprendre')
    assert [a['text'] for a in unit['objects']]==['les réponses']
    assert any(m['unit']==unit['id'] and m['kind']=='COMPARATIVE_DEGREE'
               and m['value']=='BETTER_UNSPECIFIED_STANDARD'
               for m in r['turns'][1]['analysis']['manner_modifiers'])
    assert r['turns'][2]['analysis']['missing']
    assert r['turns'][3]['analysis']['missing']
    assert not r['interpretation_revisions']
    assert not any(x.get('value')=='ton' for x in r['provisional_preferences'])
    assert r['multiturn_understanding']=='HOLD'

def test_required_five_turn_acceptance():
    # Mission acceptance criterion stays RED if the real grammar cannot deliver.
    r=run(sequence())
    assert r['multiturn_understanding']=='DEMONSTRATED',r['pending_dependencies']

def test_explicit_first_person_preference_is_temporary_not_lexical_knowledge():
    r=run([turn('Je préfère la qualité des réponses.')])
    assert r['provisional_preferences']
    p=r['provisional_preferences'][0]
    assert p['value']=='la qualité des réponses' and p['kind']=='DECLARED_PREFERENCE'
    assert p['verified_fact'] is False and p['semantic_resolution'] is False
    assert p['source_turn']=='t1' and p['status']=='PROVISIONAL_SESSION_DECLARATION'
    assert r['durable_profile_established'] is False

def test_two_positive_preferences_remain_alternatives_not_majority_vote():
    r=run([turn('Je préfère la qualité des réponses.'),turn('Je préfère la présence humaine.','t2')])
    assert {p['value'] for p in r['provisional_preferences']}=={'la qualité des réponses','la présence humaine'}
    assert r['selected_preference'] is None

def test_negation_is_conflict_not_implicit_correction():
    r=run([turn('Je préfère la qualité des réponses.'),turn('Je ne préfère pas la qualité des réponses.','t2')])
    assert r['conflicts'] and not r['interpretation_revisions']
    assert not r['provisional_preferences']
    assert len(r['declarations'])==2
    assert r['multiturn_understanding']=='HOLD'

def test_explicit_supplied_correction_reuses_original_contract_without_claiming_raw_inference():
    e1=event(emitter='speaker-a',session='session-a',scope='service')
    e2=event('e2',value='la présence humaine',operation='CORRECT',supersedes=['e1'],emitter='speaker-a',session='session-a',scope='service')
    r=run([turn(e1['source_text'],declarations=[e1]),turn(e2['source_text'],'t2',declarations=[e2])])
    assert r['interpretation_revisions']==[{'event_ref':'e2','supersedes':['e1'],'basis':'EXPLICIT_SUPPLIED_ANNOTATION_NOT_RAW_INFERENCE'}]
    assert r['supplied_calibration']['evidence'][0]['status']=='SUPERSEDED_BY_SUPPLIED_CORRECTION'
    assert len(r['supplied_calibration']['evidence'])==2

def test_supplied_correction_spans_must_bind_actual_turn():
    e=event(emitter='speaker-a',session='session-a',scope='service')
    r=run([turn('Je préfère la qualité des réponses.',declarations=[e])])
    assert r['status']=='HOLD' and r['reason']=='DECLARATION_NOT_BOUND_TO_RAW_TURN'

@pytest.mark.parametrize('role',['assistant','system'])
def test_other_roles_not_used_as_user_preferences(role):
    r=run([turn('Je préfère la qualité des réponses.',role=role)])
    assert not r['provisional_preferences']

@pytest.mark.parametrize('field,value',[('emitter_id','speaker-b'),('session_id','session-b'),('scope_id','another-scope')])
def test_foreign_context_not_reused(field,value):
    r=run([turn('Je préfère la qualité des réponses.',**{field:value})])
    assert not r['provisional_preferences'] and r['turns'][0]['use_status']=='OUT_OF_CURRENT_SCOPE'

def test_no_session_or_speaker_is_inferred():
    r=run([turn('Je préfère la qualité des réponses.')],emitter_id=None)
    assert r['status']=='HOLD' and not r['provisional_preferences']

def test_two_sessions_no_implicit_inheritance():
    a=run([turn('Je préfère la qualité des réponses.')]);assert a['provisional_preferences']
    b=run([turn(RAW[0],emitter_id='speaker-b',session_id='session-b')],emitter_id='speaker-b',session_id='session-b')
    assert not b['provisional_preferences'] and b['selected_preference'] is None

def test_closed_session_does_not_promote_or_keep_active_preference():
    r=run([turn('Je préfère la qualité des réponses.')],closed=True)
    assert r['status']=='SESSION_CLOSED' and not r['provisional_preferences']
    assert r['declarations'] and r['memory_write'] is False and r['canonical_write'] is False

def test_changed_perspective_does_not_reinterpret_old_declaration():
    r=run([turn('Je préfère la qualité des réponses.',perspective_id='business'),turn(RAW[0],'t2',perspective_id='client')])
    assert not r['provisional_preferences']
    assert r['declarations'][0]['perspective_id']=='business'

@pytest.mark.parametrize('text',['Il préfère la qualité des réponses.','Je préférerais la qualité des réponses.','Si je préfère la qualité des réponses, explique.','« Je préfère la qualité des réponses. »','Paul dit que je préfère la qualité des réponses.'])
def test_non_current_first_person_assertion_not_promoted(text):
    assert not run([turn(text)])['provisional_preferences']

@pytest.mark.parametrize('text',['faut pas que sa fasse robot','faut pas que ça fasse robot','svp explique','Explique !','Explique.'])
def test_original_spelling_and_punctuation_never_overwritten(text):
    r=run([turn(text)])
    assert r['original_expressions']==[text] and r['turns'][0]['text']==text
    assert all(c['applied_to_source'] is False for c in r['turns'][0]['calibration'].get('normalization_candidates',[]))

def test_no_implicit_history_or_preference_survives_next_call():
    run([turn('Je préfère la qualité des réponses.')])
    assert run([turn(RAW[0])])['provisional_preferences']==[]

def test_duplicate_turn_alias_does_not_establish_habit():
    r=run([turn('Je préfère la qualité des réponses.'),turn('Je préfère la qualité des réponses.','t2')])
    assert len(r['provisional_preferences'])==1 and r['durable_profile_established'] is False

def test_inputs_outputs_do_not_alias():
    turns=[turn('Je préfère la qualité des réponses.')];saved=copy.deepcopy(turns)
    r=run(turns);r['turns'][0]['text']='changed'
    assert turns==saved

@pytest.mark.parametrize('bad',[None,{},'turn',[],[{}]])
def test_malformed_turn_list_fails_closed(bad):
    assert run(bad)['status']=='HOLD'

def test_invalid_output_and_false_boolean_are_not_validated():
    turns=[turn('Je préfère la qualité des réponses.')];r=run(turns)
    assert calibration.validate_session_calibration(turns,r,emitter_id='speaker-a',session_id='session-a',scope_id='service')
    r['canonical_write']=0
    assert not calibration.validate_session_calibration(turns,r,emitter_id='speaker-a',session_id='session-a',scope_id='service')

def test_unknown_content_never_becomes_established_fact():
    r=run([turn('Je préfère zxqvortex.')])
    assert not r['provisional_preferences']
    assert any(t['pre_reasoning']['unknowns'] for t in r['turns'])

def test_memory_and_authority_boundaries_are_explicit():
    r=run(sequence())
    for key in ['memory_write','canonical_write','execution_authorized','publication_permitted']:
        assert r[key] is False
    assert r['decision_authority']=='KX108_ONLY' and r['memory_status']=='MEMORY_WRITE_HOLD'
    assert r['human_review_required'] is True

@pytest.mark.parametrize('version',['V1','V2'])
def test_native_reply_preserves_context_and_base_limitations(version):
    turns=[turn('Je préfère la qualité des réponses.'),turn(RAW_SERVICE,'t2')]
    r=composer.compose_session_contextual_exploration(turns,version=version,emitter_id='speaker-a',session_id='session-a',scope_id='service')
    assert r['status']=='SESSION_CONSULTATIVE_RESPONSE_AVAILABLE',r['hold_reasons']
    assert 'qualité des réponses' in r['text']
    assert r['base_response']['original_expression']==RAW_SERVICE
    assert r['base_response']['base_exploration']['operational_plan_status']=='HOLD'
    assert r['author']=='BRODY' and r['model_calls']==0 and not r['publication_permitted']
    assert all(s['provenance'] and s['world_fact_established'] is False for s in r['sentences'])

@pytest.mark.parametrize('gate',['HOLD','BLOCK'])
def test_governance_refusal_preserved(gate):
    r=composer.compose_session_contextual_exploration([turn(RAW_SERVICE)],emitter_id='speaker-a',session_id='session-a',scope_id='service',gate_snapshot={'decision':gate})
    assert r['status']=='HOLD' and not r['text']

def test_five_turns_real_response_and_artifacts():
    a=Path(os.environ['OBSIDIA_EDITORIAL_CAPACITY_ARTIFACTS'])
    for n in range(1,6):
        r=run(sequence()[:n]);(a/f'SESSION_A_T{n}.json').write_text(json.dumps(r,ensure_ascii=False,indent=2),encoding='utf-8')
    for v in ['V1','V2']:
        r=composer.compose_session_contextual_exploration(sequence(),version=v,emitter_id='speaker-a',session_id='session-a',scope_id='service')
        (a/f'REQUESTED_RAW_{v}.json').write_text(json.dumps(r,ensure_ascii=False,indent=2),encoding='utf-8')
        assert r['status']=='HOLD' and not r['text']
        good=composer.compose_session_contextual_exploration([turn('Je préfère la qualité des réponses.'),turn(RAW_SERVICE,'t2')],version=v,emitter_id='speaker-a',session_id='session-a',scope_id='service')
        (a/f'SUPPORTED_{v}.json').write_text(json.dumps(good,ensure_ascii=False,indent=2),encoding='utf-8')


@pytest.mark.parametrize('text',["Est-ce que je veux améliorer le service client ?", "Je préfère la qualité des réponses si le client refuse.", "Je préfère la qualité des réponses. Il répond."])
def test_open_or_conditional_context_not_promoted_as_current_unconditional_declaration(text):
    r=run([turn(text)])
    assert not r['provisional_preferences'] and not any(p['kind']=='DECLARED_DESIRE' for p in r['declarations'])

def test_true_voice_direct_rejects_partial_session():
    from apps.obsidia_api.brody_true_voice_adapter import realize_session_preference_questions
    turns=[turn('Je préfère la qualité des réponses.'),turn(RAW[2],'t2')]
    r=run(turns);assert r['status']=='SESSION_CALIBRATION_PARTIAL'
    v=realize_session_preference_questions(turns,r,emitter_id='speaker-a',session_id='session-a',scope_id='service')
    assert v['status']=='HOLD' and not v['sentences']

def test_clarify_declaration_is_retained_not_changed_to_allow():
    r=run([turn('Je préfère la qualité des réponses.')])
    assert r['turns'][0]['cognitive_guard']['router']['gate_verdict']=='CLARIFY'
    assert r['provisional_preferences'] and r['execution_authorized'] is False
    response=composer.compose_session_contextual_exploration([turn('Je préfère la qualité des réponses.')],emitter_id='speaker-a',session_id='session-a',scope_id='service')
    assert response['status']=='HOLD'

@pytest.mark.parametrize('refusal',['HOLD','BLOCK','DENY','UNKNOWN'])
def test_historical_router_refusal_prevents_reuse(monkeypatch,refusal):
    real=composer._canonical_consultative_exploration_guard
    def gate(text,**kw):
        out=real(text,**kw)
        if text.startswith('Je préfère'):
            out['router']['gate_verdict']=refusal
            if 'CANONICAL_ROUTER_REFUSAL' not in out['hold_reasons']:out['hold_reasons'].append('CANONICAL_ROUTER_REFUSAL')
        return out
    monkeypatch.setattr(composer,'_canonical_consultative_exploration_guard',gate)
    r=run([turn('Je préfère la qualité des réponses.'),turn(RAW_SERVICE,'t2')])
    assert r['status']=='SESSION_CALIBRATION_PARTIAL' and not r['provisional_preferences']

def test_supplied_correction_cannot_silently_cross_perspective():
    e1=event(emitter='speaker-a',session='session-a',scope='service')
    e2=event('e2',value='la présence humaine',operation='CORRECT',supersedes=['e1'],emitter='speaker-a',session='session-a',scope='service')
    r=run([turn(e1['source_text'],declarations=[e1],perspective_id='business'),turn(e2['source_text'],'t2',declarations=[e2],perspective_id='client')])
    assert r['status']=='HOLD' and r['reason']=='CORRECTION_PERSPECTIVE_MISMATCH'

def test_return_to_previous_meaning_is_new_supplied_revision_not_automatic_restore():
    e1=event(emitter='speaker-a',session='session-a',scope='service')
    e2=event('e2',value='la présence humaine',operation='CORRECT',supersedes=['e1'],emitter='speaker-a',session='session-a',scope='service')
    e3=event('e3',operation='CORRECT',supersedes=['e2'],emitter='speaker-a',session='session-a',scope='service')
    r=run([turn(e1['source_text'],declarations=[e1]),turn(e2['source_text'],'t2',declarations=[e2]),turn(e3['source_text'],'t3',declarations=[e3])])
    assert r['interpretation_revisions'][-1]['event_ref']=='e3'
    assert [x['status'] for x in r['supplied_calibration']['evidence'][:2]]==['SUPERSEDED_BY_SUPPLIED_CORRECTION']*2
    assert len(r['versions'])==3 and r['versions'][0]['supplied_event_refs']==['e1']

def test_variation_observations_count_sources_not_durable_habits():
    r=run([turn('Explique !'),turn('Explique.','t2')])
    assert r['session_linguistic_observations']
    assert all(o['semantic_equivalence']=='NOT_ESTABLISHED' and o['profile_established'] is False for o in r['session_linguistic_observations'])
    assert r['original_expressions']==['Explique !','Explique.']

def test_absence_of_corpus_keeps_session_hold(monkeypatch):
    from periphery.language import lexical_calibrator
    monkeypatch.setattr(lexical_calibrator,'calibrate_lexical_with_corpus',lambda *a,**kw:{'status':'SOURCE_UNAVAILABLE','corpus_status':'UNAVAILABLE'})
    assert run([turn('Je préfère la qualité des réponses.')])['status']=='HOLD'

@pytest.mark.parametrize('version',['V1','V2'])
def test_c275_cannot_be_bypassed_by_session_context(monkeypatch,version):
    import periphery.language.pre_response_calibrator as cal
    real=cal.calibrate_pre_response
    def deny(**kw):
        r=real(**kw)
        if 'préférence déclarée' in kw['candidate_response']:
            r.update(status='HOLD',calibration_required=True)
        return r
    monkeypatch.setattr(cal,'calibrate_pre_response',deny)
    r=composer.compose_session_contextual_exploration([turn('Je préfère la qualité des réponses.'),turn(RAW_SERVICE,'t2')],version=version,emitter_id='speaker-a',session_id='session-a',scope_id='service')
    assert r['status']=='HOLD' and r['text']==''

@pytest.mark.parametrize('field,value',[('memory_write',True),('canonical_write',True),('decision_authority','OTHER')])
def test_invalid_supplied_authority_or_writer_never_admitted(field,value):
    e=event(emitter='speaker-a',session='session-a',scope='service');e[field]=value
    r=run([turn(e['source_text'],declarations=[e])])
    assert r['status']=='HOLD'


def test_declared_perspective_is_transported_by_existing_sens_contract_not_inferred():
    r=run([turn('Je préfère la qualité des réponses.',perspective_id='business')])
    row=r['turns'][0]
    assert row['session_sens_context']['perspective_id']=='business'
    assert row['session_sens_context']['intention'] is None
    assert row['session_sens_context']['participants']['emitter']=='speaker-a'
    assert row['session_sens_snapshot']['status']=='OPEN'
    assert row['calibration']['sens_context']['perspective_id'] is None

@pytest.mark.parametrize('field,value',[('id',[]),('supersedes',None),('supersedes',[{}]),('supersedes','e1')])
def test_malformed_annotation_fails_closed_without_exception(field,value):
    e=event(emitter='speaker-a',session='session-a',scope='service');e[field]=value
    r=run([turn(e['source_text'],declarations=[e])])
    assert r['status']=='HOLD'

def test_normalization_is_not_semantic_selection_on_question_vs_assertion():
    r=run([turn('Je préfère la qualité des réponses.'),turn('Je préfère la qualité des réponses ?','t2')])
    assert r['session_linguistic_observations']
    assert all(x['semantic_equivalence']=='NOT_ESTABLISHED' for x in r['session_linguistic_observations'])
    assert not any(x['source_turn']=='t2' for x in r['declarations'])
