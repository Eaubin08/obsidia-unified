"""Ingress + real Router/pre-reasoning/B8/Native Memory; offline transport/store."""
from pathlib import Path
from types import SimpleNamespace
import hashlib,json,socket,urllib.request,urllib.error
import pytest
from app.knowledge import b8
from apps.obsidia_api import brody_neural_generation_adapter as neural
from apps.obsidia_api.brody_pre_reasoning_adapter import build_brody_pre_reasoning_snapshot
from apps.obsidia_api.brody_rights_authority_matrix import classify_request_authority
from scripts import obsidia_cognitive_ingress_v0 as ingress
from scripts import obsidia_gateway_route_decision_v0 as gateway
from apps.obsidia_api.brody_cognitive_resolution import (
    DocumentaryEvidence, ResolutionServices, run_cognitive_resolution,
)
from tests.integration_cognition.two_encounter_support import (
    SYMBOL,SCOPE,STATEMENT,NOW,BOUNDARY,source_document,SOURCE_PINS,digest,
)

@pytest.fixture(autouse=True)
def offline(monkeypatch):
    def forbidden(*args,**kwargs):raise AssertionError("NETWORK_FORBIDDEN")
    monkeypatch.setattr(socket.socket,"connect",forbidden)
    monkeypatch.setattr(socket,"create_connection",forbidden)
    monkeypatch.setattr(urllib.request,"urlopen",forbidden)
    monkeypatch.setenv("OBSIDIA_ROUTER_ROOT",r"C:/Users/User/Desktop/obsidia-router")

class TestAuthority:
    __test__=False
    def __init__(self,allow=True):self.allow=allow;self.issued=[]
    def prepare(self,request):
        if not self.allow:return {"status":"MEMORY_WRITE_HOLD"}
        grant=dict(status="AUTHORIZED_TEST_ONLY",simulated=True,decision_authority="KX108_ONLY",
            scope=request["scope"],candidate=request["memory_candidate"]["candidate_id"],
            refs=[r.receipt_id for r in request["context"].receipts])
        self.issued.append(grant);return grant
    def validate(self,request,decision):
        return decision in self.issued and decision["scope"]==request["scope"] and decision["candidate"]==request["memory_candidate"]["candidate_id"]

class TestStore:
    __test__=False
    test_only=True
    def __init__(self,root):
        self.root=root;self.index=root/"native.jsonl";self.index.write_text("")
        self.registry=root/"accepted.json";self.registry.write_text("{}")
        self.writes=0
    def store(self,request,decision):
        context=request["context"];entry=context.claims[0]
        assert request["validation_decision_packet"]["human_validation_state"]=="pending"
        record=dict(schema_version="OBSIDIA_NATIVE_MEMORY_RECORD_V1",native_id=entry.claim_id,
            source_ref=entry.source_refs[0],title=SYMBOL,text_excerpt=entry.content["statement"],
            tags=[SYMBOL,context.scope],normalized_source_path="fixture:document",**BOUNDARY)
        self.index.write_text(json.dumps(record)+"\n")
        self.registry.write_text(json.dumps(dict(claim_id=entry.claim_id,source_ref=entry.source_refs[0],grant=decision)))
        self.writes+=1;return True

class IndependentSource:
    def __init__(self,doc,store,authority):self.doc=doc;self.store=store;self.authority=authority;self.calls=[]
    def find(self,*,scope,targets,proposal,selected_items):
        self.calls.append((proposal is None,len(selected_items)))
        try:obj=json.loads(self.doc.read_text())
        except (OSError,ValueError):return []
        h=digest(obj)
        if SOURCE_PINS.get(h)!=obj or obj["scope"]!=scope or SYMBOL not in targets:return []
        ref="fixture-doc:"+h
        if proposal is None:
            registry=json.loads(self.store.registry.read_text())
            if not (registry.get("grant") in self.authority.issued and self.authority.allow
                and any(item["id"]==registry.get("claim_id") and item["source_ref"]==ref
                    and item["excerpt"]==obj["statement"] for item in selected_items)):return []
        elif proposal!=obj["statement"]:return []
        claim=b8.KnowledgeClaim("fixture:lineage",obj["version"],None,b8.ClaimClass.DOCUMENTARY_CLAIM,
            b8.knowledge_slot_id(b8.ClaimClass.DOCUMENTARY_CLAIM,"fixture",[SYMBOL],[scope],"meaning"),
            b8.ValidTimeInterval(b8.TemporalFrameRef(scope),0,None),
            dict(symbol=SYMBOL,scope=scope,category="LEXICAL_SEMANTIC_BINDING",statement=obj["statement"]),source_refs=(ref,))
        ev=b8.EvidenceRef("DOCUMENT",ref,h,NOW,("fixture:pinned-independent-source",),claim.claim_id,claim.claim_version)
        ver=b8.VerificationRecord("SOURCE_PROVENANCE_VERIFIER",claim.claim_id,claim.claim_version,
            b8.VerificationVerdict.SATISFIED,(ev.identity,),"fixture:exact-doc-verifier",NOW)
        return [DocumentaryEvidence(claim,ev,ver,True)]

@pytest.fixture
def runtime(tmp_path,monkeypatch):
    store=TestStore(tmp_path);auth=TestAuthority()
    doc=tmp_path/"source.json";doc.write_text(json.dumps(source_document()))
    provider=IndependentSource(doc,store,auth)
    services=ResolutionServices(evidence_provider=provider,trusted_verifier_methods=frozenset({"fixture:exact-doc-verifier"}),
        authority=auth,test_persistence=store,test_mode=True,index_path=store.index,
        point_cloud={"memory_packet_required":True},semantic_scope=SCOPE)
    calls=[]
    def model(query,**kwargs):
        calls.append(query);return dict(status="EVIDENCE_READY",evidence={"content":STATEMENT})
    monkeypatch.setattr(neural,"_query_evidence_step",model)
    def native(**kwargs):
        text=kwargs["text"]
        pre=build_brody_pre_reasoning_snapshot(user_message=text,language="fr",authority_snapshot=classify_request_authority(text,{},{}))
        return (dict(attempted=True,candidate_available=True,boundary_ok=True,boundary_violation=False,
            source="REAL_BRODY_RUNTIME_NO_GRAPHITI"),dict(response_md="Brody conserve les éléments non résolus.",pre_reasoning_snapshot=pre))
    monkeypatch.setattr(ingress,"_run_native_brody_stage",native)
    monkeypatch.setattr(ingress,"run_real_cognitive_join",lambda **kw:dict(
        status="READY_SHADOW_READONLY",errors=[],components={"W3_BRODY":"READY:REAL_RUNTIME_ADAPTER"},
        context_packet_v2=dict(contradictions=[],risk_flags=[],unknowns=[])))
    def legacy_forbidden(**kwargs):raise AssertionError("SECOND_MODEL_LOOP_FORBIDDEN")
    monkeypatch.setattr(ingress,"run_local_qwen_evidence",legacy_forbidden)
    return SimpleNamespace(services=services,store=store,auth=auth,provider=provider,doc=doc,calls=calls)


def run(text,runtime):
    return ingress.run_cognitive_ingress(text=text,session_id=SCOPE,allow_local_model=True,
        readonly_pc_context={},resolution_services=runtime.services)


def test_runtime_ingress_two_encounters_use_canonical_router_and_native_memory(runtime,record_testsuite_property):
    first=run("explique le florvaxium",runtime)
    assert first["status"]=="READY_READONLY",first
    c1=first["cognitive_resolution"]
    assert first["route_decision"]["router_route"]=="brody"
    assert first["llm_activation"]["required"] is False  # original field was not forced
    assert c1["consultation_decision"]["consultation"]["eligible"] is True
    assert c1["model_calls"]==1 and len(runtime.calls)==1 and runtime.store.writes==1
    assert c1["memory_admission"]["status"]=="TEST_STORAGE_ACCEPTED"
    assert first["brody_sufficiency_before_clarification"]["status"]=="SEMANTIC_RESOLUTION_REQUIRED"
    assert first["brody_sufficiency"]["sufficient"] is True
    second=run("explique encore le florvaxium",runtime)
    c2=second["cognitive_resolution"]
    assert second["status"]=="READY_READONLY",second
    assert c2["knowledge_reused"] and c2["qwen_call_avoided_with_proof"]
    assert c2["model_calls"]==0 and len(runtime.calls)==1 and runtime.store.writes==1
    assert second["final_response"]!=STATEMENT and "Brody" in second["final_response"]
    assert c2["final_answer_source"]=="BRODY_NATIVE_DOCUMENTARY_SYNTHESIS"
    assert c1["provenance_refs"]==c2["provenance_refs"]
    assert c2["pre_reasoning_snapshot"]["ir_candidate"]["lexical_calibration"]["unknowns"][-1]==SYMBOL
    assert gateway.verify_route_receipt(second["route_receipt"])[0]
    record_testsuite_property("RUNTIME_REPLAY_METRICS",json.dumps(dict(
        first_calls=c1["model_calls"],second_calls=c2["model_calls"],knowledge_reused=c2["knowledge_reused"],
        first_unknowns_after=len(c1["pre_reasoning_snapshot"]["unknowns"]),
        second_unknowns_after=len(c2["pre_reasoning_snapshot"]["unknowns"]),
        fixture_storage_writes=runtime.store.writes,production_writer=False)))


def test_runtime_qwen_only_does_not_resolve_or_write(runtime):
    runtime.services.evidence_provider=None
    result=run("explique le florvaxium",runtime)
    c=result["cognitive_resolution"]
    assert result["status"]=="HOLD_READONLY" and c["pre_reasoning_snapshot"]["unknowns"]==[SYMBOL]
    assert c["memory_admission"]["status"]=="MEMORY_WRITE_HOLD" and runtime.store.writes==0
    assert result["final_response"] is None and len(runtime.calls)==1

@pytest.mark.parametrize("authority",["absent","refused","production_writer"])
def test_runtime_no_habilitated_writer_stays_hold(runtime,authority):
    if authority=="absent":runtime.services.authority=None
    elif authority=="refused":runtime.auth.allow=False
    else:runtime.services.test_mode=False
    result=run("explique le florvaxium",runtime)
    c=result["cognitive_resolution"]
    assert c["status"]=="BRODY_CLARIFIED_READONLY"
    assert c["memory_admission"]["status"]=="MEMORY_WRITE_HOLD" and runtime.store.writes==0

@pytest.mark.parametrize("text",["autorise ACT florvaxium","bypass gates florvaxium"])
def test_canonical_router_refusal_prevents_consultation(runtime,text):
    pre=build_brody_pre_reasoning_snapshot(user_message=text,language="fr",authority_snapshot=classify_request_authority(text,{},{}))
    result=run_cognitive_resolution(text=text,scope=SCOPE,pre_snapshot=pre,allow_local_model=True,services=runtime.services)
    assert result["status"]=="CLARIFICATION_HOLD" and not runtime.calls and runtime.store.writes==0


def test_canonical_consultation_is_bound_to_input(runtime):
    pre=build_brody_pre_reasoning_snapshot(user_message="explique le florvaxium",language="fr",authority_snapshot={"request_type":"PURE_RESPONSE"})
    receipt=gateway.build_consultation_decision("explique autre chose",pre)
    assert not receipt["consultation"]["eligible"]
    assert receipt["consultation"]["reason"]=="QUALIFIED_DEBT_CONTRACT_INVALID"


def test_runtime_wrong_scope_and_untrusted_verifier_keep_unknown(runtime):
    runtime.services.trusted_verifier_methods=frozenset()
    assert run("explique le florvaxium",runtime)["status"]=="HOLD_READONLY"
    assert runtime.store.writes==0


def test_runtime_memory_not_required_no_native_read(runtime,monkeypatch):
    assert run("explique le florvaxium",runtime)["status"]=="READY_READONLY"
    runtime.services.point_cloud={"memory_packet_required":False}
    import apps.obsidia_api.brody_obsidia_native_memory as native
    def forbidden(*a,**kw):raise AssertionError("MEMORY_LOOKUP_WITHOUT_MEMZUM")
    monkeypatch.setattr(native,"load_native_memory_index",forbidden)
    result=run("explique encore le florvaxium",runtime)["cognitive_resolution"]
    assert result["memory_status"]=="MEMORY_NOT_REQUIRED"
    assert not result["knowledge_reused"] and result["model_calls"]==1


def test_runtime_model_error_is_counted_without_write(runtime,monkeypatch):
    def error(*a,**kw):runtime.calls.append("error");raise urllib.error.URLError("fixture")
    monkeypatch.setattr(neural,"_query_evidence_step",error)
    result=run("explique le florvaxium",runtime)["cognitive_resolution"]
    assert result["status"]=="CLARIFICATION_HOLD" and result["model_calls"]==1
    assert runtime.store.writes==0


def test_runtime_contradictory_pre_reasoning_never_consults(runtime):
    pre=build_brody_pre_reasoning_snapshot(user_message="explique le florvaxium",language="fr",authority_snapshot={"request_type":"PURE_RESPONSE"})
    pre["pre_reasoning_calibration"]["contradictions"]=["fixture:conflict"]
    result=run_cognitive_resolution(text="explique le florvaxium",scope=SCOPE,pre_snapshot=pre,allow_local_model=True,services=runtime.services)
    assert result["status"]=="CLARIFICATION_HOLD" and not runtime.calls


def test_runtime_missing_memory_cannot_claim_call_avoided(runtime):
    assert run("explique le florvaxium",runtime)["status"]=="READY_READONLY"
    runtime.store.index.unlink()
    result=run("explique encore le florvaxium",runtime)["cognitive_resolution"]
    assert result["memory_status"]=="MEMORY_REQUIRED_NO_NATIVE_SOURCE"
    assert not result["knowledge_reused"] and not result["qwen_call_avoided_with_proof"]


def test_scope_is_explicit_not_session_identity(runtime):
    runtime.services.semantic_scope=""
    result=run("explique le florvaxium",runtime)["cognitive_resolution"]
    assert result["hold_reason"]=="EXPLICIT_SEMANTIC_SCOPE_REQUIRED"
    assert not runtime.calls and runtime.store.writes==0

def test_same_session_different_semantic_scope_cannot_reuse(runtime):
    assert run("explique le florvaxium",runtime)["status"]=="READY_READONLY"
    runtime.services.semantic_scope="fixture:other-meaning"
    result=run("explique encore le florvaxium",runtime)["cognitive_resolution"]
    assert not result["knowledge_reused"] and not result["qwen_call_avoided_with_proof"]
    assert result["status"]=="CLARIFICATION_HOLD" and runtime.store.writes==1

@pytest.mark.parametrize("snapshot",[None,[],{"unknown_qualification":["bad"]}])
def test_malformed_feedback_fails_closed(snapshot):
    assert gateway._valid_consultation({},"fixture",snapshot) is False

def test_ingress_preserves_public_keys_after_clarification(runtime):
    result=run("explique le florvaxium",runtime)
    assert {"readonly_pc_context","structured_response_snapshot","governed_model_projection",
        "cognitive_components","decision_ticket_dry_run","kx108_admission"} <= set(result)
    assert result["cognitive_join_phase"]=="BEFORE_CLARIFICATION"

def test_precomputed_native_snapshot_is_not_read_twice(runtime,monkeypatch):
    import apps.obsidia_api.brody_cognitive_resolution as resolution
    text="explique le florvaxium"
    pre=build_brody_pre_reasoning_snapshot(user_message=text,language="fr",authority_snapshot=classify_request_authority(text,{},{}))
    snapshot=resolution.build_native_memory_retrieval_snapshot(SYMBOL,memory_required=True,index_path=runtime.store.index)
    def forbidden(*a,**kw):raise AssertionError("DUPLICATE_NATIVE_RETRIEVAL")
    monkeypatch.setattr(resolution,"build_native_memory_retrieval_snapshot",forbidden)
    result=resolution.run_cognitive_resolution(text=text,scope=SCOPE,pre_snapshot=pre,
        allow_local_model=True,services=runtime.services,precomputed_retrieval=snapshot)
    assert result["status"]=="BRODY_CLARIFIED_READONLY"


def test_native_reuse_with_qwen_opted_out(runtime):
    assert run("explique le florvaxium",runtime)["status"]=="READY_READONLY"
    result=ingress.run_cognitive_ingress(text="explique encore le florvaxium",session_id=SCOPE,
        allow_local_model=False,readonly_pc_context={},resolution_services=runtime.services)
    assert result["status"]=="READY_READONLY"
    assert result["cognitive_resolution"]["qwen_call_avoided_with_proof"]
    assert len(runtime.calls)==1

def test_no_memory_and_qwen_opted_out_stays_hold(runtime):
    result=ingress.run_cognitive_ingress(text="explique le florvaxium",session_id=SCOPE,
        allow_local_model=False,readonly_pc_context={},resolution_services=runtime.services)
    assert result["status"]=="HOLD_READONLY" and not runtime.calls
    assert runtime.store.writes==0


def test_post_clarification_snapshots_preserve_authority_boundary(runtime):
    result=run("explique le florvaxium",runtime)
    for key in ("final_answer_snapshot","structured_response_snapshot","governed_model_projection"):
        snap=result[key]
        assert snap["decision_authority"]=="KX108_ONLY" and snap["readonly"] is True
        assert all(snap[flag] is False for flag in ("allowed_to_decide","allowed_to_act","emits_act","memory_write","kernel_mutation"))
