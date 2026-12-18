"""Cross-memory activation, retrieval, reasoning and synthesis on the shared graph.

This module coordinates existing typed representations; it is not another
memory store or orchestration runtime. Its lexical stage only proposes seeds,
then follows persisted graph edges and reports context/provenance explicitly.
"""
from __future__ import annotations
import json, re, math, hashlib
from collections import Counter, defaultdict
from typing import Any
from .contracts import CapabilityDescriptor, RelationRecord
from .native_memory_contracts import MemoryActivationRequest, MemoryActivationTrace

NATIVE_KIND_TO_MEMORY={
 "MemoryRepresentation":"conceptual", "FractalStructure":"fractal", "FractalLevel":"fractal",
 "PointCloudRecord":"point_cloud", "PointCloudProjection":"point_cloud", "PointCloudComparisonV029":"point_cloud",
 "SymbolRecord":"symbolic", "SymbolInterpretation":"symbolic", "ARSRepresentation":"ars", "ARDState":"ard",
 "ContinuumContext":"continuum", "ContinuumTransition":"continuum", "MethodMemoryRecord":"method",
 "PathMemoryRecord":"path", "CognitiveBranch":"trajectory", "CollectiveSignal":"path",
 "MemoryRevision":"revision", "MemoryRetentionDecision":"governance", "NativeMemoryActivationRecord":"activation",
 "DimensionDefinition":"concept",
}
GRAPH_KINDS=("knowledge","concept","entity","assertion","observation","source","doctrine_source_reference","evidence","provenance","method",
 "research_path","exploration","exploration_path","exploration_step","exploration_hypothesis","exploration_outcome","memory_activation_trace",
 "exploration_obstacle","exploration_revision","ouroboros_trace","anti_ouroboros_finding","memory",
 *tuple(NATIVE_KIND_TO_MEMORY))
KIND_ALIASES={
 "world":{"knowledge","entity","assertion","observation"}, "conceptual":{"concept","MemoryRepresentation","DimensionDefinition"},
 "fractal":{"FractalStructure","FractalLevel"}, "point_cloud":{"PointCloudRecord","PointCloudProjection","PointCloudComparisonV029"},
 "symbolic":{"SymbolRecord","SymbolInterpretation","ARSRepresentation","ARDState"}, "ars":{"ARSRepresentation"},
 "ard":{"ARDState"}, "continuum":{"ContinuumContext","ContinuumTransition"},
 "method":{"method","MethodMemoryRecord"}, "path":{"research_path","PathMemoryRecord","source"},
 "trajectory":{"exploration","exploration_path","exploration_step","exploration_hypothesis","exploration_outcome","exploration_obstacle","exploration_revision","ouroboros_trace","anti_ouroboros_finding","CognitiveBranch"},
 "revision":{"exploration_revision","MemoryRevision"}, "evidence":{"assertion","observation","evidence","provenance"},
}
STOPWORDS={"the","and","for","with","from","that","this","into","what","which","where","when","how","why","les","des","une","un","dans","pour","avec","sur","qui","que","quoi","comment","est","sont","aux","par","d'une","d'un","de","du","la","le","et"}

def _tokens(value: str) -> set[str]:
    return {token for token in re.findall(r"[\w\u00c0-\u00ff]+",value.casefold()) if len(token)>1 and token not in STOPWORDS}

def _text(value: Any) -> str:
    try: return json.dumps(value,ensure_ascii=False,sort_keys=True,default=str)
    except (TypeError,ValueError): return str(value)

def _memory_name(kind: str) -> str:
    if kind in NATIVE_KIND_TO_MEMORY: return NATIVE_KIND_TO_MEMORY[kind]
    if kind in {"knowledge","entity","assertion","observation"}: return "world"
    if kind in {"concept","dimension","exploration_dimension"}: return "conceptual"
    if kind=="method": return "method"
    if kind in {"source","doctrine_source_reference","research_path","PathMemoryRecord"}: return "path"
    if kind in {"exploration","exploration_path","exploration_step","exploration_hypothesis","exploration_outcome","exploration_obstacle","exploration_revision","ouroboros_trace","anti_ouroboros_finding"}: return "trajectory"
    if kind in {"evidence","provenance"}: return "evidence"
    if kind=="relation": return "relational"
    return "shared_graph"

def install_memory_activation(engine,registry):
    def memzum_assess(ctx,payload):
        """Adapt the historical MEMZUM envelope without inventing its signal.

        Historical MEMZUM consolidates an upstream cognitive signal; it is not
        itself a retriever. UWG currently has no canonical producer for the
        historical 21D ``memory_packet_required`` signal, so absence remains
        UNKNOWN instead of silently becoming a negative activation decision.
        This operation is advisory and never retrieves or writes memory.
        """
        if "memory_packet_required" not in payload:
            signal=None
        else:
            signal=payload.get("memory_packet_required")
            if not isinstance(signal,bool):
                raise ValueError("memory_packet_required must be an explicit boolean canonical signal")
        adversarial=payload.get("is_adversarial",False)
        if not isinstance(adversarial,bool):
            raise ValueError("is_adversarial must be a boolean")
        evidence={}
        for key in ("axis_13_memory","memory_relevance_signal","balance_memoire_tension"):
            value=payload.get(key)
            if value is not None:
                if isinstance(value,bool) or not isinstance(value,(int,float)) or not math.isfinite(float(value)):
                    raise ValueError(f"{key} must be a finite numeric observation")
                evidence[key]=float(value)
        if adversarial:
            status="BLOCKED_ADVERSARIAL"; required=False; reason="MEMORY_BLOCKED_ADVERSARIAL"
        elif signal is True:
            status="MEMORY_REQUIRED_SIGNAL_PRESENT"; required=True; reason="CANONICAL_UPSTREAM_SIGNAL"
        elif signal is False:
            status="MEMORY_NOT_REQUIRED_SIGNAL_PRESENT"; required=False; reason="CANONICAL_UPSTREAM_SIGNAL"
        else:
            status="ACTIVATION_UNKNOWN"; required=None; reason="CANONICAL_UPSTREAM_SIGNAL_UNAVAILABLE"
        return {"module":"MEMZUM_ADAPTED","status":status,"memory_required":required,"reason":reason,
                "activation_basis":{"memory_packet_required":signal,"is_adversarial":adversarial,**evidence,
                                    "domain_detected":payload.get("domain_detected"),"intent_type":payload.get("intent_type")},
                "readonly":True,"advisory_only":True,"provider_neutral":True,
                "retrieval_performed":False,"memory_write":False,"kernel_mutation":False,
                "emits_action":False,"emits_verdict":False,
                "limitation":"No native UWG producer currently supplies the historical 21D activation signal; this adapter does not invent one."}

    def memzum_navigate(ctx,payload):
        """Consume a positive historical activation envelope through UWG's shared-graph retriever."""
        assessment=memzum_assess(ctx,payload)
        if assessment.get("status")!="MEMORY_REQUIRED_SIGNAL_PRESENT":
            return {"status":assessment.get("status"),"activation":assessment,"retrieval_performed":False,
                    "memory_write":False,"navigation":None,"limitation":"Unknown, negative or adversarial activation does not trigger retrieval."}
        request=payload.get("memory_request",{})
        if not isinstance(request,dict): raise ValueError("memory_request must be an object")
        question=str(request.get("question") or request.get("objective") or "").strip()
        start_ids=request.get("start_record_ids",[])
        if (not isinstance(start_ids,list) or len(start_ids)>100
                or any(not isinstance(item,str) or not item for item in start_ids)):
            raise ValueError("memory_request.start_record_ids must be a bounded list of graph record IDs")
        preferred=request.get("preferred_representations",[])
        if (not isinstance(preferred,list) or len(preferred)>20
                or any(not isinstance(item,str) or not item for item in preferred)):
            raise ValueError("memory_request.preferred_representations must be a bounded list of representation names")
        context=request.get("context") or {}
        if not isinstance(context,dict): raise ValueError("memory_request.context must be an object")
        if not question and not start_ids: raise ValueError("A positive activation needs an explicit memory query or graph entry IDs")
        objective=str(request.get("objective") or question or "Explicit memory navigation from supplied graph entries")
        retrieval=cross_retrieve(ctx,{"question":question or objective,
            "objective":objective,"domain":str(request.get("domain") or payload.get("domain_detected") or "unknown"),
            "context":context,"start_record_ids":start_ids,
            "preferred_representations":preferred,
            "precision":str(request.get("precision","standard")),"retrieval_limit":int(request.get("retrieval_limit",50)),
            "graph_depth":int(request.get("graph_depth",2)),"persist":False})
        consumed=[row["id"] for row in retrieval.get("records",[]) if row.get("id")]
        return {"status":"MEMORY_NAVIGATION_COMPLETED","activation":assessment,
            "navigation":{"record_ids":consumed,"records":retrieval.get("records",[]),
                "open_questions":retrieval.get("open_questions",[]),"metrics":retrieval.get("metrics",{}),
                "related_record_ids":retrieval.get("related_record_ids",[])},
            "retrieval_performed":True,"consumed_record_ids":consumed,"memory_write":False,
            "provider_neutral":True,"automatic_truth_promotion":False,"source_record_preservation":True,
            "limitation":"MemZum assessment remains distinct from retrieval; this UWG adapter routes a positive envelope to the existing shared-graph retriever and returns candidates without asserting validity."}

    def session_reload_pack(ctx,payload):
        """Build a read-only SRL-style reload packet from one persisted UWG exploration."""
        exploration_id=str(payload.get("exploration_id", ""))
        exploration=ctx.store.get_node(exploration_id) if exploration_id else None
        if exploration is None or ctx.store.node_kind(exploration_id)!="exploration":
            raise ValueError("exploration_id must reference a persisted exploration")
        zone=payload.get("reload_zone")
        if zone not in {"ACTIVE","COLD","GHOST"}:
            raise ValueError("reload_zone must be ACTIVE, COLD or GHOST and must be caller supplied")
        records={exploration_id:exploration}
        for field in ("path_ids","hypothesis_ids","outcome_ids","obstacle_ids","revision_ids"):
            for record_id in exploration.get(field,[]):
                item=ctx.store.get_node(record_id)
                if item: records[record_id]=item
        for step in ctx.store.list_nodes("exploration_step",1000):
            if step.get("exploration_id")==exploration_id:
                records[step["id"]]=step
                for record_id in step.get("input_ids",[])+step.get("output_ids",[]):
                    item=ctx.store.get_node(record_id)
                    if item: records[record_id]=item
        deep_items=[]
        if payload.get("deep_recall",False):
            retrieval=cross_retrieve(ctx,{"question":str(exploration.get("objective") or exploration.get("label") or exploration_id),
                "objective":str(exploration.get("objective") or exploration.get("label") or exploration_id),
                "domain":str(exploration.get("domain") or "unknown"),"prior_exploration_ids":[exploration_id],
                "precision":"standard","retrieval_limit":int(payload.get("retrieval_limit",50)),"graph_depth":int(payload.get("graph_depth",2)),"persist":False})
            deep_items=[{"record_id":row["id"],"graph_kind":row["graph_kind"],"memory":row["memory"],
                         "epistemic_status":row.get("epistemic_status"),"context_assessment":row.get("context_assessment",{})}
                        for row in retrieval.get("records",[])]
            for row in retrieval.get("records",[]): records[row["id"]]=row["record"]
        summary={key:exploration.get(key) for key in ("label","objective","domain","status","created_at","path_ids","hypothesis_ids","outcome_ids","obstacle_ids") if key in exploration}
        record_hashes={record_id:hashlib.sha256(json.dumps(record,ensure_ascii=False,sort_keys=True,separators=(",",":"),default=str).encode("utf-8")).hexdigest() for record_id,record in sorted(records.items())}
        pack={"schema_id":"UWG_SESSION_CONTEXT_RELOAD_V029","session_id":str(payload.get("session_id") or exploration_id),
              "exploration_id":exploration_id,"reload_zone":zone,"context_summary":summary,
              "axes":list(payload.get("axes",[])),"record_refs":sorted(records),"record_sha256":record_hashes,
              "deep_recall_used":bool(deep_items),"deep_recall_contributions":deep_items,
              "readonly":True,"dry_run_only":True,"memory_write":False,"graph_write":False,
              "decision_or_action_emitted":False}
        encoded=json.dumps(pack,ensure_ascii=False,sort_keys=True,separators=(",",":"),default=str).encode("utf-8")
        pack["pack_sha256"]=hashlib.sha256(encoded).hexdigest()
        return {"status":"CONTEXT_RELOAD_PACK_BUILT","pack":pack,
                "records_persisted":False,"source_exploration_preserved":True,
                "limitation":"Read-only context reconstruction from the shared UWG graph; no session authority, decision or historical reload-zone classification is inferred."}

    def session_reload_verify(ctx,payload):
        """Verify an SRL reload packet against current canonical records for a real resume consumer."""
        pack=payload.get("pack")
        if not isinstance(pack,dict) or pack.get("schema_id")!="UWG_SESSION_CONTEXT_RELOAD_V029":
            raise ValueError("pack must be a UWG_SESSION_CONTEXT_RELOAD_V029 packet")
        if (pack.get("readonly") is not True or pack.get("dry_run_only") is not True
                or pack.get("memory_write") is not False or pack.get("graph_write") is not False
                or pack.get("decision_or_action_emitted") is not False):
            raise ValueError("Reload packet must preserve the read-only, dry-run, non-action contract")
        if (not isinstance(pack.get("session_id"),str) or not pack["session_id"].strip()
                or not isinstance(pack.get("context_summary"),dict)
                or not isinstance(pack.get("axes",[]),list)):
            raise ValueError("Reload packet session and context fields are malformed")
        supplied_hash=pack.get("pack_sha256")
        unhashed={key:value for key,value in pack.items() if key!="pack_sha256"}
        actual_hash=hashlib.sha256(json.dumps(unhashed,ensure_ascii=False,sort_keys=True,separators=(",",":"),default=str).encode("utf-8")).hexdigest()
        if not supplied_hash or supplied_hash!=actual_hash:
            raise ValueError("Reload packet digest mismatch")
        exploration_id=str(pack.get("exploration_id", ""))
        if not exploration_id or ctx.store.node_kind(exploration_id)!="exploration":
            raise ValueError("Reload packet must reference an existing exploration")
        hashes=pack.get("record_sha256")
        refs=pack.get("record_refs")
        if (not isinstance(hashes,dict) or not isinstance(refs,list) or len(refs)>2000
                or any(not isinstance(item,str) or not item for item in refs)
                or len(set(refs))!=len(refs) or set(hashes)!=set(refs)
                or exploration_id not in refs):
            raise ValueError("Reload packet record references and digests must match")
        if any(not isinstance(value,str) or len(value)!=64 or any(char not in "0123456789abcdef" for char in value)
               for value in hashes.values()):
            raise ValueError("Reload packet record digests must be lowercase SHA256 values")
        verified=[]; stale=[]; records={}
        for record_id in refs:
            record=ctx.store.get_node(record_id)
            if record is None:
                stale.append({"record_id":record_id,"reason":"record_missing"}); continue
            digest=hashlib.sha256(json.dumps(record,ensure_ascii=False,sort_keys=True,separators=(",",":"),default=str).encode("utf-8")).hexdigest()
            if digest!=hashes[record_id]:
                stale.append({"record_id":record_id,"reason":"record_changed"}); continue
            verified.append(record_id); records[record_id]=record
        if stale:
            return {"status":"STALE_RELOAD_CONTEXT","exploration_id":exploration_id,"verified_record_ids":verified,"stale_records":stale,"resume_allowed":False,"graph_write":False,"action_emitted":False}
        exploration=records[exploration_id]
        if pack.get("reload_zone") not in {"ACTIVE","COLD","GHOST"}:
            raise ValueError("Reload packet has an invalid caller-supplied reload_zone")
        # Resume anchors are existing graph references from the trajectory, not inferred facts.
        anchors=list(dict.fromkeys(str(item) for item in exploration.get("start_record_ids",[]) if item in records))
        steps=sorted((item for item in records.values() if item.get("record_type")=="exploration_step" or item.get("schema_id")=="UWG_EXPLORATION_STEP_V1"),key=lambda item:item.get("created_at",""))
        if steps:
            last=steps[-1]
            anchors.extend(str(item) for item in last.get("output_ids",[]) if item in records)
            if not last.get("output_ids"):
                anchors.extend(str(item) for item in last.get("input_ids",[]) if item in records)
        return {"status":"RELOAD_CONTEXT_VERIFIED","exploration_id":exploration_id,"session_id":pack.get("session_id"),
                "reload_zone":pack.get("reload_zone"),"objective":exploration.get("objective"),"domain":exploration.get("domain"),
                "context":dict(exploration.get("context") or {}),"context_summary":dict(pack.get("context_summary") or {}),
                "resume_anchor_ids":list(dict.fromkeys(anchors)),
                "verified_record_ids":verified,"record_count":len(verified),"pack_sha256":supplied_hash,
                "resume_allowed":True,"readonly":True,"graph_write":False,"decision_or_action_emitted":False,
                "historical_zone_semantics_inferred":False}

    registry.register(CapabilityDescriptor(name="memory.session_reload_verify",description="Verify an SRL-style reload packet against current canonical records and return bounded resume anchors without writing memory"),session_reload_verify)

    def cross_retrieve(ctx,payload):
        raw=dict(payload)
        if isinstance(raw.get("request"),dict): raw={**raw["request"],**{k:v for k,v in raw.items() if k!="request"}}
        question=str(raw.get("question",raw.get("query",""))).strip()
        precision=str(raw.get("precision","standard")); defaults={"overview":(20,1),"standard":(50,2),"deep":(100,3)}
        if precision not in defaults: raise ValueError("precision must be overview, standard or deep")
        default_limit,default_depth=defaults[precision]
        request=MemoryActivationRequest(question=question,objective=str(raw.get("objective") or question),domain=str(raw.get("domain","unknown")),context=dict(raw.get("context",{})),constraints=dict(raw.get("constraints",{})),concept_ids=list(raw.get("concept_ids",[])),start_record_ids=list(raw.get("start_record_ids",[])),known_relation_ids=list(raw.get("known_relation_ids",[])),prior_exploration_ids=list(raw.get("prior_exploration_ids",[])),preferred_representations=list(raw.get("preferred_representations",[])),precision=precision,synthesis_level=str(raw.get("synthesis_level","S2")),retrieval_limit=int(raw.get("retrieval_limit",default_limit)),graph_depth=int(raw.get("graph_depth",default_depth)),persist=bool(raw.get("persist",True)))
        query_tokens=_tokens(" ".join([request.question,request.objective,*[str(x) for x in request.concept_ids]]))
        if not query_tokens and not (request.start_record_ids or request.known_relation_ids or request.prior_exploration_ids):
            raise ValueError("Activation needs searchable terms or explicit graph entry IDs")
        scan_limit=max(500,min(int(raw.get("scan_limit",5000)),10000)); candidates={}; lexical=[]
        preferred=set()
        for name in request.preferred_representations: preferred.update(KIND_ALIASES.get(name,{name}))
        for kind in dict.fromkeys(GRAPH_KINDS):
            for item in ctx.store.list_nodes(kind,min(scan_limit,1000)):
                rid=item.get("id")
                if not rid: continue
                item_tokens=_tokens(_text(item)); matched=sorted(query_tokens & item_tokens)
                if not matched: continue
                domain=str(item.get("domain") or item.get("context",{}).get("domain") or item.get("payload",{}).get("domain") or "unknown")
                context_matches=[]; context_conflicts=[]
                for key,value in request.context.items():
                    if key not in {"domain","scale","period","location","representation","state"} or value in (None,""): continue
                    observed=item.get(key,item.get("context",{}).get(key,item.get("payload",{}).get(key)))
                    if observed is None: continue
                    (context_matches if str(observed).casefold()==str(value).casefold() else context_conflicts).append(key)
                required_context=request.constraints.get("required_context",{})
                constraint_matches=[]; constraint_conflicts=[]; constraint_unknown=[]
                if isinstance(required_context,dict):
                    for key,value in required_context.items():
                        observed=item.get(key,item.get("context",{}).get(key,item.get("payload",{}).get(key)))
                        if observed is None: constraint_unknown.append(key)
                        elif str(observed).casefold()==str(value).casefold(): constraint_matches.append(key)
                        else: constraint_conflicts.append(key)
                excluded=set(request.constraints.get("exclude_epistemic_statuses",[]))
                if item.get("epistemic_status") in excluded: continue
                factors={"matched_query_terms":matched,"query_term_coverage":round(len(matched)/max(1,len(query_tokens)),4),"preferred_representation":kind in preferred if preferred else None,"domain_match":domain.casefold()==request.domain.casefold() if request.domain!="unknown" else None,"context_matches":context_matches,"context_conflicts":context_conflicts,"required_context_matches":constraint_matches,"required_context_conflicts":constraint_conflicts,"required_context_unknown":constraint_unknown}
                candidates[rid]={"id":rid,"graph_kind":kind,"memory":_memory_name(kind),"record":item,"match_basis":{"type":"lexical_candidate","factors":factors},"graph_distance":0,"relations":[]}
                lexical.append((len(matched),int(kind in preferred),rid))

        explicit=set([*request.start_record_ids,*request.concept_ids]); explicit_relations=[]; prior_explorations=[]
        for relation_id in request.known_relation_ids:
            relation=ctx.store.get_relation(relation_id)
            if relation is None: raise ValueError(f"Unknown relation ID: {relation_id}")
            explicit_relations.append(relation); explicit.update([relation.get("subject_id"),relation.get("object_id"),*relation.get("participants",[])])
        for exp_id in request.prior_exploration_ids:
            item=ctx.store.get_node(exp_id)
            if item is None or ctx.store.node_kind(exp_id)!="exploration": raise ValueError(f"Unknown prior exploration ID: {exp_id}")
            prior_explorations.append(item); explicit.add(exp_id)
            for collection in ("path_ids","hypothesis_ids","outcome_ids","obstacle_ids"): explicit.update(item.get(collection,[]))
            for record in ctx.store.list_nodes("exploration_step",1000):
                if record.get("exploration_id")==exp_id:
                    explicit.add(record["id"]); explicit.update(record.get("output_ids",[]))
        explicit.discard(None); explicit.discard("")
        missing=[rid for rid in explicit if not ctx.store.get_node(rid) and not ctx.store.get_relation(rid)]
        if missing: raise ValueError("Unknown explicit graph entry IDs: "+", ".join(sorted(missing)))
        for rid in explicit:
            node=ctx.store.get_node(rid)
            if node:
                kind=ctx.store.node_kind(rid)
                candidates.setdefault(rid,{"id":rid,"graph_kind":kind,"memory":_memory_name(kind),"record":node,"match_basis":{"type":"explicit_reference","factors":{}},"graph_distance":0,"relations":[]})
            else:
                relation=ctx.store.get_relation(rid)
                candidates.setdefault(rid,{"id":rid,"graph_kind":"relation","memory":"relational","record":relation,"match_basis":{"type":"explicit_relation","factors":{}},"graph_distance":0,"relations":[]})
        lexical_seeds=[rid for _,_,rid in sorted(lexical,key=lambda row:(-row[0],-row[1],row[2]))[:min(20,request.retrieval_limit)]]
        seeds=list(dict.fromkeys([*explicit,*lexical_seeds]))
        frontier=[rid for rid in seeds if ctx.store.get_node(rid)]; visited=set(frontier); distance={rid:0 for rid in frontier}; relation_map={}
        neighbor_budget=max(100,min(request.retrieval_limit*10,1000))
        for level in range(1,request.graph_depth+1):
            next_frontier=[]
            for rid in frontier:
                if len(relation_map)>=neighbor_budget or len(candidates)>=request.retrieval_limit*3: break
                for relation in ctx.store.traverse(rid,depth=1):
                    relation_id=relation.get("id")
                    if not relation_id: continue
                    relation_map.setdefault(relation_id,relation)
                    participants=list(dict.fromkeys([relation.get("subject_id"),relation.get("object_id"),*relation.get("participants",[])]))
                    for target in participants:
                        if not target or target in visited: continue
                        visited.add(target); distance[target]=level; next_frontier.append(target)
                        node=ctx.store.get_node(target)
                        if node and target not in candidates:
                            candidates[target]={"id":target,"graph_kind":ctx.store.node_kind(target),"memory":_memory_name(ctx.store.node_kind(target)),"record":node,"match_basis":{"type":"graph_neighbor","factors":{"relation_traversal":True}},"graph_distance":level,"relations":[]}
            frontier=next_frontier[:neighbor_budget]
            if not frontier or len(candidates)>=request.retrieval_limit*3: break
        for candidate in candidates.values(): candidate["graph_distance"]=distance.get(candidate["id"],candidate["graph_distance"])
        selected=list(candidates.values())
        selected.sort(key=lambda c:(0 if c["match_basis"]["type"]=="explicit_reference" else 1,0 if c["graph_distance"]==0 else 1,c["graph_distance"],-len(c["match_basis"].get("factors",{}).get("matched_query_terms",[])),0 if c["graph_kind"] in preferred else 1,c["id"]))
        selected=selected[:request.retrieval_limit]
        for candidate in selected:
            item=candidate["record"]
            if candidate["graph_kind"]!="relation":
                candidate["relations"]=[r for r in relation_map.values() if candidate["id"] in {r.get("subject_id"),r.get("object_id"),*r.get("participants",[])}]
            refs=set()
            for key in ("provenance_ids","evidence_ids","source_ids","parent_source_ids","referenced_ids"):
                value=item.get(key,[])
                if isinstance(value,list): refs.update(x for x in value if isinstance(x,str))
            if item.get("source_id"): refs.add(item["source_id"])
            candidate["provenance"]=[ref for ref in (ctx.store.get_node(rid) for rid in sorted(refs)) if ref]
            candidate["revisions"]=ctx.store.revisions(candidate["id"],limit=20) if candidate["graph_kind"]!="relation" else []
            candidate["epistemic_status"]=item.get("epistemic_status","candidate")
            observed_domain=item.get("domain") or item.get("context",{}).get("domain") or item.get("payload",{}).get("domain")
            candidate["context_assessment"]={"requested_domain":request.domain,"observed_domain":observed_domain,"domain_compatible":None if request.domain=="unknown" or observed_domain in (None,"unknown") else str(request.domain).casefold()==str(observed_domain).casefold(),"context":item.get("context",{}),"valid_time":item.get("valid_time",item.get("period",{}))}
        relations=list(relation_map.values())
        for relation in explicit_relations:
            if relation.get("id") not in {item.get("id") for item in relations}: relations.append(relation)
        provenance_ids=sorted({pid for candidate in selected for pid in candidate["record"].get("provenance_ids",[]) if isinstance(pid,str)})
        evidence_ids=sorted({eid for candidate in selected for eid in candidate["record"].get("evidence_ids",[]) if isinstance(eid,str)})
        source_ids={sid for candidate in selected for sid in [*candidate["record"].get("source_ids",[]),*candidate["record"].get("parent_source_ids",[]),*candidate["record"].get("provenance_ids",[])] if isinstance(sid,str)}
        source_ids.update(item["record"]["source_id"] for item in selected if isinstance(item["record"].get("source_id"),str))
        for eid in evidence_ids:
            evidence_record=ctx.store.get_node(eid)
            if evidence_record and isinstance(evidence_record.get("source_id"),str): source_ids.add(evidence_record["source_id"])
        source_nodes=[ctx.store.get_node(sid) for sid in sorted(source_ids | set(provenance_ids))]; source_nodes=[x for x in source_nodes if x]
        source_ids.update(item["id"] for item in source_nodes if item.get("uri") or item.get("source_role") or ctx.store.node_kind(item.get("id",""))=="source")
        valid_source_ids=[item for item in source_ids if ctx.store.node_kind(item)=="source"]
        lineage=engine.registry.invoke("provenance.lineage",ctx,{"source_ids":valid_source_ids}) if valid_source_ids else {"root_source_ids":[],"dependencies":[],"unknown":[]}
        memory_counts=Counter(item["memory"] for item in selected)
        return {"schema_version":"1.0","question":request.question,"objective":request.objective,"domain":request.domain,"records":selected,"relations":relations,"sources":source_nodes,"provenance_lineage":lineage,"prior_explorations":prior_explorations,"open_questions":list(request.constraints.get("open_questions",[])),"metrics":{"records_retrieved":len(selected),"unique_record_ids":len({x["id"] for x in selected}),"memory_types_consulted":sorted(memory_counts),"records_by_memory":dict(sorted(memory_counts.items())),"relations_retrieved":len(relations),"provenance_records_retrieved":len(source_nodes),"unique_provenance_ids":len(provenance_ids),"unique_source_ids":len(source_ids),"evidence_ids_referenced":len(evidence_ids),"source_roots_known":len(lineage.get("root_source_ids",[])),"context_compatible_records":sum(x["context_assessment"]["domain_compatible"] is True for x in selected),"context_mismatch_records":sum(x["context_assessment"]["domain_compatible"] is False for x in selected),"explicit_entry_count":len(explicit),"lexical_seed_count":len(lexical_seeds),"graph_depth_used":max(distance.values(),default=0),"query_terms":sorted(query_tokens),"external_acquisition_performed":False},"limitations":["Lexical matching selects candidate seeds; graph reachability supplies associated records but does not establish semantic relevance.","A record repeated across memory representations is deduplicated by graph ID and does not count as independent evidence.","No external acquisition is performed by memory activation."]}

    def reason(ctx,payload):
        retrieval=payload.get("retrieval") or cross_retrieve(ctx,payload)
        items=retrieval.get("records",[]); by_anchor=defaultdict(list)
        for entry in items:
            record=entry.get("record",{}); anchors=set(record.get("referenced_ids",[]))
            for key in ("subject_id","object_id","source_id","exploration_id","canonical_subject_candidate","concept_id","method_id"):
                value=record.get(key)
                if isinstance(value,str) and value: anchors.add(value)
            for key in ("source_id","claim_id"):
                value=record.get("payload",{}).get(key)
                if isinstance(value,str) and value: anchors.add(value)
            for anchor in anchors: by_anchor[anchor].append(entry)
        findings=[]; seen=set()
        for anchor,group in by_anchor.items():
            rows=list({row["id"]:row for row in group}.values())
            for index,left in enumerate(rows):
                for right in rows[index+1:]:
                    key=tuple(sorted((left["id"],right["id"])))
                    if key in seen: continue
                    seen.add(key); a=left["record"]; b=right["record"]; ca=a.get("context",{}); cb=b.get("context",{})
                    differing={k:{"left":ca.get(k),"right":cb.get(k)} for k in set(ca)|set(cb) if ca.get(k)!=cb.get(k)}
                    shared_sources=set(a.get("provenance_ids",[])) & set(b.get("provenance_ids",[]))
                    findings.append({"type":"shared_graph_anchor","anchor_id":anchor,"left_id":left["id"],"right_id":right["id"],"left_memory":left["memory"],"right_memory":right["memory"],"context_differences":differing,"shared_provenance_ids":sorted(shared_sources),"independent_confirmation_claimed":False,"automatic_merge":False,"epistemic_status":"candidate"})
        contradiction_edges=[r for r in retrieval.get("relations",[]) if r.get("predicate") in {"CONTRADICTS","CONTRADICTION_CANDIDATE","ASSERTIONS_CONTRADICT"}]
        unique_origins={pid for entry in items for pid in entry["record"].get("provenance_ids",[])}
        lineage=retrieval.get("provenance_lineage",{})
        if lineage.get("shared_root_ids"):
            findings.append({"type":"shared_documentary_origin","source_ids":[p["document_source_id"] for p in lineage.get("document_paths",[])],"root_source_ids":lineage["shared_root_ids"],"independent_corroboration":"unverified","automatic_merge":False,"epistemic_status":"candidate"})
        return {"findings":findings,"contradiction_relations":contradiction_edges,"metrics":{"representations_compared":len(items),"anchored_pairs_compared":len(seen),"cross_memory_pairs":sum(f["left_memory"]!=f["right_memory"] for f in findings if "left_memory" in f),"shared_provenance_reuse_pairs":sum(bool(f.get("shared_provenance_ids")) for f in findings),"unique_provenance_ids":len(unique_origins),"shared_root_source_count":len(lineage.get("shared_root_ids",[])),"independent_corroboration":lineage.get("independent_corroboration","unverified"),"contradictions_preserved":len(contradiction_edges)},"limitations":["Cross-memory links are comparisons on shared graph references, not proof of identity.","Context differences are reported as data; no representation is overwritten or silently reconciled.","Only explicit contradiction relations are counted; this operation does not infer a fact-level contradiction from arbitrary prose."]}

    def synthesize(ctx,payload):
        retrieval=payload.get("retrieval") or cross_retrieve(ctx,payload); reasoning=payload.get("reasoning") or reason(ctx,{"retrieval":retrieval}); records=[]
        for entry in retrieval.get("records",[]):
            original=entry["record"]; item=dict(original); item.setdefault("record_type",entry["graph_kind"]); item.setdefault("domain",entry.get("context_assessment",{}).get("observed_domain") or "unknown")
            if not any(item.get(k) for k in ("content","definition","object_value","attributes","steps")): item["content"]=_text(original.get("payload",{}))[:2000]
            item["context"]={**dict(item.get("context",{})),"memory_origin":entry["memory"],"graph_kind":entry["graph_kind"]}; records.append(item)
        structured=engine.registry.invoke("synthesis.build",ctx,{"records":records,"level":payload.get("level","S2"),"open_questions":retrieval.get("open_questions",[]),"source_confrontations":[]})
        return {"schema_version":"1.0","status":"candidate_synthesis","question":retrieval["question"],"objective":retrieval["objective"],"domain":retrieval["domain"],"memory_records":retrieval["records"],"cross_memory_findings":reasoning["findings"],"contradictions":reasoning["contradiction_relations"],"synthesis":structured,"references":sorted({entry["id"] for entry in retrieval["records"]}),"source_ids":sorted({source["id"] for source in retrieval.get("sources",[])}),"epistemic_boundary":"Candidate synthesis of persisted records; no source claim is promoted or merged.","metrics":{"records_in_synthesis":len(records),"memory_types_used":retrieval["metrics"]["memory_types_consulted"],"cross_memory_findings":len(reasoning["findings"]),"contradictions_retained":len(reasoning["contradiction_relations"]),"open_questions":len(structured.get("open_questions",[]))}}

    def activate(ctx,payload):
        raw=dict(payload); raw.setdefault("question",raw.get("query","")); retrieval=cross_retrieve(ctx,raw); reasoning=reason(ctx,{"retrieval":retrieval}); result_synthesis=synthesize(ctx,{"retrieval":retrieval,"reasoning":reasoning,"level":raw.get("synthesis_level","S2")})
        activation_id=None; exploration_id=""; trace_data=None
        if raw.get("persist",True):
            refs=[item["id"] for item in retrieval["records"] if item.get("graph_kind")!="relation"]
            activation=engine.registry.invoke("native_memory.record",ctx,{"category":"activation","label":retrieval["objective"],"referenced_ids":refs,"context":{"domain":retrieval["domain"],"question":retrieval["question"],"request_id":raw.get("request_id",ctx.request_id),"memory_activation":True},"provenance_ids":retrieval.get("provenance_lineage",{}).get("root_source_ids",[]),"epistemic_status":"candidate","payload":{"retrieval_metrics":retrieval["metrics"],"reasoning_metrics":reasoning["metrics"],"synthesis":result_synthesis,"open_questions":retrieval["open_questions"],"external_acquisition_performed":False}})
            activation_id=activation["id"]
            if refs:
                started=engine.registry.invoke("ouroboros.start",ctx,{"objective":retrieval["objective"],"domain":retrieval["domain"],"start_record_ids":refs[:20],"directions":["forward","cross_domain"],"context":{"source":"native_memory_activation","request_id":raw.get("request_id",ctx.request_id)},"open_questions":retrieval["open_questions"]})
                exploration=started["exploration"]; exploration_id=exploration["id"]
                step=engine.registry.invoke("ouroboros.step",ctx,{"exploration_id":exploration_id,"operation":"cross_memory_activation_and_synthesis","direction":"forward","query":retrieval["question"],"from_ids":refs[:20],"input_ids":refs[:100],"output_ids":[activation_id],"context":{"memory_types":retrieval["metrics"]["memory_types_consulted"],"retrieval_counts":retrieval["metrics"]["records_by_memory"],"automatic_merge":False},"representation":"cross_memory_candidate","epistemic_status":"candidate"})
                activation_node=ctx.store.get_node(activation_id); activation_node["context"]["exploration_id"]=exploration_id; activation_node["context"]["exploration_step_id"]=step["step"]["id"]; ctx.store.put_node(activation_node,"NativeMemoryActivationRecord")
                trace=MemoryActivationTrace(request_id=raw.get("request_id",ctx.request_id),question=retrieval["question"],selected_memory_kinds=retrieval["metrics"]["memory_types_consulted"],activated_record_ids=refs,relation_ids=[r["id"] for r in retrieval["relations"] if r.get("id")],provenance_ids=retrieval.get("provenance_lineage",{}).get("root_source_ids",[]),exploration_id=exploration_id,metrics={"retrieval":retrieval["metrics"],"reasoning":reasoning["metrics"],"synthesis":result_synthesis["metrics"]},synthesis_level=raw.get("synthesis_level","S2"))
                ctx.store.put_node(trace,"memory_activation_trace"); trace_data=trace.model_dump()
                ctx.store.put_edge(RelationRecord(subject_id=activation_id,object_id=trace.id,predicate="HAS_MEMORY_ACTIVATION_TRACE",participants=[activation_id,trace.id],epistemic_status="observed",uncertainty=0.0,context={"runtime":"central"}))
            ctx.store.save_event("memory.activation.completed",{"activation_id":activation_id,"exploration_id":exploration_id,"metrics":retrieval["metrics"],"cross_memory_metrics":reasoning["metrics"]})
        return {"schema_version":"1.0","status":"activated" if retrieval["records"] else "no_matching_memory","activation_id":activation_id,"exploration_id":exploration_id,"trace":trace_data,"retrieval":retrieval,"reasoning":reasoning,"synthesis":result_synthesis,"memory_changes_persisted":bool(activation_id),"limitations":[*retrieval["limitations"],*reasoning["limitations"],"Activation is a deterministic retrieval and organization operation; it does not demonstrate general semantic understanding."]}

    def fractal_traverse(ctx,payload):
        supplied_starts=payload.get("start_record_ids",[])
        if not isinstance(supplied_starts,list) or len(supplied_starts)>100 or any(not isinstance(item,str) or not item for item in supplied_starts):
            raise ValueError("start_record_ids must be a bounded list of graph record IDs")
        single_start=payload.get("start_record_id","")
        if single_start and (not isinstance(single_start,str) or not single_start.strip()):
            raise ValueError("start_record_id must be a non-empty graph record ID")
        starts=list(dict.fromkeys([*([single_start] if single_start else []),*supplied_starts]))
        result=cross_retrieve(ctx,{**payload,"start_record_ids":starts,"preferred_representations":["fractal"]})
        result["records"]=[r for r in result["records"] if r["memory"] in {"fractal","world","conceptual"} or r["match_basis"]["type"]=="explicit_reference"]
        max_depth=max(0,min(int(payload.get("max_depth",3)),20)); budget=max(1,min(int(payload.get("operation_budget",256)),5000))
        levels=[]; frontier=[]; visited=set(); operations=0; budget_truncated=False
        for root_id in starts:
            if ctx.store.node_kind(root_id) in {"FractalStructure","FractalLevel"}:
                frontier.append((root_id,0,[]))
        while frontier and operations<budget:
            record_id,depth,ancestors=frontier.pop(0)
            if record_id in visited or depth>max_depth: continue
            visited.add(record_id); record=ctx.store.get_node(record_id)
            if not record: continue
            members=list(dict.fromkeys(str(item) for item in record.get("referenced_ids",[]) if isinstance(item,str) and item))
            levels.append({"depth":depth,"structure_id":record_id,"label":record.get("label"),
                "parent_structure_id":ancestors[-1] if ancestors else None,"explicit_member_ids":members,
                "membership_source":"persisted_referenced_ids","epistemic_status":record.get("epistemic_status","unknown")})
            for member_id in members:
                if operations>=budget:
                    budget_truncated=True
                    break
                operations+=1
                if ctx.store.node_kind(member_id) in {"FractalStructure","FractalLevel"} and depth<max_depth:
                    frontier.append((member_id,depth+1,[*ancestors,record_id]))
        leaf_ids=sorted({member for row in levels for member in row["explicit_member_ids"]
                         if ctx.store.node_kind(member) not in {"FractalStructure","FractalLevel"}})
        leaf_budget=max(1,min(int(payload.get("leaf_retrieval_limit",100)),200))
        expansion=None
        if leaf_ids:
            expansion=cross_retrieve(ctx,{"question":str(payload.get("question") or payload.get("objective") or "explicit fractal member expansion"),
                "objective":str(payload.get("objective") or payload.get("question") or "explicit fractal member expansion"),
                "domain":str(payload.get("domain","unknown")),"context":dict(payload.get("context") or {}),
                "start_record_ids":leaf_ids[:leaf_budget],"precision":str(payload.get("precision","deep")),
                "retrieval_limit":max(1,min(int(payload.get("retrieval_limit",60)),200)),
                "graph_depth":max(0,min(int(payload.get("graph_depth",2)),5)),"persist":False})
            records={row["id"]:row for row in result.get("records",[]) if row.get("id")}
            records.update({row["id"]:row for row in expansion.get("records",[]) if row.get("id")})
            result["records"]=list(records.values())
            relations={row["id"]:row for row in result.get("relations",[]) if row.get("id")}
            relations.update({row["id"]:row for row in expansion.get("relations",[]) if row.get("id")})
            result["relations"]=list(relations.values())
            sources={row["id"]:row for row in result.get("sources",[]) if row.get("id")}
            sources.update({row["id"]:row for row in expansion.get("sources",[]) if row.get("id")})
            result["sources"]=list(sources.values())
        result["fractal_navigation"]={"status":"EXPLICIT_HIERARCHY_EXPANDED" if levels else "NO_EXPLICIT_FRACTAL_ROOT",
            "levels":levels,"expanded_leaf_ids":leaf_ids,"max_depth_requested":max_depth,"max_depth_observed":max((row["depth"] for row in levels),default=0),
            "operations":operations,"operation_budget":budget,"truncated":budget_truncated or bool(frontier) or len(leaf_ids)>leaf_budget,
            "member_retrieval":{"performed":bool(expansion),"record_ids":[row["id"] for row in (expansion or {}).get("records",[]) if row.get("id")],
                "metrics":(expansion or {}).get("metrics",{}),"limit":leaf_budget},
            "decomposition":"Each level reports only persisted member references; no partition or self-similarity is inferred.",
            "granularity_change":"Caller-selected traversal depth over explicit nested structures only; no scale transform is performed.",
            "transversal_retrieval_record_ids":[row["id"] for row in result.get("records",[]) if row.get("id")],
            "historical_status":"FORMAL_SCAFFOLD_ONLY",
            "source_record_preservation":True,"equivalence_claimed":False,"scientific_law_claimed":False}
        return result
    def pointcloud_query(ctx,payload):
        if payload.get("point_id"):
            neighbors=engine.registry.invoke("native_memory.neighbors",ctx,payload)
            result=cross_retrieve(ctx,{"question":payload.get("query",payload["point_id"]),"start_record_ids":[payload["point_id"]],"preferred_representations":["point_cloud"],"retrieval_limit":payload.get("retrieval_limit",50),"graph_depth":payload.get("graph_depth",1),"persist":False})
            result["geometric_neighbors"]=neighbors; result["limitation"]="Geometric proximity does not assert conceptual similarity."; return result
        return cross_retrieve(ctx,{**payload,"preferred_representations":["point_cloud",*payload.get("preferred_representations",[])]})
    def symbolic_query(ctx,payload): return cross_retrieve(ctx,{**payload,"preferred_representations":["symbolic","ars","ard",*payload.get("preferred_representations",[])]})
    def context_reactivate(ctx,payload):
        result=cross_retrieve(ctx,{**payload,"preferred_representations":["continuum"]})
        for item in result["records"]: item["reactivation_assessment"]={"retrieved_only":True,"actions_replayed":False,"requires_context_comparison":True,"historical_context":item["record"].get("context",{})}
        return result
    def continuum_resume(ctx,payload):
        """Append an explicit current context to a prior Continuum node and compare both states."""
        prior_id=str(payload.get("prior_context_id","")); prior=ctx.store.get_node(prior_id)
        if not prior or ctx.store.node_kind(prior_id)!="ContinuumContext":
            raise ValueError("prior_context_id must identify an existing ContinuumContext")
        state=payload.get("current_state")
        event_ids=payload.get("event_ids",[])
        if not isinstance(state,dict): raise ValueError("current_state must be an explicit object")
        if not isinstance(event_ids,list) or len(event_ids)>500 or any(not isinstance(item,str) or not item for item in event_ids):
            raise ValueError("event_ids must be a bounded list of graph record IDs")
        missing=[item for item in event_ids if ctx.store.get_node(item) is None]
        if missing: raise ValueError("Every event_id must resolve to an existing canonical graph node: "+", ".join(missing[:10]))
        transition=engine.registry.invoke("native_memory.continuum_transition",ctx,{"from_context_id":prior_id,
            "label":str(payload.get("label") or "Resumed Continuum context"),
            "reason":str(payload.get("reason") or "Caller supplied a new context while preserving prior state"),
            "referenced_ids":list(dict.fromkeys(event_ids)),"state":state,
            "context":{"resume_requested":True,"actions_replayed":False,"history_overwritten":False,
                "caller_supplied_state":True,"decision_authority":"caller"},"branch_id":str(payload.get("branch_id") or "")})
        comparison=engine.registry.invoke("native_memory.compare_continuum",ctx,{"before_id":prior_id,"after_id":transition["context"]["id"]})
        return {"status":"CONTINUUM_CONTEXT_RESUMED","prior_context_id":prior_id,"current_context":transition["context"],
            "transition":transition["transition"],"comparison":comparison,"history_preserved":True,
            "actions_replayed":False,"divergence_scored":False,"semantic_improvement_established":False}
    def method_retrieve(ctx,payload): return cross_retrieve(ctx,{**payload,"preferred_representations":["method"]})
    def path_retrieve(ctx,payload): return cross_retrieve(ctx,{**payload,"preferred_representations":["path","trajectory"]})
    def revise(ctx,payload): return engine.registry.invoke("verification.propose_revision",ctx,payload)
    def provenance(ctx,payload):
        records=[]; missing=[]
        for rid in payload.get("record_ids",[]):
            item=ctx.store.get_node(rid)
            if item is None: missing.append(rid); continue
            ids=list(dict.fromkeys([*item.get("provenance_ids",[]),*item.get("evidence_ids",[]),*item.get("source_ids",[])]))
            resolved=[]
            for ref in ids:
                value=ctx.store.get_node(ref) or ctx.store.get_relation(ref)
                if value: resolved.append(value)
            records.append({"record_id":rid,"graph_kind":ctx.store.node_kind(rid),"references":resolved,"revisions":ctx.store.revisions(rid,50)})
        return {"records":records,"missing_record_ids":missing,"shared_graph":True}

    # session_reload_verify is registered above with its own contract; keep it
    # out of this shared registration loop to avoid duplicate registration.
    handlers={"memory.cross_retrieve":cross_retrieve,"memory.retrieve":cross_retrieve,"memory.cross_reason":reason,"memory.synthesize":synthesize,"memory.activate":activate,"memory.fractal_traverse":fractal_traverse,"memory.pointcloud_query":pointcloud_query,"memory.symbolic_query":symbolic_query,"memory.context_reactivate":context_reactivate,"memory.continuum_resume":continuum_resume,"memory.method_retrieve":method_retrieve,"memory.path_retrieve":path_retrieve,"memory.compare":reason,"memory.revise":revise,"memory.provenance":provenance,"memory.memzum_assess":memzum_assess,"memory.memzum_navigate":memzum_navigate,"memory.session_reload_pack":session_reload_pack}
    descriptions={"memory.cross_retrieve":"Retrieve typed records from specialized memories and traverse their shared graph relations","memory.retrieve":"Retrieve representations from all applicable shared-graph memories","memory.cross_reason":"Compare retrieved representations by explicit shared anchors and contexts without merging them","memory.synthesize":"Build a provenance-linked synthesis from retrieved cross-memory representations","memory.activate":"Run shared retrieval, cross-memory reasoning, synthesis, persistence and Ouroboros trace","memory.fractal_traverse":"Retrieve multiscale structures and graph-connected world/concept records","memory.pointcloud_query":"Retrieve points/projections and optionally return declared-space geometric neighbors","memory.symbolic_query":"Retrieve contextual symbols plus distinct ARS/ARD structures","memory.context_reactivate":"Retrieve prior Continuum contexts without replaying prior actions","memory.continuum_resume":"Append an explicit current context to a prior Continuum node, compare state and preserve history without replay","memory.method_retrieve":"Retrieve methods and method-use records through the common graph","memory.path_retrieve":"Retrieve source paths and exploration trajectories through the common graph","memory.compare":"Compare persisted representations without overwriting either side","memory.revise":"Propose a revision through the existing verification capability","memory.provenance":"Resolve provenance/evidence references and revision history for graph records","memory.memzum_assess":"Assess an explicit upstream memory-activation signal without retrieving or mutating memory","memory.memzum_navigate":"Route a positive explicit MemZum activation through the shared-graph retriever and return consumed candidate records","memory.session_reload_pack":"Build a read-only context reload packet from a persisted exploration and shared-graph records"}
    for name,handler in handlers.items(): registry.register(CapabilityDescriptor(name=name,version="0.11",description=descriptions[name]),handler)
