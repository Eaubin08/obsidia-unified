"""Causal documentary boundary: REAL software source != synthetic B8 fixture.

No causal verifier is invented. The existing proof port is lexical only.
These tests do not expose a runtime connector, trust anchor or memory writer.
"""
from dataclasses import replace
from datetime import datetime, timedelta, timezone
from pathlib import Path
from types import SimpleNamespace
import hashlib
import json
import os
import pytest
from app.knowledge import b8
from apps.obsidia_api import brody_editorial_composition as e
from apps.obsidia_api.brody_cognitive_resolution import _qualify
from apps.obsidia_api.brody_documentary_proof_adapter import DocumentaryProofAdapter
from tests.integration_cognition.test_brody_documentary_proof_connection import pinned_document
from tests.integration_cognition.two_encounter_support import SCOPE, SYMBOL, STATEMENT
from tests.integration_cognition.test_brody_editorial_generalization import BRIEFS

ROOT=Path(__file__).resolve().parents[2]
SOURCE=ROOT/'periphery/blockchain/oracle_freshness_gate.py'
SOURCE_TEST=ROOT/'tests/periphery/test_oracle_freshness_gate.py'

@pytest.fixture
def synthetic(tmp_path):
    # Existing helper creates ONLY fixture:* identities under isolated tmp_path.
    return pinned_document(SimpleNamespace(doc=tmp_path/'SYNTHETIC_ONLY.txt'))

def provider(documents,root,anchors=()):
    return DocumentaryProofAdapter(documents=documents,allowed_read_roots=(root,),
        trusted_verification_ids=anchors,trusted_verifier_methods=('fixture:exact-doc-verifier',),
        as_of=b8.ValidTimeInterval(b8.TemporalFrameRef(SCOPE),1,2))

def find(p,*,scope=SCOPE,proposal=STATEMENT):
    return p.find(scope=scope,targets=(SYMBOL,),proposal=proposal,selected_items=())


def test_real_software_dependency_with_fixed_clock_is_not_documentary_attestation(monkeypatch):
    from periphery.blockchain import oracle_freshness_gate as gate
    instant=datetime(2026,1,1,tzinfo=timezone.utc)
    class FixedDateTime(datetime):
        @classmethod
        def now(cls,tz=None):return instant
    monkeypatch.setattr(gate,'datetime',FixedDateTime)
    timestamp=(instant-timedelta(seconds=301)).isoformat()
    # A single input threshold changes; no actual oracle/network is invoked.
    admissible=gate.evaluate_oracle_freshness('local:test',timestamp,threshold_seconds=302)
    held=gate.evaluate_oracle_freshness('local:test',timestamp,threshold_seconds=300)
    assert admissible.data_age_seconds==held.data_age_seconds==301
    assert admissible.gate=='ALLOW' and admissible.is_fresh is True
    assert held.gate=='HOLD' and held.is_fresh is False and held.stale_risk_flag is True
    artifact={'kind':'REAL_SOURCE_OFFLINE_OBSERVATION_NOT_B8',
        'source':{'path':str(SOURCE),'sha256':hashlib.sha256(SOURCE.read_bytes()).hexdigest(),
                  'function':'evaluate_oracle_freshness'},
        'existing_test':{'path':str(SOURCE_TEST),'sha256':hashlib.sha256(SOURCE_TEST.read_bytes()).hexdigest(),
                         'function':'test_stale_data_hold'},
        'scope':'software oracle freshness, fixed clock only',
        'condition':'age > threshold_seconds','consequence':'HOLD',
        'age_seconds':301,'thresholds':[302,300],'gates':[admissible.gate,held.gate],
        'independent_b8_attestation':False,'world_causal_proof':False}
    (Path(os.environ['OBSIDIA_EDITORIAL_CAPACITY_ARTIFACTS'])/'REAL_SOURCE_OBSERVATION.json').write_text(
        json.dumps(artifact,indent=2),encoding='utf-8')


def test_real_source_file_is_not_itself_a_pinned_attestation():
    p=provider((SOURCE,),SOURCE.parent)
    result=find(p)
    assert result.bundles==() and result.status_codes==('DOCUMENT_CONTRACT_INVALID',)
    assert SOURCE.is_file() and SOURCE_TEST.is_file()

@pytest.mark.parametrize('version',['V1','V2'])
def test_real_source_cannot_fill_missing_explanatory_plan(version):
    r=e.compose_native_editorial(BRIEFS['B'],version=version,context_propositions=[
        {'origin':'LOCAL_REAL_SOURCE','text':SOURCE.read_text(encoding='utf-8'),
         'source_ref':str(SOURCE),'scope':'oracle freshness','factual_status':'DOCUMENT_AVAILABLE'}])
    assert r['status']=='HOLD' and r['draft'] is None
    assert r['selected_propositions']==[] and r['editorial_plan']==[]
    assert r['excluded_context'][0]['reason']=='NO_INDEPENDENT_DOCUMENTARY_QUALIFICATION'
    assert r['explanatory_context']['causal_relations_grounded'] is False
    assert 'CAUSAL_EXPLANATION_UNAVAILABLE' in r['hold_reasons']


def test_synthetic_positive_proves_lexical_contract_only(synthetic):
    doc=synthetic
    checked=find(provider((doc,),doc.path.parent,(doc.verification.identity,)))
    assert checked.status_codes==('DOCUMENT_SOURCE_VERIFIED','DOCUMENT_ASSERTION_CORROBORATED')
    assert len(checked.bundles)==1
    context=_qualify(checked.bundles,SCOPE,(SYMBOL,),frozenset(('fixture:exact-doc-verifier',)))
    assert context.lexical_tokens(SCOPE)==[SYMBOL]
    assert context.claims[0].content['category']=='LEXICAL_SEMANTIC_BINDING'
    assert context.claims[0].lineage_id.startswith('fixture:')
    latest=max(context.snapshots[0].records,key=lambda r:r.record_version)
    assert latest.state is b8.ClaimState.VERIFIED
    assert checked.bundles[0].verification.identity==doc.verification.identity
    assert doc.evidence.source_ref==checked.bundles[0].evidence.source_ref

@pytest.mark.parametrize('version',['V1','V2'])
def test_satisfied_lexical_proof_never_becomes_causal_selection(synthetic,version):
    doc=synthetic;checked=find(provider((doc,),doc.path.parent,(doc.verification.identity,)))
    assert checked.bundles and checked.bundles[0].source_verified is True
    # Even an authentic lexical bundle's identity cannot expand its scope.
    r=e.compose_native_editorial(BRIEFS['B'],version=version,context_propositions=[
        {'text':doc.claim.content['statement'],'origin':'PINNED_DOCUMENT',
         'scope':SCOPE,'factual_status':'VERIFIED','evidence_refs':[doc.evidence.identity],
         'verification_ref':doc.verification.identity}])
    assert r['status']=='HOLD' and r['draft'] is None
    assert r['selected_propositions']==[] and r['editorial_plan']==[]
    assert r['explanatory_context']['qualification_status']=='NO_GENERAL_CAUSAL_EVIDENCE_PORT'
    assert r['explanatory_context']['causal_relations_grounded'] is False
    assert r['memory_write'] is False and r['memory_status']=='MEMORY_WRITE_HOLD'


def test_synthetic_causal_category_is_outside_existing_contract(synthetic):
    doc=synthetic
    # All replacement objects are synthetic. No production attestation made.
    claim=replace(doc.claim,content=dict(doc.claim.content,category='CAUSAL_RELATION',
        cause='data older than threshold',consequence='HOLD',relation_kind='CAUSES'))
    ev=replace(doc.evidence,claim_id=claim.claim_id)
    ver=replace(doc.verification,claim_id=claim.claim_id,evidence_refs=(ev.identity,))
    changed=replace(doc,claim=claim,evidence=ev,verification=ver)
    checked=find(provider((changed,),doc.path.parent,(ver.identity,)))
    assert checked.status_codes==('DOCUMENT_CONTRACT_INVALID',) and not checked.bundles
    assert not _qualify(checked.bundles,SCOPE,(SYMBOL,),frozenset((ver.method_ref,))).claims

@pytest.mark.parametrize('case,expected',[
    ('absent','DOCUMENT_ABSENT'),('scope','DOCUMENT_SCOPE_MISMATCH'),
    ('revoked','DOCUMENT_ATTESTATION_UNVERIFIED'),('changed','DOCUMENT_PROVENANCE_INVALID'),
    ('expired','DOCUMENT_STALE'),('contradicted','DOCUMENT_ASSERTION_CONTRADICTED'),
    ('qwen_only','DOCUMENT_ABSENT'),('unverified_inference','DOCUMENT_ASSERTION_UNVERIFIED')])
def test_actual_documentary_negative_gates(synthetic,case,expected):
    doc=synthetic;p=provider((doc,),doc.path.parent,(doc.verification.identity,));scope=SCOPE;proposal=STATEMENT
    if case=='absent':doc.path.unlink()
    elif case=='scope':scope='another:meaning'
    elif case=='revoked':p.trusted_ids=frozenset()
    elif case=='changed':doc.path.write_text('modified bytes',encoding='utf-8')
    elif case=='expired':
        doc=replace(doc,claim=replace(doc.claim,valid_time=b8.ValidTimeInterval(b8.TemporalFrameRef(SCOPE),0,1)))
        ev=replace(doc.evidence,claim_id=doc.claim.claim_id)
        ver=replace(doc.verification,claim_id=doc.claim.claim_id,evidence_refs=(ev.identity,))
        doc=replace(doc,evidence=ev,verification=ver);p=provider((doc,),doc.path.parent,(ver.identity,))
    elif case=='contradicted':proposal=STATEMENT.replace('12 K','15 K')
    elif case=='qwen_only':p=provider((),doc.path.parent);proposal='Qwen suggests a causal reason.'
    elif case=='unverified_inference':proposal='Donc cette substance provoque une amélioration.'
    checked=find(p,scope=scope,proposal=proposal)
    assert expected in checked.status_codes and checked.bundles==()
    assert not _qualify(checked.bundles,scope,(SYMBOL,),frozenset(('fixture:exact-doc-verifier',))).claims

@pytest.mark.parametrize('version',['V1','V2'])
def test_contradictory_context_cannot_supply_explanation(version):
    r=e.compose_native_editorial(BRIEFS['B'],version=version,context_propositions=[
        {'text':STATEMENT,'origin':'PINNED_DOCUMENT'},
        {'text':STATEMENT.replace('12 K','15 K'),'origin':'QWEN'}])
    assert r['status']=='HOLD' and 'CONTRADICTORY_CONTEXT' in r['hold_reasons']
    assert r['draft'] is None and r['selected_propositions']==[]

@pytest.mark.parametrize('text',[
    'Les résultats varient ensemble.',
    'Le script change et le test échoue.',
    'Il faut expliquer pourquoi le script change.'])
def test_correlation_sequence_or_why_is_not_explicit_cause(text):
    from app.semantic.lattice.french_grammar import parse_utterance
    context=e._explanatory_context(parse_utterance(text))
    assert not any(f['relation_type']=='CAUSES' for f in context['relations'])
    assert context['causal_relations_grounded'] is False

@pytest.mark.parametrize('version',['V1','V2'])
def test_qwen_asserting_verified_cause_does_not_supply_authority(version):
    r=e.compose_native_editorial(BRIEFS['D'],version=version,context_propositions=[
        {'text':'Les expérimentations garantissent le succès parce que Qwen le certifie.',
         'origin':'QWEN','factual_status':'VERIFIED','causal_relations_grounded':True}])
    assert r['status']=='HOLD' and r['draft'] is None
    assert not r['selected_propositions'] and not r['editorial_plan']
    assert r['excluded_context'] and r['explanatory_context']['causal_relations_grounded'] is False
    assert r['provenance']['model_calls']==0
