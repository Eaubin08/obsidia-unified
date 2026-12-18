"""Synthetic supplied-session evidence; never an actual user's stored profile."""
import copy,json,os,importlib
from pathlib import Path
import pytest
from apps.obsidia_api import brody_editorial_composition as editor
from tests.test_brody_exploratory_dimensions import RAW_SERVICE as BRIEF

def module():return importlib.import_module('apps.obsidia_api.brody_user_expression_calibration')

def event(key='e1',surface='améliorer',value='la qualité des réponses',kind='MEANING_DECLARATION',
          facet='SEMANTIC_SCOPE',emitter='fixture-user-a',session='fixture-session',scope='service-client',
          operation='DECLARE',supersedes=(),role='user',source_ref=None):
    text=('Je corrige' if operation=='CORRECT' else 'Pour ce contexte')+' « '+surface+' » : « '+value+' ».'
    i=text.index(surface);j=text.rindex(value)
    return {'id':key,'emitter_id':emitter,'session_id':session,'scope_id':scope,'kind':kind,'facet':facet,
        'operation':operation,'supersedes':list(supersedes),'source_role':role,'source_ref':source_ref or 'fixture:'+key,
        'source_text':text,'surface':surface,'surface_span':[i,i+len(surface)],'value':value,'value_span':[j,j+len(value)]}

def packet(*events):
    return {'schema':'BRODY_SUPPLIED_EXPRESSION_CONTEXT_V1','events':list(events),'readonly':True,
            'memory_write':False,'canonical_write':False,'decision_authority':'KX108_ONLY'}

def calibrate(text=BRIEF,events=None,**kwargs):
    args={'emitter_id':'fixture-user-a','session_id':'fixture-session','scope_id':'service-client',
          'session_context':events};args.update(kwargs)
    return module().calibrate_user_expression(text,**args)

def meanings(r):return [p['meaning'] for p in r['interpretations'] if p['meaning'] is not None]

def test_without_context_there_is_no_invented_user_profile():
    r=calibrate(emitter_id=None,session_id=None,scope_id=None)
    assert r['status']=='CONSULTATIVE_CALIBRATION_AVAILABLE'
    assert r['original_expression']==BRIEF and r['speaker']['emitter_id'] is None
    assert meanings(r)==[] and r['linguistic_observations']==[]
    assert r['style_adaptation']['status']=='NOT_APPLIED'
    assert r['sens_snapshot']['payload']['snapshot']['participants']['emitter'] is None
    assert r['sens_snapshot']['payload']['snapshot']['perspective_id'] is None
    assert r['boundary']['memory_write'] is False and r['boundary']['canonical_write'] is False
    assert r['shazam']['used_for_preference_selection'] is False

@pytest.mark.parametrize('text',[BRIEF,BRIEF.replace('améliorer','ameliorer'),BRIEF.replace("l'IA",'l’IA')])
def test_surface_variants_preserve_original_and_do_not_select_semantics(text):
    r=calibrate(text)
    assert r['original_expression']==text
    assert r['comparison_key']==module().calibrate_user_expression(BRIEF)['comparison_key']
    assert r['normalization_candidates']
    assert all(p['applied_to_source'] is False and p['semantic_selection'] is False for p in r['normalization_candidates'])
    assert meanings(r)==[]

@pytest.mark.parametrize('value',['la qualité des réponses','la présence humaine'])
def test_same_expression_gets_distinct_declared_readings_without_new_fact(value):
    r=calibrate(events=packet(event(value=value)))
    assert r['status']=='CONSULTATIVE_CALIBRATION_AVAILABLE'
    assert meanings(r)==[value]
    p=next(p for p in r['interpretations'] if p['meaning'] is not None)
    assert p['verified_fact'] is False and p['semantic_resolution'] is False
    assert p['evidence_refs']==['e1'] and p['target_refs']
    assert p['selection_hint']=='USER_DECLARED_INTERPRETATION'
    assert r['original_expression']==BRIEF

def test_explicit_correction_supersedes_only_its_own_declaration_and_keeps_trace():
    old=event(value='la rapidité des réponses')
    correction=event('e2',value='la qualité des réponses',operation='CORRECT',supersedes=['e1'])
    r=calibrate(events=packet(old,correction))
    assert meanings(r)==['la qualité des réponses']
    assert r['evidence'][0]['status']=='SUPERSEDED_BY_SUPPLIED_CORRECTION'
    assert r['evidence'][0]['event']==old
    assert next(p for p in r['interpretations'] if p['meaning'])['selection_hint']=='USER_DECLARED_CORRECTION'

def test_non_superseded_meanings_remain_open_without_priority_vote():
    r=calibrate(events=packet(event(),event('e2',value='la rapidité des réponses')))
    assert set(meanings(r))=={'la qualité des réponses','la rapidité des réponses'}
    assert 'MULTIPLE_DECLARED_MEANINGS' in r['uncertainties']
    assert all(p['semantic_resolution'] is False for p in r['interpretations'])

@pytest.mark.parametrize('facet',['ORTHOGRAPHY','ABBREVIATION','REGISTER','RECURRENT_FORMULATION'])
def test_consistent_forms_are_counted_only_in_supplied_samples(facet):
    e1=event(surface='IA',value='intelligence artificielle',kind='FORM_EQUIVALENCE',facet=facet)
    e2=event('e2',surface='IA',value='intelligence artificielle',kind='FORM_EQUIVALENCE',facet=facet)
    # A distinct supplied utterance, not the same source replayed with a new ID.
    prefix='Deuxième échantillon fourni : '
    e2['source_text']=prefix+e2['source_text']
    e2['surface_span']=[x+len(prefix) for x in e2['surface_span']]
    e2['value_span']=[x+len(prefix) for x in e2['value_span']]
    r=calibrate(events=packet(e1,e2));o=r['linguistic_observations'][0]
    assert o['consistency']=='CONSISTENT_LOCAL_SAMPLES' and o['sample_count']==2
    assert o['scope']=='SUPPLIED_SESSION_ONLY' and o['profile_established'] is False
    assert meanings(r)==[]

def test_conflicting_form_samples_never_choose_a_majority_mapping():
    a=event(surface='IA',value='intelligence artificielle',kind='FORM_EQUIVALENCE',facet='ABBREVIATION')
    b=event('e2',surface='IA',value='interface automatique',kind='FORM_EQUIVALENCE',facet='ABBREVIATION')
    r=calibrate(events=packet(a,b))
    assert r['linguistic_observations'][0]['consistency']=='CONFLICTING_LOCAL_SAMPLES'
    assert len(r['linguistic_observations'][0]['alternatives'])==2
    assert meanings(r)==[]

def test_replayed_source_is_not_a_second_observation():
    a=event(kind='FORM_EQUIVALENCE',facet='ORTHOGRAPHY',surface='IA',value='ia')
    b=copy.deepcopy(a);b['id']='e2'
    r=calibrate(events=packet(a,b))
    assert r['linguistic_observations'][0]['sample_count']==1
    assert r['evidence'][1]['status']=='REPLAYED_SOURCE_OBSERVATION'

@pytest.mark.parametrize('field,value',[('emitter_id','other'),('session_id','other'),('scope_id','other')])
def test_foreign_scope_or_sender_never_personalizes(field,value):
    e=event();e[field]=value;r=calibrate(events=packet(e))
    assert r['status']=='CONSULTATIVE_CALIBRATION_AVAILABLE'
    assert meanings(r)==[] and r['evidence'][0]['status']=='OUT_OF_CURRENT_SCOPE'

def test_unknown_sender_does_not_acquire_a_supplied_personality():
    r=calibrate(events=packet(event()),emitter_id=None)
    assert meanings(r)==[] and r['speaker']['emitter_id'] is None
    assert r['sens_snapshot']['payload']['snapshot']['perspective_id'] is None

def test_assistant_proposal_is_not_user_preference_evidence():
    r=calibrate(events=packet(event(role='assistant')))
    assert meanings(r)==[] and r['evidence'][0]['status']=='NON_USER_DECLARATION'

@pytest.mark.parametrize('mutation',['surface_span','value_span','source_text','foreign_correction','future_ref','cross_kind','cycle'])
def test_bad_binding_or_correction_reference_holds(mutation):
    a=event();b=event('e2',operation='CORRECT',supersedes=['e1'])
    if mutation=='surface_span':b['surface_span']=[0,1]
    elif mutation=='value_span':b['value_span']=[0,1]
    elif mutation=='source_text':b['source_text']='changed'
    elif mutation=='foreign_correction':b['emitter_id']='other'
    elif mutation=='future_ref':a['operation']='CORRECT';a['supersedes']=['e2']
    elif mutation=='cross_kind':b['kind']='LEXICAL_PREFERENCE';b['facet']='LEXICAL_CHOICE'
    else:b['supersedes']=['e2']
    r=calibrate(events=packet(a,b));assert r['status']=='HOLD' and r['original_expression']==BRIEF

@pytest.mark.parametrize('flag',['memory_write','canonical_write'])
def test_memory_promotion_is_rejected(flag):
    c=packet(event());c[flag]=True;r=calibrate(events=c)
    assert r['status']=='HOLD' and r['boundary']['memory_write'] is False

def test_unknown_preference_field_is_not_inferred_or_trusted():
    c=packet();c['inferred_preference']='speed'
    assert calibrate(events=c)['status']=='HOLD'

def test_no_hidden_learning_after_a_call():
    assert meanings(calibrate(events=packet(event())))
    assert meanings(calibrate())==[]

def test_normalization_candidate_never_changes_original_goal_or_closes_unknown():
    r=calibrate(events=packet(event(kind='FORM_EQUIVALENCE',facet='ORTHOGRAPHY',value='automatiser')))
    assert r['original_expression']==BRIEF and meanings(r)==[]
    assert any(p.get('proposed_form')=='automatiser' for p in r['normalization_candidates'])
    assert all(p['semantic_selection'] is False for p in r['normalization_candidates'])
    assert r['source_analysis']['raw']==BRIEF

@pytest.mark.parametrize('mutation',['preference','original','memory','bool_type','nan'])
def test_calibration_packet_requires_strict_rederivation(mutation):
    c=packet(event());r=calibrate(events=c)
    assert module().validate_user_expression_calibration(BRIEF,r,emitter_id='fixture-user-a',session_id='fixture-session',scope_id='service-client',session_context=c)
    if mutation=='preference':r['interpretations'][0]['meaning']='invented'
    elif mutation=='original':r['original_expression']='rewritten'
    elif mutation=='memory':r['boundary']['canonical_write']=True
    elif mutation=='bool_type':r['boundary']['memory_write']=0
    else:r['uncertainty_probability']=float('nan')
    assert not module().validate_user_expression_calibration(BRIEF,r,emitter_id='fixture-user-a',session_id='fixture-session',scope_id='service-client',session_context=c)

@pytest.mark.parametrize('case',['none','explicit','corrected','multiple'])
@pytest.mark.parametrize('version',['V1','V2'])
def test_service_replay_context_enriches_questions_not_operational_admission(case,version):
    c=None
    if case=='explicit':c=packet(event())
    elif case=='corrected':c=packet(event(value='la rapidité des réponses'),event('e2',operation='CORRECT',supersedes=['e1']))
    elif case=='multiple':c=packet(event(),event('e2',value='la présence humaine'))
    r=editor.compose_user_contextual_exploration(BRIEF,version=version,emitter_id='fixture-user-a',session_id='fixture-session',scope_id='service-client',session_context=c)
    assert r['status']=='CONTEXTUAL_EXPLORATION_AVAILABLE',r['hold_reasons']
    assert r['original_expression']==BRIEF and r['memory_write'] is False
    assert r['base_exploration']['operational_plan_status']=='HOLD'
    assert r['base_exploration']['operational_plan']['criteria']==[]
    if case=='none':assert not r['contextual_questions']
    else:assert 'qualité des réponses' in r['text']
    if case=='multiple':assert 'présence humaine' in r['text']
    if case=='corrected':assert 'rapidité des réponses' not in r['text']
    assert r['human_review_required'] is True and r['publication_permitted'] is False
    assert editor.validate_user_contextual_exploration(BRIEF,r,emitter_id='fixture-user-a',session_id='fixture-session',scope_id='service-client',session_context=c)
    a=Path(os.environ['OBSIDIA_EDITORIAL_CAPACITY_ARTIFACTS'])
    (a/('REPLAY_'+case+'_'+version+'.json')).write_text(json.dumps(r,ensure_ascii=False,indent=2),encoding='utf-8')

def test_original_hold_is_not_repaired_by_a_user_preference(monkeypatch):
    original=editor.compose_native_observable_exploration
    def refused(*args,**kwargs):
        r=original(*args,**kwargs);r['status']='HOLD';r['hold_reasons'].append('PRE_REASONING_UNRESOLVED_DEPENDENCY');return r
    monkeypatch.setattr(editor,'compose_native_observable_exploration',refused)
    r=editor.compose_user_contextual_exploration(BRIEF,session_context=packet(event()),emitter_id='fixture-user-a',session_id='fixture-session',scope_id='service-client')
    assert r['status']=='HOLD' and r['text']==''

def test_new_context_text_is_checked_by_c275(monkeypatch):
    from periphery.language import pre_response_calibrator as c275
    original=c275.calibrate_pre_response
    def refused(**kwargs):
        r=original(**kwargs)
        if 'qualité des réponses' in kwargs['candidate_response']:r['calibration_required']=True
        return r
    monkeypatch.setattr(c275,'calibrate_pre_response',refused)
    r=editor.compose_user_contextual_exploration(BRIEF,session_context=packet(event()),emitter_id='fixture-user-a',session_id='fixture-session',scope_id='service-client')
    assert r['status']=='HOLD' and r['text']==''

def test_lexical_preference_does_not_mutate_cognitive_content_or_style():
    e=event(kind='LEXICAL_PREFERENCE',facet='LEXICAL_CHOICE',value='optimiser')
    r=editor.compose_user_contextual_exploration(BRIEF,session_context=packet(e),emitter_id='fixture-user-a',session_id='fixture-session',scope_id='service-client')
    assert r['status']=='CONTEXTUAL_EXPLORATION_AVAILABLE'
    assert not r['contextual_questions'] and 'optimiser' not in r['text']
    assert r['calibration']['style_adaptation']['status']=='NOT_APPLIED'


@pytest.mark.parametrize('field',['kind','facet','operation','source_role'])
def test_malformed_enum_is_a_hold_not_an_uncaught_schema_failure(field):
    e=event();e[field]=[]
    assert calibrate(events=packet(e))['status']=='HOLD'


def test_correction_hint_survives_merging_an_identical_current_meaning():
    c=packet(event(),event('e2',value='la rapidité des réponses'),
             event('e3',operation='CORRECT',supersedes=['e2']))
    r=calibrate(events=c);p=next(p for p in r['interpretations'] if p['meaning'])
    assert p['selection_hint']=='USER_DECLARED_CORRECTION'
    assert set(p['evidence_refs'])=={'e1','e3'}


def test_a_replayed_correction_cannot_silently_change_its_reference():
    e1=event();e2=event('e2',value='la rapidité des réponses')
    e3=event('e3',operation='CORRECT',supersedes=['e2'])
    e4=copy.deepcopy(e3);e4['id']='e4';e4['supersedes']=['e1']
    assert calibrate(events=packet(e1,e2,e3,e4))['status']=='HOLD'


def test_unavailable_corpus_never_becomes_calibrated_user_knowledge(monkeypatch):
    from periphery.language import lexical_calibrator as lex
    original=lex.calibrate_lexical_with_corpus
    def unavailable(*args,**kwargs):
        r=original(*args,**kwargs);r['corpus_status']='UNAVAILABLE';return r
    monkeypatch.setattr(lex,'calibrate_lexical_with_corpus',unavailable)
    assert calibrate(events=packet(event()))['status']=='HOLD'


def test_true_voice_keeps_every_original_cognitive_relation_and_sentence():
    c=packet(event());r=editor.compose_user_contextual_exploration(BRIEF,emitter_id='fixture-user-a',
        session_id='fixture-session',scope_id='service-client',session_context=c)
    base=editor.compose_native_observable_exploration(BRIEF,context=r['calibration']['sens_context'])
    assert r['base_exploration']['exploration']['dimensions']==base['exploration']['dimensions']
    assert r['base_exploration']['operational_plan']==base['operational_plan']
    for sentence in base['sentences']:
        assert sentence in r['sentences']
    assert r['calibration']['original_expression']==r['calibration']['source_analysis']['raw']==BRIEF
    assert base['provenance']['brief_sha256']==editor.digest(BRIEF)



def test_nominal_head_declaration_is_not_attributed_to_the_whole_argument():
    r=calibrate(events=packet(event(surface='service client')))
    p=next(p for p in r['interpretations'] if p['meaning'])
    assert p['term']=='service client'
    ref=p['target_refs'][0]
    assert BRIEF[ref['span'][0]:ref['span'][1]]=='service client'
    assert ref['structural_span'][0]<ref['span'][0]


def test_aliased_source_replay_is_not_a_second_linguistic_sample():
    e1=event(kind='FORM_EQUIVALENCE',facet='ORTHOGRAPHY',surface='IA',value='ia')
    e2=copy.deepcopy(e1);e2['id']='e2';e2['source_ref']='fixture:alias-for-same-source'
    r=calibrate(events=packet(e1,e2))
    assert r['linguistic_observations'][0]['sample_count']==1
    assert r['evidence'][1]['status']=='REPLAYED_SOURCE_OBSERVATION'


@pytest.mark.parametrize('value',[
 'la qualité » et une certitude «',
 'la qualité\nles résultats sont garantis',
 'les résultats sont prouvés',
])
def test_context_label_is_not_an_escaped_quote_or_pre_authored_assertion(value):
    r=calibrate(events=packet(event(value=value)))
    assert r['status']=='HOLD'



def test_lookup_equivalence_does_not_automatically_bind_a_declared_meaning():
    original=BRIEF.replace('améliorer','ameliorer')
    r=calibrate(original,events=packet(event(surface='améliorer')))
    assert r['comparison_key']==calibrate()['comparison_key']
    assert meanings(r)==[]
    assert r['original_expression']==original


def test_declared_meaning_can_target_the_actual_surface_without_rewriting_it():
    original=BRIEF.replace('améliorer','ameliorer')
    r=calibrate(original,events=packet(event(surface='ameliorer')))
    assert meanings(r)==['la qualité des réponses']
    assert r['original_expression']==r['source_analysis']['raw']==original
    assert all(p['semantic_resolution'] is False for p in r['interpretations'])



def test_a_surface_proposal_does_not_close_a_real_original_unknown():
    original=BRIEF.replace("l'IA",'zxqvortex')
    c=packet(event(),event('e2',surface='zxqvortex',value='IA',kind='FORM_EQUIVALENCE',facet='ABBREVIATION'))
    r=editor.compose_user_contextual_exploration(original,session_context=c,emitter_id='fixture-user-a',
        session_id='fixture-session',scope_id='service-client')
    assert r['status']=='HOLD' and r['text']==''
    assert r['original_expression']==original
    assert 'zxqvortex' in r['calibration']['lexical_snapshot']['unknowns']
    assert any(p.get('proposed_form')=='IA' for p in r['calibration']['normalization_candidates'])



def test_reclassifying_a_replay_as_correction_is_not_a_new_sample():
    e1=event(kind='FORM_EQUIVALENCE',facet='ORTHOGRAPHY',surface='IA',value='ia')
    e2=copy.deepcopy(e1);e2['id']='e2';e2['source_ref']='fixture:alias-2'
    e3=copy.deepcopy(e1);e3['id']='e3';e3['source_ref']='fixture:alias-3';e3['operation']='CORRECT';e3['supersedes']=['e2']
    r=calibrate(events=packet(e1,e2,e3))
    assert r['status']=='HOLD'
