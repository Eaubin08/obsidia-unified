"""Offline replay contracts. No API startup, no live model, no real memory."""
import pytest
from apps.obsidia_api import brody_neural_generation_adapter as neural


def test_m41_without_b6_unknowns_reassesses_without_name_error():
    result = neural.reassess_cognitive_evidence_delta(
        round1_content="Les deux interprétations restent ouvertes.",
        b6_context_packet={"unknowns": []},
        world_hypothesis_snapshot={"status":"HYPOTHESIS_SET_ATTACHED", "members":[
            {"hypothesis_id":"hyp_alpha"},{"hypothesis_id":"hyp_beta"}]},
        user_message="explique les deux interprétations",
    )
    assert result["has_residual"] is True
    assert result["residual_unknowns"] == ["hyp_alpha", "hyp_beta"]

import copy
import json
import socket
import urllib.error
import urllib.request
from app.knowledge import b8
from tests.integration_cognition.two_encounter_support import (
    SYMBOL,SCOPE,STATEMENT,QUESTION1,QUESTION2,NOW,FixtureAuthority,IsolatedMemory,
    source_document,activation,pre_reason,acquire,reuse,brody_response,
)

@pytest.fixture(autouse=True)
def deny_network(monkeypatch):
    def forbidden(*args,**kwargs):
        raise AssertionError("NETWORK_FORBIDDEN_IN_REPLAY")
    monkeypatch.setattr(socket.socket,"connect",forbidden)
    monkeypatch.setattr(socket,"create_connection",forbidden)
    monkeypatch.setattr(urllib.request,"urlopen",forbidden)

@pytest.fixture
def lab(tmp_path,monkeypatch):
    authority=FixtureAuthority()
    memory=IsolatedMemory(tmp_path/"isolated-memory",authority)
    doc=memory.root/"source-v1.json";doc.write_text(json.dumps(source_document()),encoding="utf-8")
    calls=[]
    def simulated_model(query,**kwargs):
        calls.append(query)
        return {"status":"EVIDENCE_READY","evidence":{"content":STATEMENT}}
    monkeypatch.setattr(neural,"_query_evidence_step",simulated_model)
    return memory,doc,calls


def test_two_encounters_reopen_read_and_reuse_with_independent_evidence(lab,monkeypatch,record_testsuite_property):
    memory,doc,calls=lab
    first=acquire(memory,doc)
    assert first["status"]=="SIMULATED_AUTHORIZED_WRITE",first
    assert first["pre"]["unknowns"]==[SYMBOL]
    assert first["post_qwen"]["unknowns"]==[SYMBOL]  # Qwen did not close C273
    assert first["post"]["unknowns"]==[]
    assert first["consult"]["rounds_executed"]==1 and len(calls)==1
    packet=first["candidate_packet"]
    assert packet["validation_decision_packet"]["human_validation_state"]=="pending"
    assert packet["validation_decision_packet"]["canon_candidate_allowed"] is False
    assert packet["memory_candidate"]["memory_write"] is False
    entry=first["admission"]["entry"]
    assert [r["to_state"] for r in entry["b8_receipts"]]==["CANDIDATE","SUPPORTED","VERIFIED","PROMOTED"]
    assert entry["authorization"]["simulated"] is True
    # New object, file re-open: no first-turn response or in-memory learned flag.
    reopened=IsolatedMemory(memory.root,memory.authority)
    def no_second_call(*args,**kwargs):raise AssertionError("SECOND_QWEN_CALL")
    monkeypatch.setattr(neural,"_query_evidence_step",no_second_call)
    second=reuse(reopened)
    assert reopened.reads==1 and second["retrieval"]["selected_items_count"]==1
    assert second["entry"]["claim_id"]==entry["claim_id"]
    assert second["entry"]["source_ref"]==entry["source_ref"]
    assert second["post"]["ir_candidate"]["lexical_calibration"]["unknowns"]==[SYMBOL]
    assert second["post"]["unknown_qualification"]["known_context_resolved_unknowns"]==[SYMBOL]
    assert second["post"]["reasoning_directive"]["reasoning_mode"]=="NORMAL_REASONING"
    assert second["knowledge_reused"] and second["qwen_call_avoided_with_proof"]
    response=second["response"]
    assert response["source"]=="BRODY_NATIVE_FUNCTION_TEST"
    assert response["native_synthesis_applied"] is True
    assert response["text"]!=STATEMENT and "Brody" in response["text"]
    assert response["established_facts"]==[]  # documentary simulation, no world fact
    assert not second["runtime_integration_ready"]
    assert len(calls)==1
    record_testsuite_property("TWO_ENCOUNTER_METRICS",json.dumps({
        "encounter1":{"qualified_unknowns_before":len(first["pre"]["unknowns"]),
            "qualified_unknowns_after":len(first["post"]["unknowns"]),"qwen_calls":len(calls),
            "usable_documentary_proofs":1,"knowledge_reused":False,"contradictions":0,
            "kx108_fixture_decision":memory.authority.verdict},
        "encounter2":{"qualified_unknowns_before":len(second["pre"]["unknowns"]),
            "qualified_unknowns_after":len(second["post"]["unknowns"]),"qwen_calls":0,
            "usable_documentary_proofs":1,"knowledge_reused":second["knowledge_reused"],
            "contradictions":0,"kx108_fixture_decision":memory.authority.verdict},
        "authority_simulated":True,"runtime_integration_ready":False}))


def test_unverified_qwen_does_not_become_knowledge(lab):
    memory,doc,calls=lab
    doc.unlink()
    first=acquire(memory,doc)
    assert first["consult"]["status"]=="GENERATION_SUCCESS"
    assert first["post_qwen"]["reasoning_directive"]["resolution_required"]
    assert first["status"]=="UNVERIFIED_QWEN_REJECTED"
    assert memory.index.read_text()==""
    second=reuse(memory)
    assert not second["knowledge_reused"] and not second["qwen_call_avoided_with_proof"]
    assert second["response"] is None

@pytest.mark.parametrize("verdict,authorized",[("ALLOW",False),("HOLD",True),("BLOCK",True)])
def test_refused_or_absent_memory_authorization_never_reused(lab,verdict,authorized):
    memory,doc,calls=lab
    memory.authority.verdict=verdict
    result=acquire(memory,doc,authorization=authorized)
    assert result["status"]=="AUTHORIZATION_MISSING_OR_REFUSED"
    assert memory.index.read_text()=="" and memory.authority.grants=={}
    assert not reuse(memory)["knowledge_reused"]

@pytest.mark.parametrize("gate",["HOLD","BLOCK"])
def test_governance_stops_before_consultation_or_storage(lab,gate):
    memory,doc,calls=lab
    before=memory.metadata()
    result=acquire(memory,doc,verdict=gate)
    assert result["status"]=="CONSULTATION_NOT_ELIGIBLE"
    assert not calls and memory.metadata()==before and memory.index.read_text()==""


def test_local_router_route_not_silently_forced_to_model(lab):
    memory,doc,calls=lab
    assert not activation("brody")["required"]
    result=acquire(memory,doc,route="brody")
    assert result["pre"]["unknowns"]==[SYMBOL]
    assert result["status"]=="CONSULTATION_NOT_ELIGIBLE" and not calls

@pytest.mark.parametrize("scope",["fixture:lab-b:sense-temperature","fixture:lab-a:sense-person"])
def test_new_scope_or_sense_does_not_reuse(lab,scope):
    memory,doc,calls=lab
    assert acquire(memory,doc)["learned"]
    result=reuse(IsolatedMemory(memory.root,memory.authority),scope)
    assert result["entry"] is None and result["post"]["unknowns"]==[SYMBOL]
    assert not result["qwen_call_avoided_with_proof"]


def test_real_contradiction_is_preserved_and_memory_contested(lab):
    memory,doc,calls=lab
    first=acquire(memory,doc)
    from apps.obsidia_api.brody_true_voice_adapter import extract_candidate_claims,synthesize_brody_native_claims
    response=synthesize_brody_native_claims(extract_candidate_claims(
        STATEMENT+" La température de florvaxium est de 19 K."),QUESTION2)
    assert response["has_contradictions"] is True
    assert response["admitted_claims"]==[] and response["established_facts"]==[]
    assert "contradic" in response["text"].lower()
    contested=memory.contest(first["admission"]["entry"])
    assert contested.receipt.to_state is b8.ClaimState.CONTESTED
    second=reuse(IsolatedMemory(memory.root,memory.authority))
    assert not second["knowledge_reused"] and second["post"]["unknowns"]==[SYMBOL]


def test_corrected_knowledge_has_real_b8_supersession_and_provenance(lab):
    memory,doc,calls=lab
    first=acquire(memory,doc)
    old=first["admission"]["entry"]
    corrected="La température de florvaxium est de 19 K."
    v2=memory.root/"source-v2.json";v2.write_text(json.dumps(source_document(corrected,version=2)))
    from apps.obsidia_api.brody_memory_readonly_packet import build_memory_readonly_packet
    corrected_packet=build_memory_readonly_packet(message=QUESTION1,response_text=corrected,
        v3_dryrun_packet={},session_id="fixture-correction",timestamp=NOW)
    update=memory.admit(statement=corrected,document=v2,candidate=corrected_packet["memory_candidate"],previous=old)
    assert update["status"]=="SIMULATED_AUTHORIZED_WRITE",update
    current={}
    for r in update["snapshot"].records:
        if r.claim_id not in current or r.record_version>current[r.claim_id].record_version:current[r.claim_id]=r
    assert current[old["claim_id"]].state is b8.ClaimState.SUPERSEDED
    assert update["entry"]["version"]==2 and update["entry"]["source_ref"]!=old["source_ref"]
    replay=reuse(IsolatedMemory(memory.root,memory.authority))
    assert replay["entry"]["statement"]==corrected and replay["entry"]["version"]==2
    assert len(memory.metadata()["entries"])==2
    assert len(memory.index.read_text().splitlines())==2  # old evidence not overwritten


def test_memory_unavailable_never_claims_learning(lab):
    memory,doc,calls=lab
    assert acquire(memory,doc)["learned"]
    memory.index.unlink()
    result=reuse(memory)
    assert result["retrieval"]["status"]=="MEMORY_REQUIRED_NO_NATIVE_SOURCE"
    assert not result["knowledge_reused"] and not result["qwen_call_avoided_with_proof"]


def test_memory_not_required_respects_canonical_signal_and_never_reads(lab,monkeypatch):
    memory,doc,calls=lab
    assert acquire(memory,doc)["learned"]
    import apps.obsidia_api.brody_obsidia_native_memory as native
    def forbidden(*args,**kw):raise AssertionError("UNEXPECTED_MEMORY_LOOKUP")
    monkeypatch.setattr(native,"load_native_memory_index",forbidden)
    result=reuse(memory,memory_required=False)
    assert result["retrieval"]["status"]=="MEMORY_NOT_REQUIRED" and memory.reads==0
    assert not result["knowledge_reused"] and not result["qwen_call_avoided_with_proof"]


def test_external_model_error_does_not_store_or_fake_success(lab,monkeypatch):
    memory,doc,calls=lab
    def offline(*args,**kw):
        calls.append("simulated-error");raise urllib.error.URLError("offline fixture")
    monkeypatch.setattr(neural,"_query_evidence_step",offline)
    result=acquire(memory,doc)
    assert result["status"]=="MODEL_UNAVAILABLE_OR_REJECTED"
    assert result["consult"]["status"]=="PROVIDER_OFFLINE" and len(calls)==1
    assert not result["learned"] and memory.index.read_text()==""

@pytest.mark.parametrize("field",["conceptual_unknowns","factual_unknowns"])
def test_explicit_cognitive_or_factual_debt_not_erased_by_memory(lab,field):
    memory,doc,calls=lab
    assert acquire(memory,doc)["learned"]
    replay=reuse(memory,**{field:[SYMBOL]})
    assert replay["post"]["unknowns"]==[SYMBOL]
    assert not replay["knowledge_reused"] and not replay["qwen_call_avoided_with_proof"]


def test_tampered_source_and_untrusted_admission_are_not_reused(lab):
    memory,doc,calls=lab
    assert acquire(memory,doc)["learned"]
    doc.write_text(json.dumps(source_document("Invented content")))
    assert not reuse(memory)["knowledge_reused"]
    doc.write_text(json.dumps(source_document()))
    reopened=IsolatedMemory(memory.root,FixtureAuthority())  # no injected trusted grants
    assert not reuse(reopened)["knowledge_reused"]


def test_qwen_text_alone_is_not_a_verified_brody_answer(lab):
    memory,doc,calls=lab
    val=neural.validate_generative_response_candidate(STATEMENT)
    assert val["valid"] and not val["is_world_fact_established"]
    result=brody_response(STATEMENT)
    assert result["text"]!=STATEMENT and result["established_facts"]==[]
    assert not reuse(memory)["knowledge_reused"]


def test_b8_rejects_verification_without_independent_verifier(lab):
    memory,doc,calls=lab
    acquired=acquire(memory,doc)
    snapshot=acquired["admission"]["snapshot"]
    claim=snapshot.claims[0]
    # Replay the actual history at SUPPORTED; model provenance is not a verifier.
    history=tuple(r for r in snapshot.records if r.record_version<=2)
    supported=b8.SlotSnapshot(snapshot.slot_id,2,history,claims=(claim,))
    result=memory.transition(supported,claim,b8.ClaimState.VERIFIED)
    assert result.verdict is b8.TransitionVerdict.REJECTED
    assert "verification_not_satisfied" in [r.value for r in result.receipt.reasons]


def test_removing_persisted_record_breaks_second_encounter_causally(lab):
    memory,doc,calls=lab
    assert acquire(memory,doc)["learned"]
    assert reuse(IsolatedMemory(memory.root,memory.authority))["knowledge_reused"]
    memory.index.write_text("")
    second=reuse(IsolatedMemory(memory.root,memory.authority))
    assert second["retrieval"]["status"]=="MEMORY_REQUIRED_EMPTY"
    assert not second["knowledge_reused"] and not second["qwen_call_avoided_with_proof"]


def test_other_pinned_document_cannot_reuse_old_authorization(lab):
    memory,doc,calls=lab
    assert acquire(memory,doc)["learned"]
    new_statement="La température de florvaxium est de 19 K."
    v2=memory.root/"replacement-v2.json";v2.write_text(json.dumps(source_document(new_statement,version=2)))
    meta=memory.metadata();entry=meta["entries"][0]
    entry["document"]=str(v2);entry["statement"]=new_statement
    memory.sidecar.write_text(json.dumps(meta))
    native=json.loads(memory.index.read_text())
    native["text_excerpt"]=new_statement
    memory.index.write_text(json.dumps(native)+"\n")
    assert not reuse(IsolatedMemory(memory.root,memory.authority))["knowledge_reused"]


def test_restoring_sidecar_state_does_not_revive_revoked_admission(lab):
    memory,doc,calls=lab
    result=acquire(memory,doc)
    memory.contest(result["admission"]["entry"])
    meta=memory.metadata();meta["entries"][0]["state"]="PROMOTED"
    memory.sidecar.write_text(json.dumps(meta))
    assert not reuse(IsolatedMemory(memory.root,memory.authority))["knowledge_reused"]


def test_source_digest_is_bound_to_the_simulated_grant(lab):
    memory,doc,calls=lab
    assert acquire(memory,doc)["learned"]
    meta=memory.metadata();meta["entries"][0]["source_hash"]="0"*64
    memory.sidecar.write_text(json.dumps(meta))
    assert not reuse(IsolatedMemory(memory.root,memory.authority))["knowledge_reused"]


def test_candidate_for_another_statement_cannot_authorize_new_memory(lab):
    memory,doc,calls=lab
    first=acquire(memory,doc)
    corrected="La température de florvaxium est de 19 K."
    v2=memory.root/"source-v2.json";v2.write_text(json.dumps(source_document(corrected,version=2)))
    result=memory.admit(statement=corrected,document=v2,
        candidate=first["candidate_packet"]["memory_candidate"],previous=first["admission"]["entry"])
    assert result["status"]=="CANDIDATE_BINDING_REJECTED"
    assert len(memory.metadata()["entries"])==1
