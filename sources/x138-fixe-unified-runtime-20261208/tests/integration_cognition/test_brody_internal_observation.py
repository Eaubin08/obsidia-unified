"""Internal Oracle observation contract. No production memory/network/writer."""
from pathlib import Path
from datetime import datetime,timezone,timedelta
from types import SimpleNamespace
import copy,hashlib,importlib,json,os
import pytest
from apps.obsidia_api import brody_editorial_composition as editor

ROOT=Path(__file__).resolve().parents[2]
BRIEF='Rédige une publication LinkedIn expliquant comment le seuil peut modifier le résultat.'
SOURCE=ROOT/'periphery/blockchain/oracle_freshness_gate.py'
SCOPE='oracle_freshness:fixed_clock:two_thresholds'
def sha(data):return hashlib.sha256(data).hexdigest()
def encoded(obj):return json.dumps(obj,sort_keys=True,ensure_ascii=False).encode('utf-8')
def api():return importlib.import_module('apps.obsidia_api.brody_internal_observation_adapter')

@pytest.fixture
def sample(tmp_path):
    # Consume a separate, completed acquisition run, not this test's own PASS.
    a=Path(os.environ['OBSIDIA_EDITORIAL_CAPACITY_ARTIFACTS'])
    observation=json.loads((a/'ACQUIRED_OBSERVATION.json').read_text(encoding='utf-8'))
    pin=json.loads((a/'ACQUISITION_TEST_PIN.json').read_text(encoding='utf-8'))
    path=tmp_path/'observation.json';path.write_bytes(encoded(observation))
    trace_path=tmp_path/'trace.json';trace_path.write_bytes((a/'ACQUIRED_TRACE.json').read_bytes())
    report=a/'capture.xml'
    reference=api().InternalObservationReference(path,sha(path.read_bytes()),trace_path,sha(trace_path.read_bytes()),
        Path(pin['test_path']),pin['test_sha256'],pin['test_function'],editor.digest(BRIEF),report,sha(report.read_bytes()))
    return SimpleNamespace(observation=observation,reference=reference)


def test_adapter_missing_before_build():
    assert hasattr(api(),'verify_internal_observation')


def test_real_observation_verified_not_general_proof(sample):
    r=api().verify_internal_observation(sample.observation,sample.reference,brief=BRIEF)
    assert r['status']=='VERIFIED_INTERNAL_OBSERVATION'
    assert r['relation']['relation_type']=='OBSERVED_DEPENDENCY'
    assert r['relation']['metadata']['validated_proof'] is False
    assert r['validated_causal_proof'] is False and r['memory_write'] is False
    assert r['software_results']==['ALLOW','HOLD']
    assert r['provenance']['source']['sha256']==sha(SOURCE.read_bytes())

@pytest.mark.parametrize('version',['V1','V2'])
def test_native_composer_uses_verified_observation(sample,version):
    r=editor.compose_native_editorial(BRIEF,version=version,internal_observation=sample.observation,
        internal_observation_reference=sample.reference)
    assert r['status']=='DRAFT_AVAILABLE',r['hold_reasons']
    assert r['draft']['kind']=='INTERNAL_OBSERVATION_EXPLANATION'
    assert r['draft']['author']=='BRODY' and r['provenance']['model_calls']==0
    assert r['human_review_required'] is True and r['publication_permitted'] is False
    assert r['memory_status']=='MEMORY_WRITE_HOLD' and r['memory_write'] is False
    assert r['internal_observation_verification']['validated_causal_proof'] is False
    assert all(p['factual_status']=='OBSERVED_DEPENDENCY' for p in r['selected_propositions'])
    assert editor.validate_native_editorial_artifact(r,brief=BRIEF,internal_observation_reference=sample.reference)
    assert not editor.validate_native_editorial_artifact(r,brief=BRIEF)
    for token in ('301','302','300','ALLOW','HOLD'):assert token in r['draft']['text']
    assert 'horloge fixe' in r['draft']['text']
    sentences=r['realization']['sentences'];clauses=r['realization']['realizations']
    assert sentences and all(s['observation_ref']==sample.reference.observation_sha256 for s in sentences)
    assert all(s['author']=='BRODY' and s['world_fact_established'] is False for s in sentences)
    assert set(p for s in sentences for p in s['proposition_ids'])=={p['id'] for p in r['selected_propositions']}
    assert all(c['is_world_fact_established'] is False for c in clauses)
    a=Path(os.environ['OBSIDIA_EDITORIAL_CAPACITY_ARTIFACTS'])
    (a/('OBSERVATION_'+version+'.json')).write_text(json.dumps(r,ensure_ascii=False,indent=2),encoding='utf-8')
    (a/('OBSERVATION_'+version+'.txt')).write_bytes(r['draft']['text'].encode('utf-8'))

@pytest.mark.parametrize('mutation',['output','code_hash','second_variable','clock','scope','b8','canonical','qwen','contradiction','proof_promotion'])
def test_observation_mutants_refused(sample,mutation):
    obs=copy.deepcopy(sample.observation)
    if mutation=='output':obs['runs'][1]['output']['gate']='ALLOW'
    elif mutation=='code_hash':obs['code_sha256']='0'*64
    elif mutation=='second_variable':obs['runs'][1]['inputs']['oracle_id']='other'
    elif mutation=='clock':obs['clock']['fixed']=False
    elif mutation=='scope':obs['scope']='ALL_ORACLES_ALWAYS'
    elif mutation=='b8':obs['b8_verification']={'verdict':'SATISFIED'}
    elif mutation=='canonical':obs['memory_write']=True
    elif mutation=='qwen':obs['draft']='Qwen authored this explanation.'
    elif mutation=='contradiction':obs['runs'][0]['output']['is_fresh']=False
    else:obs['relation_type']='VALIDATED_CAUSAL_PROOF'
    checked=api().verify_internal_observation(obs,sample.reference,brief=BRIEF)
    assert checked['status']=='HOLD' and checked['validated_causal_proof'] is False
    r=editor.compose_native_editorial(BRIEF,internal_observation=obs,internal_observation_reference=sample.reference)
    assert r['status']=='HOLD' and r['draft'] is None


def test_rehashed_forged_receipt_cannot_override_actual_replay(sample):
    from dataclasses import replace
    obs=copy.deepcopy(sample.observation);obs['runs'][1]['output']['gate']='ALLOW'
    sample.reference.observation_path.write_bytes(encoded(obs))
    trace={'schema':'BRODY_INTERNAL_OBSERVATION_TRACE_V1','clock':obs['clock'],'runs':obs['runs']}
    sample.reference.trace_path.write_bytes(encoded(trace))
    obs['trace_sha256']=sha(sample.reference.trace_path.read_bytes())
    sample.reference.observation_path.write_bytes(encoded(obs))
    ref=replace(sample.reference,observation_sha256=sha(sample.reference.observation_path.read_bytes()),trace_sha256=obs['trace_sha256'])
    checked=api().verify_internal_observation(obs,ref,brief=BRIEF)
    assert checked['status']=='HOLD' and checked['reason']=='OBSERVED_OUTPUT_REPLAY_MISMATCH'

@pytest.mark.parametrize('artifact',['trace','test','receipt'])
def test_artifact_mutation_refused(sample,artifact):
    from dataclasses import replace
    ref=sample.reference
    if artifact=='test':ref=replace(ref,test_sha256='0'*64)
    else:getattr(ref,'trace_path' if artifact=='trace' else 'observation_path').write_bytes(b'{}')
    assert api().verify_internal_observation(sample.observation,ref,brief=BRIEF)['status']=='HOLD'

@pytest.mark.parametrize('gate',['HOLD','BLOCK'])
@pytest.mark.parametrize('version',['V1','V2'])
def test_governance_refusal_is_not_software_gate(sample,gate,version):
    r=editor.compose_native_editorial(BRIEF,version=version,internal_observation=sample.observation,
        internal_observation_reference=sample.reference,
        gate_snapshot={'gate_verdict':gate,'decision_authority':'KX108_ONLY','fail_closed_hold':True})
    assert r['status']=='HOLD' and r['draft'] is None
    assert 'UPSTREAM_REFUSAL_OR_AUTHORITY_UNKNOWN' in r['hold_reasons']


def test_out_of_scope_brief_refused(sample):
    r=editor.compose_native_editorial(BRIEF+' Prouve que tous les oracles sont fiables.',
        internal_observation=sample.observation,internal_observation_reference=sample.reference)
    assert r['status']=='HOLD' and r['draft'] is None
    assert 'INTERNAL_OBSERVATION_REFUSED' in r['hold_reasons']


def test_no_trust_pin_from_payload(sample):
    checked=api().verify_internal_observation(sample.observation,dict(vars(sample.reference)),brief=BRIEF)
    assert checked['status']=='HOLD'


def test_replay_does_not_trust_monkeypatched_live_function(sample,monkeypatch):
    from periphery.blockchain import oracle_freshness_gate as oracle
    monkeypatch.setattr(oracle,'evaluate_oracle_freshness',lambda **kw: (_ for _ in ()).throw(AssertionError('LIVE_MODULE_NOT_ALLOWED')))
    assert api().verify_internal_observation(sample.observation,sample.reference,brief=BRIEF)['status']=='VERIFIED_INTERNAL_OBSERVATION'


def test_contradictions_and_essential_unknowns_preserved(sample):
    baseline=editor.compose_native_editorial(BRIEF)
    pre=copy.deepcopy(baseline['pre_reasoning']);pre['reasoning_directive']['contradictions']=['CONFLICT']
    r=editor.compose_native_editorial(BRIEF,pre_reasoning_snapshot=pre,internal_observation=sample.observation,internal_observation_reference=sample.reference)
    assert r['status']=='HOLD' and 'PRE_REASONING_CONTRADICTIONS' in r['hold_reasons']
    pre=copy.deepcopy(baseline['pre_reasoning']);pre['unknowns'].append('seuil')
    r=editor.compose_native_editorial(BRIEF,pre_reasoning_snapshot=pre,internal_observation=sample.observation,internal_observation_reference=sample.reference)
    assert r['status']=='HOLD' and 'ESSENTIAL_UNRESOLVED_DEPENDENCY' in r['hold_reasons']


def repin(sample,observation):
    from dataclasses import replace
    trace={'schema':'BRODY_INTERNAL_OBSERVATION_TRACE_V1','clock':observation['clock'],'runs':observation['runs']}
    sample.reference.trace_path.write_bytes(encoded(trace))
    observation['trace_sha256']=sha(sample.reference.trace_path.read_bytes())
    sample.reference.observation_path.write_bytes(encoded(observation))
    return replace(sample.reference,observation_sha256=sha(sample.reference.observation_path.read_bytes()),
                   trace_sha256=observation['trace_sha256'])

@pytest.mark.parametrize('mutation,reason',[
    ('clock','FIXED_CLOCK_REQUIRED'),('scope','OBSERVATION_SCOPE_INVALID'),
    ('input','CONTROLLED_INPUTS_REQUIRED'),('extra_variable','CONTROLLED_INPUTS_REQUIRED'),
    ('code','CODE_PIN_MISMATCH'),('b8','OBSERVATION_FIELDS_INVALID'),
    ('knowledge','OBSERVATION_FIELDS_INVALID'),('qwen','OBSERVATION_FIELDS_INVALID')])
def test_rehashed_mutants_hit_independent_semantic_checks(sample,mutation,reason):
    obs=copy.deepcopy(sample.observation)
    if mutation=='clock':obs['clock']['fixed']=False
    elif mutation=='scope':obs['scope']='ALL_SYSTEMS'
    elif mutation=='input':obs['runs'][1]['inputs']['last_update_iso']='2020-01-01T00:00:00+00:00'
    elif mutation=='extra_variable':obs['runs'][1]['inputs']['oracle_id']='uncontrolled'
    elif mutation=='code':obs['code_sha256']='0'*64
    elif mutation=='b8':obs['b8_verification']={'verdict':'SATISFIED'}
    elif mutation=='knowledge':obs['memory_write']=True
    else:obs['response']='Qwen composed this.'
    ref=repin(sample,obs)
    result=api().verify_internal_observation(obs,ref,brief=BRIEF)
    assert result['status']=='HOLD' and result['reason']==reason

@pytest.mark.parametrize('kind',['failure','error','skipped','wrong_identity'])
def test_junit_execution_evidence_is_checked(sample,tmp_path,kind):
    from dataclasses import replace
    classname='.'.join(sample.reference.test_path.relative_to(ROOT).with_suffix('').parts)
    name=sample.reference.test_function if kind!='wrong_identity' else 'different_test'
    inner='<'+kind+'/>' if kind!='wrong_identity' else ''
    report=tmp_path/'bad.xml'
    report.write_text('<testsuites><testsuite><testcase classname="'+classname+'" name="'+name+'">'+inner+'</testcase></testsuite></testsuites>',encoding='utf-8')
    ref=replace(sample.reference,test_result_path=report,test_result_sha256=sha(report.read_bytes()))
    result=api().verify_internal_observation(sample.observation,ref,brief=BRIEF)
    assert result['status']=='HOLD' and result['reason']=='EXECUTED_TEST_PASS_REQUIRED'


def test_observation_cannot_be_rebound_to_another_subject(sample):
    from dataclasses import replace
    brief='Rédige une publication LinkedIn expliquant comment une petite entreprise peut utiliser l’IA pour gagner du temps.'
    ref=replace(sample.reference,brief_sha256=editor.digest(brief))
    r=editor.compose_native_editorial(brief,internal_observation=sample.observation,internal_observation_reference=ref)
    assert r['status']=='HOLD' and 'INTERNAL_OBSERVATION_REFUSED' in r['hold_reasons']

@pytest.mark.parametrize('field',['draft','proposition','sentence','observation_relation'])
def test_internal_artifact_provenance_mutants_rejected(sample,field):
    r=editor.compose_native_editorial(BRIEF,internal_observation=sample.observation,internal_observation_reference=sample.reference)
    assert r['status']=='DRAFT_AVAILABLE'
    if field=='draft':r['draft']['text']='Texte Qwen substitué.'
    elif field=='proposition':r['selected_propositions'][0]['origin']['kind']='QWEN'
    elif field=='sentence':r['realization']['sentences'][0]['observation_ref']='forged'
    else:r['internal_observation_verification']['relation']['relation_type']='VALIDATED_CAUSAL_PROOF'
    assert not editor.validate_native_editorial_artifact(r,brief=BRIEF,internal_observation_reference=sample.reference)
