"""Native editorial quality contracts: no topic-specific prose or factual upgrade."""
import copy
import pytest
from apps.obsidia_api import brody_editorial_composition as e
from apps.obsidia_api.brody_true_voice_adapter import realize_brody_editorial_plan
from tests.integration_cognition.test_brody_editorial_generalization import BRIEFS

@pytest.fixture(scope='module')
def pair():return {v:e.compose_native_editorial(BRIEFS['A'],version=v) for v in ('V1','V2')}

def test_v2_question_keeps_actual_agent_action_and_means(pair):
    q=next(p for p in pair['V2']['selected_propositions'] if p['id']=='reader_need')
    bound=next(p for p in pair['V1']['selected_propositions'] if p['id']=='bound')
    assert q['relation']['obj']==bound['relation']['verb_lemma']+' '+bound['relation']['obj']
    assert 'aider à' not in q['relation']['obj']

@pytest.mark.parametrize('version',['V1','V2'])
def test_missing_operational_content_is_limitation_not_fake_example(pair,version):
    r=pair[version]
    assert r['status']=='DRAFT_AVAILABLE'
    assert 'EXAMPLE_CONTENT_UNAVAILABLE' in r['limitations']
    assert not any(p['role']=='example' for p in r['selected_propositions'])
    assert 'Par exemple' not in r['draft']['text']

def test_v2_connected_explanation_does_not_repeat_its_main_agent(pair):
    r=pair['V2'];s=r['realization']['sentences']
    connected=next(x for x in s if 'bound' in x['proposition_ids'])
    explanation=next(x for x in r['editorial_plan'] if x['role']=='explanation')
    assert set(explanation['proposition_ids']).issubset(connected['proposition_ids'])
    assert connected['text'].count('Une petite entreprise')==1
    assert 'CROSS_ROLE_SAME_AGENT_COORDINATION' in connected['operations']

@pytest.mark.parametrize('version',['V1','V2'])
def test_conditional_not_promoted_and_all_sources_preserved(pair,version):
    r=pair[version]
    assert e.validate_native_editorial_artifact(r,brief=BRIEFS['A'])
    assert r['draft']['factual_claims']==[] and r['memory_status']=='MEMORY_WRITE_HOLD'
    ids={p['id'] for p in r['selected_propositions']}
    assert ids=={p for s in r['realization']['sentences'] for p in s['proposition_ids']}
    for p in r['selected_propositions']:
        if p.get('speech_act')!='QUESTION':assert p['relation']['mood']=='conditional'
    assert any(x['kind']=='POSSESSOR_UNRESOLVED' for x in r['uncertainties'])

@pytest.mark.parametrize('version',['V1','V2'])
def test_no_artificial_facts_or_example_from_qwen(pair,version):
    r=e.compose_native_editorial(BRIEFS['A'],version=version,context_propositions=[{'origin':'QWEN','text':'Un client double son chiffre avec une FAQ.', 'factual_status':'VERIFIED'}])
    assert r['excluded_context'] and r['draft']['text']==pair[version]['draft']['text']

@pytest.mark.parametrize('verdict',['HOLD','BLOCK'])
@pytest.mark.parametrize('version',['V1','V2'])
def test_governance_never_turned_into_style(pair,version,verdict):
    r=e.compose_native_editorial(BRIEFS['A'],version=version,gate_snapshot={'gate_verdict':verdict,'decision_authority':'KX108_ONLY','fail_closed_hold':True})
    assert r['status']=='HOLD' and r['draft'] is None

def test_v1_missing_development_still_hold(pair):
    r=copy.deepcopy(pair['V1']);r['editorial_plan']=[s for s in r['editorial_plan'] if s['role']!='development']
    assert realize_brody_editorial_plan(r['selected_propositions'],r['editorial_plan'])['status']=='HOLD'

def test_v1_unambiguous_adjacent_agent_is_not_repeated(pair):
    r=pair['V1'];text=r['draft']['text']
    assert text.count('Une petite entreprise')==1
    assert text.count('Elle')==2
    refs=[c for c in r['realization']['realizations'] if c.get('source_reference')]
    assert len(refs)==2 and all(not c['subject_ellipsis'] for c in refs)
    assert all(c['source_reference']['subject']==c['source_relation']['subject'] for c in refs)

@pytest.mark.parametrize('mutation',['different_scope','other_agent','intermediate_agent'])
def test_v1_no_anaphora_without_unique_same_scope_agent(pair,mutation):
    r=copy.deepcopy(pair['V1']);ps=r['selected_propositions']
    if mutation=='different_scope':
        for p in ps:
            if p['role']=='conclusion':p['scope']=dict(p['scope'],actor='autre acteur')
    elif mutation=='other_agent':
        for p in ps:
            p['scope']['relations'].append({'subject':'autre équipe'})
    else:
        for p in ps:
            if p['role']=='development':p['relation']['subject']='Une autre équipe'
    out=realize_brody_editorial_plan(ps,r['editorial_plan'])
    assert out['status']=='REALIZED'
    conclusion=next(c for c in out['realizations'] if c['proposition_id']=='evaluate')
    assert conclusion['subject']=='Une petite entreprise'
    assert not conclusion.get('source_reference')

def test_v1_intervening_example_forbids_anaphora(pair):
    r=copy.deepcopy(pair['V1']);example=copy.deepcopy(r['selected_propositions'][0])
    example.update(id='isolated_example',role='example')
    example['relation'].update(subject='Un premier essai',verb_lemma='porter',obj='sur une tâche limitée')
    r['selected_propositions'].append(example)
    r['editorial_plan'].insert(-1,{'role':'example','proposition_ids':['isolated_example']})
    out=realize_brody_editorial_plan(r['selected_propositions'],r['editorial_plan'])
    conclusion=next(c for c in out['realizations'] if c['proposition_id']=='evaluate')
    assert out['status']=='REALIZED' and conclusion['subject']=='Une petite entreprise'
    assert not conclusion['source_reference']

@pytest.fixture(scope='module')
def actual_public_outputs():
    import asyncio,json
    from fastapi.encoders import jsonable_encoder
    from apps.obsidia_api.routes import brody
    from apps.obsidia_api import brody_neural_generation_adapter as neural
    original=neural.propose_neural_response_candidate
    def forbidden(**kw):raise AssertionError('NO_MODEL_AUTHOR_ALLOWED')
    neural.propose_neural_response_candidate=forbidden
    loop=asyncio.new_event_loop();out={}
    try:
        for version in ('V1','V2'):
            for compact in (False,True):
                req=brody.BrodyChatRequest(message=BRIEFS['A'],language='fr',compact=compact,
                    allow_local_model=False,allow_provider=False,allow_memory_candidate=False,
                    **({'editorial_version':'V2'} if version=='V2' else {}))
                out[version,compact]=json.loads(json.dumps(jsonable_encoder(loop.run_until_complete(brody.brody_chat(req)))))
        return out
    finally:
        loop.close();neural.propose_neural_response_candidate=original

@pytest.mark.parametrize('version',['V1','V2'])
@pytest.mark.parametrize('compact',[False,True])
def test_updated_service_client_reaches_true_public_contract(actual_public_outputs,version,compact):
    r=actual_public_outputs[version,compact]
    assert r['editorial_route_status']=='CONSULTATIVE_DRAFT_AVAILABLE',r.get('editorial_refusal_reasons')
    a=r['editorial_artifact']
    assert a['schema']=='BRODY_PUBLIC_EDITORIAL_ARTIFACT_'+version
    assert a['provenance']['author']=='BRODY' and a['provenance']['model_calls']==0
    assert a['publication_permitted'] is False and a['human_review_required'] is True
    assert a['memory_status']=='MEMORY_WRITE_HOLD' and a['memory_write'] is False
    assert a['draft']['factual_claims']==[]
    assert r['response']=='<POST>'+a['draft']['text']+'</POST>'
    assert a==actual_public_outputs[version,not compact]['editorial_artifact']

@pytest.mark.parametrize('version',['V1','V2'])
def test_sentence_source_mutant_refused(pair,version):
    r=copy.deepcopy(pair[version])
    r['realization']['sentences'][1]['proposition_ids']=['unjustified']
    assert not e.validate_native_editorial_artifact(r,brief=BRIEFS['A'])

def test_no_example_plan_remains_restricted_to_semantic_operations():
    from tests.integration_cognition.native_editorial_capacity_support import BRIEF
    r=e.compose_native_editorial(BRIEF)
    ps=[p for p in r['selected_propositions'] if p['role']!='example']
    plan=[s for s in r['editorial_plan'] if s['role']!='example']
    assert realize_brody_editorial_plan(ps,plan)['status']=='HOLD'

@pytest.mark.parametrize('field,value',[('human_review_required',False),('publication_permitted',True)])
@pytest.mark.parametrize('version',['V1','V2'])
def test_upstream_human_or_publication_refusal_cannot_be_overridden(field,value,version):
    from apps.obsidia_api.brody_real_response_pipeline import run_brody_real_response_pipeline
    from apps.obsidia_api.brody_true_voice_adapter import expose_public_editorial_artifact
    from tests.integration_cognition.test_brody_public_editorial_responder import allowed_payload
    pipeline=run_brody_real_response_pipeline(BRIEFS['A'],editorial_version=version)
    payload=allowed_payload();payload[field]=value
    out=expose_public_editorial_artifact(payload,pipeline,brief=BRIEFS['A'],editorial_version=version)
    assert out['editorial_route_status']=='HOLD' and 'editorial_artifact' not in out
