"""Provenance-aware independence, corroboration and repetition analysis."""
from __future__ import annotations
import json,re
from .contracts import CapabilityDescriptor, IndependenceAssessment, KnowledgeRecord, RelationRecord, stable_identifier, utc_now

def _norm(value):
    if isinstance(value,(dict,list)): value=json.dumps(value,ensure_ascii=False,sort_keys=True)
    return " ".join(re.findall(r"[\w\u00c0-\u00ff]+",str(value or "").casefold()))

def install_epistemic_capabilities(engine,registry):
    def trace(ctx,payload):
        ids=list(dict.fromkeys(payload.get("record_ids",[])+payload.get("source_ids",[])))
        if not ids: raise ValueError("record_ids or source_ids is required")
        sources=set(); records=[]
        for rid in ids:
            record=ctx.store.get_node(rid)
            if record and ctx.store.node_kind(rid)=="source": sources.add(rid); records.append(rid); continue
            if record:
                records.append(rid)
                sources.update(x for x in record.get("provenance_ids",[]) if ctx.store.node_kind(x)=="source")
                for eid in record.get("evidence_ids",[]):
                    ev=ctx.store.get_node(eid)
                    if ev and ev.get("source_id"): sources.add(ev["source_id"])
            else:
                relation=ctx.store.get_relation(rid)
                if relation: sources.update(x for x in relation.get("provenance_ids",[]) if ctx.store.node_kind(x)=="source")
                else: raise ValueError(f"Unknown record/source ID: {rid}")
        origins={}; dependencies=[]; missing=[]
        for sid in sorted(sources):
            source=ctx.store.get_node(sid) or {}; matched=[]
            for edge in ctx.store.traverse(sid,depth=1):
                if edge.get("predicate")=="SOURCE_REPORTS_ORIGIN":
                    origin=ctx.store.get_node(edge.get("object_id",""))
                    if origin:
                        key=origin.get("id"); origins.setdefault(key,{**origin,"consulting_source_ids":[]})["consulting_source_ids"].append(sid); matched.append(key)
                if edge.get("predicate")=="DERIVED_FROM": dependencies.append({"source_id":sid,"upstream_id":edge.get("object_id"),"relation_id":edge.get("id"),"dependency":"declared"})
            for parent in source.get("parent_source_ids",[]):
                if parent not in {x["upstream_id"] for x in dependencies if x["source_id"]==sid}: dependencies.append({"source_id":sid,"upstream_id":parent,"dependency":"declared_source_parent"})
            if not matched: missing.append(sid)
        groups={}
        for key,origin in origins.items(): groups.setdefault(f"{origin.get('origin_type')}:{origin.get('canonical_id')}",[]).append(origin)
        common=[{ "origin_key":key,"origin_ids":[x["id"] for x in vals],"source_ids":sorted({sid for x in vals for sid in x.get("consulting_source_ids",[])})} for key,vals in groups.items() if len({sid for x in vals for sid in x.get("consulting_source_ids",[])})>1]
        duplicate_origins=[x for x in common if x["origin_key"].startswith(("doi:","wikidata_entity:","gbif_taxon:","nasa_eonet_event:"))]
        distinct_docs=len({f"{x.get('origin_type')}:{x.get('canonical_id')}" for x in origins.values() if x.get("origin_type") in {"doi","europepmc_record","openalex_work"}})
        if duplicate_origins: overall="common_origin_identified"; doc_status="not_independent"
        elif dependencies: overall="dependency_identified"; doc_status="dependency_identified"
        elif len(sources)>=2 and distinct_docs>=2: overall="partial"; doc_status="distinct_document_ids"
        else: overall="independence_not_established" if sources else "insufficient_information"; doc_status="unknown"
        assessment=IndependenceAssessment(id=stable_identifier("uwg.independence.assessment",*sorted(ids),*sorted(sources),utc_now()),record_ids=records,source_ids=sorted(sources),common_origin_ids=sorted({oid for item in common for oid in item["origin_ids"]}),document_independence=doc_status,data_independence="unknown",observation_independence="unknown",method_independence="unknown",institutional_independence="unknown",citation_independence="partially_known" if common else "unknown",overall_status=overall,rationale=["Origin identifiers are reported only when a provider schema exposes them.","Distinct provider names do not establish independent data, observations, methods or citation chains."],limitations=["No dataset-level lineage is inferred unless explicitly represented.","Absence of a known shared origin is not evidence that origins are independent."])
        ctx.store.put_node(assessment,"independence_assessment")
        for item in common: ctx.store.save_event("epistemic.common_origin_detected",{"assessment_id":assessment.id,**item})
        return {"assessment":assessment.model_dump(),"origins":list(origins.values()),"common_origins":common,"dependencies":dependencies,"untraced_source_ids":missing,"independent_corroboration_established":False}

    registry.register(CapabilityDescriptor(name="epistemic.assess_independence",version="0.13",description="Trace declared provider-record origins and report independent dimensions without source-count scoring",inputs=["record_ids","source_ids"],outputs=["IndependenceAssessment","origins","dependencies"]),trace)

    def corroborate(ctx,payload):
        ids=list(dict.fromkeys(payload.get("assertion_ids",[])))
        if len(ids)<2: raise ValueError("At least two assertion_ids are required")
        assessment=registry.invoke("verification.confront_sources",ctx,{"assertion_ids":ids})
        provenance=[]
        for aid in ids:
            item=ctx.store.get_node(aid)
            if not item or ctx.store.node_kind(aid)!="assertion": raise ValueError("All assertion_ids must reference persisted assertions")
            provenance.extend(item.get("provenance_ids",[]))
        independence=trace(ctx,{"record_ids":ids,"source_ids":provenance})
        record={"schema_version":"1.0","id":stable_identifier("uwg.corroboration.v0.13",*sorted(ids)),"assertion_ids":ids,"source_comparisons":assessment,"independence_assessment_id":independence["assessment"]["id"],"corroboration_status":"candidate_only","truth_promotion":False,"created_at":utc_now()}
        ctx.store.put_node(record,"corroboration_record")
        ctx.store.save_event("epistemic.corroboration_assessed",record)
        return {**record,"independence":independence,"limitations":["Agreement across assertions is not truth proof.","Provider-level diversity is not data-level independence."]}
    registry.register(CapabilityDescriptor(name="epistemic.corroborate",version="0.13",description="Compare assertions and assess provenance dependence without automatic promotion",inputs=["assertion_ids"],outputs=["candidate corroboration","IndependenceAssessment"]),corroborate)

    def repetition(ctx,payload):
        limit=max(1,min(int(payload.get("limit",500)),2000)); rows=ctx.store.db.execute("SELECT payload FROM nodes WHERE kind='assertion' ORDER BY updated_at DESC LIMIT ?",(limit,)).fetchall()
        buckets={}
        for row in rows:
            item=json.loads(row[0]); key=tuple(_norm(item.get(k)) for k in ("subject","predicate","object_value","unit"))
            if not all(key[:3]): continue
            buckets.setdefault(key,[]).append(item)
        repeats=[]
        for key,items in buckets.items():
            if len(items)<2: continue
            source_ids=sorted({sid for x in items for sid in x.get("provenance_ids",[]) if ctx.store.node_kind(sid)=="source"})
            origins=trace(ctx,{"record_ids":[x["id"] for x in items]}) if source_ids else {"common_origins":[]}
            shared=[x for x in origins.get("common_origins",[]) if len(x.get("source_ids",[]))>1]
            repeats.append({"kind":"normalized_structural_repetition","assertion_ids":[x["id"] for x in items],"source_ids":source_ids,"common_origins":shared,"epistemic_status":"repetition_candidate","equivalence_proven":False,"independent_confirmations_counted":False})
        record={"schema_version":"1.0","id":stable_identifier("uwg.semantic.repetition",utc_now(),len(repeats)),"repetitions":repeats,"assertions_scanned":len(rows),"method":"normalized subject-predicate-object-unit exact key","similarity_used":False,"truth_effect":False,"created_at":utc_now()}
        ctx.store.put_node(record,"semantic_repetition_audit")
        return record
    registry.register(CapabilityDescriptor(name="anti_ouroboros.semantic_repetition",version="0.13",description="Detect normalized exact assertion repetitions and common declared origins without treating similarity as equivalence",inputs=["limit"],outputs=["repetition candidates"]),repetition)
