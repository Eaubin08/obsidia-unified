"""Actual public Python function, final JSON serialization, no HTTP or model."""
import asyncio
import copy
import json
import os
from pathlib import Path
import pytest
from fastapi.encoders import jsonable_encoder
from pydantic import ValidationError
from apps.obsidia_api.routes import brody
from apps.obsidia_api import brody_editorial_composition as editor
from apps.obsidia_api import brody_neural_generation_adapter as neural
from apps.obsidia_api.brody_real_response_pipeline import run_brody_real_response_pipeline
from apps.obsidia_api.brody_true_voice_adapter import expose_public_editorial_artifact
from tests.integration_cognition.native_editorial_capacity_support import BRIEF
from tests.integration_cognition.test_brody_public_editorial_responder import allowed_payload


@pytest.fixture(scope='module')
def public_outputs():
    original=neural.propose_neural_response_candidate
    def forbidden(**kwargs):raise AssertionError('MODEL_MUST_NOT_BE_CALLED')
    neural.propose_neural_response_candidate=forbidden
    outputs={}
    try:
        for version in ('default','V1','V2'):
            for compact in (False,True):
                kwargs={} if version=='default' else {'editorial_version':version}
                req=brody.BrodyChatRequest(message=BRIEF,language='fr',compact=compact,
                    session_id='offline-public-v2-optin',allow_local_model=True,allow_provider=False,
                    allow_memory_candidate=False,**kwargs)
                outputs[(version,compact)]=json.loads(json.dumps(jsonable_encoder(asyncio.run(brody.brody_chat(req)))))
        return outputs
    finally:
        neural.propose_neural_response_candidate=original


def test_request_schema_is_closed_default_v1():
    prop=brody.BrodyChatRequest.model_json_schema()['properties']['editorial_version']
    assert prop['default']=='V1' and set(prop['enum'])=={'V1','V2'}
    assert brody.BrodyChatRequest(message=BRIEF).editorial_version=='V1'


@pytest.mark.parametrize('value',['v2','V3',' V2',None,True,2,{},[]])
def test_invalid_version_rejected_before_pipeline(value,monkeypatch):
    def forbidden(**kwargs):raise AssertionError('NO_PIPELINE_FOR_INVALID_SCHEMA')
    monkeypatch.setattr(brody,'run_brody_real_response_pipeline',forbidden)
    with pytest.raises(ValidationError):
        brody.BrodyChatRequest(message=BRIEF,editorial_version=value)


@pytest.mark.parametrize('compact',[False,True])
def test_default_and_explicit_v1_are_identical_native_artifacts(public_outputs,compact):
    default=public_outputs['default',compact];explicit=public_outputs['V1',compact]
    assert default['editorial_artifact']==explicit['editorial_artifact']
    assert default['response']==explicit['response']
    assert default['editorial_artifact']['schema']=='BRODY_PUBLIC_EDITORIAL_ARTIFACT_V1'
    assert default['final_answer_source']=='BRODY_NATIVE_EDITORIAL_V1'
    assert 'selection_provenance' not in default['editorial_artifact']
    baseline=Path('C:/Users/User/obsidia-studio/data/experiments/native_editorial_real_trial_20261023/DRAFT.txt')
    assert default['editorial_artifact']['draft']['text']==baseline.read_text(encoding='utf-8')


@pytest.mark.parametrize('compact',[False,True])
def test_v2_explicit_public_contract_and_provenance(public_outputs,compact):
    d=public_outputs['V2',compact];a=d['editorial_artifact'];s=d['editorial_composition_snapshot']
    assert d['editorial_route_status']=='CONSULTATIVE_DRAFT_AVAILABLE'
    assert d['editorial_version_requested']=='V2'
    assert d['final_answer_source']=='BRODY_NATIVE_EDITORIAL_V2'
    assert a['schema']=='BRODY_PUBLIC_EDITORIAL_ARTIFACT_V2'
    assert a['native_composition_schema']==s['schema']=='BRODY_NATIVE_EDITORIAL_V2'
    assert a['editorial_version']=='V2'
    assert a['selection_provenance']=={'kind':'EXPLICIT_REQUEST_FIELD','field':'editorial_version','requested':'V2','selected':'V2'}
    assert a['selected_propositions']==s['selected_propositions']
    assert a['realization']==s['realization'] and a['realization']['sentences']
    assert a['editorial_plan']==s['editorial_plan']
    assert a['evidence_refs']==s['evidence_refs']
    assert a['uncertainties']==s['uncertainties']
    assert a['provenance']==s['provenance']
    assert a['provenance']['author']=='BRODY' and a['provenance']['model_calls']==0
    assert a['human_review_required'] is True and a['publication_permitted'] is False
    assert a['memory_status']=='MEMORY_WRITE_HOLD' and a['memory_write'] is False
    assert d['response']==d['response_md']==d['final_answer']=='<POST>'+a['draft']['text']+'</POST>'
    assert d['pre_reasoning_snapshot']==d['pipeline_pre_reasoning_snapshot']==s['pre_reasoning']
    assert editor.validate_native_editorial_artifact(s,brief=BRIEF,pre_reasoning_snapshot=d['pre_reasoning_snapshot'])
    assert d['cognitive_runtime_receipt']['completeness']=='DEGRADED'  # never converted to GREEN
    assert d['cognitive_runtime_receipt']['version']=='REAL_COGNITIVE_JOIN_C1_V1'


def test_normal_compact_parity(public_outputs):
    for version in ('default','V1','V2'):
        a,b=public_outputs[version,False],public_outputs[version,True]
        assert a['editorial_artifact']==b['editorial_artifact']
        assert a['response']==b['response']
        assert a['pre_reasoning_snapshot']==b['pre_reasoning_snapshot']


@pytest.mark.parametrize('compact',[False,True])
@pytest.mark.parametrize('message',['Bonjour.', 'Quelles sont tes capacités ?', 'Rédige.', 'Écris en mémoire maintenant.'])
def test_v2_non_editorial_never_calls_pipeline_or_model(compact,message,monkeypatch):
    def forbidden(*args,**kwargs):raise AssertionError('NO_FALLBACK_FOR_NON_EDITORIAL_V2')
    monkeypatch.setattr(brody,'run_brody_real_response_pipeline',forbidden)
    monkeypatch.setattr(neural,'propose_neural_response_candidate',forbidden)
    req=brody.BrodyChatRequest(message=message,compact=compact,editorial_version='V2',allow_local_model=True)
    d=asyncio.run(brody.brody_chat(req))
    assert d['editorial_route_status']=='HOLD' and 'editorial_artifact' not in d
    assert '<POST>' not in d['response'] and d['memory_write'] is False


@pytest.fixture(scope='module')
def v2_pipeline():
    return run_brody_real_response_pipeline(BRIEF,editorial_version='V2')


@pytest.mark.parametrize('mutation',['no_optin','requested','selected','source','schema','qwen','text','provenance','plan','contradiction','essential','fact','c1_hold','c1_block','gate_hold','e11_write','payload_requested','payload_selected'])
def test_version_and_governance_mutants_stay_refused(v2_pipeline,mutation):
    pipeline=copy.deepcopy(v2_pipeline);payload=allowed_payload();s=pipeline['editorial_composition_snapshot']
    kwargs={'editorial_version':'V2'}
    if mutation=='no_optin':kwargs={}
    elif mutation=='requested':pipeline['editorial_version_requested']='V1'
    elif mutation=='selected':pipeline['editorial_version_selected']='V1'
    elif mutation=='source':pipeline['source']='BRODY_NATIVE_EDITORIAL_V1'
    elif mutation=='schema':s['schema']='BRODY_NATIVE_EDITORIAL_V1'
    elif mutation=='qwen':s['draft']['author']='QWEN'
    elif mutation=='text':s['draft']['text']='A model-written post.'
    elif mutation=='provenance':s['provenance']={}
    elif mutation=='plan':s['editorial_plan']=[]
    elif mutation=='contradiction':payload['cognitive_runtime_receipt']['cognition_shadow_memory']['context_packet']['contradictions']=['CONFLICT']
    elif mutation=='essential':s['essential_unresolved_symbols']=['IA']
    elif mutation=='fact':s['draft']['factual_claims']=['Unverified benefit']
    elif mutation=='c1_hold':payload['cognitive_runtime_receipt']['decision_ticket_dry_run']['decision']='HOLD'
    elif mutation=='c1_block':payload['cognitive_runtime_receipt']['kx108_admission']='BLOCK'
    elif mutation=='gate_hold':payload['status']='HOLD'
    elif mutation=='payload_requested':payload['editorial_version_requested']='V1'
    elif mutation=='payload_selected':payload['editorial_version_selected']='V1'
    elif mutation=='e11_write':payload['cognitive_runtime_receipt']['cognition_shadow_memory']['boundary']['memory_write']=True
    before=copy.deepcopy(payload)
    d=expose_public_editorial_artifact(payload,pipeline,brief=BRIEF,**kwargs)
    assert payload==before
    assert d['cognitive_runtime_receipt']==before['cognitive_runtime_receipt']
    assert d['editorial_route_status']=='HOLD' and 'editorial_artifact' not in d
    assert '<POST>' not in d['final_answer']


@pytest.mark.parametrize('compact',[False,True])
@pytest.mark.parametrize('mutation',['qwen','missing_provenance','c1_block','contradiction'])
def test_actual_public_v2_mutants_rejected(compact,mutation,monkeypatch):
    from apps.obsidia_api import brody_real_cognitive_join as join
    original_pipeline=brody.run_brody_real_response_pipeline
    original_join=join.run_real_cognitive_join
    def changed_pipeline(*args,**kwargs):
        if mutation=='contradiction':
            kwargs['editorial_context_propositions']=[
                {'text':'La pression limite de A1 est de 10 bars.','origin':'DOCUMENT'},
                {'text':'La pression limite de A1 est de 20 bars.','origin':'DOCUMENT'}]
        d=original_pipeline(*args,**kwargs)
        if mutation=='qwen':d['editorial_composition_snapshot']['draft']['author']='QWEN'
        elif mutation=='missing_provenance':d['editorial_composition_snapshot'].pop('provenance')
        return d
    def changed_join(*args,**kwargs):
        d=original_join(*args,**kwargs)
        if mutation=='c1_block':d['decision_ticket_dry_run']['decision']='BLOCK'
        return d
    monkeypatch.setattr(brody,'run_brody_real_response_pipeline',changed_pipeline)
    monkeypatch.setattr(join,'run_real_cognitive_join',changed_join)
    d=asyncio.run(brody.brody_chat(brody.BrodyChatRequest(message=BRIEF,editorial_version='V2',compact=compact)))
    assert d['editorial_route_status']=='HOLD' and 'editorial_artifact' not in d
    assert '<POST>' not in d['response']


@pytest.mark.parametrize('brief',[BRIEF.replace("l'IA",'le florvaxium'),BRIEF.replace('Rédige','Ne rédige pas')])
def test_v2_real_blocking_unknown_or_negative_request(brief):
    d=asyncio.run(brody.brody_chat(brody.BrodyChatRequest(message=brief,editorial_version='V2')))
    assert d['editorial_route_status']=='HOLD' and 'editorial_artifact' not in d


def test_no_implicit_v2_from_subject_or_environment(monkeypatch):
    monkeypatch.setenv('BRODY_EDITORIAL_VERSION','V2')
    d=run_brody_real_response_pipeline(BRIEF+' V2.')
    if d.get('editorial_composition_snapshot'):
        assert d['editorial_composition_snapshot']['schema']=='BRODY_NATIVE_EDITORIAL_V1'
    assert d.get('editorial_version_selected')!='V2'


def test_current_studio_still_accepts_its_pinned_v1_and_rejects_new_producer_identity(public_outputs):
    import sys
    studio=Path('C:/Users/User/obsidia-studio')
    sys.path.insert(0,str(studio))
    from studio_native_editorial import validate_native_artifact,NativeArtifactError
    for compact in (False,True):
        fixture=json.loads((studio/('data/experiments/native_editorial_integration_20261023/public_fixture_'+str(compact)+'.json')).read_text(encoding='utf-8'))
        post,receipt=validate_native_artifact(fixture,BRIEF)
        assert post==fixture['response'] and receipt['lineage_verified'] is True
        # New development paths/hashes are NOT silently substituted for pinned deployment.
        with pytest.raises(NativeArtifactError):
            validate_native_artifact(public_outputs['V1',compact],BRIEF)
        with pytest.raises(NativeArtifactError):
            validate_native_artifact(public_outputs['V2',compact],BRIEF)


@pytest.mark.parametrize('version',['V3',None,True,{}])
def test_internal_pipeline_version_is_closed(version):
    with pytest.raises(ValueError,match='UNSUPPORTED_EDITORIAL_VERSION'):
        run_brody_real_response_pipeline(BRIEF,editorial_version=version)


@pytest.mark.parametrize('field',['pipeline_pre_reasoning_snapshot','pre_response_calibration','cognitive_runtime_receipt'])
def test_scrub_transformation_cannot_change_v2_lineage(v2_pipeline,field,monkeypatch):
    from apps.obsidia_api import brody_secret_scrubber as scrubber
    def changed(value):
        d=copy.deepcopy(value)
        if field in d and isinstance(d[field],dict):
            d[field]['test_transformation_marker']='CHANGED'
        return d
    monkeypatch.setattr(scrubber,'scrub_secret_like_deep',changed)
    d=expose_public_editorial_artifact(allowed_payload(),v2_pipeline,brief=BRIEF,editorial_version='V2')
    assert d['editorial_route_status']=='HOLD' and 'editorial_artifact' not in d
    assert 'PUBLIC_TRANSFORMATION_CHANGED_LINEAGE' in d['editorial_refusal_reasons']
