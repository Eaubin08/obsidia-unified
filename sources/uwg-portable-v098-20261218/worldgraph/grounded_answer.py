"""Extractive answers whose claims remain attached to graph evidence."""
from __future__ import annotations
import json
from .contracts import AnswerClaim, CapabilityDescriptor, GroundedAnswer, RelationRecord, stable_identifier, utc_now

def install_grounded_answer(engine,registry):
    def answer(ctx,payload):
        question=str(payload.get("question","")).strip()
        if not question: raise ValueError("question is required")
        ids=list(dict.fromkeys(payload.get("record_ids",[])))
        candidates=[]
        if ids:
            candidates=[ctx.store.get_node(rid) for rid in ids if ctx.store.node_kind(rid)=="assertion"]
        else:
            candidates=ctx.store.search(question,limit=max(1,min(int(payload.get("limit",20)),100)),kinds=["assertion"],domain=payload.get("domain"))
        claims=[]; sources=set(); used_records=[]; open_questions=[]
        for item in candidates:
            if not item: continue
            evidence=[]
            for eid in item.get("evidence_ids",[]):
                ev=ctx.store.get_node(eid)
                if ev and ctx.store.node_kind(eid)=="evidence" and ev.get("claim_id")==item["id"]: evidence.append(ev)
            source_ids=set(item.get("provenance_ids",[]))
            source_ids.update(ev.get("source_id") for ev in evidence if ev.get("source_id"))
            source_ids={sid for sid in source_ids if ctx.store.node_kind(sid)=="source"}
            if not source_ids:
                open_questions.append(f"Assertion {item['id']} lacks a resolvable source."); continue
            value=item.get("object_value")
            value_text=str(value)
            if item.get("unit"): value_text+=f" {item['unit']}"
            text=f"{item.get('subject','?')} {item.get('predicate','?')} {value_text}"
            if item.get("conditions"): text+=" under: "+"; ".join(str(x) for x in item["conditions"][:5])
            status="supported_in_source" if evidence else "candidate_only"
            claim=AnswerClaim(id=stable_identifier("uwg.answer.claim",item["id"],*sorted(ev["id"] for ev in evidence)),text=text,record_ids=[item["id"]],evidence_ids=[ev["id"] for ev in evidence],source_ids=sorted(source_ids),epistemic_status=item.get("epistemic_status","asserted_in_source"),support_status=status,context={"conditions":item.get("conditions",[]),"period":item.get("period",{}),"source_excerpt_available":any(bool(ev.get("excerpt")) for ev in evidence)})
            claims.append(claim.model_dump()); sources.update(source_ids); used_records.append(item["id"])
        independence={}
        if sources:
            independence=registry.invoke("epistemic.assess_independence",ctx,{"record_ids":used_records,"source_ids":sorted(sources)})
        answer_status="answered_with_source_claims" if claims and all(c["support_status"]=="supported_in_source" for c in claims) else "answered_partially" if claims else "abstained"
        result=GroundedAnswer(question=question,claims=claims,answer_status=answer_status,source_ids=sorted(sources),independence_assessment_id=(independence.get("assessment") or {}).get("id",""),open_questions=open_questions+(["No source-linked assertions were retrieved; the engine abstains rather than infer an answer."] if not claims else []),limitations=["A source-linked claim is not automatically true.","Source-level agreement does not establish independent corroboration.","This operation only formats existing graph assertions and does not perform new acquisition."])
        ctx.store.put_node(result,"grounded_answer")
        for claim in claims:
            for rid in [*claim["record_ids"],*claim["evidence_ids"]]:
                if ctx.store.get_node(rid): ctx.store.put_edge(RelationRecord(id=stable_identifier("uwg.answer.references",result.id,rid),subject_id=result.id,object_id=rid,participants=[result.id,rid],predicate="GROUNDED_ANSWER_REFERENCES",epistemic_status="observed",uncertainty=0.0,provenance_ids=claim["source_ids"],evidence_ids=claim["evidence_ids"],context={"claim_status":claim["support_status"]}))
        ctx.store.save_event("answer.grounded_created",{"answer_id":result.id,"question":question,"status":answer_status,"claim_count":len(claims),"source_ids":result.source_ids})
        return {**result.model_dump(),"sources":[{key:(ctx.store.get_node(sid) or {}).get(key) for key in ("id","uri","provider","title","content_hash","retrieved_at")} for sid in result.source_ids],"independence":independence,"answer_text":"\n".join("- "+c["text"] for c in claims) if claims else "Insufficient source-linked evidence; abstaining."}
    registry.register(CapabilityDescriptor(name="knowledge.answer_grounded",version="0.13",description="Compose a source-linked extractive answer from persisted assertions; abstain when no supported claims exist",inputs=["question","record_ids","domain","limit"],outputs=["GroundedAnswer","source and evidence references"]),answer)
