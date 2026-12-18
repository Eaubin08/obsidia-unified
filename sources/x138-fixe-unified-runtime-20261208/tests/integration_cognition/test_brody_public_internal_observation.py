"""Public Python responder contract, no HTTP transport or live model."""
import asyncio,copy,json,os
from pathlib import Path
import pytest
from fastapi.encoders import jsonable_encoder
from pydantic import ValidationError
from apps.obsidia_api.routes import brody
from apps.obsidia_api import brody_internal_observation_adapter as obs_api
from apps.obsidia_api import brody_neural_generation_adapter as neural
from apps.obsidia_api.brody_real_response_pipeline import run_brody_real_response_pipeline
from apps.obsidia_api.brody_true_voice_adapter import expose_public_editorial_artifact
from tests.integration_cognition.test_brody_internal_observation import sample,BRIEF,sha
from tests.integration_cognition.test_brody_public_editorial_responder import allowed_payload

ID='oracle-two-thresholds-v1'
@pytest.fixture(scope='module')
def loop():
    event_loop=asyncio.new_event_loop()
    yield event_loop
    event_loop.close()

@pytest.fixture(scope='module')
def trusted_reference():
    a=Path(os.environ['OBSIDIA_EDITORIAL_CAPACITY_ARTIFACTS'])
    pin=json.loads((a/'ACQUISITION_TEST_PIN.json').read_text(encoding='utf-8'))
    from apps.obsidia_api.brody_editorial_composition import digest
    return obs_api.InternalObservationReference(a/'ACQUIRED_OBSERVATION.json',sha((a/'ACQUIRED_OBSERVATION.json').read_bytes()),
        a/'ACQUIRED_TRACE.json',sha((a/'ACQUIRED_TRACE.json').read_bytes()),Path(pin['test_path']),pin['test_sha256'],
        pin['test_function'],digest(BRIEF),a/'capture.xml',sha((a/'capture.xml').read_bytes()))

@pytest.fixture(scope='module')
def public_outputs(trusted_reference,loop):
    obs_api.configure_internal_observation_catalog({ID:trusted_reference})
    original=neural.propose_neural_response_candidate
    def forbidden(**kw):raise AssertionError('NO_MODEL_FOR_INTERNAL_OBSERVATION')
    neural.propose_neural_response_candidate=forbidden
    out={};a=Path(os.environ['OBSIDIA_EDITORIAL_CAPACITY_ARTIFACTS'])
    try:
        for version in ('V1','V2'):
            for compact in (False,True):
                req=brody.BrodyChatRequest(message=BRIEF,language='fr',editorial_version=version,compact=compact,
                    internal_observation_id=ID,allow_local_model=True,allow_provider=False,allow_memory_candidate=False)
                value=loop.run_until_complete(brody.brody_chat(req))
                out[version,compact]=json.loads(json.dumps(jsonable_encoder(value)))
                (a/('PUBLIC_'+version+'_'+str(compact)+'.json')).write_text(json.dumps(out[version,compact],ensure_ascii=False,indent=2),encoding='utf-8')
        return out
    finally:
        obs_api.configure_internal_observation_catalog({})
        neural.propose_neural_response_candidate=original

@pytest.mark.parametrize('version',['V1','V2'])
@pytest.mark.parametrize('compact',[False,True])
def test_actual_public_observation_artifact(public_outputs,trusted_reference,version,compact):
    r=public_outputs[version,compact]
    assert r['editorial_route_status']=='CONSULTATIVE_DRAFT_AVAILABLE',r.get('editorial_refusal_reasons')
    a=r['editorial_artifact']
    assert a['schema']=='BRODY_PUBLIC_INTERNAL_OBSERVATION_ARTIFACT_'+version
    assert a['kind']=='INTERNAL_OBSERVATION_EXPLANATION' and a['draft']['author']=='BRODY'
    assert a['editorial_version']==version and a['human_review_required'] is True
    assert a['publication_permitted'] is False and a['memory_write'] is False
    assert a['memory_status']=='MEMORY_WRITE_HOLD' and a['validated_causal_proof'] is False
    assert a['internal_observation_id']==ID
    view=a['internal_observation']
    assert view['schema']=='BRODY_PUBLIC_INTERNAL_OBSERVATION_VIEW_V1'
    assert view['original_observation_sha256']==trusted_reference.observation_sha256
    assert view['verification']['relation']['relation_type']=='OBSERVED_DEPENDENCY'
    assert view['verification']['software_results']==['ALLOW','HOLD']
    assert [x['output']['gate'] for x in view['observation']['runs']]==['ALLOW','HOLD']
    assert a['selected_propositions'] and a['realization']['sentences']
    assert all(s['observation_ref']==trusted_reference.observation_sha256 for s in a['realization']['sentences'])
    assert r['response']==r['final_answer']==r['response_md']=='<POST>'+a['draft']['text']+'</POST>'
    assert r['final_answer_source']=='BRODY_NATIVE_INTERNAL_OBSERVATION_'+version
    assert r['cognitive_runtime_receipt']['version']=='REAL_COGNITIVE_JOIN_C1_V1'
    assert r['cognitive_runtime_receipt']['completeness']=='DEGRADED'
    encoded=json.dumps(r)
    for path in (trusted_reference.observation_path,trusted_reference.trace_path,trusted_reference.test_result_path):
        assert str(path) not in encoded and str(path).replace('\\','/') not in encoded
    assert 'InternalObservationReference' not in encoded


def test_public_normal_compact_parity(public_outputs):
    for version in ('V1','V2'):
        a,b=public_outputs[version,False],public_outputs[version,True]
        assert a['editorial_artifact']==b['editorial_artifact']
        assert a['response']==b['response']
        from datetime import datetime
        x,y=copy.deepcopy(a['editorial_composition_snapshot']),copy.deepcopy(b['editorial_composition_snapshot'])
        # Each runtime call has its own router receipt timestamp; do not fake it.
        for snapshot in (x,y):
            assert datetime.fromisoformat(snapshot['router']['created_at'])
            snapshot['router'].pop('created_at')
        assert x==y

@pytest.mark.parametrize('value',['../receipt.json','C:\\private\\receipt','', 'x'*129])
def test_id_is_not_a_file_path(value):
    with pytest.raises(ValidationError):brody.BrodyChatRequest(message=BRIEF,internal_observation_id=value)

@pytest.mark.parametrize('field',['internal_observation','internal_observation_reference','internal_observation_verification','internal_observation_catalog'])
def test_payload_cannot_supply_its_trust_anchor(field):
    with pytest.raises(ValidationError):
        brody.BrodyChatRequest(message=BRIEF,internal_observation_id=ID,**{field:{'verified':True}})

@pytest.mark.parametrize('compact',[False,True])
def test_unknown_id_holds_without_pipeline_or_model(loop,monkeypatch,compact):
    def forbidden(*a,**kw):raise AssertionError('NO_FALLBACK')
    obs_api.configure_internal_observation_catalog({})
    monkeypatch.setattr(brody,'run_brody_real_response_pipeline',forbidden)
    r=loop.run_until_complete(brody.brody_chat(brody.BrodyChatRequest(message=BRIEF,compact=compact,
        internal_observation_id='unknown',allow_local_model=True)))
    assert r['editorial_route_status']=='HOLD' and 'editorial_artifact' not in r
    assert r['internal_observation_status']=='HOLD'

@pytest.mark.parametrize('language,message',[('en',BRIEF),('fr','Bonjour.'),('fr','Quelles sont tes capacités ?')])
def test_selected_id_cannot_enter_another_fastpath(trusted_reference,loop,monkeypatch,language,message):
    obs_api.configure_internal_observation_catalog({ID:trusted_reference})
    def forbidden(*a,**kw):raise AssertionError('NO_FALLBACK')
    monkeypatch.setattr(brody,'run_brody_real_response_pipeline',forbidden)
    try:
        r=loop.run_until_complete(brody.brody_chat(brody.BrodyChatRequest(message=message,language=language,
            internal_observation_id=ID,compact=True,allow_local_model=True)))
        assert r['editorial_route_status']=='HOLD' and 'editorial_artifact' not in r
    finally:obs_api.configure_internal_observation_catalog({})

@pytest.mark.parametrize('version',['V1','V2'])
def test_pipeline_accepts_only_verified_server_reference(sample,version):
    r=run_brody_real_response_pipeline(BRIEF,editorial_version=version,
        internal_observation=sample.observation,internal_observation_reference=sample.reference,internal_observation_id=ID)
    assert r['editorial_route_status']=='NATIVE_CANDIDATE_VALIDATED'
    assert r['editorial_composition_snapshot']['draft']['kind']=='INTERNAL_OBSERVATION_EXPLANATION'
    r=run_brody_real_response_pipeline(BRIEF,editorial_version=version,internal_observation=sample.observation,internal_observation_id=ID)
    assert r['editorial_route_status']=='HOLD'

@pytest.mark.parametrize('mutation',['output','missing_file','provenance','qwen','generalization','missing_pin','receipt_changed'])
def test_public_boundary_revalidates_source_and_lineage(sample,mutation):
    r=run_brody_real_response_pipeline(BRIEF,internal_observation=sample.observation,internal_observation_reference=sample.reference,internal_observation_id=ID)
    assert r['editorial_route_status']=='NATIVE_CANDIDATE_VALIDATED'
    snap=r['editorial_composition_snapshot'];brief=BRIEF;ref=sample.reference
    if mutation=='output':snap['internal_observation']['runs'][1]['output']['gate']='ALLOW'
    elif mutation=='missing_file':ref.trace_path.unlink()
    elif mutation=='provenance':snap['realization']['sentences'][0].pop('observation_ref')
    elif mutation=='qwen':snap['draft']['text']='Un texte Qwen.'
    elif mutation=='generalization':brief+=' Tous les oracles sont donc fiables.'
    elif mutation=='missing_pin':ref=None
    else:ref.observation_path.write_bytes(b'{}')
    out=expose_public_editorial_artifact(allowed_payload(),r,brief=brief,
        internal_observation_reference=ref,internal_observation_id=ID)
    assert out['editorial_route_status']=='HOLD' and 'editorial_artifact' not in out
    assert '<POST>' not in out['response']
    assert str(sample.reference.observation_path) not in json.dumps(out)

@pytest.mark.parametrize('surface',['root','ticket','b6','contradiction'])
@pytest.mark.parametrize('decision',['HOLD','BLOCK'])
def test_public_governance_refuses_even_real_observation(sample,surface,decision):
    r=run_brody_real_response_pipeline(BRIEF,internal_observation=sample.observation,internal_observation_reference=sample.reference,internal_observation_id=ID)
    p=allowed_payload()
    if surface=='root':p['status']=decision
    elif surface=='ticket':p['cognitive_runtime_receipt']['decision_ticket_dry_run']['decision']=decision
    elif surface=='b6':p['cognitive_runtime_receipt']['cognition_shadow_memory']['context_packet']['boundary']['memory_write']=True
    else:p['cognitive_runtime_receipt']['cognition_shadow_memory']['context_packet']['contradictions']=['CONFLICT']
    original=copy.deepcopy(p['cognitive_runtime_receipt'])
    out=expose_public_editorial_artifact(p,r,brief=BRIEF,internal_observation_reference=sample.reference,internal_observation_id=ID)
    assert out['editorial_route_status']=='HOLD' and 'editorial_artifact' not in out
    assert out['cognitive_runtime_receipt']==original


def test_current_studio_does_not_silently_accept_observation_contract(public_outputs):
    import sys
    sys.path.insert(0,r'C:/Users/User/obsidia-studio')
    from studio_native_editorial import validate_native_artifact,NativeArtifactError
    for version in ('V1','V2'):
        for compact in (False,True):
            with pytest.raises(NativeArtifactError):
                validate_native_artifact(public_outputs[version,compact],BRIEF,editorial_version=version)


@pytest.mark.parametrize('version',['V1','V2'])
@pytest.mark.parametrize('compact',[False,True])
def test_public_view_never_contains_private_storage_paths(public_outputs,trusted_reference,version,compact):
    def strings(v):
        if isinstance(v,dict):return [s for item in v.values() for s in strings(item)]
        if isinstance(v,list):return [s for item in v for s in strings(item)]
        return [v] if isinstance(v,str) else []
    r=public_outputs[version,compact];values=strings(r)
    for path in (trusted_reference.observation_path,trusted_reference.trace_path,trusted_reference.test_result_path):
        assert str(path) not in values and str(path).replace('\\','/') not in values
    provenance=r['editorial_artifact']['internal_observation']['verification']['provenance']
    assert not Path(provenance['source']['path']).is_absolute()
    assert not Path(provenance['referenced_test']['identity'].split('::')[0]).is_absolute()
    assert 'path' not in provenance['test_execution_result']
    assert all('path' not in a and a['artifact_ref'].startswith('sha256:') for a in provenance['artifacts'])


def test_catalog_change_between_pipeline_and_exposure_holds(sample,loop,monkeypatch):
    original=brody.run_brody_real_response_pipeline
    def changed(**kwargs):
        r=original(**kwargs)
        obs_api.configure_internal_observation_catalog({})
        return r
    obs_api.configure_internal_observation_catalog({ID:sample.reference})
    monkeypatch.setattr(brody,'run_brody_real_response_pipeline',changed)
    r=loop.run_until_complete(brody.brody_chat(brody.BrodyChatRequest(message=BRIEF,internal_observation_id=ID)))
    assert r['editorial_route_status']=='HOLD' and 'editorial_artifact' not in r
    assert 'INTERNAL_OBSERVATION_BINDING_INVALID' in r['editorial_refusal_reasons']


def test_known_id_different_brief_refuses_without_model(sample,loop,monkeypatch):
    def forbidden(**kw):raise AssertionError('NO_MODEL_FALLBACK')
    monkeypatch.setattr(neural,'propose_neural_response_candidate',forbidden)
    obs_api.configure_internal_observation_catalog({ID:sample.reference})
    try:
        r=loop.run_until_complete(brody.brody_chat(brody.BrodyChatRequest(message=BRIEF+' Toujours.',
            internal_observation_id=ID,allow_local_model=True)))
        assert r['editorial_route_status']=='HOLD' and 'editorial_artifact' not in r
    finally:obs_api.configure_internal_observation_catalog({})


def test_post_validation_public_mutation_cannot_change_evidence(sample,monkeypatch):
    from apps.obsidia_api import brody_secret_scrubber as scrubber
    def altered(value):
        value=copy.deepcopy(value)
        if 'editorial_artifact' in value:
            value['editorial_artifact']['internal_observation']['verification']['relation']['relation_type']='VALIDATED_CAUSAL_PROOF'
        return value
    r=run_brody_real_response_pipeline(BRIEF,internal_observation=sample.observation,internal_observation_reference=sample.reference,internal_observation_id=ID)
    monkeypatch.setattr(scrubber,'scrub_secret_like_deep',altered)
    out=expose_public_editorial_artifact(allowed_payload(),r,brief=BRIEF,
        internal_observation_reference=sample.reference,internal_observation_id=ID)
    assert out['editorial_route_status']=='HOLD' and 'editorial_artifact' not in out
    assert 'PUBLIC_TRANSFORMATION_CHANGED_LINEAGE' in out['editorial_refusal_reasons']


def test_missing_provenance_cannot_become_a_public_observation(sample):
    r=run_brody_real_response_pipeline(BRIEF,internal_observation=sample.observation,internal_observation_reference=sample.reference,internal_observation_id=ID)
    r['editorial_composition_snapshot']['internal_observation_verification'].pop('provenance')
    out=expose_public_editorial_artifact(allowed_payload(),r,brief=BRIEF,
        internal_observation_reference=sample.reference,internal_observation_id=ID)
    assert out['editorial_route_status']=='HOLD' and 'editorial_artifact' not in out


def test_catalogue_rejects_untyped_client_reference():
    with pytest.raises(ValueError):obs_api.configure_internal_observation_catalog({ID:{'verified':True}})


def test_selected_id_cannot_promote_an_ordinary_editorial_artifact(sample):
    from tests.integration_cognition.native_editorial_capacity_support import BRIEF as baseline
    r=run_brody_real_response_pipeline(baseline)
    out=expose_public_editorial_artifact(allowed_payload(),r,brief=baseline,
        internal_observation_reference=sample.reference,internal_observation_id=ID)
    assert out['editorial_route_status']=='HOLD' and 'editorial_artifact' not in out
    assert 'INTERNAL_OBSERVATION_BINDING_INVALID' in out['editorial_refusal_reasons']


@pytest.mark.parametrize('marker',[None,'','wrong-id','missing_pipeline_marker'])
def test_explicit_public_selection_id_is_mandatory(sample,marker):
    r=run_brody_real_response_pipeline(BRIEF,internal_observation=sample.observation,
        internal_observation_reference=sample.reference,internal_observation_id=ID)
    identifier=marker
    if marker=='missing_pipeline_marker':
        r.pop('internal_observation_id');identifier=ID
    out=expose_public_editorial_artifact(allowed_payload(),r,brief=BRIEF,
        internal_observation_reference=sample.reference,internal_observation_id=identifier)
    assert out['editorial_route_status']=='HOLD' and 'editorial_artifact' not in out
    assert 'INTERNAL_OBSERVATION_ID_MISMATCH' in out['editorial_refusal_reasons']


def test_route_never_recreates_a_missing_pipeline_marker(sample,loop,monkeypatch):
    original=brody.run_brody_real_response_pipeline
    def dropped(**kwargs):
        r=original(**kwargs);r.pop('internal_observation_id',None);return r
    obs_api.configure_internal_observation_catalog({ID:sample.reference})
    monkeypatch.setattr(brody,'run_brody_real_response_pipeline',dropped)
    try:
        out=loop.run_until_complete(brody.brody_chat(brody.BrodyChatRequest(message=BRIEF,internal_observation_id=ID)))
        assert out['editorial_route_status']=='HOLD' and 'editorial_artifact' not in out
        assert 'INTERNAL_OBSERVATION_ID_MISMATCH' in out['editorial_refusal_reasons']
    finally:obs_api.configure_internal_observation_catalog({})


@pytest.mark.parametrize('version',['V1','V2'])
def test_missing_all_editorial_metadata_refuses_and_never_calls_model(sample,loop,monkeypatch,version):
    original=brody.run_brody_real_response_pipeline
    def dropped(**kwargs):
        r=original(**kwargs)
        for key in ('editorial_route_status','editorial_composition_snapshot','internal_observation_id'):
            r.pop(key,None)
        return r
    model_calls=[]
    def forbidden(**kwargs):
        model_calls.append(kwargs);raise AssertionError('NO_MODEL_FALLBACK')
    monkeypatch.setattr(brody,'run_brody_real_response_pipeline',dropped)
    monkeypatch.setattr(neural,'propose_neural_response_candidate',forbidden)
    obs_api.configure_internal_observation_catalog({ID:sample.reference})
    try:
        out=loop.run_until_complete(brody.brody_chat(brody.BrodyChatRequest(message=BRIEF,
            internal_observation_id=ID,editorial_version=version,allow_local_model=True)))
        assert model_calls==[]
        assert out['editorial_route_status']=='HOLD' and 'editorial_artifact' not in out
        assert 'INTERNAL_OBSERVATION_BINDING_INVALID' in out['editorial_refusal_reasons']
    finally:obs_api.configure_internal_observation_catalog({})


def test_exposure_missing_all_editorial_metadata_is_not_a_legacy_return(sample):
    out=expose_public_editorial_artifact(allowed_payload(),{},brief=BRIEF,
        internal_observation_reference=sample.reference,internal_observation_id=ID)
    assert out['editorial_route_status']=='HOLD' and 'editorial_artifact' not in out
    assert 'INTERNAL_OBSERVATION_BINDING_INVALID' in out['editorial_refusal_reasons']
