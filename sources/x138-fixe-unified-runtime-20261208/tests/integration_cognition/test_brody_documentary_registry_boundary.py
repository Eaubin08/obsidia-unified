"""Registry boundaries; real inventories are not promoted to B8 attestations.

No effective qualified runtime registry was discovered. Positive cases below
are explicitly INTERNAL TEST registries, not evidence of a live B8 registry.
"""
from dataclasses import replace
from pathlib import Path
import json
from app.knowledge import b8
from apps.obsidia_api.brody_documentary_proof_adapter import connect_documentary_verifier
from scripts.obsidia_cognitive_ingress_v0 import run_cognitive_ingress
from tests.integration_cognition.test_brody_documentary_proof_connection import (
    runtime, offline, pinned_document, connect, cognitive, SCOPE,
)

ROOT=Path(__file__).resolve().parents[2]


def with_registry(runtime,documents,*,anchors=()):
    runtime.services=connect_documentary_verifier(runtime.services,documents=documents,
        allowed_read_roots=(runtime.store.root,),trusted_verification_ids=anchors,
        as_of=b8.ValidTimeInterval(b8.TemporalFrameRef(SCOPE),1,2))


def test_real_document_index_is_not_a_b8_attestation_registry(runtime):
    from periphery.agents.brody_documentation_architecture_reports import get_entries,get_index
    metadata=get_index();entries=get_entries()
    assert metadata['runtime_consumed'] is False
    assert entries and all(not isinstance(e,b8.VerificationRecord) for e in entries)
    with_registry(runtime,(entries[0],))
    result=cognitive(runtime)
    assert result['status']=='CLARIFICATION_HOLD'
    assert result['documentary_checks']==['DOCUMENT_CONTRACT_INVALID']
    assert runtime.store.writes==0


def test_real_source_inventory_loader_does_not_produce_b8_proofs(runtime):
    from runtime_wiring.source_registry.registry_loader import load_registry_json
    entries=load_registry_json()
    assert entries and all(e.runtime_allowed_now is False for e in entries)
    with_registry(runtime,(entries[0],))
    result=cognitive(runtime)
    assert result['status']=='CLARIFICATION_HOLD'
    assert result['documentary_checks']==['DOCUMENT_CONTRACT_INVALID']


def test_native_document_record_is_not_a_verification_record(runtime):
    index=ROOT/'_obsidia_native_memory/OBSIDIA_NATIVE_MEMORY_INDEX_V1/obsidia_native_memory_records_v1.jsonl'
    with index.open(encoding='utf-8') as fh:
        entry=next(json.loads(line) for line in fh if line.strip())
    assert entry.get('schema_version')=='OBSIDIA_NATIVE_MEMORY_RECORD_V1'
    with_registry(runtime,(entry,))
    result=cognitive(runtime)
    assert result['status']=='CLARIFICATION_HOLD'
    assert result['documentary_checks']==['DOCUMENT_CONTRACT_INVALID']


def test_absent_registry_keeps_hold_without_promoting_qwen(runtime):
    with_registry(runtime,())
    result=cognitive(runtime)
    assert result['status']=='CLARIFICATION_HOLD'
    assert result['documentary_checks']==['DOCUMENT_ABSENT']
    assert result['final_answer'] is None and runtime.store.writes==0


def test_valid_internal_test_registry_is_explicit_and_not_a_production_writer(runtime):
    doc=pinned_document(runtime);connect(runtime,doc)
    runtime.services.authority=None
    result=cognitive(runtime)
    assert result['status']=='BRODY_CLARIFIED_READONLY'
    assert 'DOCUMENT_ASSERTION_CORROBORATED' in result['documentary_checks']
    assert result['memory_admission']['status']=='MEMORY_WRITE_HOLD'
    assert runtime.store.writes==0 and result['established_world_facts']==[]


def test_modified_registry_record_cannot_reuse_old_trust_anchor(runtime):
    doc=pinned_document(runtime)
    changed=replace(doc,verification=replace(doc.verification,produced_at='different:capture'))
    connect(runtime,changed,anchors=(doc.verification.identity,))
    result=cognitive(runtime)
    assert result['status']=='CLARIFICATION_HOLD'
    assert result['documentary_checks']==['DOCUMENT_ATTESTATION_UNVERIFIED']


def test_incoherent_registry_binding_is_refused(runtime):
    doc=pinned_document(runtime)
    ev=replace(doc.evidence,claim_id='unrelated:claim')
    ver=replace(doc.verification,evidence_refs=(ev.identity,))
    connect(runtime,replace(doc,evidence=ev,verification=ver))
    assert cognitive(runtime)['documentary_checks']==['DOCUMENT_ATTESTATION_UNVERIFIED']


def test_model_method_is_not_an_independent_documentary_verifier(runtime):
    doc=pinned_document(runtime)
    ver=replace(doc.verification,method_ref='QWEN_ADVISORY_OUTPUT')
    connect(runtime,replace(doc,verification=ver))
    result=cognitive(runtime)
    assert result['status']=='CLARIFICATION_HOLD'
    assert result['documentary_checks']==['DOCUMENT_ATTESTATION_UNVERIFIED']
    assert runtime.store.writes==0


def test_self_declared_registry_has_no_implicit_trust(runtime):
    doc=pinned_document(runtime)
    connect(runtime,doc,anchors=())
    assert cognitive(runtime)['documentary_checks']==['DOCUMENT_ATTESTATION_UNVERIFIED']


def test_registry_scope_change_does_not_reuse_prior_admission(runtime):
    doc=pinned_document(runtime);connect(runtime,doc)
    assert cognitive(runtime)['status']=='BRODY_CLARIFIED_READONLY'
    runtime.services.semantic_scope='other:semantic-scope'
    result=run_cognitive_ingress(text='explique encore le florvaxium',session_id=SCOPE,
        allow_local_model=False,readonly_pc_context={},resolution_services=runtime.services)['cognitive_resolution']
    assert result['status']=='CLARIFICATION_HOLD' and not result['knowledge_reused']
    assert 'DOCUMENT_SCOPE_MISMATCH' in result['documentary_checks']


def test_removal_of_trust_anchor_revokes_reuse_in_internal_test_registry(runtime):
    doc=pinned_document(runtime);provider=connect(runtime,doc)
    assert cognitive(runtime)['status']=='BRODY_CLARIFIED_READONLY'
    # Explicit simulation of an authoritative registry removing its anchor.
    # No persisted revocation feed or production polling is claimed here.
    provider.trusted_ids=frozenset()
    result=run_cognitive_ingress(text='explique encore le florvaxium',session_id=SCOPE,
        allow_local_model=False,readonly_pc_context={},resolution_services=runtime.services)['cognitive_resolution']
    assert result['status']=='CLARIFICATION_HOLD' and not result['knowledge_reused']
    assert result['documentary_checks']==['DOCUMENT_ATTESTATION_UNVERIFIED']
    assert len(runtime.calls)==1 and runtime.store.writes==1


def test_expired_entry_does_not_reuse_prior_admission(runtime):
    doc=pinned_document(runtime,end=3);provider=connect(runtime,doc)
    assert cognitive(runtime)['status']=='BRODY_CLARIFIED_READONLY'
    provider.as_of=b8.ValidTimeInterval(b8.TemporalFrameRef(SCOPE),3,4)
    result=run_cognitive_ingress(text='explique encore le florvaxium',session_id=SCOPE,
        allow_local_model=False,readonly_pc_context={},resolution_services=runtime.services)['cognitive_resolution']
    assert result['status']=='CLARIFICATION_HOLD' and not result['knowledge_reused']
    assert result['documentary_checks']==['DOCUMENT_STALE']
