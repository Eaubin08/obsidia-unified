"""Real document verifier and B8 contracts; offline Qwen/admission fixtures."""
from dataclasses import replace
from pathlib import Path
import hashlib,json
import pytest
from app.knowledge import b8
from apps.obsidia_api.brody_cognitive_resolution import DocumentarySearchResult
from apps.obsidia_api.brody_documentary_proof_adapter import (
    PinnedDocument, connect_documentary_verifier,
)
from tests.integration_cognition.test_brody_runtime_cognitive_resolution import (
    runtime, offline, run, SYMBOL, SCOPE, STATEMENT, NOW,
)


def pinned_document(runtime, *, statement=STATEMENT, end=None, verdict=None):
    runtime.doc.write_bytes(statement.encode('utf-8'))
    digest=hashlib.sha256(runtime.doc.read_bytes()).hexdigest()
    ref='pinned-document:'+digest
    claim=b8.KnowledgeClaim('fixture:documentary-lineage',1,None,b8.ClaimClass.DOCUMENTARY_CLAIM,
        b8.knowledge_slot_id(b8.ClaimClass.DOCUMENTARY_CLAIM,'fixture',[SYMBOL],[SCOPE],'meaning'),
        b8.ValidTimeInterval(b8.TemporalFrameRef(SCOPE),0,end),
        dict(symbol=SYMBOL,scope=SCOPE,category='LEXICAL_SEMANTIC_BINDING',statement=statement),
        source_refs=(ref,))
    ev=b8.EvidenceRef('DOCUMENT',ref,digest,NOW,('fixture:independent-attestation-registry',),claim.claim_id,1)
    ver=b8.VerificationRecord('SOURCE_PROVENANCE_VERIFIER',claim.claim_id,1,
        verdict or b8.VerificationVerdict.SATISFIED,(ev.identity,),'fixture:exact-doc-verifier',NOW)
    return PinnedDocument(runtime.doc,claim,ev,ver,'doc-version:1','doc-version:1')


class TestAdmissionReader:
    __test__=False
    def __init__(self,runtime,doc):self.runtime=runtime;self.doc=doc
    def is_admitted(self,*,claim_id,scope,source_ref,verification_ref):
        runtime=self.runtime
        registry=json.loads(runtime.store.registry.read_text())
        grant=registry.get('grant')
        return (runtime.auth.allow and grant in runtime.auth.issued
            and registry.get('claim_id')==claim_id and registry.get('source_ref')==source_ref
            and grant.get('scope')==scope and verification_ref==self.doc.verification.identity)


def connect(runtime,doc,*,anchors=None,as_of=None,reader=True):
    runtime.services=connect_documentary_verifier(runtime.services,documents=(doc,),
        allowed_read_roots=(runtime.store.root,),
        trusted_verification_ids=anchors if anchors is not None else (doc.verification.identity,) if doc.verification else (),
        as_of=as_of or b8.ValidTimeInterval(b8.TemporalFrameRef(SCOPE),1,2),
        admission_reader=TestAdmissionReader(runtime,doc) if reader else None)
    return runtime.services.evidence_provider


def cognitive(runtime):return run('explique le florvaxium',runtime)['cognitive_resolution']


def test_corroborating_document_uses_real_hash_and_b8(runtime):
    doc=pinned_document(runtime);connect(runtime,doc)
    result=cognitive(runtime)
    assert result['status']=='BRODY_CLARIFIED_READONLY'
    assert result['documentary_checks']==['DOCUMENT_SOURCE_VERIFIED','DOCUMENT_ASSERTION_CORROBORATED']
    assert result['provenance_refs']==[doc.evidence.source_ref]
    assert result['resolution_refs'] and result['established_world_facts']==[]
    assert result['final_answer']!=STATEMENT and result['final_answer_source']=='BRODY_NATIVE_DOCUMENTARY_SYNTHESIS'
    assert result['decision_authority']=='KX108_ONLY' and result['memory_write'] is False


def test_corroborated_response_does_not_authorize_production_memory(runtime):
    doc=pinned_document(runtime);connect(runtime,doc)
    runtime.services.authority=None
    result=cognitive(runtime)
    assert result['status']=='BRODY_CLARIFIED_READONLY'
    assert result['memory_admission']['status']=='MEMORY_WRITE_HOLD' and runtime.store.writes==0


def test_contradictory_qwen_proposal_stays_hold(runtime,monkeypatch):
    doc=pinned_document(runtime);connect(runtime,doc)
    from apps.obsidia_api import brody_neural_generation_adapter as neural
    monkeypatch.setattr(neural,'_query_evidence_step',lambda *a,**kw:dict(
        status='EVIDENCE_READY',evidence={'content':STATEMENT.replace('12 K','15 K')}))
    result=cognitive(runtime)
    assert result['status']=='CLARIFICATION_HOLD' and result['hold_reason']=='DOCUMENTARY_CONTRADICTION'
    assert 'DOCUMENT_ASSERTION_CONTRADICTED' in result['documentary_checks']
    assert result['final_answer'] is None and runtime.store.writes==0
    assert result['pre_reasoning_snapshot']['unknowns']==[SYMBOL]


def test_document_absent(runtime):
    doc=pinned_document(runtime);connect(runtime,doc);runtime.doc.unlink()
    result=cognitive(runtime)
    assert result['status']=='CLARIFICATION_HOLD' and result['documentary_checks']==['DOCUMENT_ABSENT']
    assert runtime.store.writes==0


def test_forged_document_bytes_rejected(runtime):
    doc=pinned_document(runtime);connect(runtime,doc)
    runtime.doc.write_text('different source bytes',encoding='utf-8')
    result=cognitive(runtime)
    assert result['documentary_checks']==['DOCUMENT_PROVENANCE_INVALID']
    assert result['status']=='CLARIFICATION_HOLD' and runtime.store.writes==0


def test_forged_source_ref_not_authenticated_by_claim_id(runtime):
    doc=pinned_document(runtime)
    forged=replace(doc,claim=replace(doc.claim,source_refs=('forged:source',)))
    # B8 claim identity excludes source_refs; adapter must bind to pinned evidence.
    assert forged.claim.claim_id==doc.claim.claim_id
    connect(runtime,forged)
    assert cognitive(runtime)['documentary_checks']==['DOCUMENT_ATTESTATION_UNVERIFIED']


def test_wrong_scope(runtime):
    doc=pinned_document(runtime)
    content=dict(doc.claim.content,scope='different:meaning')
    connect(runtime,replace(doc,claim=replace(doc.claim,content=content)))
    result=cognitive(runtime)
    assert result['documentary_checks']==['DOCUMENT_SCOPE_MISMATCH']
    assert result['status']=='CLARIFICATION_HOLD'


@pytest.mark.parametrize('mode',['valid_until','source_version'])
def test_source_staleness_uses_explicit_source_contract(runtime,mode):
    doc=pinned_document(runtime,end=1 if mode=='valid_until' else None)
    if mode=='source_version':doc=replace(doc,current_source_version='doc-version:2')
    connect(runtime,doc)
    result=cognitive(runtime)
    assert result['documentary_checks']==['DOCUMENT_STALE' if mode=='valid_until' else 'DOCUMENT_SOURCE_VERSION_CHANGED']
    assert result['status']=='CLARIFICATION_HOLD' and runtime.store.writes==0


def test_other_temporal_frame_is_unknown_not_fresh(runtime):
    doc=pinned_document(runtime)
    connect(runtime,doc,as_of=b8.ValidTimeInterval(b8.TemporalFrameRef('another:timeline'),1,2))
    assert cognitive(runtime)['documentary_checks']==['DOCUMENT_TIME_INDETERMINATE']


@pytest.mark.parametrize('kind',['missing','unanchored','unsatisfied','wrong_family'])
def test_integrity_alone_never_creates_verification(runtime,kind):
    doc=pinned_document(runtime)
    if kind=='missing':doc=replace(doc,verification=None)
    if kind=='unsatisfied':doc=replace(doc,verification=replace(doc.verification,verdict=b8.VerificationVerdict.NOT_SATISFIED))
    if kind=='wrong_family':doc=replace(doc,verification=replace(doc.verification,verifier_family='UNTRUSTED'))
    connect(runtime,doc,anchors=() if kind=='unanchored' else None)
    result=cognitive(runtime)
    assert result['documentary_checks']==['DOCUMENT_ATTESTATION_UNVERIFIED']
    assert result['status']=='CLARIFICATION_HOLD' and runtime.store.writes==0


def test_document_must_actually_assert_pinned_statement(runtime):
    doc=pinned_document(runtime,statement='Ce document ne corrobore aucune assertion.')
    # Keep source hash valid, but the separately pinned claim says something else.
    content=dict(doc.claim.content,statement=STATEMENT)
    claim=replace(doc.claim,content=content)
    ev=replace(doc.evidence,claim_id=claim.claim_id)
    ver=replace(doc.verification,claim_id=claim.claim_id,evidence_refs=(ev.identity,))
    connect(runtime,replace(doc,claim=claim,evidence=ev,verification=ver))
    result=cognitive(runtime)
    assert result['documentary_checks']==['DOCUMENT_ASSERTION_UNVERIFIED']
    assert result['status']=='CLARIFICATION_HOLD'


def test_second_encounter_reuses_only_admitted_native_memory(runtime,record_testsuite_property):
    doc=pinned_document(runtime);connect(runtime,doc)
    first=cognitive(runtime)
    assert first['memory_admission']['status']=='TEST_STORAGE_ACCEPTED'
    from scripts.obsidia_cognitive_ingress_v0 import run_cognitive_ingress
    second=run_cognitive_ingress(text='explique encore le florvaxium',session_id=SCOPE,
        allow_local_model=False,readonly_pc_context={},resolution_services=runtime.services)['cognitive_resolution']
    assert second['status']=='BRODY_CLARIFIED_READONLY'
    assert second['knowledge_reused'] and second['qwen_call_avoided_with_proof']
    assert first['model_calls']==1 and second['model_calls']==0 and len(runtime.calls)==1
    assert first['provenance_refs']==second['provenance_refs'] and runtime.store.writes==1
    record_testsuite_property('DOCUMENTARY_REPLAY',json.dumps(dict(first_calls=1,second_calls=0,
        document_verified=True,b8_checked=True,native_reader=True,admission_simulated=True)))


def test_memory_without_admission_not_reused(runtime):
    doc=pinned_document(runtime);connect(runtime,doc,reader=False)
    assert cognitive(runtime)['status']=='BRODY_CLARIFIED_READONLY'
    from scripts.obsidia_cognitive_ingress_v0 import run_cognitive_ingress
    result=run_cognitive_ingress(text='explique encore le florvaxium',session_id=SCOPE,
        allow_local_model=False,readonly_pc_context={},resolution_services=runtime.services)['cognitive_resolution']
    assert result['status']=='CLARIFICATION_HOLD' and not result['knowledge_reused']
    assert 'DOCUMENT_MEMORY_ADMISSION_UNVERIFIED' in result['documentary_checks']


def test_unknown_proof_status_cannot_be_success(runtime):
    class BadProvider:
        def find(self,**kwargs):return DocumentarySearchResult((),('PRIVATE_UNBOUNDED_PRODUCER_TEXT',))
    runtime.services.evidence_provider=BadProvider()
    result=cognitive(runtime)
    assert result['status']=='CLARIFICATION_HOLD'
    assert result['documentary_checks']==['DOCUMENT_STATUS_UNKNOWN']
    assert 'PRIVATE_UNBOUNDED_PRODUCER_TEXT' not in json.dumps(result)


def test_unmatched_proposal_is_unverified_not_invented_corroboration(runtime,monkeypatch):
    doc=pinned_document(runtime);connect(runtime,doc)
    from apps.obsidia_api import brody_neural_generation_adapter as neural
    monkeypatch.setattr(neural,'_query_evidence_step',lambda *a,**kw:dict(
        status='EVIDENCE_READY',evidence={'content':'La proposition reste une hypothèse sans source.'}))
    result=cognitive(runtime)
    assert result['status']=='CLARIFICATION_HOLD'
    assert 'DOCUMENT_ASSERTION_UNVERIFIED' in result['documentary_checks']


def test_port_contradiction_blocks_even_if_provider_supplies_valid_bundles(runtime):
    doc=pinned_document(runtime);provider=connect(runtime,doc)
    checked=provider.find(scope=SCOPE,targets=(SYMBOL,),proposal=STATEMENT,selected_items=())
    assert checked.bundles
    class ContradictoryPort:
        def find(self,**kwargs):return DocumentarySearchResult(checked.bundles,('DOCUMENT_ASSERTION_CONTRADICTED',))
    runtime.services.evidence_provider=ContradictoryPort()
    result=cognitive(runtime)
    assert result['status']=='CLARIFICATION_HOLD' and result['final_answer'] is None
    assert runtime.store.writes==0


@pytest.mark.parametrize('start,end',[(2,1),(1,1),(None,2),(1,None)])
def test_invalid_evaluation_interval_is_refused(runtime,start,end):
    doc=pinned_document(runtime)
    with pytest.raises(ValueError,match='DOCUMENT_AS_OF_INTERVAL_REQUIRED'):
        connect(runtime,doc,as_of=b8.ValidTimeInterval(b8.TemporalFrameRef(SCOPE),start,end))


def test_conflicting_current_pinned_documents_block_memory_reuse(runtime):
    first=pinned_document(runtime);connect(runtime,first)
    assert cognitive(runtime)['status']=='BRODY_CLARIFIED_READONLY'
    original=runtime.doc
    runtime.doc=runtime.store.root/'contradicting.txt'
    second=pinned_document(runtime,statement=STATEMENT.replace('12 K','15 K'))
    runtime.doc=original
    runtime.services=connect_documentary_verifier(runtime.services,documents=(first,second),
        allowed_read_roots=(runtime.store.root,),trusted_verification_ids=(first.verification.identity,second.verification.identity),
        as_of=b8.ValidTimeInterval(b8.TemporalFrameRef(SCOPE),1,2),admission_reader=TestAdmissionReader(runtime,first))
    from scripts.obsidia_cognitive_ingress_v0 import run_cognitive_ingress
    result=run_cognitive_ingress(text='explique encore le florvaxium',session_id=SCOPE,
        allow_local_model=False,readonly_pc_context={},resolution_services=runtime.services)['cognitive_resolution']
    assert result['status']=='CLARIFICATION_HOLD' and result['hold_reason']=='DOCUMENTARY_CONTRADICTION'
    assert not result['knowledge_reused'] and len(runtime.calls)==1
