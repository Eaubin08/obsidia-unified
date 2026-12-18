"""Frozen V1/V2 comparisons and adversarial controls, offline native author only."""
import copy
import json
import os
import re
from collections import Counter
from pathlib import Path
import pytest
from apps.obsidia_api import brody_editorial_composition as editor
from apps.obsidia_api.brody_true_voice_adapter import realize_brody_editorial_plan
from tests.integration_cognition.native_editorial_capacity_support import BRIEF


def metrics(result):
    text=result['draft']['text']
    sentences=re.split(r'(?<=[.!?])\s+',text)
    # Including the conjugated verb hides the repeated subject (L’équipe...).
    starts=[s.casefold().split()[0] for s in sentences]
    counts=Counter(starts)
    rs=result['realization']['realizations']
    return {'paragraphs':len(text.split('\n\n')), 'sentences':len(sentences),
        'words':len(text.split()), 'max_words_per_sentence':max(len(s.split()) for s in sentences),
        'mean_words_per_sentence':round(len(text.split())/len(sentences),2),
        'repeated_sentence_starts':sum(n-1 for n in counts.values() if n>1),
        'conditional_clauses':sum(r['mood']=='conditional' for r in rs),
        'imperative_clauses':sum(r['mood']=='imperative' for r in rs),
        'interrogative_clauses':sum(r['mood']=='interrogative' for r in rs),
        'moods':sorted({r['mood'] for r in rs}),
        'unjustified_established_facts':sum(r['is_world_fact_established'] for r in rs),
        'unknowns':len(result['uncertainties'])}


@pytest.fixture(scope='module')
def pair():
    v1=editor.compose_native_editorial(BRIEF)
    v2=editor.compose_native_editorial(BRIEF,version='V2')
    assert v1['status']==v2['status']=='DRAFT_AVAILABLE',(v1['hold_reasons'],v2['hold_reasons'])
    a=Path(os.environ['OBSIDIA_EDITORIAL_CAPACITY_ARTIFACTS'])
    for version,result in [('V1',v1),('V2',v2)]:
        (a/(version+'_COMPOSITION.json')).write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8')
        (a/(version+'_DRAFT.txt')).write_bytes(result['draft']['text'].encode('utf-8'))
    (a/'quality_metrics.json').write_text(json.dumps({'V1':metrics(v1),'V2':metrics(v2)},indent=2),encoding='utf-8')
    return v1,v2


def test_v1_text_is_exact_real_trial_baseline(pair):
    baseline=Path(os.environ['OBSIDIA_EDITORIAL_CAPACITY_ARTIFACTS'])/'V1_REAL_BASELINE.txt'
    assert pair[0]['draft']['text']==baseline.read_text(encoding='utf-8')
    assert pair[0]['schema']=='BRODY_NATIVE_EDITORIAL_V1'


def test_v2_hook_plan_and_goal_conclusion(pair):
    v1,v2=pair
    assert v2['schema']=='BRODY_NATIVE_EDITORIAL_V2'
    plan=v2['editorial_plan']
    assert [p['role'] for p in plan]==['problem','main_idea','explanation','example','conclusion']
    previous=[]
    for step in plan:
        assert step['depends_on']==previous
        previous+=step['proposition_ids']
    hook=v2['realization']['sentences'][0]
    assert hook['text'].endswith('?') and 'temps' in hook['text'] and 'IA' in hook['text']
    assert 'budget' in hook['text']
    end=v2['realization']['sentences'][-1]
    assert 'evaluate' in end['proposition_ids'] and 'temps' in end['text']
    assert end['operations'][-1]=='GOAL_EVALUATION_LINK'
    assert v2['draft']['text']!=v1['draft']['text']


def test_variation_does_not_promote_hypotheses(pair):
    v1,v2=pair;a,b=metrics(v1),metrics(v2)
    assert b['repeated_sentence_starts']<a['repeated_sentence_starts']
    assert b['conditional_clauses']<a['conditional_clauses']
    assert set(b['moods'])=={'imperative','interrogative','conditional'}
    assert a['unjustified_established_facts']==b['unjustified_established_facts']==0
    assert v2['draft']['factual_claims']==[]
    for p in v2['selected_propositions']:
        if p['speech_act']=='ILLUSTRATION':
            assert p['relation']['mood']=='conditional'
            assert p['epistemic_status']=='HYPOTHETICAL_NOT_VERIFIED'
        elif p['speech_act']=='ADVICE':
            assert p['relation']['mood']=='imperative' and p['factual_status']=='NON_ASSERTIVE'


def test_each_sentence_has_native_selection_and_realization_lineage(pair):
    v2=pair[1];rendered=v2['realization']
    selected={p['id'] for p in v2['selected_propositions']}
    realization_ids={r['realization_id'] for r in rendered['realizations']}
    traced=[]
    for sentence in rendered['sentences']:
        assert sentence['author']=='BRODY' and sentence['world_fact_established'] is False
        assert set(sentence['proposition_ids'])<=selected
        assert set(sentence['realization_ids'])<=realization_ids
        assert 'NATIVE_RELATION_REALIZATION' in sentence['operations']
        traced+=sentence['proposition_ids']
    assert len(traced)==len(set(traced)) and set(traced)==selected
    assert editor.validate_native_editorial_artifact(v2,brief=BRIEF)
    assert v2['provenance']['model_calls']==0 and rendered['model_calls']==0
    assert v2['human_review_required'] is True and v2['publication_permitted'] is False


def test_coordination_preserves_every_safeguard_and_its_scope(pair):
    v2=pair[1];sentences=v2['realization']['sentences']
    joined=[s for s in sentences if set(s['proposition_ids'])=={'review','verify'}]
    assert len(joined)==1
    assert 'SAME_AGENT_COORDINATION' in joined[0]['operations']
    assert 'SHARED_SCOPE_ATTACHMENT' in joined[0]['operations']
    assert joined[0]['text'].count('avant tout usage')==1
    assert {'relire','vérifier'}<={r['verb_lemma'] for r in v2['realization']['realizations']}


def test_optional_example_depends_on_available_native_proposition(pair,monkeypatch):
    original=editor._operations
    def no_trial(interpretation,**kwargs):
        return [p for p in original(interpretation,**kwargs) if p['id']!='trial']
    monkeypatch.setattr(editor,'_operations',no_trial)
    result=editor.compose_native_editorial(BRIEF,version='V2')
    assert result['status']=='DRAFT_AVAILABLE',result['hold_reasons']
    assert 'trial' not in [p['id'] for p in result['candidate_propositions']]
    assert 'example' not in [s['role'] for s in result['editorial_plan']]
    assert 'Par exemple' not in result['draft']['text']
    assert len(result['draft']['text'].split('\n\n'))!=len(pair[1]['draft']['text'].split('\n\n'))
    assert result['draft']['text']!=pair[1]['draft']['text']


def test_candidate_order_is_not_editorial_order(pair):
    v2=pair[1]
    selected,plan=editor._select_and_plan(list(reversed(v2['candidate_propositions'])),v2['constraints'],version='V2')
    assert selected==v2['selected_propositions'] and plan==v2['editorial_plan']
    assert [p['id'] for p in v2['candidate_propositions']]!=v2['realization']['proposition_ids']


@pytest.mark.parametrize('brief',[
    BRIEF.replace('des Ardennes ','').replace('sans gros budget','avec un budget adapté'),
    BRIEF.replace('des Ardennes','de Sedan'),
    BRIEF.replace('des Ardennes ',''),
])
def test_control_briefs_are_recomputed_not_a_single_post(pair,brief):
    result=editor.compose_native_editorial(brief,version='V2')
    assert result['status']=='DRAFT_AVAILABLE',result['hold_reasons']
    assert result['provenance']['brief_sha256']==editor.digest(brief)
    assert result['subject']==result['interpretation']['subject']
    assert result['provenance']['brief_sha256']!=pair[1]['provenance']['brief_sha256']
    assert editor.validate_native_editorial_artifact(result,brief=brief)
    if not result['constraints']['low_budget']:
        assert 'budget plafonné' not in result['draft']['text'] and 'sans gros budget' not in result['draft']['text']
        assert result['draft']['text']!=pair[1]['draft']['text']
    # Geography is an accessory unknown; no invented local fact or testimony.
    assert 'Sedan' not in result['draft']['text'] and 'Ardennes' not in result['draft']['text']


@pytest.mark.parametrize('brief',[
    'Rédige.', 'Rédige une publication LinkedIn sur la médecine.',
    BRIEF.replace("l'IA",'le florvaxium'),BRIEF.replace('Rédige','Ne rédige pas'),
    BRIEF+' Ou rédige sur une autre activité.',
])
def test_unresolved_or_unsupported_briefs_stay_held(brief):
    result=editor.compose_native_editorial(brief,version='V2')
    assert result['status']=='HOLD' and result['draft'] is None


@pytest.mark.parametrize('gate',['HOLD','BLOCK','DENY','UNKNOWN'])
def test_no_style_upgrade_overrides_governance(gate):
    result=editor.compose_native_editorial(BRIEF,version='V2',gate_snapshot={
        'gate_verdict':gate,'decision_authority':'KX108_ONLY','fail_closed_hold':True})
    assert result['status']=='HOLD' and result['draft'] is None


def test_same_unknowns_and_memory_boundary(pair):
    a,b=pair
    assert a['pre_reasoning']==b['pre_reasoning'] and a['uncertainties']==b['uncertainties']
    assert b['pre_reasoning']['reasoning_directive']['resolution_required'] is True
    assert b['c275']['calibration_required'] is False
    assert b['memory_status']=='MEMORY_WRITE_HOLD' and b['memory_write'] is False
    assert b['decision_authority']=='KX108_ONLY' and b['emits_act'] is False


@pytest.mark.parametrize('origin',['QWEN','USER_PREWRITTEN_POST','DOCUMENT'])
def test_prose_and_unverified_claims_never_become_native_material(pair,origin):
    text='Notre client a gagné 50 % en une semaine avec cet outil garanti.'
    result=editor.compose_native_editorial(BRIEF,version='V2',context_propositions=[
        {'text':text,'origin':origin,'factual_status':'VERIFIED'}])
    assert result['status']=='DRAFT_AVAILABLE' and result['draft']==pair[1]['draft']
    assert text not in result['draft']['text']
    assert result['excluded_context'][0]['reason']=='NO_INDEPENDENT_DOCUMENTARY_QUALIFICATION'


def test_contradictions_are_not_rewritten_as_advice():
    result=editor.compose_native_editorial(BRIEF,version='V2',context_propositions=[
        {'text':'La pression limite de A1 est de 10 bars.','origin':'DOCUMENT'},
        {'text':'La pression limite de A1 est de 20 bars.','origin':'DOCUMENT'}])
    assert result['status']=='HOLD' and 'CONTRADICTORY_CONTEXT' in result['hold_reasons']


@pytest.mark.parametrize('mutation',['author','provenance','text','sentences','unknowns','facts','human','publication','plan'])
def test_forged_v2_artifact_is_rejected(pair,mutation):
    result=copy.deepcopy(pair[1])
    if mutation=='author':result['draft']['author']='QWEN'
    elif mutation=='provenance':result['provenance']['components']=[]
    elif mutation=='text':result['draft']['text']='Une publication écrite ailleurs.'
    elif mutation=='sentences':result['realization']['sentences']=[]
    elif mutation=='unknowns':result['uncertainties']=[]
    elif mutation=='facts':result['draft']['factual_claims']=['Gain établi']
    elif mutation=='human':result['human_review_required']=False
    elif mutation=='publication':result['publication_permitted']=True
    else:result['editorial_plan'][1]['depends_on']=[]
    assert not editor.validate_native_editorial_artifact(result,brief=BRIEF)


@pytest.mark.parametrize('mutation',['fact','hypothesis_indicative','advice_indicative','scope','cycle','no_plan'])
def test_realizer_cannot_self_authorize_assertions(pair,mutation):
    result=copy.deepcopy(pair[1]);ps=result['selected_propositions'];plan=result['editorial_plan']
    if mutation=='fact':ps[0]['factual_status']='VERIFIED'
    elif mutation=='hypothesis_indicative':next(p for p in ps if p['id']=='trial')['relation']['mood']='indicative'
    elif mutation=='advice_indicative':next(p for p in ps if p['id']=='choose')['relation']['mood']='indicative'
    elif mutation=='scope':next(p for p in ps if p['id']=='review')['scope_modifier']='OTHER'
    elif mutation=='cycle':plan[0]['depends_on']=['evaluate']
    else:plan=[]
    assert realize_brody_editorial_plan(ps,plan,version='V2')['status']=='HOLD'


def test_v2_is_not_silently_exposed_as_public_v1(pair):
    from apps.obsidia_api.brody_real_response_pipeline import run_brody_real_response_pipeline
    from apps.obsidia_api.brody_true_voice_adapter import expose_public_editorial_artifact
    from tests.integration_cognition.test_brody_public_editorial_responder import allowed_payload
    pipeline=run_brody_real_response_pipeline(BRIEF)
    pipeline['editorial_composition_snapshot']=copy.deepcopy(pair[1])
    pipeline['pre_response_calibration']=copy.deepcopy(pair[1]['c275'])
    exposed=expose_public_editorial_artifact(allowed_payload(),pipeline,brief=BRIEF)
    assert exposed['editorial_route_status']=='HOLD'
    assert 'EDITORIAL_VERSION_NOT_PUBLICLY_BOUND' in exposed['editorial_refusal_reasons']
    assert 'editorial_artifact' not in exposed and '<POST>' not in exposed['response']


def test_v2_unavailable_lexical_source_cannot_be_hidden_by_style(monkeypatch):
    from apps.obsidia_api import brody_pre_reasoning_adapter as pre
    original=pre.build_brody_pre_reasoning_snapshot
    def unavailable(**kwargs):
        result=original(**kwargs)
        result['pre_reasoning_calibration']['lexical_source_status']='SOURCE_UNAVAILABLE'
        return result
    monkeypatch.setattr(pre,'build_brody_pre_reasoning_snapshot',unavailable)
    result=editor.compose_native_editorial(BRIEF,version='V2')
    assert result['status']=='HOLD' and result['draft'] is None
    assert 'LEXICAL_SOURCE_UNAVAILABLE' in result['hold_reasons']


@pytest.mark.parametrize('lang,subject,verb,obj',[
    ('fr','', 'choisir','une tâche'),
    ('en','The team','write','a draft'),
])
def test_existing_fr_en_realization_remains_the_source(lang,subject,verb,obj):
    from app.semantic.lattice.native_realization import realize_semantic_relation
    kwargs=dict(subject=subject,verb_lemma=verb,obj=obj,lang=lang)
    if lang=='fr':kwargs.update(mood='imperative',person='2',number='pl')
    result=realize_semantic_relation(**kwargs)
    assert result['text'] and result['has_linguistic_limitations'] is False
    assert result['is_world_fact_established'] is False


def test_no_unjustified_audience_projection(pair):
    interpretation=copy.deepcopy(pair[1]['interpretation'])
    interpretation['audience']['label']='Unknown audience without native projection'
    assert editor._operations(interpretation,version='V2')==[]
