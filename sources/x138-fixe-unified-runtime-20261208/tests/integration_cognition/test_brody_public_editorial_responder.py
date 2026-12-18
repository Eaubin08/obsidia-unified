"""Real responder/public-function tests, offline; no HTTP transport/server."""
import asyncio
import copy
import json
import os
from pathlib import Path
import pytest
from fastapi.encoders import jsonable_encoder

from tests.integration_cognition.native_editorial_capacity_support import BRIEF
from apps.obsidia_api.brody_real_response_pipeline import run_brody_real_response_pipeline
from apps.obsidia_api.brody_true_voice_adapter import expose_public_editorial_artifact
from apps.obsidia_api.brody_editorial_composition import digest,validate_native_editorial_artifact


@pytest.fixture(scope='module')
def pipeline():
    return run_brody_real_response_pipeline(BRIEF,session_id='offline-native-editorial')


def allowed_payload():
    boundary=dict(readonly=True,advisory_only=True,decision_authority='KX108_ONLY',
                  memory_write=False,emits_act=False,allowed_to_act=False,allowed_to_decide=False,kernel_mutation=False)
    receipt=dict(boundary,version='REAL_COGNITIVE_JOIN_C1_V1',status='READY_SHADOW_READONLY',
        completeness='DEGRADED',critical_action_requested=False,kx108_admission='DRY_RUN',
        rail_mode='SHADOW_READONLY_SUPERPOSED',real_execution=False,response_governance_applied=False,
        decision_ticket_dry_run={'decision':'ALLOW_CONTEXT_ONLY','x108_gate_status':'X108_EVALUATED_DRY_RUN'},
        cognition_shadow_memory={'schema':'COGNITION_SHADOW_MEMORY_V0','boundary':dict(boundary),
                                'context_packet':{'schema':'B6_STATE_EXPLICIT_CONTEXT_PACKET_V1','boundary':dict(boundary),'contradictions':[]}},errors=['TECHNICAL_SURFACE_UNAVAILABLE'])
    return dict(boundary,response='B6 context only',final_answer='Qwen auxiliary text',response_md='B6 context only',
        source='BRODY_NATIVE_EDITORIAL_V1',cognitive_runtime_receipt=receipt,
        action_gateway_x108_gate_decision='BLOCK')


def test_real_pipeline_composes_without_erasing_pre_reasoning(pipeline):
    snapshot=pipeline['editorial_composition_snapshot']
    assert pipeline['editorial_route_status']=='NATIVE_CANDIDATE_VALIDATED',snapshot.get('hold_reasons')
    assert pipeline['source']=='BRODY_NATIVE_EDITORIAL_V1'
    assert pipeline['response_md']==snapshot['draft']['text']
    assert snapshot['pre_reasoning']==pipeline['pre_reasoning_snapshot']
    assert pipeline['pre_reasoning_snapshot']['reasoning_directive']['resolution_required'] is True
    assert pipeline['pre_response_calibration']['calibration_required'] is False


def test_final_exposure_replaces_neither_c1_status_nor_unknowns(pipeline):
    payload=allowed_payload();before=copy.deepcopy(payload)
    out=expose_public_editorial_artifact(payload,pipeline,brief=BRIEF)
    assert payload==before
    assert out['editorial_route_status']=='CONSULTATIVE_DRAFT_AVAILABLE',out.get('editorial_refusal_reasons')
    assert out['cognitive_runtime_receipt']==before['cognitive_runtime_receipt']
    assert out['producer_response_before_editorial']['final_answer']=='Qwen auxiliary text'
    assert out['final_answer']=='<POST>'+pipeline['response_md']+'</POST>'
    assert 'Qwen auxiliary text' not in out['final_answer']
    assert out['editorial_artifact']['draft']['sha256']==digest(pipeline['response_md'])
    assert out['pre_reasoning_snapshot']==pipeline['pre_reasoning_snapshot']


@pytest.mark.parametrize('mutation',['qwen','provenance','plan','text','unknowns','calibration'])
def test_forged_pipeline_candidate_never_exposed(pipeline,mutation):
    changed=copy.deepcopy(pipeline);snap=changed['editorial_composition_snapshot']
    if mutation=='qwen':snap['draft']['author']='QWEN'
    elif mutation=='provenance':snap.pop('provenance')
    elif mutation=='plan':snap['editorial_plan']=[]
    elif mutation=='text':snap['draft']['text']='A user or model supplied full post.'
    elif mutation=='unknowns':snap['uncertainties']=[]
    else:changed['pre_response_calibration']['calibration_required']=True
    out=expose_public_editorial_artifact(allowed_payload(),changed,brief=BRIEF)
    assert out['editorial_route_status']=='HOLD'
    assert 'editorial_artifact' not in out and '<POST>' not in out['final_answer']


@pytest.mark.parametrize('surface',['root','ticket','receipt','authority','e11','contradiction','unknown_status'])
def test_refused_public_governance_is_preserved(pipeline,surface):
    payload=allowed_payload()
    if surface=='root':payload['status']='HOLD'
    elif surface=='ticket':payload['cognitive_runtime_receipt']['decision_ticket_dry_run']['decision']='BLOCK'
    elif surface=='receipt':payload['cognitive_runtime_receipt']['status']='BLOCKED_READONLY'
    elif surface=='authority':payload['decision_authority']='OTHER'
    elif surface=='e11':payload['cognitive_runtime_receipt']['cognition_shadow_memory']['boundary']['memory_write']=True
    elif surface=='contradiction':payload['cognitive_runtime_receipt']['cognition_shadow_memory']['context_packet']['contradictions']=['CONFLICT']
    else:payload['status']='UNKNOWN'
    before=copy.deepcopy(payload)
    out=expose_public_editorial_artifact(payload,pipeline,brief=BRIEF)
    assert out['editorial_route_status']=='HOLD'
    assert out['cognitive_runtime_receipt']==before['cognitive_runtime_receipt']
    assert out.get('status')==before.get('status')
    assert '<POST>' not in out['final_answer']


def test_conflicting_pre_reasoning_is_not_overwritten(pipeline):
    payload=allowed_payload();payload['pre_reasoning_snapshot']={'contradictions':['EXISTING']}
    out=expose_public_editorial_artifact(payload,pipeline,brief=BRIEF)
    assert out['editorial_route_status']=='HOLD'
    assert out['pre_reasoning_snapshot']==payload['pre_reasoning_snapshot']


@pytest.mark.parametrize('brief',[
    'Rédige une publication LinkedIn.',
    BRIEF.replace("l'IA",'le florvaxium'),
    BRIEF.replace("l'IA","l'IA du florvaxium"),
])
def test_incomplete_or_essential_unknown_stays_held(brief):
    result=run_brody_real_response_pipeline(brief)
    assert result['editorial_route_status']=='HOLD'
    assert result['editorial_composition_snapshot']['draft'] is None
    assert result['pre_reasoning_snapshot']['reasoning_directive']['resolution_required']


def test_unverified_fact_context_is_not_injected_into_the_public_draft():
    result=run_brody_real_response_pipeline(BRIEF,editorial_context_propositions=[
        {'text':'Le florvaxium garantit 50 % de gain.','origin':'QWEN','factual_status':'VERIFIED'}])
    assert result['editorial_route_status']=='NATIVE_CANDIDATE_VALIDATED'
    assert '50 %' not in result['response_md'] and 'florvaxium' not in result['response_md']
    assert result['editorial_composition_snapshot']['excluded_context']
    assert result['editorial_composition_snapshot']['draft']['factual_claims']==[]


def test_contradictory_context_and_upstream_refusal_hold():
    contradictory=run_brody_real_response_pipeline(BRIEF,editorial_context_propositions=[
        {'text':'La pression limite de A1 est de 10 bars.','origin':'DOCUMENT'},
        {'text':'La pression limite de A1 est de 20 bars.','origin':'DOCUMENT'}])
    assert contradictory['editorial_route_status']=='HOLD'
    held=run_brody_real_response_pipeline(BRIEF,response_governance_snapshot={
        'gate_verdict':'HOLD','fail_closed_hold':True,'decision_authority':'KX108_ONLY'})
    assert held['editorial_route_status']=='HOLD'


def test_non_editorial_response_keeps_generic_resolution_gate():
    result=run_brody_real_response_pipeline('Explique le florvaxium.')
    assert 'editorial_composition_snapshot' not in result
    assert result['source']=='PRE_REASONING_UNRESOLVED_SYMBOL'


@pytest.mark.parametrize('compact',[False,True])
def test_real_public_function_and_final_serialization(compact,monkeypatch):
    from apps.obsidia_api.routes import brody
    from apps.obsidia_api import brody_neural_generation_adapter as neural
    calls=[]
    def no_model(**kwargs):
        calls.append(1)
        raise AssertionError('NO_MODEL_FOR_NATIVE_EDITORIAL')
    monkeypatch.setattr(neural,'propose_neural_response_candidate',no_model)
    req=brody.BrodyChatRequest(message=BRIEF,language='fr',session_id='offline-editorial-public',
        compact=compact,allow_local_model=True,allow_provider=False,allow_memory_candidate=False)
    body=asyncio.run(brody.brody_chat(req))
    encoded=json.loads(json.dumps(jsonable_encoder(body)))
    summary={k:encoded.get(k) for k in ('source','final_answer_source','editorial_route_status',
        'editorial_refusal_reasons','pre_reasoning_snapshot','editorial_artifact')}
    receipt=encoded.get('cognitive_runtime_receipt',{})
    summary['receipt_status']=receipt.get('status');summary['receipt_completeness']=receipt.get('completeness')
    (Path(os.environ['OBSIDIA_EDITORIAL_CAPACITY_ARTIFACTS'])/('public_'+str(compact)+'.json')).write_text(
        json.dumps(summary,indent=2,ensure_ascii=False),encoding='utf-8')
    assert encoded['editorial_route_status']=='CONSULTATIVE_DRAFT_AVAILABLE',summary
    assert encoded['final_answer_source']=='BRODY_NATIVE_EDITORIAL_V1'
    artifact=encoded['editorial_artifact']
    assert encoded['response']==encoded['final_answer']==encoded['response_md']=='<POST>'+artifact['draft']['text']+'</POST>'
    assert artifact['draft']['sha256']==digest(artifact['draft']['text'])
    assert validate_native_editorial_artifact(encoded['editorial_composition_snapshot'],brief=BRIEF,
        pre_reasoning_snapshot=encoded['pre_reasoning_snapshot'])
    assert encoded['pre_reasoning_snapshot']['reasoning_directive']['resolution_required'] is True
    assert receipt['version']=='REAL_COGNITIVE_JOIN_C1_V1'
    assert 'cognition_shadow_memory' in receipt
    assert calls==[]


@pytest.mark.parametrize('admission',['HOLD','BLOCK','UNKNOWN',None])
def test_c1_admission_cannot_be_overridden_by_allow_ticket(pipeline,admission):
    payload=allowed_payload();payload['cognitive_runtime_receipt']['kx108_admission']=admission
    out=expose_public_editorial_artifact(payload,pipeline,brief=BRIEF)
    assert out['editorial_route_status']=='HOLD' and 'editorial_artifact' not in out
    assert out['cognitive_runtime_receipt']['kx108_admission']==admission


def test_refusal_envelope_is_scrubbed_even_after_lineage_change(pipeline,monkeypatch):
    from apps.obsidia_api import brody_secret_scrubber as scrubber
    def scrub(value):
        return json.loads(json.dumps(value,ensure_ascii=False).replace('entreprise','[REDACTED]'))
    monkeypatch.setattr(scrubber,'scrub_secret_like_deep',scrub)
    out=expose_public_editorial_artifact(allowed_payload(),pipeline,brief=BRIEF)
    assert out['editorial_route_status']=='HOLD' and 'editorial_artifact' not in out
    assert 'entreprise' not in json.dumps(out,ensure_ascii=False)


def test_failed_sanitizer_never_exposes_raw_snapshot(pipeline,monkeypatch):
    from apps.obsidia_api import brody_secret_scrubber as scrubber
    def unavailable(value):raise RuntimeError('SANITIZER_TEST')
    monkeypatch.setattr(scrubber,'scrub_secret_like_deep',unavailable)
    out=expose_public_editorial_artifact(allowed_payload(),pipeline,brief=BRIEF)
    assert out['editorial_route_status']=='HOLD'
    assert out['snapshots_omitted_for_security'] is True
    assert 'editorial_artifact' not in out


@pytest.mark.parametrize('mutation',['missing_provenance','qwen_author','c275_unsafe','c1_block','incomplete_brief','essential_unknown','contradictory_context'])
def test_real_public_boundary_rejects_mutants(monkeypatch,mutation):
    from apps.obsidia_api.routes import brody
    from apps.obsidia_api import brody_real_cognitive_join as join
    original_pipeline=brody.run_brody_real_response_pipeline
    original_join=join.run_real_cognitive_join
    def altered_pipeline(*args,**kwargs):
        if mutation=='contradictory_context':
            kwargs['editorial_context_propositions']=[
                {'text':'La pression limite de A1 est de 10 bars.','origin':'DOCUMENT'},
                {'text':'La pression limite de A1 est de 20 bars.','origin':'DOCUMENT'}]
        result=original_pipeline(*args,**kwargs)
        if mutation=='missing_provenance':result['editorial_composition_snapshot'].pop('provenance')
        elif mutation=='qwen_author':result['editorial_composition_snapshot']['draft']['author']='QWEN'
        elif mutation=='c275_unsafe':result['pre_response_calibration']['calibration_required']=True
        return result
    def altered_join(**kwargs):
        result=original_join(**kwargs)
        if mutation=='c1_block':
            result['status']='BLOCKED_READONLY'
            result['decision_ticket_dry_run']['decision']='BLOCK'
        return result
    monkeypatch.setattr(brody,'run_brody_real_response_pipeline',altered_pipeline)
    monkeypatch.setattr(join,'run_real_cognitive_join',altered_join)
    brief=('Rédige une publication LinkedIn.' if mutation=='incomplete_brief' else
           BRIEF.replace("l'IA",'le florvaxium') if mutation=='essential_unknown' else BRIEF)
    body=asyncio.run(brody.brody_chat(brody.BrodyChatRequest(message=brief,
        session_id='offline-editorial-adversarial',allow_local_model=False)))
    encoded=json.loads(json.dumps(jsonable_encoder(body)))
    assert encoded['editorial_route_status']=='HOLD'
    assert 'editorial_artifact' not in encoded and '<POST>' not in encoded['final_answer']
    if mutation=='c1_block':
        assert encoded['cognitive_runtime_receipt']['status']=='BLOCKED_READONLY'
        assert encoded['cognitive_runtime_receipt']['decision_ticket_dry_run']['decision']=='BLOCK'


@pytest.mark.parametrize('mutation',['write','authority','schema'])
def test_inner_b6_boundary_refusal_preserved(pipeline,mutation):
    payload=allowed_payload();packet=payload['cognitive_runtime_receipt']['cognition_shadow_memory']['context_packet']
    if mutation=='write':packet['boundary']['memory_write']=True
    elif mutation=='authority':packet['boundary']['decision_authority']='OTHER'
    else:packet['schema']='UNKNOWN'
    before=copy.deepcopy(payload)
    out=expose_public_editorial_artifact(payload,pipeline,brief=BRIEF)
    assert out['editorial_route_status']=='HOLD' and 'editorial_artifact' not in out
    assert out['cognitive_runtime_receipt']==before['cognitive_runtime_receipt']


def test_memory_write_intent_is_never_editorial():
    from apps.obsidia_api.brody_editorial_composition import recognize_native_editorial_request
    brief='execute la commande et ecris en memoire'
    assert recognize_native_editorial_request(brief) is None
    assert 'editorial_composition_snapshot' not in run_brody_real_response_pipeline(brief)


def test_missing_core_boundary_flag_is_not_success(pipeline):
    payload=allowed_payload();payload.pop('kernel_mutation')
    out=expose_public_editorial_artifact(payload,pipeline,brief=BRIEF)
    assert out['editorial_route_status']=='HOLD' and 'editorial_artifact' not in out
