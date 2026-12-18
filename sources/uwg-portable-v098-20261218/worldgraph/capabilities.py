"""Capabilities are registered on the single central runtime."""
from __future__ import annotations
import json
from .acquisition import acquire, acquire_local_file
from .comprehension import analyze
from .contracts import AssertionRecord, CapabilityDescriptor, EntityRecord, KnowledgeRecord, ObservationRecord, ProvenanceRecord, SourceRecord, WorldGraphResponse, RevisionRecord, HumanReviewRequest, MemoryRequest, RelationRecord, identifier, stable_identifier, utc_now
from .verification import compare_assertions
from .confrontation import confront_pair, assertion_source_ids
from .vision import build_visual_records
from .semantic import compare_representations
from .semantic import _jaccard, _tokens
from .semantic_alignment import align_assertions, align_concepts, assertion_identity, normalize_quantity

def _graph_signature(store, record_id):
    predicates=set()
    for relation in store.traverse(record_id,depth=1):
        value=relation.get("predicate")
        if isinstance(value,str) and value not in {"SOURCE_FOR","RETRIEVED_VIA"}: predicates.add(value)
    return sorted(predicates)

def _cross_domain_candidate(ctx,left,right):
    comparison=compare_representations(left,right,left_structure=_graph_signature(ctx.store,left["id"]),right_structure=_graph_signature(ctx.store,right["id"]))
    relation=None
    if comparison["decision"]=="candidate_transfer":
        relation=RelationRecord(id=stable_identifier("worldgraph.candidate_transfer",left["id"],right["id"]),subject_id=left["id"],object_id=right["id"],participants=[left["id"],right["id"]],predicate="CANDIDATE_TRANSFER",semantic={"comparison":comparison,"left_domain":left.get("domain"),"right_domain":right.get("domain")},compatibility_conditions=["Validate domain meanings and application conditions before transfer.","Shared structure remains an analogy candidate, not an identity or proof."],epistemic_status="candidate",uncertainty=max(0.35,1.0-comparison["score"]),context={"identity_asserted":False,"analogy_is_proof":False,"candidate_basis":comparison["components"]},provenance_ids=list(dict.fromkeys([*left.get("provenance_ids",[]),*right.get("provenance_ids",[])])),evidence_ids=list(dict.fromkeys([*left.get("evidence_ids",[]),*right.get("evidence_ids",[])])))
        ctx.store.put_edge(relation)
    return {"left_id":left["id"],"right_id":right["id"],"left_domain":left.get("domain"),"right_domain":right.get("domain"),**comparison,"relation_id":relation.id if relation else None}

def _assertion_key(assertion):
    if hasattr(assertion,"model_dump"): assertion=assertion.model_dump()
    return assertion_identity(assertion)

def _assertion_signature(assertion):
    if hasattr(assertion,"model_dump"): assertion=assertion.model_dump()
    context={key:value for key,value in (assertion.get("context") or {}).items() if key not in {"source_locator","extractor","candidate_only"}}
    return json.dumps({"value":assertion.get("object_value"),"unit":assertion.get("unit"),"period":assertion.get("period",assertion.get("valid_time",{})),"context":context,"conditions":assertion.get("conditions",[])},sort_keys=True,ensure_ascii=False,default=str)

def _reconcile_segment_concepts(source_id, concepts):
    groups={}
    for item in concepts:
        if not item.context.get("source_locator") or not item.definition or item.definition.startswith("Frequency-based concept candidate"): continue
        groups.setdefault(" ".join(sorted(_tokens(item.label))),[]).append(item)
    relations=[]
    for label,items in groups.items():
        items=items[:20]
        for index,left in enumerate(items):
            for right in items[index+1:]:
                if left.context.get("source_locator")==right.context.get("source_locator"): continue
                overlap=_jaccard(_tokens(left.definition),_tokens(right.definition))
                if overlap<0.25: continue
                relations.append(RelationRecord(id=stable_identifier("worldgraph.segment_concept_candidate",source_id,left.id,right.id),subject_id=left.id,object_id=right.id,participants=[left.id,right.id],predicate="SEGMENT_CONCEPT_CONTINUITY_CANDIDATE",semantic={"normalized_label":label,"definition_overlap":round(overlap,4)},epistemic_status="candidate",uncertainty=max(0.35,1-overlap),provenance_ids=list(dict.fromkeys([*left.provenance_ids,*right.provenance_ids])),evidence_ids=list(dict.fromkeys([*left.evidence_ids,*right.evidence_ids])),compatibility_conditions=["Compare each segment's local meaning and source context.","Do not merge concept records automatically."],context={"source_id":source_id,"left_segment":left.context.get("source_locator"),"right_segment":right.context.get("source_locator"),"automatic_merge":False}))
                if len(relations)>=100: return relations
    return relations

def _balanced_synthesis_records(records, limit):
    categories={key:[] for key in ("source","assertion","concept","method","observation","hypothesis","phenomenon","relation","knowledge","entity","other")}
    def category(item):
        kind=item.get("record_type","")
        if item.get("uri") and item.get("allowed"): return "source"
        if "subject" in item and "predicate" in item: return "assertion"
        if item.get("observation_type") or item.get("epistemic_status")=="observed": return "observation"
        if kind.startswith("hypothesis") or str(item.get("epistemic_status","")).startswith("hypothesis"): return "hypothesis"
        if kind.startswith("phenomenon"): return "phenomenon"
        if "steps" in item: return "method"
        if "definition" in item and item.get("domain") not in {None,"unknown"}: return "concept"
        if "subject_id" in item and "object_id" in item: return "relation"
        if kind=="knowledge" or kind.endswith("candidate") or "content" in item: return "knowledge"
        if item.get("entity_type"): return "entity"
        return "other"
    for item in records: categories[category(item)].append(item)
    selected=[]; keys=list(categories)
    while len(selected)<limit and any(categories.values()):
        for key in keys:
            if categories[key] and len(selected)<limit: selected.append(categories[key].pop(0))
    return selected,{key:sum(1 for item in records if category(item)==key) for key in keys}

def _append_unique(records, additions):
    known={item.get("id") for item in records if isinstance(item,dict)}
    for item in additions:
        value=item.model_dump() if hasattr(item,"model_dump") else item
        if isinstance(value,dict) and value.get("id") not in known:
            records.append(value); known.add(value.get("id"))

def _record_dump(value):
    return value if isinstance(value,dict) else value.model_dump()

def _cached_source(ctx, uri, ttl_days):
    """Return a recent, currently allowlisted source and its graph representations."""
    if ttl_days <= 0: return None
    from datetime import datetime, timezone
    from urllib.parse import urldefrag, urlparse
    normalized=urldefrag(uri)[0]
    parsed=urlparse(normalized)
    if parsed.scheme != "https" or not parsed.hostname or not ctx.metadata.get("source_registry").permits(parsed.hostname): return None
    rows=ctx.store.db.execute("SELECT payload FROM nodes WHERE kind='source' ORDER BY updated_at DESC LIMIT 10000").fetchall()
    now=datetime.now(timezone.utc)
    for row in rows:
        source=json.loads(row[0])
        if urldefrag(str(source.get("uri","")))[0] != normalized or not source.get("allowed") or source.get("status") != "retrieved": continue
        try:
            retrieved=datetime.fromisoformat(source["retrieved_at"].replace("Z","+00:00"))
            if retrieved.tzinfo is None: retrieved=retrieved.replace(tzinfo=timezone.utc)
        except (KeyError,ValueError,TypeError): continue
        age=(now-retrieved).total_seconds()/86400
        if age < 0 or age > ttl_days: continue
        links=ctx.store.db.execute("SELECT payload FROM edges WHERE source=? AND predicate='SOURCE_FOR'",(source["id"],)).fetchall()
        represented=[source]
        for link in links:
            edge=json.loads(link[0]); record=ctx.store.get_node(edge.get("object_id",""))
            if record: represented.append(record)
        return {"source":source,"records":represented,"age_days":round(age,4)}
    return None

def _compare_and_record(ctx,left,right,*,persist_event=True):
    result=compare_assertions(left,right)
    if result["status"]=="contradiction_candidate":
        result["evidence_ids"]=sorted(set([*left.get("evidence_ids",[]),*right.get("evidence_ids",[])]))
        relation=RelationRecord(id=stable_identifier("worldgraph.contradiction",*result["assertion_ids"]),subject_id=str(left["id"]),object_id=str(right["id"]),participants=[str(left["id"]),str(right["id"])],participant_roles={str(left["id"]):"conflicting_assertion",str(right["id"]):"conflicting_assertion"},predicate="CONTRADICTS",semantic={"comparison":"structured_assertion_values","reason":result["reason"]},epistemic_status="contradiction_candidate",uncertainty=0.25,provenance_ids=list(dict.fromkeys([*left.get("provenance_ids",[]),*right.get("provenance_ids",[])])),context={"automatic_resolution":False,"evidence_ids":result["evidence_ids"]})
        ctx.store.put_edge(relation); result["relation_id"]=relation.id
        review=HumanReviewRequest(question="Review two structured source assertions with different values?",options=["retain_both", "request_more_context", "request_revision_after_review"],evidence_ids=result["evidence_ids"])
        ctx.store.save_review(review); ctx.store.save_event("human_review.requested",review.model_dump()); result["review_request_id"]=review.id
    if persist_event and result["status"] not in {"insufficient_information","agreement_candidate"}:
        ctx.store.save_event("verification.assertion_comparison",result)
    return result

def install_capabilities(engine):
    registry=engine.registry
    def perceive_image(ctx,payload):
        client=ctx.metadata.get("vision_model_client")
        image=payload.get("image_bytes")
        media_type=payload.get("media_type")
        if client is None: raise ValueError("No local vision model adapter is configured")
        if not isinstance(image,bytes) or not image: raise ValueError("Image bytes are unavailable for this request")
        return build_visual_records(image,media_type,payload["source"],payload.get("domain","unknown"),client)
    registry.register(CapabilityDescriptor(name="vision.perceive",description="Run bounded local-only candidate image perception and return shared graph records",inputs=["authorized image source"],outputs=["EntityRecord","ObservationRecord","RelationRecord","EvidenceRecord","ProvenanceRecord"]),perceive_image)
    def query(ctx,request):
        active_source_registry=ctx.metadata.get("source_registry") or engine.source_registry
        if request.mode=="grounded_answer":
            if request.source_urls or request.source_files: raise ValueError("Grounded answers only use persisted graph evidence; acquire sources in a separate authorized request")
            result=engine.registry.invoke("knowledge.answer_grounded",ctx,{"question":request.query,**request.context.get("grounded_answer",{})})
            claims=result.get("claims",[])
            return WorldGraphResponse(request_id=request.request_id,status="ok" if claims else "partial",answer=result.get("answer_text","Insufficient evidence; abstaining."),records=[ctx.store.get_node(rid) for claim in claims for rid in claim.get("record_ids",[]) if ctx.store.get_node(rid)],evidence=[ctx.store.get_node(eid) for claim in claims for eid in claim.get("evidence_ids",[]) if ctx.store.get_node(eid)],provenance=[ctx.store.get_node(sid) for sid in result.get("source_ids",[]) if ctx.store.get_node(sid)],limitations=result.get("limitations",[]),open_questions=result.get("open_questions",[]),journey={"mode":"grounded_answer","runtime":"central","graph":"shared_sqlite","answer":result,"acquisition_performed":False})
        if request.mode=="activate_memory":
            if request.source_urls or request.source_files: raise ValueError("Memory activation never acquires sources implicitly; submit a separate authorized acquisition request")
            from .native_memory_contracts import MemoryActivationRequest
            data=dict(request.context.get("memory_activation",{}))
            for key in ("objective","domain","context","constraints","concept_ids","start_record_ids","known_relation_ids","prior_exploration_ids","preferred_representations","precision","synthesis_level","retrieval_limit","graph_depth","persist"):
                if key not in data and key in request.context: data[key]=request.context[key]
            data["question"]=request.query
            activation_request=MemoryActivationRequest(**data)
            result=engine.registry.invoke("memory.activate",ctx,{**activation_request.model_dump(),"request_id":request.request_id})
            retrieval=result["retrieval"]
            records=[row["record"] for row in retrieval["records"] if row.get("graph_kind")!="relation"]
            evidence=[item for row in retrieval["records"] for item in row.get("provenance",[]) if item.get("id") and item.get("id") not in {x.get("id") for x in records}]
            return WorldGraphResponse(request_id=request.request_id,status="ok" if result["status"]=="activated" else "partial",answer=json.dumps(result["synthesis"],ensure_ascii=False),records=records,evidence=evidence,provenance=retrieval.get("sources",[]),synthesis=result["synthesis"],limitations=result["limitations"],open_questions=retrieval.get("open_questions",[]),graph_changes=[{"id":rid,"kind":"memory_activation_record"} for rid in ([result.get("activation_id")] if result.get("activation_id") else [])],journey={"mode":"activate_memory","runtime":"central","graph":"shared_sqlite","memory_activation":result,"external_acquisition_performed":False})
        # Research/query grounding starts from cognitive records. Operational
        # trajectories and step logs remain available through their dedicated
        # memory/path capabilities instead of dominating lexical candidates.
        records=ctx.store.search(request.query,limit=20,kinds=["concept","knowledge","semantic_proposition","assertion","method","source","knowledge_summary","phenomenon","mathematical_expression","entity","path"])
        prior_graph_records=list(records)
        memory_result=engine.memory.recall(MemoryRequest(query=request.query,layer="semantic",limit=10))
        known_ids={item.get("id") for item in records}
        records.extend(item for item in memory_result.items if item.get("id") not in known_ids)
        prior_graph_records.extend(item for item in memory_result.items if item.get("id") not in known_ids)
        reused_ids={item.get("id") for item in prior_graph_records if item.get("id")}
        initial_ids=set(reused_ids)
        reused_kinds={"knowledge":0,"concept":0,"method":0,"relation":0,"path":0,"source":0,"summary":0}
        for item in prior_graph_records:
            kind=ctx.store.node_kind(item.get("id",""))
            if kind in reused_kinds: reused_kinds[kind]+=1
            elif kind=="knowledge_summary": reused_kinds["summary"]+=1
            elif item.get("record_type")=="research_path": reused_kinds["path"]+=1
        summary_retrieval=engine.registry.invoke("summary.retrieve",ctx,{"query":request.query,"limit":5})
        for result in summary_retrieval.get("items",[]):
            _append_unique(records,[result["summary"]])
            if result.get("source"): _append_unique(records,[result["source"]])
            if result["summary"].get("id") not in reused_ids:
                reused_ids.add(result["summary"]["id"]); prior_graph_records.append(result["summary"]); reused_kinds["summary"]+=1
                initial_ids.add(result["summary"]["id"])
            source_record=result.get("source") or {}
            if source_record.get("id") and source_record["id"] not in reused_ids:
                reused_ids.add(source_record["id"]); prior_graph_records.append(source_record)
                if source_record.get("id") not in initial_ids: reused_kinds["source"]+=1; initial_ids.add(source_record["id"])
        reused_relation_ids=set()
        for item in prior_graph_records[:20]:
            for relation in ctx.store.traverse(item.get("id",""),depth=1)[:20]:
                if relation.get("id") in reused_relation_ids: continue
                reused_relation_ids.add(relation["id"]); reused_ids.add(relation["id"]); _append_unique(records,[relation])
        reused_kinds["relation"]+=len(reused_relation_ids)
        evidence=[]; provenance=[]; limitations=[]; contradictions=[]; graph_changes=[]; open_questions=[]
        acquired_source_ids=[]; reused_sources=[]; source_age_days={}; source_confrontations=[]
        if request.mode in {"align","propose_revision"} and (request.source_urls or request.source_files): raise ValueError(f"{request.mode} mode uses persisted graph records only; acquisition must be a separate authorized request")
        if request.mode=="align":
            left_id=request.context.get("left_id"); right_id=request.context.get("right_id")
            if not left_id or not right_id: raise ValueError("align mode requires context.left_id and context.right_id")
            kind=request.context.get("record_kind","assertion")
            capability="semantic.align_concepts" if kind=="concept" else "semantic.align_assertions" if kind=="assertion" else None
            if capability is None: raise ValueError("record_kind must be assertion or concept")
            assessment=engine.registry.invoke(capability,ctx,{"left_id":left_id,"right_id":right_id})
            relation=ctx.store.get_relation(assessment.get("relation_id")) if assessment.get("relation_id") else None
            return WorldGraphResponse(request_id=request.request_id,status="ok",answer=json.dumps(assessment,ensure_ascii=False),records=[item for item in (ctx.store.get_node(left_id),ctx.store.get_node(right_id)) if item],graph_changes=[{"id":relation["id"],"kind":"relation","status":relation["predicate"]}] if relation else [],limitations=assessment.get("limitations",[]),journey={"mode":"align","runtime":"central","graph":"shared_sqlite","alignment":assessment,"automatic_merge":False,"acquisition_performed":False})
        if request.mode=="propose_revision":
            revision=request.context.get("revision",{})
            if not isinstance(revision,dict): raise ValueError("propose_revision mode requires context.revision object")
            result=engine.registry.invoke("verification.propose_revision",ctx,revision)
            return WorldGraphResponse(request_id=request.request_id,status="ok",answer=json.dumps(result,ensure_ascii=False),records=[result["revision"]["previous"],result["candidate"]],graph_changes=[{"id":result["relation_id"],"kind":"relation","status":"REVISION_PROPOSES"}],journey={"mode":"propose_revision","runtime":"central","graph":"shared_sqlite","revision_id":result["revision"]["id"],"candidate_id":result["candidate"]["id"],"applied":False,"acquisition_performed":False},limitations=["Revision is a persisted candidate; the previous representation remains unchanged."])
        if request.mode=="explore" and request.context.get("dynamic_exploration"):
            if request.source_urls or request.source_files: raise ValueError("Dynamic exploration plans sources itself; direct sources must use a separate authorized research request")
            data=dict(request.context["dynamic_exploration"]); action=str(data.pop("action","run"))
            operations={"discover":"dynamic_exploration.discover","plan":"dynamic_exploration.discover","run":"dynamic_exploration.run","progress":"dynamic_exploration.progress","reorient":"dynamic_exploration.reorient","resume":"dynamic_exploration.resume","perspective":"dynamic_exploration.perspective"}
            capability=operations.get(action)
            if not capability: raise ValueError(f"Unsupported dynamic exploration action: {action}")
            data.setdefault("objective",request.query); data.setdefault("domain",request.context.get("domain","unknown")); data.setdefault("context",request.context.get("domain_context",{}))
            result=engine.registry.invoke(capability,ctx,data)
            records=[]; seen=set()
            def collect(value):
                if isinstance(value,dict):
                    rid=value.get("id")
                    if rid and rid not in seen and ctx.store.get_node(rid): records.append(ctx.store.get_node(rid)); seen.add(rid)
                    for child in value.values(): collect(child)
                elif isinstance(value,list):
                    for child in value: collect(child)
            collect(result)
            acquisition_responses=result.get("acquisition",{}).get("responses",[])
            acquisition_evidence=[item for response in acquisition_responses for item in response.get("evidence",[])]
            acquisition_provenance=[item for response in acquisition_responses for item in response.get("provenance",[])]
            acquisition_synthesis=next((response.get("synthesis") for response in acquisition_responses if response.get("synthesis")),None)
            status="partial" if result.get("status")=="blocked_insufficient_information" else "ok"
            return WorldGraphResponse(request_id=request.request_id,status=status,answer=json.dumps(result,ensure_ascii=False),records=records,evidence=acquisition_evidence,provenance=acquisition_provenance,synthesis=acquisition_synthesis,limitations=result.get("limitations",[]),open_questions=result.get("final_retrieval",{}).get("open_questions",[]),graph_changes=[{"id":result.get("plan",{}).get("exploration_id"),"kind":"exploration","status":result.get("status")}],journey={"mode":"dynamic_exploration","action":action,"runtime":"central","graph":"shared_sqlite","dynamic_exploration":result,"external_acquisition_performed":bool(result.get("acquisition",{}).get("performed",False))})
        if request.mode=="explore" and request.context.get("exploration_action"):
            if request.source_urls or request.source_files: raise ValueError("Structured exploration actions do not acquire sources implicitly; submit a separate authorized research request")
            action=str(request.context["exploration_action"])
            operations={"start":"ouroboros.start","step":"ouroboros.step","dependencies":"ouroboros.dependencies","reciprocal":"exploration.reciprocal","fractal":"exploration.fractal","analyze":"anti_ouroboros.analyze","evaluate":"ouroboros.evaluate","reorient":"anti_ouroboros.reorient","request_orientation":"ouroboros.request_orientation","resume":"ouroboros.resume","stop":"ouroboros.stop","trace":"ouroboros.trace","list":"ouroboros.list","hypothesis":"ouroboros.hypothesis","obstacle":"ouroboros.obstacle","obstacles":"ouroboros.obstacles.search","lineage":"provenance.lineage"}
            capability=operations.get(action)
            if not capability: raise ValueError(f"Unsupported exploration_action: {action}")
            payload=dict(request.context.get("payload",{}))
            if action=="start": payload.setdefault("objective",request.context.get("objective",request.query))
            if action not in {"start","list","lineage","obstacles"} and not payload.get("exploration_id"): raise ValueError(f"exploration_action {action} requires payload.exploration_id")
            result=engine.registry.invoke(capability,ctx,payload)
            records=[]; seen_record_ids=set()
            def collect_records(value):
                if isinstance(value,dict):
                    if value.get("id") and value.get("schema_version")=="1.0" and value["id"] not in seen_record_ids:
                        records.append(value); seen_record_ids.add(value["id"])
                    for child in value.values(): collect_records(child)
                elif isinstance(value,list):
                    for child in value: collect_records(child)
            collect_records(result)
            journey={"mode":"explore","exploration_action":action,"runtime":"central","graph":"shared_sqlite","capability":capability,"acquisition_performed":False,"result":result}
            return WorldGraphResponse(request_id=request.request_id,status="ok",answer=json.dumps(result,ensure_ascii=False),records=records,journey=journey,limitations=["Exploration directions, alignments and reorientations remain candidates; no facts are promoted automatically."])
        if request.mode=="transfer":
            if request.source_urls or request.source_files: raise ValueError("transfer mode evaluates the current graph only; submit a separate authorized research request to acquire sources")
            target=request.context.get("target_context",{})
            assessment=engine.registry.invoke("methods.select_transfer",ctx,{"query":request.query,"target_context":target,"limit":request.context.get("method_limit",5)})
            method_ids={item.get("method_id") for item in assessment.get("candidates",[])}
            transfer_records=[ctx.store.get_node(item_id) for item_id in method_ids if item_id and ctx.store.get_node(item_id)]
            provenance_ids={value for item in transfer_records for value in item.get("provenance_ids",[])}
            evidence_ids={value for item in transfer_records for value in item.get("evidence_ids",[])}
            provenance=[ctx.store.get_node(value) for value in provenance_ids if ctx.store.get_node(value)]
            evidence=[ctx.store.get_node(value) for value in evidence_ids if ctx.store.get_node(value)]
            relations=[item.get("relation_id") for item in assessment.get("candidates",[]) if item.get("relation_id")]
            return WorldGraphResponse(request_id=request.request_id,status="ok",answer=json.dumps(assessment,ensure_ascii=False),records=transfer_records,evidence=evidence,provenance=provenance,limitations=assessment.get("limitations",[]),open_questions=[item.get("status","INSUFFICIENT_EVIDENCE") for item in assessment.get("candidates",[]) if item.get("status") in {"TRANSFER_PARTIALLY_COMPATIBLE","INSUFFICIENT_EVIDENCE"}],graph_changes=[{"id":value,"kind":"relation","status":assessment["status"]} for value in relations],journey={"mode":"transfer","runtime":"central","graph":"shared_sqlite","reused_counts":reused_kinds,"reused_record_ids":sorted(item for item in reused_ids if item)[:250],"candidate_source_urls":request.context.get("candidate_source_urls",[]),"method_transfer":assessment,"acquisition_performed":False,"epistemic_policy":"candidate_is_not_verified"})
        if request.source_urls or request.source_files:
            if request.mode not in {"acquire","answer","synthesize","understand","research","explore"}: raise ValueError("sources require a research-capable request mode")
            sources=[("url",url) for url in request.source_urls]+[("file",path) for path in request.source_files]
            for source_kind,location in sources:
                ctx.checkpoint()
                cache_ttl=max(0.0,min(float(request.context.get("source_reuse_ttl_days",7)),365.0))
                cache=_cached_source(ctx,location,cache_ttl) if source_kind=="url" else None
                if cache:
                    _append_unique(records,cache["records"])
                    reused_sources.append(cache["source"]["id"]); source_age_days[cache["source"]["id"]]=cache["age_days"]
                    for item in cache["records"]:
                        if item.get("id"): reused_ids.add(item["id"])
                        if item.get("id") and item.get("id") not in initial_ids:
                            kind=ctx.store.node_kind(item.get("id",""))
                            if kind in reused_kinds: reused_kinds[kind]+=1
                    continue
                try:
                    content=acquire(location,ctx.metadata.get("allowed_hosts",set()),before_request=ctx.metadata.get("source_registry").before_request if ctx.metadata.get("source_registry") else None) if source_kind=="url" else acquire_local_file(location,ctx.metadata.get("allowed_file_roots",()))
                except Exception:
                    if source_kind=="url":
                        from urllib.parse import urlparse
                        host=urlparse(location).hostname or "unknown"
                        if active_source_registry.permits(host): ctx.store.record_path(host,"failure",0.0,{"failure":"acquisition_failed"})
                    raise
                domain=str(request.context.get("domain") or "unknown")
                if source_kind=="url":
                    from urllib.parse import urlparse
                    host=urlparse(content.url).hostname or ""
                    policy=next((item for item in active_source_registry.describe() if item["host"]==host.lower().rstrip(".")),{})
                    source_policy={key:policy.get(key) for key in ("license","terms_url","attribution","provider","independence_group","source_role","parent_source_uris")}
                    # Preserve campaign-supplied article-level license evidence
                    # alongside the host policy; a provider's OA subset does
                    # not grant one universal license to every article.
                    item_policy=request.context.get("source_policy",{})
                    if isinstance(item_policy,dict):
                        for key in ("article_license_verification","license_uri","license_verification_source"):
                            if key in item_policy: source_policy[key]=item_policy[key]
                    access={**(content.access_conditions or {}),"allowlist_host":host,"access_method":policy.get("access_method","https_get"),"requests_per_minute":policy.get("requests_per_minute",30),"source_policy":source_policy}
                else: access={**(content.access_conditions or {}),"authorized_root":next((str(root) for root in ctx.metadata.get("allowed_file_roots",()) if content.url.startswith(root.as_uri())),"configured_root")}
                source_overrides=request.context.get("source_uri_overrides",{}) if isinstance(request.context.get("source_uri_overrides",{}),dict) else {}
                canonical_source_uri=source_overrides.get(location,content.url)
                source_type="api_response" if source_kind=="url" and (content.media_type=="application/json" or content.media_type.endswith(("/json","+json"))) else "web" if source_kind=="url" or canonical_source_uri!=content.url else "local_file"
                extraction_status="technical_observations_only" if content.media_type.startswith("image/") else "partial" if content.media_type=="application/pdf" and (content.metadata or {}).get("text_page_count",0)<(content.metadata or {}).get("page_count",0) else "extracted"
                raw_metadata=content.metadata or {}; source_policy=source_policy if source_kind=="url" else (request.context.get("source_policy",{}) or {"license":"unassessed","terms_url":None,"attribution":None,"provider":"local_file","independence_group":"","source_role":"unassessed","parent_source_uris":[]})
                html_meta=raw_metadata.get("meta",{}) if isinstance(raw_metadata.get("meta",{}),dict) else {}
                author_value=raw_metadata.get("author") or raw_metadata.get("author_name") or raw_metadata.get("creator") or html_meta.get("author") or ""
                if isinstance(author_value,dict): author_value=author_value.get("name","")
                if isinstance(author_value,list): author_value="; ".join(str(item.get("name",item)) if isinstance(item,dict) else str(item) for item in author_value[:10])
                published=next((raw_metadata.get(key) or html_meta.get(key) for key in ("datePublished","published_at","published","timestamp","date_created","article:published_time") if isinstance(raw_metadata.get(key) or html_meta.get(key),str)),"")
                parent_uris=source_policy.get("parent_source_uris") or []
                parent_ids=[]
                for parent_uri in parent_uris:
                    row=ctx.store.db.execute("SELECT payload FROM nodes WHERE kind='source' ORDER BY updated_at DESC LIMIT 10000").fetchall()
                    match=next((json.loads(item[0]) for item in row if json.loads(item[0]).get("uri")==parent_uri),None)
                    if match: parent_ids.append(match["id"])
                provider=source_policy.get("provider") or (raw_metadata.get("publisher") if isinstance(raw_metadata.get("publisher"),str) else "") or (urlparse(content.url).hostname if source_kind=="url" else "local_file")
                independence_group=source_policy.get("independence_group") or (provider if source_policy.get("provider") else "")
                provenance_uncertainty=0.25 if source_policy.get("provider") and (author_value or published) else 0.45 if source_policy.get("provider") else 0.7
                source_metadata={**raw_metadata,"source_policy":source_policy,"provenance_fields":{"provider":"registered" if source_policy.get("provider") else "inferred_from_host_or_file","author":"extracted" if author_value else "unknown","published_at":"extracted" if published else "unknown","source_role":"declared" if source_policy.get("source_role") in {"primary","secondary"} else "unassessed","independence_group":"declared" if independence_group else "unassessed","parent_source_uris":parent_uris,"unresolved_parent_source_uris":[uri for uri in parent_uris if uri and uri not in {ctx.store.get_node(pid).get("uri") for pid in parent_ids if ctx.store.get_node(pid)}]}}
                source=SourceRecord(id=content.source_id or identifier(),uri=canonical_source_uri,media_type=content.media_type,title=raw_metadata.get("title") or canonical_source_uri,content_hash=content.content_hash,allowed=True,status="retrieved",domain=domain,source_type=source_type,metadata={**source_metadata,"staged_local_acquisition":source_kind=="file" and canonical_source_uri!=content.url,"source_uri_external":canonical_source_uri if canonical_source_uri!=content.url else ""},access_conditions=access,extraction_status=extraction_status,extraction_limits=content.extraction_limits or [],provenance_status=content.provenance_status,provider=provider,author=str(author_value)[:300],published_at=published[:100],source_role=source_policy.get("source_role","unassessed"),independence_group=independence_group,parent_source_ids=parent_ids,provenance_uncertainty=provenance_uncertainty)
                ctx.store.put_node(source,"source")
                acquired_source_ids.append(source.id)
                for parent_id in parent_ids:
                    dependency=RelationRecord(subject_id=source.id,object_id=parent_id,participants=[source.id,parent_id],participant_roles={source.id:"dependent_source",parent_id:"upstream_source"},predicate="DERIVED_FROM",epistemic_status="asserted_in_source",uncertainty=source.provenance_uncertainty,provenance_ids=[source.id,parent_id],context={"dependency_declared":True,"automatic_independence_assumption":False})
                    ctx.store.put_edge(dependency)
                schema_interpretation=None; interpreted_records=[]
                if content.structured_payload is not None or raw_metadata.get("extractor")=="json-path-flatten":
                    schema_interpretation=engine.registry.invoke("acquisition.interpret",ctx,{"source_id":source.id,"provider":provider,"domain":domain,"structured_payload":content.structured_payload,"raw_source_text":content.text if content.media_type in {"application/xml","text/xml"} else ""})
                    interpreted_records=schema_interpretation.get("records",[])
                # Provider JSON is analyzed only through schema-designated semantic text.
                # Transport keys and API control fields never enter lexical concept extraction.
                semantic_segments=(schema_interpretation or {}).get("semantic_text",[])
                analysis_text="\n".join(item.get("text","") for item in semantic_segments if isinstance(item,dict) and isinstance(item.get("text"),str)) if schema_interpretation else content.text
                try:
                    analysis_character_limit=max(2000,min(int(request.context.get("comprehension_max_characters",300000)),1_000_000))
                except (TypeError,ValueError):
                    analysis_character_limit=300000
                bounded_analysis_text=analysis_text[:analysis_character_limit]
                comprehension=analyze(analysis_text,source,domain=domain,model_client=ctx.metadata.get("semantic_model_client"),
                    max_characters=analysis_character_limit)
                # Preserve the existing analyzer; add a source-grounded, bounded
                # summary and document structure to the same graph as a separate
                # candidate representation (never as a verified fact).
                native_comprehension=engine.registry.invoke("content.comprehend",ctx,{"source_id":source.id,"text":bounded_analysis_text,"title":source.title,"domain":domain,"max_characters":analysis_character_limit})
                native_summary_records=[native_comprehension["summary"]] if native_comprehension.get("summary_id") else []
                semantic_summary_id=native_comprehension.get("semantic_summary_id","")
                if semantic_summary_id and ctx.store.get_node(semantic_summary_id):
                    native_summary_records.append(ctx.store.get_node(semantic_summary_id))
                composed_ids=[*native_comprehension.get("candidate_ids",[]),*native_comprehension.get("semantic_proposition_ids",[]),*native_comprehension.get("semantic_assertion_ids",[])]
                semantic_result=native_comprehension.get("semantic_composition",{})
                composed_ids.extend([semantic_result.get("analysis",{}).get("id","")])
                composed_ids.extend(semantic_result.get("equation_ids",[])); composed_ids.extend(semantic_result.get("method_ids",[])); composed_ids.extend(semantic_result.get("etymology_ids",[]))
                native_candidate_records=[ctx.store.get_node(rid) for rid in dict.fromkeys(composed_ids) if rid and ctx.store.get_node(rid)]
                knowledge,entities,concepts,methods,relations,hypotheses,proofs,prov=comprehension
                phenomena=comprehension.phenomena
                segment_relations=_reconcile_segment_concepts(source.id,concepts)
                visual=None; visual_error=None
                if content.media_type.startswith("image/") and content.image_bytes and ctx.metadata.get("vision_model_client"):
                    try: visual=engine.registry.invoke("vision.perceive",ctx,{"image_bytes":content.image_bytes,"media_type":content.media_type,"source":source,"domain":domain})
                    except Exception as exc: visual_error=type(exc).__name__
                ctx.store.put_node(knowledge,"knowledge")
                for segment_summary in comprehension.segment_summaries or []: ctx.store.put_node(segment_summary,"knowledge")
                for entity in entities: ctx.store.put_node(entity,"entity")
                for concept in concepts: ctx.store.put_node(concept,"concept")
                for method in methods: ctx.store.put_node(method,"method")
                for relation in relations: ctx.store.put_edge(relation)
                for relation in segment_relations: ctx.store.put_edge(relation)
                for hypothesis in hypotheses: ctx.store.put_node(hypothesis,"knowledge")
                for phenomenon in phenomena: ctx.store.put_node(phenomenon,"phenomenon")
                for proof in proofs: ctx.store.put_node(proof,"evidence")
                ctx.store.put_node(prov,"provenance")
                visual_entities=visual["entities"] if visual else []; visual_observations=visual["observations"] if visual else []; visual_relations=visual["relations"] if visual else []; visual_evidence=visual["evidence"] if visual else []
                if visual:
                    for item in visual_entities: ctx.store.put_node(item,"entity")
                    for item in visual_observations: ctx.store.put_node(item,"observation")
                    for item in visual_relations: ctx.store.put_edge(item)
                    for item in visual_evidence: ctx.store.put_node(item,"evidence")
                    ctx.store.put_node(visual["provenance"],"provenance")
                interpreted_entities=[x["record"] for x in interpreted_records if x.get("graph_kind")=="entity"]
                interpreted_knowledge=[x["record"] for x in interpreted_records if x.get("graph_kind")=="knowledge"]
                interpreted_assertions=[x["record"] for x in interpreted_records if x.get("graph_kind")=="assertion"]
                interpreted_observations=[x["record"] for x in interpreted_records if x.get("graph_kind")=="observation"]
                interpreted_evidence=[x["record"] for x in interpreted_records if x.get("graph_kind")=="evidence"]
                for item in interpreted_entities: ctx.store.put_node(item,"entity")
                for item in interpreted_knowledge: ctx.store.put_node(item,"knowledge")
                for item in interpreted_assertions: ctx.store.put_node(item,"assertion")
                for item in interpreted_observations: ctx.store.put_node(item,"observation")
                for item in interpreted_evidence: ctx.store.put_node(item,"evidence")
                interpreted_edges=[RelationRecord(**x) for x in (schema_interpretation or {}).get("edges",[])]
                created_relations=[*relations,*segment_relations,*visual_relations,*interpreted_edges]
                evidence_by_claim={item.claim_id:item for item in [*proofs,*visual_evidence]}
                represented=[knowledge,*(comprehension.segment_summaries or []),*native_summary_records,*native_candidate_records,*entities,*concepts,*methods,*hypotheses,*phenomena,*comprehension.assertions,*comprehension.observations,*relations,*segment_relations,*visual_entities,*visual_observations,*visual_relations,*interpreted_entities,*interpreted_knowledge,*interpreted_assertions,*interpreted_observations,*interpreted_evidence,*interpreted_edges]
                for represented_item in represented:
                    represented_id=represented_item.get("id") if isinstance(represented_item,dict) else represented_item.id
                    linked_evidence=[evidence_by_claim[represented_id].id] if represented_id in evidence_by_claim else (represented_item.get("evidence_ids",[])[:10] if isinstance(represented_item,dict) else [])
                    source_link=RelationRecord(id=stable_identifier("worldgraph.source_for",source.id,represented_id),subject_id=source.id,object_id=represented_id,participants=[source.id,represented_id],participant_roles={source.id:"source",represented_id:"represented_item"},predicate="SOURCE_FOR",epistemic_status="asserted_in_source",uncertainty=0.1,provenance_ids=[prov.id],evidence_ids=linked_evidence,context={"source_status":source.status})
                    ctx.store.put_edge(source_link); created_relations.append(source_link)
                entity_by_label={item.label.casefold():item for item in entities}
                existing_assertions=[json.loads(row[0]) for row in ctx.store.db.execute("SELECT payload FROM nodes WHERE kind='assertion' ORDER BY updated_at DESC LIMIT 1000").fetchall()]
                seen_assertions={}
                for existing in existing_assertions:
                    bucket=seen_assertions.setdefault(_assertion_key(existing),{})
                    bucket.setdefault(_assertion_signature(existing),existing)
                for assertion in comprehension.assertions:
                    bucket=seen_assertions.setdefault(_assertion_key(assertion),{})
                    signature=_assertion_signature(assertion)
                    if signature not in bucket:
                        for previous in list(bucket.values())[-100:]:
                            finding=_compare_and_record(ctx,previous,assertion.model_dump(),persist_event=False)
                            if finding["status"] in {"contradiction_candidate","context_difference","temporal_difference","unit_difference","conditions_difference","verification_method_difference","reference_frame_difference"}:
                                finding["evidence_ids"]=sorted(set([*previous.get("evidence_ids",[]),*assertion.evidence_ids]))
                                contradictions.append(finding); ctx.store.save_event("verification.assertion_comparison",finding)
                        bucket[signature]=assertion.model_dump()
                    ctx.store.put_node(assertion,"assertion")
                    subject=entity_by_label.get(assertion.subject.casefold())
                    if subject is None:
                        subject=EntityRecord(label=assertion.subject,entity_type="assertion_subject_candidate",domain=domain,confidence=0.35,context={"candidate_only":True},provenance_ids=[source.id]); entity_by_label[assertion.subject.casefold()]=subject; ctx.store.put_node(subject,"entity")
                    assertion_edge=RelationRecord(id=stable_identifier("worldgraph.has_assertion",subject.id,assertion.id),subject_id=subject.id,object_id=assertion.id,participants=[subject.id,assertion.id],participant_roles={subject.id:"subject",assertion.id:"assertion"},predicate="has_assertion",semantic={"domain":domain},epistemic_status=assertion.epistemic_status,uncertainty=assertion.uncertainty,context={"source_assertion":True},provenance_ids=[source.id],evidence_ids=assertion.evidence_ids)
                    ctx.store.put_edge(assertion_edge); created_relations.append(assertion_edge)
                    if assertion.predicate=="occurred_in_year":
                        year=str(assertion.object_value); year_entity=EntityRecord(id=stable_identifier("worldgraph.time_entity",domain,year),label=year,entity_type="year_candidate",domain=domain,confidence=0.7,context={"temporal_reference":True},provenance_ids=[source.id]); ctx.store.put_node(year_entity,"entity")
                        chronology=RelationRecord(id=stable_identifier("worldgraph.event_time",assertion.id,year_entity.id),subject_id=subject.id,object_id=year_entity.id,participants=[subject.id,year_entity.id],participant_roles={subject.id:"event_or_subject",year_entity.id:"time_reference"},predicate="OCCURS_AT",temporal={"interval":[year,year]},epistemic_status="asserted_in_source",uncertainty=assertion.uncertainty,context={"assertion_id":assertion.id,"chronology_candidate":True},provenance_ids=[source.id],evidence_ids=assertion.evidence_ids); ctx.store.put_edge(chronology); created_relations.append(chronology)
                for observation in comprehension.observations: ctx.store.put_node(observation,"observation")
                records.extend([source.model_dump(),knowledge.model_dump(),*[x.model_dump() for x in comprehension.segment_summaries or []],*native_summary_records,*native_candidate_records,*[x.model_dump() for x in entities],*[x.model_dump() for x in concepts],*[x.model_dump() for x in methods],*[x.model_dump() for x in relations],*[x.model_dump() for x in hypotheses],*[x.model_dump() for x in phenomena],*[x.model_dump() for x in comprehension.assertions],*[x.model_dump() for x in comprehension.observations],*[x.model_dump() for x in visual_entities],*[x.model_dump() for x in visual_observations],*[x.model_dump() for x in visual_relations],*[x["record"] for x in interpreted_records]])
                records.extend((schema_interpretation or {}).get("origins",[]))
                if schema_interpretation: records.append(schema_interpretation["result"])
                evidence.extend(_record_dump(item) for item in interpreted_evidence)
                evidence.extend(x.model_dump() for x in [*proofs,*visual_evidence]); provenance.append(prov.model_dump())
                if visual: provenance.append(visual["provenance"].model_dump())
                graph_record_groups=(
                    ("source",[source.model_dump()]),
                    ("knowledge",[_record_dump(x) for x in [knowledge,*(comprehension.segment_summaries or []),*native_summary_records,*interpreted_knowledge,*[x for x in native_candidate_records if ctx.store.node_kind(x.get("id",""))=="knowledge"]]]),
                    ("entity",[_record_dump(x) for x in [*entities,*visual_entities,*interpreted_entities]]),
                    ("concept",[x.model_dump() for x in concepts]+[x for x in native_candidate_records if ctx.store.node_kind(x.get("id",""))=="concept"]),
                    ("method",[x.model_dump() for x in methods]+[x for x in native_candidate_records if ctx.store.node_kind(x.get("id",""))=="method"]),
                    ("assertion",[_record_dump(x) for x in [*comprehension.assertions,*interpreted_assertions]]),
                    ("hypothesis",[x.model_dump() for x in hypotheses]),
                    ("phenomenon",[x.model_dump() for x in phenomena]),
                    ("observation",[_record_dump(x) for x in [*comprehension.observations,*visual_observations,*interpreted_observations]]),
                    ("evidence",[_record_dump(x) for x in [*proofs,*visual_evidence,*interpreted_evidence]]),
                    ("relation",[x.model_dump() for x in created_relations]),
                )
                graph_changes.extend({"id":item.get("id"),"kind":kind} for kind,items in graph_record_groups for item in items)
                if source_kind=="url": ctx.store.record_path(content.url.split('/')[2],"success",min(1.0,0.3+0.1*len(comprehension.assertions)),{"source_id":source.id,"domain":domain,"strategy":"https_get","verification":"unverified","results":{"assertions":len(comprehension.assertions),"concepts":len(concepts),"methods":len(methods)}})
                ctx.store.save_event("source.acquired",{"source_id":source.id,"uri":source.uri,"hash":source.content_hash,"domain":domain,"status":source.status,"original_content_retained":False})
                limitations.extend(["Source content was processed transiently and not retained.","Extraction produces candidates and does not establish truth."])
                limitations.extend(native_comprehension.get("limitations",[]))
                if native_comprehension.get("summary_id"):
                    graph_changes.append({"id":native_comprehension["summary_id"],"kind":"knowledge_summary","status":native_comprehension.get("status")})
                if semantic_summary_id:
                    graph_changes.append({"id":semantic_summary_id,"kind":"knowledge_summary","status":semantic_result.get("status","partial")})
                for native_id in native_comprehension.get("native_enrichment_ids",[]):
                    if ctx.store.get_node(native_id): graph_changes.append({"id":native_id,"kind":ctx.store.node_kind(native_id),"status":"persisted_native_enrichment"})
                if content.media_type.startswith("image/"):
                    if visual: limitations.append("Image object labels and OCR are local-model candidates with normalized regions; geometry-derived spatial relations are candidates, not verified semantics.")
                    elif visual_error: limitations.append(f"Local visual perception failed ({visual_error}); only technical image statistics were retained.")
                    else: limitations.append("Only image format, dimensions and color statistics were extracted; enable a locally installed Ollama vision model for object/OCR candidates.")
                if content.media_type=="application/pdf": limitations.append("PDF extraction reads text layer only; scanned pages require OCR, which is not configured.")
                if content.media_type=="application/pdf" and content.metadata and content.metadata.get("text_page_count",0)<content.metadata.get("page_count",0): limitations.append("Some PDF pages had no extractable text; book coverage is partial and page-indexed.")
                limitations.extend(content.extraction_limits or [])
                if prov.details.get("model_state")=="disabled": limitations.append("Local semantic model is disabled; deterministic candidate extraction was used.")
                elif str(prov.details.get("model_state","")).startswith("fallback:"): limitations.append("Local model was unavailable or returned invalid data; deterministic candidates were retained.")
                coverage=prov.details.get("input_coverage",{})
                if coverage.get("truncated"):
                    limitations.append("Comprehension input was bounded; uncovered content requires a follow-up acquisition or smaller source set.")
                    open_questions.append("Review remaining source content beyond the configured comprehension limits.")
                model_coverage=prov.details.get("model_coverage",{})
                if model_coverage.get("truncated"):
                    limitations.append("The local model processed only the first bounded portion of the source; deterministic processing limits still apply.")
        auto_confront=request.context.get("confront_sources",(len(request.source_urls)+len(request.source_files))>1)
        if auto_confront:
            request_source_ids={item.get("id") for item in records if item.get("uri") and item.get("allowed") and item.get("status")=="retrieved"}
            if request_source_ids:
                assertion_rows=ctx.store.db.execute("SELECT payload FROM nodes WHERE kind='assertion' ORDER BY updated_at DESC LIMIT 2000").fetchall()
                incoming=[]; comparison_keys=set()
                for row in assertion_rows:
                    assertion=json.loads(row[0]);
                    source_ids=set(assertion.get("provenance_ids",[]))
                    for evidence_id in assertion.get("evidence_ids",[]):
                        evidence_record=ctx.store.get_node(evidence_id)
                        if evidence_record: source_ids.add(evidence_record.get("source_id"))
                    if source_ids & request_source_ids:
                        incoming.append(assertion); comparison_keys.add(_assertion_key(assertion))
                assertion_ids=[item["id"] for item in incoming[:100]]
                if comparison_keys and len(assertion_ids)<100:
                    incoming_ids=set(assertion_ids)
                    for row in assertion_rows:
                        assertion=json.loads(row[0])
                        if assertion.get("id") not in incoming_ids and _assertion_key(assertion) in comparison_keys:
                            assertion_ids.append(assertion["id"]); incoming_ids.add(assertion["id"])
                            if len(assertion_ids)>=100: break
                if len(assertion_ids)>1:
                    confrontation=engine.registry.invoke("verification.confront_sources",ctx,{"assertion_ids":assertion_ids})
                    source_confrontations=confrontation["comparisons"]
                    graph_changes.extend({"id":item.get("relation_id"),"kind":"relation","status":item["classification"]} for item in source_confrontations if item.get("relation_id"))
                    open_questions.extend([f"Review source confrontation {item['relation_id']} ({item['classification']})" for item in source_confrontations if item.get("review_request_id")])
        if source_confrontations:
            limitations.append("Multisource comparisons are candidate classifications; source independence and truth are not automatically established.")
        evidence_ids={eid for item in records for eid in item.get("evidence_ids",[])}
        provenance_ids={pid for item in records for pid in item.get("provenance_ids",[])}
        evidence_seen={item.get("id") for item in evidence}; provenance_seen={item.get("id") for item in provenance}
        for item_id in evidence_ids-evidence_seen:
            item=ctx.store.get_node(item_id)
            if item: evidence.append(item)
        for item_id in provenance_ids-provenance_seen:
            item=ctx.store.get_node(item_id)
            if item: provenance.append(item)
        if not records: limitations.append("No matching graph records. Empty graph does not imply the queried fact is false.")
        if contradictions: limitations.append("Structured assertion conflicts are candidates only; no knowledge was deleted or automatically resolved.")
        review_request_id=next((item.get("review_request_id") for item in contradictions if item.get("review_request_id")),None) or next((item.get("review_request_id") for item in source_confrontations if item.get("review_request_id")),None)
        if review_request_id: limitations.append("A pending human review request was created; both assertions remain in the graph.")
        answer="\n".join(f"[{r.get('epistemic_status','record')}] {r.get('label',r.get('subject',''))}: {r.get('content',r.get('definition',r.get('object_value','')))}" for r in records[:10]) or "No matching knowledge is currently stored."
        synthesis=None
        if request.mode in {"synthesize","understand","research","explore"}:
            if request.mode=="explore":
                exploration=engine.registry.invoke("exploration.propose",ctx,{"question":request.query,"domain":request.context.get("domain","unknown"),"open_questions":request.context.get("open_questions",[]),"limit":request.context.get("source_limit",3)})
                open_questions=exploration["open_questions"]; ctx.store.save_event("exploration.proposed",exploration)
            synthesis=engine.registry.invoke("synthesis.build",ctx,{"records":records,"level":request.context.get("level","S2" if request.mode in {"understand","research"} else "S1"),"contradictions":contradictions,"source_confrontations":source_confrontations,"open_questions":open_questions})
            for candidate in synthesis.get("sections",{}).get("cross_domain_candidates",[]):
                relation_id=candidate.get("relation_id")
                if relation_id: graph_changes.append({"id":relation_id,"kind":"relation","status":"candidate_transfer"})
            if not open_questions: open_questions=list(synthesis.get("open_questions",[]))
            if request.mode=="explore": synthesis["exploration"]=exploration
            answer=json.dumps(synthesis,ensure_ascii=False)
        elif request.mode=="search":
            answer=f"Found {len(records)} matching graph record(s)."
        path_id=None
        if request.mode in {"understand","research","explore"}:
            path=engine.registry.invoke("exploration.record",ctx,{"question":request.query,"domain":request.context.get("domain","unknown"),"source_ids":[source.get("id") for source in records if source.get("uri") and source.get("id")],"provenance_ids":[item.get("id") for item in provenance if item.get("id")],"strategies":["canonical_graph_search",*( ["allowlisted_https"] if request.source_urls else []),*( ["authorized_local_file"] if request.source_files else [])],"results":[{"record_count":len(records),"assertion_count":sum("subject" in item and "predicate" in item for item in records),"contradiction_count":len(contradictions)}],"dead_ends":[],"relevant_sources":[item.get("uri") for item in records if item.get("uri")],"open_questions":open_questions})
            path_id=path["id"]
        return WorldGraphResponse(request_id=request.request_id,status="ok",answer=answer,records=records,evidence=evidence,provenance=provenance,synthesis=synthesis,limitations=list(dict.fromkeys(limitations)),contradictions=contradictions,open_questions=open_questions,graph_changes=graph_changes,review_required=review_request_id is not None,journey={"mode":request.mode,"runtime":"central","graph":"shared_sqlite","memory_adapter":memory_result.adapter,"memory_records_recalled":len(memory_result.items),"summary_records_retrieved":len(summary_retrieval.get("items",[])),"reuse_before_acquisition":True,"reused_record_ids":sorted(item for item in reused_ids if item)[:250],"reused_counts":reused_kinds,"reused_source_ids":reused_sources,"reused_source_age_days":source_age_days,"new_acquisition_count":len(acquired_source_ids),"new_acquisition_source_ids":acquired_source_ids,"sources_consulted":len([item for item in records if item.get("uri")]),"source_confrontation_count":len(source_confrontations),"source_confrontations":source_confrontations,"epistemic_policy":"candidate_is_not_verified","review_request_id":review_request_id,"path_id":path_id})
    registry.register(CapabilityDescriptor(name="world.query",description="Search graph and optionally acquire allowlisted sources",inputs=["WorldGraphRequest"],outputs=["WorldGraphResponse"]),query)

    def add_knowledge(ctx,payload):
        record=KnowledgeRecord(**payload); ctx.store.put_node(record,"knowledge"); return record.model_dump()
    registry.register(CapabilityDescriptor(name="knowledge.add",description="Persist a versioned knowledge candidate"),add_knowledge)
    def add_assertion(ctx,payload):
        assertion=AssertionRecord(**payload)
        if assertion.epistemic_status=="formally_proven": raise ValueError("No formal proof verifier is configured; formally_proven cannot be assigned")
        if assertion.epistemic_status in {"verified","corroborated"} and (not assertion.evidence_ids or any(ctx.store.node_kind(eid)!="evidence" for eid in assertion.evidence_ids)):
            raise ValueError("Verified or corroborated assertions require persisted evidence record IDs")
        ctx.store.put_node(assertion,"assertion")
        ctx.store.save_event("assertion.added",{"assertion_id":assertion.id,"epistemic_status":assertion.epistemic_status,"provenance_ids":assertion.provenance_ids})
        findings=[]
        for row in ctx.store.db.execute("SELECT payload FROM nodes WHERE kind='assertion' AND id<>? ORDER BY updated_at DESC LIMIT 1000",(assertion.id,)).fetchall():
            previous=json.loads(row[0]); finding=_compare_and_record(ctx,previous,assertion.model_dump())
            if finding["status"]!="insufficient_information" and finding["status"]!="agreement_candidate": findings.append(finding)
        return {**assertion.model_dump(),"comparisons":findings}
    registry.register(CapabilityDescriptor(name="assertion.add",description="Persist a structured claim without automatic promotion"),add_assertion)
    def search(ctx,payload): return ctx.store.search(payload["query"],payload.get("limit",20),kinds=payload.get("kinds"),domain=payload.get("domain"),statuses=payload.get("statuses"))
    registry.register(CapabilityDescriptor(name="graph.search",description="Search persisted graph nodes"),search)
    def graph_records(ctx,payload):
        kind=payload["kind"]; limit=max(0,min(int(payload.get("limit",100)),1000))
        if kind=="relation": rows=ctx.store.db.execute("SELECT payload FROM edges ORDER BY rowid DESC LIMIT ?",(limit,)).fetchall()
        else:
            if kind not in {"knowledge","entity","concept","method","evidence","provenance","source","memory","assertion","observation","phenomenon","path"}: raise ValueError(f"Unsupported record kind: {kind}")
            rows=ctx.store.db.execute("SELECT payload FROM nodes WHERE kind=? ORDER BY updated_at DESC LIMIT ?",(kind,limit)).fetchall()
        return [json.loads(row[0]) for row in rows]
    registry.register(CapabilityDescriptor(name="graph.records",description="Read typed records from the canonical graph"),graph_records)
    def relation_search(ctx,payload): return ctx.store.search_relations(**payload)
    registry.register(CapabilityDescriptor(name="graph.relations.search",description="Query typed, temporal, spatial and symbolic graph relations"),relation_search)
    def traverse(ctx,payload): return ctx.store.traverse(payload["node_id"],payload.get("depth",1))
    registry.register(CapabilityDescriptor(name="graph.traverse",description="Traverse typed multidimensional relations"),traverse)
    def revise(ctx,payload):
        before=ctx.store.get_node(payload["record_id"])
        record_kind=ctx.store.node_kind(payload["record_id"]) if before is not None else None
        if before is None:
            before=ctx.store.get_relation(payload["record_id"]); record_kind="relation" if before is not None else None
        if before is None: raise ValueError("Cannot revise unknown record")
        updated=dict(before); updated.update(payload["changes"]); updated["id"]=before["id"]
        target_status=updated.get("epistemic_status")
        if target_status=="formally_proven": raise ValueError("No formal proof verifier is configured; formally_proven cannot be assigned")
        if target_status in {"verified","corroborated"} and (not payload.get("actor") or not updated.get("evidence_ids")):
            raise ValueError("Promotion requires an explicit actor and evidence_ids")
        if target_status in {"verified","corroborated"} and any(ctx.store.node_kind(eid)!="evidence" for eid in updated.get("evidence_ids",[])):
            raise ValueError("Promotion evidence_ids must reference persisted evidence records")
        revision=RevisionRecord(record_id=before["id"],previous=before,revised=updated,reason=payload["reason"],actor=payload.get("actor","human"))
        ctx.store.save_revision(revision)
        if record_kind=="relation":
            from .contracts import RelationRecord
            ctx.store.put_edge(RelationRecord(**updated))
        else: ctx.store.put_node(updated,record_kind or "knowledge")
        return revision.model_dump()
    registry.register(CapabilityDescriptor(name="graph.revise",description="Revise while preserving historical version"),revise)
    def revision_history(ctx,payload):
        record_id=str(payload.get("record_id","")).strip()
        if not record_id: raise ValueError("record_id is required")
        if ctx.store.get_node(record_id) is None and ctx.store.get_relation(record_id) is None: raise ValueError("Unknown record_id")
        return {"record_id":record_id,"revisions":ctx.store.revisions(record_id,payload.get("limit",100))}
    registry.register(CapabilityDescriptor(name="graph.revision_history",description="Read persisted revision records without changing the graph",inputs=["record_id","limit"],outputs=["revision history"]),revision_history)
    def propose_revision(ctx,payload):
        record_id=payload.get("record_id"); before=ctx.store.get_node(record_id)
        if before is None or ctx.store.node_kind(record_id)!="assertion": raise ValueError("Revision proposal requires an existing assertion record")
        reason=str(payload.get("reason","")).strip(); changes=payload.get("changes")
        if not reason or not isinstance(changes,dict) or not changes: raise ValueError("reason and non-empty changes are required")
        evidence_ids=payload.get("evidence_ids",[])
        if not isinstance(evidence_ids,list) or not evidence_ids or any(ctx.store.node_kind(value)!="evidence" for value in evidence_ids): raise ValueError("Revision proposal requires persisted evidence record IDs")
        from .contracts import AssertionRecord
        new_evidence=[ctx.store.get_node(value) for value in evidence_ids]
        if any(item.get("claim_id")!=record_id or item.get("stance") not in {"supports","confirms","asserted_in_source","candidate"} or not item.get("source_id") for item in new_evidence): raise ValueError("Revision evidence must be source-linked and scoped to the prior assertion with a supporting/candidate stance")
        candidate=dict(before); candidate.update(changes); candidate["id"]=identifier(); candidate["epistemic_status"]="revision_candidate"; candidate["evidence_ids"]=list(dict.fromkeys([*before.get("evidence_ids",[]),*evidence_ids])); candidate["provenance_ids"]=list(dict.fromkeys([*before.get("provenance_ids",[]),*[item["source_id"] for item in new_evidence]]))
        if "source_excerpt" not in changes:
            excerpts=[str(item.get("excerpt","")).strip()[:500] for item in new_evidence if str(item.get("excerpt","")).strip()]
            if excerpts: candidate["source_excerpt"]=excerpts[0]
        if "location" not in changes:
            locator=next((item.get("locator") for item in new_evidence if item.get("locator")),"")
            candidate["location"]={"source_id":new_evidence[0]["source_id"],"locator":locator}
        candidate["context"]={**before.get("context",{}),"revision_candidate_for":record_id,"revision_reason":reason,"automatic_application":False,"evidence_value_match":all(item.get("object_value") is None or item.get("object_value")==candidate.get("object_value") for item in new_evidence)}
        candidate_record=AssertionRecord(**candidate)
        revision=RevisionRecord(record_id=record_id,previous=before,revised=candidate_record.model_dump(),reason=reason,actor=str(payload.get("actor") or "worldgraph_revision_candidate"))
        ctx.store.save_revision(revision); ctx.store.put_node(candidate_record,"assertion")
        relation=RelationRecord(id=stable_identifier("worldgraph.revision_candidate",record_id,candidate_record.id),subject_id=record_id,object_id=candidate_record.id,participants=[record_id,candidate_record.id],predicate="REVISION_PROPOSES",semantic={"revision_id":revision.id,"reason":reason},epistemic_status="candidate",uncertainty=float(candidate_record.uncertainty),provenance_ids=list(dict.fromkeys([*before.get("provenance_ids",[]),*candidate_record.provenance_ids])),evidence_ids=candidate_record.evidence_ids,context={"automatic_application":False,"previous_preserved":True})
        ctx.store.put_edge(relation); ctx.store.save_event("assertion.revision_proposed",{"revision_id":revision.id,"record_id":record_id,"candidate_id":candidate_record.id,"reason":reason})
        return {"revision":revision.model_dump(),"candidate":candidate_record.model_dump(),"relation_id":relation.id,"applied":False}
    registry.register(CapabilityDescriptor(name="verification.propose_revision",description="Persist a provenance-backed assertion revision candidate without replacing its predecessor",inputs=["record_id","changes","reason","evidence_ids"],outputs=["RevisionRecord","revision candidate"]),propose_revision)
    def review(ctx,payload):
        request=HumanReviewRequest(**payload); ctx.store.save_review(request); ctx.store.save_event("human_review.requested",request.model_dump()); return request.model_dump()
    registry.register(CapabilityDescriptor(name="human.review",description="Persist an explicit human review request"),review)
    def respond_review(ctx,payload):
        before=ctx.store.get_review(payload["id"])
        if before is None: raise ValueError("Unknown human review request")
        if before["status"]!="pending": raise ValueError("Human review request is not pending")
        if str(payload["decision"]) not in before.get("options",[]): raise ValueError("Decision must match one of the recorded review options")
        updated=dict(before,status="answered",decision=str(payload["decision"]),answered_at=utc_now())
        if updated["decision"]=="request_revision_after_review": updated["follow_up"]="Submit an explicit graph.revise request with actor, reason and evidence references; no automatic change was applied."
        ctx.store.save_review(updated); ctx.store.save_event("human_review.answered",{"previous":before,"updated":updated,"note":payload.get("note","")}); return updated
    registry.register(CapabilityDescriptor(name="human.review.respond",description="Record a human decision while retaining request history"),respond_review)
    def contradictions(ctx,payload):
        """Detect only explicit opposing evidence stances on the same claim id."""
        by_claim={}
        for item in payload.get("evidence",[]): by_claim.setdefault(item.get("claim_id",""),[]).append(item)
        findings=[]
        opposites=({"supports","contradicts"},{"confirms","refutes"})
        for claim_id,items in by_claim.items():
            stances={item.get("stance") for item in items}
            if any(pair<=stances for pair in opposites):
                findings.append({"claim_id":claim_id,"evidence_ids":[item.get("id") for item in items],"status":"contradiction_candidate","resolution":"human_review_required"})
        return {"findings":findings,"limitations":["Only explicit opposing stances attached to the same claim identifier are compared; semantic contradiction detection is not implemented."]}
    registry.register(CapabilityDescriptor(name="verification.contradictions",description="Find explicit opposing evidence stances for one claim"),contradictions)
    def compare_claims(ctx,payload):
        left=payload.get("left") or ctx.store.get_node(payload.get("left_id","")); right=payload.get("right") or ctx.store.get_node(payload.get("right_id",""))
        if not isinstance(left,dict) or not isinstance(right,dict): raise ValueError("two assertion records or stored assertion IDs are required")
        return _compare_and_record(ctx,left,right)
    registry.register(CapabilityDescriptor(name="verification.compare_assertions",description="Compare structured assertions by subject, value, units, period, context and conditions"),compare_claims)
    def align_claims(ctx,payload):
        left=payload.get("left") or ctx.store.get_node(payload.get("left_id","")); right=payload.get("right") or ctx.store.get_node(payload.get("right_id",""))
        if not isinstance(left,dict) or not isinstance(right,dict): raise ValueError("two assertion records or stored assertion IDs are required")
        result=align_assertions(left,right)
        comparison=compare_assertions(left,right) if result["decision"] in {"EQUIVALENCE_CANDIDATE","PARTIAL_CORRESPONDENCE"} else None
        relation_id=None
        if left.get("id")!=right.get("id") and result["decision"] in {"EQUIVALENCE_CANDIDATE","PARTIAL_CORRESPONDENCE","ANALOGY_CANDIDATE"}:
            provenance_ids=list(dict.fromkeys([*left.get("provenance_ids",[]),*right.get("provenance_ids",[])]))
            evidence_ids=list(dict.fromkeys([*left.get("evidence_ids",[]),*right.get("evidence_ids",[])]))
            relation=RelationRecord(id=stable_identifier("worldgraph.semantic_alignment",left["id"],right["id"]),subject_id=left["id"],object_id=right["id"],participants=[left["id"],right["id"]],predicate="SEMANTIC_ALIGNMENT_CANDIDATE",semantic={"alignment":result,"comparison":comparison},epistemic_status="candidate",uncertainty=max(float(left.get("uncertainty",0.5)),float(right.get("uncertainty",0.5))),context={"automatic_merge":False,"identity_asserted":False},provenance_ids=provenance_ids,evidence_ids=evidence_ids)
            ctx.store.put_edge(relation); relation_id=relation.id
        result={**result,"comparison":comparison,"relation_id":relation_id,"automatic_merge":False}
        ctx.store.save_event("semantic.assertion_alignment",result)
        return result
    registry.register(CapabilityDescriptor(name="semantic.align_assertions",description="Align contextual assertion identities and persist only candidate relations",inputs=["left_id","right_id"],outputs=["semantic alignment candidate"]),align_claims)
    def align_concept_records(ctx,payload):
        left=payload.get("left") or ctx.store.get_node(payload.get("left_id","")); right=payload.get("right") or ctx.store.get_node(payload.get("right_id",""))
        if not isinstance(left,dict) or not isinstance(right,dict): raise ValueError("two concept records or stored concept IDs are required")
        result=align_concepts(left,right); relation_id=None
        if result["decision"] in {"EQUIVALENCE_CANDIDATE","PARTIAL_CORRESPONDENCE","ANALOGY_CANDIDATE","HIERARCHICAL_RELATION_CANDIDATE"}:
            relation=RelationRecord(id=stable_identifier("worldgraph.concept_alignment",left["id"],right["id"]),subject_id=left["id"],object_id=right["id"],participants=[left["id"],right["id"]],predicate=result["decision"],semantic=result,epistemic_status="candidate",uncertainty=0.6,context={"automatic_merge":False,"identity_asserted":False},provenance_ids=result["provenance_ids"])
            ctx.store.put_edge(relation); relation_id=relation.id
        return {**result,"relation_id":relation_id}
    registry.register(CapabilityDescriptor(name="semantic.align_concepts",description="Align contextual concepts without merging records",inputs=["left_id","right_id"],outputs=["candidate concept relation"]),align_concept_records)
    def confront_sources(ctx,payload):
        assertion_ids=payload.get("assertion_ids",[])
        if not isinstance(assertion_ids,list) or len(assertion_ids)>100: raise ValueError("assertion_ids must be an array of at most 100 IDs")
        assertions=[]
        for assertion_id in dict.fromkeys(assertion_ids):
            if not isinstance(assertion_id,str) or ctx.store.node_kind(assertion_id)!="assertion": raise ValueError(f"Not a persisted assertion record: {assertion_id!r}")
            assertions.append(ctx.store.get_node(assertion_id))
        results=[]; skipped_not_comparable=0; skipped_same_source=0
        for index,left in enumerate(assertions):
            for right in assertions[index+1:]:
                if set(assertion_source_ids(ctx.store,left)) & set(assertion_source_ids(ctx.store,right)):
                    skipped_same_source+=1; continue
                if _assertion_key(left)!=_assertion_key(right) and len(assertions)>2:
                    skipped_not_comparable+=1; continue
                result=confront_pair(ctx.store,left,right)
                if result["classification"]=="CONTRADICTION_CANDIDATE":
                    review=HumanReviewRequest(question="Review source assertions flagged as a contradiction candidate?",options=["retain_both","request_more_context","request_revision_after_review"],evidence_ids=result["evidence_ids"])
                    ctx.store.save_review(review); result["review_request_id"]=review.id
                results.append(result)
                if len(results)>=300: break
            if len(results)>=300: break
        counts={key:sum(item["classification"]==key for item in results) for key in ("AGREEMENT_CANDIDATE","CONTRADICTION_CANDIDATE","CONTEXT_DIFFERENCE","TEMPORAL_DIFFERENCE","UNIT_DIFFERENCE","INSUFFICIENT_EVIDENCE","NOT_COMPARABLE")}
        return {"comparisons":results,"counts":counts,"skipped_not_comparable_pairs":skipped_not_comparable,"skipped_same_source_pairs":skipped_same_source,"automatic_resolution":False,"independent_truth_claimed":False,
                "status":"completed" if results else "insufficient_evidence","limitations":["Different declared provider groups only make evidence independent-candidate; they do not prove independent authorship, methods or upstream data."]}
    registry.register(CapabilityDescriptor(name="verification.confront_sources",description="Confront persisted assertions with source lineage and evidence relations",inputs=["assertion_ids"],outputs=["typed comparisons","source independence candidates","graph evidence relations"]),confront_sources)
    def compatibility(ctx,payload):
        method=payload.get("method",{}); target=payload.get("target_context",{})
        conditions=method.get("preconditions",[]); established=target.get("established_conditions",[])
        assumptions=method.get("assumptions",[]); validated=target.get("validated_assumptions",[])
        if not isinstance(conditions,list) or not isinstance(established,list) or not isinstance(assumptions,list) or not isinstance(validated,list):
            raise ValueError("method preconditions/assumptions and target established_conditions/validated_assumptions must be arrays")
        missing_conditions=[condition for condition in conditions if condition not in established]
        missing_assumptions=[assumption for assumption in assumptions if assumption not in validated]
        contradicted=[condition for condition in conditions if condition in target.get("contradicted_conditions",[])]
        source_domain=method.get("domain","unknown"); target_domain=target.get("domain","unknown")
        transfer_evidence=target.get("domain_transfer_evidence",[])
        if not isinstance(transfer_evidence,list): raise ValueError("domain_transfer_evidence must be an array of persisted evidence IDs")
        valid_transfer_evidence=[]; invalid_transfer_evidence=[]
        for evidence_id in transfer_evidence:
            evidence=ctx.store.get_node(evidence_id) if isinstance(evidence_id,str) and ctx.store.node_kind(evidence_id)=="evidence" else None
            evidence_context=evidence.get("context",{}) if evidence else {}
            if evidence and evidence.get("claim_id")==method.get("id") and evidence_context.get("target_domain")==target_domain and evidence_context.get("transfer_compatibility") is True:
                valid_transfer_evidence.append(evidence_id)
            else: invalid_transfer_evidence.append(evidence_id)
        domain_supported=source_domain==target_domain or bool(valid_transfer_evidence)
        if contradicted: status="incompatible_candidate"
        elif missing_conditions or missing_assumptions: status="insufficient_conditions"
        elif not domain_supported: status="insufficient_transfer_evidence"
        elif not conditions and not assumptions: status="insufficient_method_specification"
        else: status="compatible_candidate" if source_domain==target_domain else "conditional_transfer_candidate"
        result={"status":status,"method_id":method.get("id"),"method_domain":source_domain,"target_domain":target_domain,
                "target_context":target,"missing_conditions":missing_conditions,"missing_assumptions":missing_assumptions,
                "contradicted_conditions":contradicted,"transfer_evidence":valid_transfer_evidence,"invalid_transfer_evidence":invalid_transfer_evidence,
                "execution_authorized":False,"automatic_transfer":False,
                "limitations":["Condition matching is explicit and conservative; it does not execute the method or prove semantic/domain compatibility."]}
        ctx.store.save_event("method.transfer_screened",result)
        return result
    registry.register(CapabilityDescriptor(name="methods.compatibility",description="Screen method preconditions against an explicit target context"),compatibility)
    registry.register(CapabilityDescriptor(name="methods.evaluate_transfer",description="Evaluate method assumptions and target conditions before proposing cross-domain reuse",inputs=["method","target_context"],outputs=["conditional applicability candidate"]),compatibility)
    def select_transfer(ctx,payload):
        query=str(payload.get("query","")).strip(); target=payload.get("target_context",{})
        if not query or not isinstance(target,dict): raise ValueError("query and object target_context are required")
        limit=max(1,min(int(payload.get("limit",5)),10)); method_id=payload.get("method_id")
        candidates=[]
        if method_id:
            item=ctx.store.get_node(str(method_id))
            if not item or ctx.store.node_kind(str(method_id))!="method": raise ValueError("method_id must identify a stored method")
            candidates=[item]
        else:
            # Doctrinal archive notes are searchable, but they are not executable
            # method specifications. Keep them out of transfer screening while
            # searching beyond them for operational records in the shared graph.
            candidates=[item for item in ctx.store.search(query,limit=200,kinds=["method"]) if not item.get("context",{}).get("operational_capability_not_implied")][:limit]
        from .semantic import _jaccard, _tokens
        evaluated=[]
        for method in candidates:
            if method.get("context",{}).get("operational_capability_not_implied"):
                evaluated.append({"method_id":method["id"],"method_label":method.get("label"),"method_domain":method.get("domain"),"status":"INSUFFICIENT_EVIDENCE","reason":"Historical/doctrinal description is not an executable method specification; establish conditions and evidence before transfer.","automatic_transfer":False,"provenance_ids":method.get("provenance_ids",[])})
                continue
            if not method.get("provenance_ids"):
                evaluated.append({"method_id":method["id"],"status":"INSUFFICIENT_EVIDENCE","reason":"Method lacks source provenance.","automatic_transfer":False}); continue
            screen=compatibility(ctx,{"method":method,"target_context":target})
            if screen["status"]=="incompatible_candidate": status="TRANSFER_INCOMPATIBLE"
            elif screen["status"] in {"insufficient_conditions"} and (screen["missing_conditions"] or screen["missing_assumptions"]): status="TRANSFER_PARTIALLY_COMPATIBLE"
            elif screen["status"] in {"compatible_candidate","conditional_transfer_candidate"}: status="TRANSFER_CANDIDATE_COMPATIBLE"
            else: status="INSUFFICIENT_EVIDENCE"
            description=" ".join([str(method.get("label","")),*map(str,method.get("steps",[])),*map(str,method.get("preconditions",[])),*map(str,method.get("assumptions",[]))])
            relevance=round(_jaccard(_tokens(query),_tokens(description)),4)
            target_domain=str(target.get("domain","unknown")); target_id=stable_identifier("worldgraph.method_transfer_target",query,target_domain,json.dumps(target,sort_keys=True,ensure_ascii=False,default=str))
            if status!="INSUFFICIENT_EVIDENCE":
                target_record=KnowledgeRecord(id=target_id,label="Method transfer target: "+query[:120],content="User-supplied target conditions for a bounded method transfer assessment.",domain=target_domain,epistemic_status="candidate",uncertainty=0.7,record_type="method_transfer_context",context={"query":query,"target_context":target,"not_a_verified_world_claim":True})
                ctx.store.put_node(target_record,"knowledge")
                relation=RelationRecord(id=stable_identifier("worldgraph.method_transfer_assessment",method["id"],target_id,status),subject_id=method["id"],object_id=target_id,participants=[method["id"],target_id],participant_roles={method["id"]:"source_method",target_id:"target_context"},predicate=status,semantic={"screen":screen,"relevance":relevance},compatibility_conditions=[*screen.get("missing_conditions",[]),*screen.get("missing_assumptions",[])],epistemic_status="candidate",uncertainty=max(float(method.get("uncertainty",0.5)),0.4),provenance_ids=method.get("provenance_ids",[]),evidence_ids=method.get("evidence_ids",[]),context={"automatic_transfer":False,"domain_transfer_evidence":target.get("domain_transfer_evidence",[])})
                ctx.store.put_edge(relation)
            else: relation=None
            evaluated.append({"method_id":method["id"],"method_label":method.get("label"),"method_domain":method.get("domain"),"target_domain":target_domain,"status":status,"relevance":relevance,"screen":screen,"relation_id":relation.id if relation else None,"provenance_ids":method.get("provenance_ids",[]),"evidence_ids":method.get("evidence_ids",[]),"automatic_transfer":False})
        if any(item["status"]=="TRANSFER_CANDIDATE_COMPATIBLE" for item in evaluated): overall="TRANSFER_CANDIDATE_COMPATIBLE"
        elif any(item["status"]=="TRANSFER_PARTIALLY_COMPATIBLE" for item in evaluated): overall="TRANSFER_PARTIALLY_COMPATIBLE"
        elif evaluated and all(item["status"]=="TRANSFER_INCOMPATIBLE" for item in evaluated): overall="TRANSFER_INCOMPATIBLE"
        else: overall="INSUFFICIENT_EVIDENCE"
        result={"status":overall,"query":query,"target_context":target,"candidates":evaluated,"candidate_count":len(evaluated),"automatic_transfer":False,"limitations":["Lexical retrieval selects candidates; applicability is conditional and is not proof of transfer or authorization to execute."]}
        ctx.store.save_event("method.transfer_selection",result)
        return result
    registry.register(CapabilityDescriptor(name="methods.select_transfer",description="Retrieve prior methods from the shared graph and evaluate them against target-domain conditions",inputs=["query","target_context"],outputs=["contextual transfer assessment"]),select_transfer)
    def synthesize(ctx,payload):
        records=payload.get("records",[]); level=payload.get("level","S1")
        if not isinstance(records,list) or any(not isinstance(item,dict) for item in records): raise ValueError("records must be a list of typed record objects")
        if level not in {"S1","S2","S3"}: raise ValueError("level must be S1, S2 or S3")
        caps={"S1":12,"S2":80,"S3":120}; available_count=len(records); records,category_counts=_balanced_synthesis_records(records,caps[level])
        entries=[]; ideas=[]; assertions=[]; observations=[]; methods=[]; hypotheses=[]; phenomena=[]; relations=[]; segment_summaries=[]; domains=set(); labels={}
        for item in records:
            kind=item.get("record_type","")
            description=item.get("content",item.get("definition",item.get("object_value",item.get("attributes",item.get("steps",[])))))
            if isinstance(description,str): description=description[:500 if level=="S1" else 2000 if level=="S2" else 3000]
            entry={"record_id":item.get("id"),"label":item.get("label",item.get("subject",item.get("title",item.get("uri","")))),"status":item.get("epistemic_status","candidate"),"provenance_ids":item.get("provenance_ids",[]),"evidence_ids":item.get("evidence_ids",[]),"description":description,"domain":item.get("domain","unknown"),"context":item.get("context",{})}
            entries.append(entry)
            if item.get("context",{}).get("segment_locator"):
                segment_summaries.append(entry)
            if entry["domain"] not in {"unknown",""}: domains.add(entry["domain"])
            if "subject" in item and "predicate" in item: assertions.append(entry)
            elif kind in {"observation"} or item.get("epistemic_status")=="observed": observations.append(entry)
            elif kind=="phenomenon" or kind=="phenomenon_candidate": phenomena.append(entry)
            elif kind=="hypothesis" or str(item.get("epistemic_status","")).startswith("hypothesis"): hypotheses.append(entry)
            elif kind=="method" or "steps" in item: methods.append(entry)
            elif kind in {"relation"} or "subject_id" in item and "object_id" in item: relations.append(entry)
            else: ideas.append(entry)
            label=" ".join(str(entry["label"]).casefold().split())
            if label and entry["domain"] not in {"unknown",""}: labels.setdefault(label,[]).append(entry)
        cross_domain=[]; comparable=[]; comparisons=0
        if level=="S3" and len(domains)>=2:
            comparable=[item for item in records if item.get("id") and item.get("domain") not in {"unknown",""} and (item.get("definition") or item.get("steps"))]
            for index,left in enumerate(comparable):
                for right in comparable[index+1:]:
                    if left.get("domain")==right.get("domain"): continue
                    if comparisons>=500: break
                    comparisons+=1
                    result=_cross_domain_candidate(ctx,left,right)
                    if result["decision"]!="refused_unjustified" or result.get("components",{}).get("label_overlap",0)>0:
                        cross_domain.append(result)
                if comparisons>=500: break
        if level=="S3" and len(domains)<2: limits=["S3 requires evidence from at least two identified domains; no cross-domain relation was inferred."]
        else: limits=[]
        if level=="S3" and len(comparable)>=2 and comparisons>=500: limits.append("Cross-domain comparison was bounded at 500 pairs; omitted pairs require another scoped request.")
        if level=="S3" and any(item["decision"]=="refused_unjustified" for item in cross_domain): limits.append("Name/context overlaps without definition or structural support remain refused comparisons and create no transfer edge.")
        if not records: limits.append("No records were available; synthesis contains no world claims.")
        raw_questions=payload.get("open_questions",[])
        if not isinstance(raw_questions,list): raise ValueError("open_questions must be a list")
        open_questions=[str(item)[:500] for item in raw_questions[:40] if isinstance(item,str) and item.strip()]
        if not open_questions and not assertions and not observations: open_questions.append("No structured source assertions or observations are available for this request.")
        claims=[]; model_state="disabled"
        client=ctx.metadata.get("semantic_model_client")
        if client is not None and not (level=="S3" and len(domains)<2):
            try:
                candidate=client.synthesize(records,level)
                allowed_ids={str(item.get("id")) for item in records if item.get("id")}
                claims=[]
                for claim in candidate.get("claims",[]):
                    refs=claim.get("record_ids",[]) if isinstance(claim,dict) else []
                    if isinstance(claim,dict) and isinstance(claim.get("text"),str) and isinstance(refs,list) and refs and all(isinstance(ref,str) and ref in allowed_ids for ref in refs):
                        claims.append({**claim,"record_ids":list(dict.fromkeys(refs)),"epistemic_status":"candidate_synthesis"})
                if candidate.get("claims") and len(claims)<len(candidate["claims"]): limits.append("Some model synthesis candidates were discarded because their citations did not match supplied records.")
                limits.extend(candidate.get("limitations",[])); model_state=f"used:{client.model}"
            except Exception as exc:
                limits.append(f"Optional synthesis model unavailable; deterministic sections retained ({type(exc).__name__}).")
                model_state=f"fallback:{type(exc).__name__}"
        all_refs={ref for item in records for ref in [*(item.get("provenance_ids",[]) if isinstance(item.get("provenance_ids",[]),list) else []),*(item.get("evidence_ids",[]) if isinstance(item.get("evidence_ids",[]),list) else [])] if isinstance(ref,str) and ref}
        for comparison in payload.get("source_confrontations",[]):
            all_refs.update(ref for ref in [*comparison.get("source_ids",[]),*comparison.get("evidence_ids",[])] if isinstance(ref,str) and ref)
        source_items=[item for item in records if item.get("uri")]
        hierarchy_groups={}
        for item in segment_summaries:
            source_id=(item.get("provenance_ids") or [None])[0]
            if source_id: hierarchy_groups.setdefault(source_id,[]).append(item)
        hierarchy=[{"source_id":source_id,"segment_count":len(items),"segments":sorted(items,key=lambda row:str(row.get("context",{}).get("segment_locator")))[:100],"coverage_status":"partial" if available_count>caps[level] else "processed_segments"} for source_id,items in hierarchy_groups.items()]
        page_total=sum(int(item.get("metadata",{}).get("page_count",0) or 0) for item in source_items)
        text_page_total=sum(int(item.get("metadata",{}).get("text_page_count",0) or 0) for item in source_items)
        input_coverages=[item.get("context",{}).get("input_coverage") for item in records if item.get("context",{}).get("input_coverage")]
        coverage={"records_available":available_count,"records_considered":len(records),"category_counts_available":category_counts,"domains":sorted(domains),"truncated":available_count>caps[level],"source_count":len(source_items),"source_formats":sorted({item.get("media_type","unknown") for item in source_items}),"pdf_pages_total":page_total,"pdf_text_pages_total":text_page_total,"segment_summaries_available":sum(bool(item.get("context",{}).get("segment_locator")) for item in payload.get("records",[])),"source_processing":input_coverages}
        result={"schema_version":"1.0","level":level,"status":"candidate_synthesis","coverage":coverage,"hierarchy":{"source_segments":hierarchy,"method":"bounded segment representations grouped by source provenance","complete_source_understanding":False},"sections":{"ideas_and_concepts":ideas,"phenomena":phenomena,"source_assertions_not_verified":assertions,"observations":observations,"methods":methods,"hypotheses":hypotheses,"relations":relations,"segment_summaries":segment_summaries,"cross_domain_candidates":cross_domain,"contradictions":payload.get("contradictions",[]),"source_confrontations":payload.get("source_confrontations",[])},"claims":claims,"open_questions":open_questions,"model_state":model_state,"references":sorted(all_refs),"limitations":limits+["Synthesis organizes supplied representations only; source assertions are not independently verified, and model claims are retained only when they cite supplied record IDs."]}
        ctx.store.save_event("synthesis.created",result); return result
    registry.register(CapabilityDescriptor(name="synthesis.build",description="Build provenance-linked descriptive or structural candidate synthesis"),synthesize)
    def transverse(ctx,payload):
        rows=ctx.store.db.execute("SELECT kind,payload FROM nodes WHERE kind IN ('concept','method') ORDER BY updated_at DESC, rowid DESC LIMIT 2000").fetchall()
        items=[json.loads(row["payload"]) for row in reversed(rows)]
        output=[]; compared=0
        for index,left in enumerate(items):
            for right in items[index+1:]:
                if left.get("domain")==right.get("domain") or left.get("domain") in {None,"unknown"} or right.get("domain") in {None,"unknown"}: continue
                if compared>=500: break
                compared+=1
                result=_cross_domain_candidate(ctx,left,right)
                if result["decision"]!="refused_unjustified" or result.get("components",{}).get("label_overlap",0)>0 or result.get("components",{}).get("context_overlap",0)>0:
                    output.append(result)
            if compared>=500: break
        ctx.store.save_event("exploration.transversal_candidates",{"comparisons":compared,"count":len(output),"relation_ids":[item["relation_id"] for item in output if item.get("relation_id")]})
        return {"comparisons":output,"candidate_count":sum(item["decision"]=="candidate_transfer" for item in output),"refused_count":sum(item["decision"]=="refused_unjustified" for item in output),"status":"contextual_candidate_comparisons","truncated":compared>=500,"limitations":["Lexical/context scoring is a deterministic screening step, not semantic proof. Transfer remains candidate and retains conditions/differences."]}
    registry.register(CapabilityDescriptor(name="exploration.transversal",description="Compare cross-domain concept and method contexts and create only justified candidate links"),transverse)
    def compare_concepts(ctx,payload):
        left=ctx.store.get_node(payload.get("left_id","")); right=ctx.store.get_node(payload.get("right_id",""))
        if not left or not right or ctx.store.node_kind(left["id"])!="concept" or ctx.store.node_kind(right["id"])!="concept":
            raise ValueError("left_id and right_id must identify stored concept records")
        if left["id"]==right["id"]: raise ValueError("a concept cannot be compared to itself")
        if left.get("label","").casefold().strip()==right.get("label","").casefold().strip():
            from .semantic import _tokens, _jaccard
            overlap=_jaccard(_tokens(left.get("definition")),_tokens(right.get("definition")))
            result={"decision":"distinct_sense_candidate" if overlap<0.25 else "same_label_context_comparison","definition_overlap":round(overlap,4),"identity_asserted":False,"automatic_merge":False,"left_context":left.get("context",{}),"right_context":right.get("context",{}),"domains":[left.get("domain"),right.get("domain")],"reason":"Same label with weak contextual-definition overlap; preserve as distinct senses." if overlap<0.25 else "Same label has overlapping definitions; retain both until evidence supports contextual reconciliation."}
            if result["decision"]=="distinct_sense_candidate":
                edge=RelationRecord(subject_id=left["id"],object_id=right["id"],participants=[left["id"],right["id"]],predicate="DISTINCT_SENSE_CANDIDATE",semantic={"definition_overlap":result["definition_overlap"]},epistemic_status="candidate",uncertainty=0.25,provenance_ids=list(dict.fromkeys([*left.get("provenance_ids",[]),*right.get("provenance_ids",[])])),context={"automatic_merge":False,"reason":result["reason"]},evidence_ids=list(dict.fromkeys([*left.get("evidence_ids",[]),*right.get("evidence_ids",[])])))
                ctx.store.put_edge(edge); result["relation_id"]=edge.id
            return result
        return _cross_domain_candidate(ctx,left,right)
    registry.register(CapabilityDescriptor(name="concepts.compare",description="Compare contextual concept meanings without automatic identity or merging",inputs=["left_id","right_id"],outputs=["candidate comparison"]),compare_concepts)
    def select_sources(ctx,payload):
        query=str(payload.get("query"," ")).strip(); domain=payload.get("domain")
        if not query: raise ValueError("query is required")
        learned=ctx.store.rank_paths(limit=100,domain=domain); allowlisted=ctx.metadata.get("allowed_hosts",set())
        ranked_hosts=[{**item,"eligible":item["host"] in allowlisted,"selection_basis":"observed local path utility"} for item in learned if item["host"] in allowlisted][:10]
        cached=ctx.store.search(query,limit=20,kinds=["source"],domain=domain)
        cached=[{key:item.get(key) for key in ("id","uri","title","domain","media_type","content_hash","retrieved_at","provenance_status","provider","independence_group","source_role","parent_source_ids")} for item in cached if item.get("allowed") and item.get("status")=="retrieved"]
        represented_groups={str(item.get("independence_group")) for item in cached if item.get("independence_group")}
        source_registry=ctx.metadata.get("source_registry")
        policies={item["host"]:item for item in source_registry.describe()} if source_registry else {}
        independent_options=[{"host":host,"provider":policies[host].get("provider"),"independence_group":policies[host].get("independence_group") or policies[host].get("provider"),"source_role":policies[host].get("source_role"),"independence_new_candidate":bool((policies[host].get("independence_group") or policies[host].get("provider")) and (policies[host].get("independence_group") or policies[host].get("provider")) not in represented_groups)} for host in sorted(allowlisted) if host in policies]
        independent_options.sort(key=lambda item:(not item["independence_new_candidate"],item["host"]))
        return {"query":query,"domain":domain or "unknown","cached_sources":cached,"represented_independence_groups":sorted(represented_groups),"allowlisted_provider_options":independent_options[:20],"ranked_allowlisted_hosts":ranked_hosts,"automatic_fetch":False,"selection_rule":"relevant cache first; propose a currently allowlisted declared provider group not already represented when available; a new group is only an independence candidate","limitations":["A host candidate does not grant permission to access arbitrary paths; every future URL still requires caller-approved URL and destination checks.","Different provider groups do not prove independent authorship, methods or upstream evidence."]}
    registry.register(CapabilityDescriptor(name="sources.select",description="Rank retrieved sources and explicitly allowlisted research paths without fetching",inputs=["query","domain"],outputs=["cached source candidates","allowlisted host candidates"]),select_sources)
    def record_path(ctx,payload):
        question=str(payload.get("question","" )).strip()
        if not question: raise ValueError("question is required")
        def bounded_list(key):
            value=payload.get(key,[])
            if not isinstance(value,list): raise ValueError(f"{key} must be a list")
            return value[:100]
        source_ids=list(dict.fromkeys(item for item in bounded_list("source_ids") if isinstance(item,str) and ctx.store.node_kind(item)=="source" and (ctx.store.get_node(item) or {}).get("allowed") and (ctx.store.get_node(item) or {}).get("status")=="retrieved"))
        provenance_ids=list(dict.fromkeys(item for item in bounded_list("provenance_ids") if isinstance(item,str) and ctx.store.node_kind(item)=="provenance"))
        path=KnowledgeRecord(label="Research path: "+question[:160],content="Persisted bounded exploration record",domain=str(payload.get("domain","unknown")),epistemic_status="navigation_observation",record_type="research_path",uncertainty=0.2,provenance_ids=provenance_ids,context={"question":question,"domains":payload.get("domains",[payload.get("domain","unknown")]),"source_ids":source_ids,"strategies":payload.get("strategies",[])[:20],"results":payload.get("results",[])[:20],"dead_ends":payload.get("dead_ends",[])[:20],"relevant_sources":payload.get("relevant_sources",[])[:20],"open_questions":payload.get("open_questions",[])[:20],"read_only":True})
        ctx.store.put_node(path,"path"); ctx.store.save_event("exploration.path_recorded",path.model_dump())
        for source_id in path.context["source_ids"]:
            source=ctx.store.get_node(source_id)
            if ctx.store.node_kind(source_id)=="source" and source and source.get("allowed") and source.get("status")=="retrieved": ctx.store.put_edge(RelationRecord(subject_id=path.id,object_id=source_id,participants=[path.id,source_id],participant_roles={path.id:"research_path",source_id:"consulted_source"},predicate="RETRIEVED_VIA",epistemic_status="observed",provenance_ids=path.provenance_ids))
        return path.model_dump()
    registry.register(CapabilityDescriptor(name="exploration.record",description="Persist bounded research paths and open questions in the shared graph"),record_path)
    def propose_search(ctx,payload):
        limit=max(0,min(int(payload.get("limit",3)),3)); question=str(payload.get("question", "")).strip(); domain=str(payload.get("domain","unknown"))
        gaps=[str(item).strip() for item in payload.get("open_questions",[]) if str(item).strip()]
        if not gaps: gaps=[f"What authorized evidence and conditions can resolve: {question}?" if question else "Which source and context are still needed?"]
        hosts=set(ctx.metadata.get("allowed_hosts",set())); ranked=ctx.store.rank_paths(limit=limit,domain=domain)
        selection=registry.invoke("sources.select",ctx,{"query":question or gaps[0],"domain":domain})
        suggestions=[]
        for index,gap in enumerate(gaps[:limit]):
            prior=next((item["host"] for item in ranked if item["host"] in hosts),None)
            novel=next((item["host"] for item in selection["allowlisted_provider_options"] if item.get("independence_new_candidate")),None)
            if novel: prior=novel
            source_ids=[item["id"] for item in selection["cached_sources"][:5] if item.get("id")]
            suggestions.append({"query":gap[:500],"domain":domain,"candidate_host":prior,"candidate_independence_group":next((item.get("independence_group") for item in selection["allowlisted_provider_options"] if item["host"]==prior),None),"cached_source_ids":source_ids,"strategy":"reuse_cached_source" if source_ids else "prefer_new_declared_provider_group" if novel else "reuse_ranked_allowlisted_path" if prior else "request_explicit_source","access":"allowlisted HTTPS only" if prior else "select a host from the explicit source allowlist","fetch_performed":False,"status":"proposed"})
        path=KnowledgeRecord(label="Proposed research: "+(question or domain)[:120],content="Bounded next-search suggestions",domain=domain,epistemic_status="navigation_proposal",record_type="research_path_proposal",uncertainty=0.7,context={"question":question,"suggestions":suggestions,"open_questions":gaps[:limit],"allowed_hosts_considered":sorted(hosts),"fetch_performed":False})
        ctx.store.put_node(path,"path")
        return {"path_id":path.id,"status":"proposed_only","open_questions":gaps[:limit],"searches":suggestions,"limitations":["No network request was performed; every future fetch must pass the runtime source registry and per-host quota."]}
    registry.register(CapabilityDescriptor(name="exploration.propose",description="Suggest bounded next searches only on authorized source paths"),propose_search)
    def rank_paths(ctx,payload): return ctx.store.rank_paths(payload.get("limit",20),payload.get("domain"))
    registry.register(CapabilityDescriptor(name="paths.rank",description="Rank previously observed source paths by recorded utility"),rank_paths)
    def path_feedback(ctx,payload):
        utility=float(payload["utility"])
        if not 0 <= utility <= 1: raise ValueError("utility must be between 0 and 1")
        if payload["outcome"] not in {"success","failure","partial"}: raise ValueError("outcome must be success, failure or partial")
        if not engine.source_registry.permits(payload["host"]): raise ValueError("path feedback host must be in the explicit source allowlist")
        ctx.store.record_path(payload["host"],payload["outcome"],utility,{"domain":payload.get("domain","unknown"),"verification":payload.get("verification","unverified"),"note":payload.get("note","")})
        return ctx.store.rank_paths(domain=payload.get("domain"))
    registry.register(CapabilityDescriptor(name="paths.feedback",description="Record observed utility and verification for a source path"),path_feedback)
    def remember(ctx,payload): return engine.memory.remember(MemoryRequest(**payload)).model_dump()
    def recall(ctx,payload): return engine.memory.recall(MemoryRequest(**payload)).model_dump()
    registry.register(CapabilityDescriptor(name="memory.remember",description="Store a memory record as a node in the canonical graph"),remember)
    registry.register(CapabilityDescriptor(name="memory.recall",description="Recall memory-layer candidates from the canonical graph"),recall)
    def forget(ctx,payload): return engine.memory.forget(MemoryRequest(**payload)).model_dump()
    registry.register(CapabilityDescriptor(name="memory.forget",description="Soft-hide memory while preserving revision history"),forget)
    def model_status(ctx,payload):
        client=ctx.metadata.get("semantic_model_client")
        if client is None: return {"status":"disabled","model":None,"runtime_independent":True}
        try: return {"status":"available" if client.model in client.available_models() else "model_missing","model":client.model,"runtime_independent":True}
        except Exception as exc: return {"status":"service_unavailable","model":client.model,"error":str(exc),"runtime_independent":True}
    registry.register(CapabilityDescriptor(name="models.status",description="Inspect optional loopback-only local model availability"),model_status)

    # Ouroboros/Anti-Ouroboros extend the same capability registry and graph.
    from .exploration_runtime import install_exploration_capabilities
    install_exploration_capabilities(engine,registry)
    from .doctrine import install_doctrine_capabilities
    install_doctrine_capabilities(engine,registry)
    from .native_memory import install_native_memory
    install_native_memory(engine,registry)
    from .memory_adapters_v018 import install_memory_adapters
    install_memory_adapters(engine,registry)
    from .memory_activation import install_memory_activation
    install_memory_activation(engine,registry)
    from .dynamic_exploration import install_dynamic_exploration
    install_dynamic_exploration(engine,registry)
    from .source_interpreters import install_source_interpreters
    install_source_interpreters(engine,registry)
    from .epistemic import install_epistemic_capabilities
    install_epistemic_capabilities(engine,registry)
    from .grounded_answer import install_grounded_answer
    install_grounded_answer(engine,registry)
    from .legacy_graph_audit import install_legacy_graph_audit
    install_legacy_graph_audit(engine,registry)
    from .summarization import install_summarization_capabilities
    install_summarization_capabilities(engine,registry)
    from .dynamic_semantic_learning import install_dynamic_semantic_learning
    install_dynamic_semantic_learning(engine,registry)
    from .method_engine import install_method_engine
    install_method_engine(engine,registry)
    from .real_data import install_real_data_capabilities
    install_real_data_capabilities(engine,registry)
    from .cognitive_synthesis_v020 import install_cognitive_synthesis_v020
    install_cognitive_synthesis_v020(engine,registry)
    from .cognitive_reconstruction_v021 import install_cognitive_reconstruction
    install_cognitive_reconstruction(engine,registry)
    from .cognitive_method_engine_v022 import install_cognitive_method_engine_v022
    install_cognitive_method_engine_v022(engine,registry)
    from .scientific_campaign import install_scientific_campaign_capabilities
    install_scientific_campaign_capabilities(engine,registry)
    from .patrimony import install_patrimony_capabilities
    install_patrimony_capabilities(engine,registry)
    from .structural_intelligence import install_structural_intelligence
    install_structural_intelligence(engine,registry)
    from .vertical_cognition import install_vertical_cognition
    install_vertical_cognition(engine,registry)
    from .world_timeline import install_world_timeline
    install_world_timeline(engine,registry)
    from .tree_taxonomy import install_tree_taxonomy
    install_tree_taxonomy(engine,registry)
    from .scientific_model_generalization_v031 import install_scientific_model_generalization_v031
    install_scientific_model_generalization_v031(engine,registry)
    from .representation_generalization_v032 import install_representation_generalization_v032
    install_representation_generalization_v032(engine,registry)
    from .functional_expansion_v033 import install_functional_expansion_v033
    install_functional_expansion_v033(engine,registry)
    from .universal_representation_v034 import install_universal_representation_v034
    install_universal_representation_v034(engine,registry)
    from .universal_exploitation_v035 import install_universal_exploitation_v035
    install_universal_exploitation_v035(engine,registry)
    from .universal_traversal_v036 import install_universal_traversal_v036
    install_universal_traversal_v036(engine,registry)
    from .advanced_expansion_v037 import install_advanced_expansion_v037
    install_advanced_expansion_v037(engine,registry)
    from .universal_deepening_v038 import install_universal_deepening_v038
    install_universal_deepening_v038(engine,registry)
    from .universal_closure_v039 import install_universal_closure_v039
    install_universal_closure_v039(engine,registry)
    from .universal_convergence_v040 import install_universal_convergence_v040
    install_universal_convergence_v040(engine,registry)
    from .universal_knowledge_circulation_v041 import install_universal_knowledge_circulation_v041
    install_universal_knowledge_circulation_v041(engine,registry)
    from .active_knowledge_connection_v042 import install_active_knowledge_connection_v042
    install_active_knowledge_connection_v042(engine,registry)
    from .universal_convergence_v043 import install_universal_convergence_v043
    install_universal_convergence_v043(engine,registry)
    from .universal_deepening_v044_history import install_universal_deepening_v044
    install_universal_deepening_v044(engine,registry)
    from .universal_expansion_v045_composition import install_universal_expansion_v045
    install_universal_expansion_v045(engine,registry)
    from .universal_construction_v046_convergence import install_universal_construction_v046
    install_universal_construction_v046(engine,registry)
    from .universal_expansion_v047_convergence import install_universal_expansion_v047
    install_universal_expansion_v047(engine,registry)
    from .universal_patrimony_v048_convergence import install_universal_patrimony_v048
    install_universal_patrimony_v048(engine,registry)
    from .universal_expansion_v049_convergence import install_universal_expansion_v049
    install_universal_expansion_v049(engine,registry)
    from .universal_structural_v050_convergence import install_universal_structural_v050
    install_universal_structural_v050(engine,registry)
    from .universal_consolidation_v051_campaign import install_universal_consolidation_v051
    install_universal_consolidation_v051(engine,registry)
    from .universal_scale_v052_wave_campaign import install_universal_scale_v052
    install_universal_scale_v052(engine,registry)
    from .universal_recursive_v053_propagation_campaign import install_universal_recursive_v053
    install_universal_recursive_v053(engine,registry)
    from .universal_composition_v054_campaign_metrics import install_universal_composition_v054
    install_universal_composition_v054(engine,registry)
    from .universal_differential_v055_campaign_metrics import install_universal_differential_v055
    install_universal_differential_v055(engine,registry)
    from .universal_combinatorial_v056_campaign_metrics import install_universal_combinatorial_v056
    install_universal_combinatorial_v056(engine,registry)
    from .universal_canonical_v057_storage_metrics import install_universal_canonical_v057
    install_universal_canonical_v057(engine,registry)
    from .universal_unified_v058_campaign_metrics import install_universal_unified_v058
    install_universal_unified_v058(engine,registry)
    from .universal_fractal_v059_campaign_metrics import install_universal_fractal_v059
    install_universal_fractal_v059(engine,registry)
    from .universal_crystallization_v060_convergence_campaign import install_universal_crystallization_v060
    install_universal_crystallization_v060(engine,registry)
    from .universal_networks_v061_convergence_campaign import install_universal_networks_v061
    install_universal_networks_v061(engine,registry)
    from .universal_semantic_v062_science_campaign import install_universal_semantic_v062
    install_universal_semantic_v062(engine,registry)
    from .universal_activation_v063_convergence_campaign import install_universal_activation_v063
    install_universal_activation_v063(engine,registry)
    from .transformation_networks_v064_convergence_campaign import install_transformation_networks_v064
    install_transformation_networks_v064(engine,registry)
    from .large_scale_exploitation_v065_convergence_campaign import install_large_scale_exploitation_v065
    install_large_scale_exploitation_v065(engine,registry)
    from .recursive_transformation_v066_convergence_campaign import install_recursive_transformation_v066
    install_recursive_transformation_v066(engine,registry)
    from .massive_recursive_v067_convergence_campaign import install_massive_recursive_v067
    install_massive_recursive_v067(engine,registry)
    from .multidim_relational_v068_convergence_campaign import install_multidim_relational_v068
    install_multidim_relational_v068(engine,registry)
    from .intellectual_densification_v069_convergence_campaign import install_intellectual_densification_v069
    install_intellectual_densification_v069(engine,registry)
    from .combinatorial_exploitation_v070_convergence_campaign import install_combinatorial_exploitation_v070
    install_combinatorial_exploitation_v070(engine,registry)
    from .deep_exploitation_v071_convergence_campaign import install_deep_exploitation_v071
    install_deep_exploitation_v071(engine,registry)
    from .continuous_activation_v072_convergence_campaign import install_continuous_activation_v072
    install_continuous_activation_v072(engine,registry)
    from .problem_exploitation_v073_convergence_campaign import install_problem_exploitation_v073
    install_problem_exploitation_v073(engine,registry)
    from .universal_exploitability_v074_convergence_campaign import install_universal_exploitability_v074
    install_universal_exploitability_v074(engine,registry)
    from .universal_convergence_v075_campaign import install_universal_convergence_v075
    install_universal_convergence_v075(engine,registry)
    from .interoperability_combinatorial_v076_campaign import install_interoperability_combinatorial_v076
    install_interoperability_combinatorial_v076(engine,registry)
    from .semantic_specialization_v077_campaign import install_semantic_specialization_v077
    install_semantic_specialization_v077(engine,registry)
    from .combinatorial_synthesis_v078_campaign import install_combinatorial_synthesis_v078
    install_combinatorial_synthesis_v078(engine,registry)
    from .derived_networks_v079_campaign import install_derived_networks_v079
    install_derived_networks_v079(engine,registry)
    from .integral_convergence_v080_campaign import install_integral_convergence_v080
    install_integral_convergence_v080(engine,registry)
    from .deep_structural_v081_campaign import install_deep_structural_v081
    install_deep_structural_v081(engine,registry)
    from .math_spectral_v082_campaign import install_math_spectral_v082
    install_math_spectral_v082(engine,registry)
    from .structural_discovery_v083_campaign import install_structural_discovery_v083
    install_structural_discovery_v083(engine,registry)
    from .multiscale_fractal_v084_campaign import install_multiscale_fractal_v084
    install_multiscale_fractal_v084(engine,registry)
    from .multirepresentational_v085_campaign import install_multirepresentational_v085
    install_multirepresentational_v085(engine,registry)
    from .massive_activation_v086 import install_massive_activation_v086
    install_massive_activation_v086(engine,registry)
    from .recovered_convergence_v087_campaign import install_recovered_convergence_v087
    install_recovered_convergence_v087(engine,registry)
    from .integral_activation_v088_campaign import install_integral_activation_v088
    install_integral_activation_v088(engine,registry)
    from .massive_convergence_v089_campaign import install_massive_convergence_v089
    install_massive_convergence_v089(engine,registry)
    from .integral_combinatorial_v090_campaign import install_integral_combinatorial_v090
    install_integral_combinatorial_v090(engine,registry)
    from .semantic_network_v091_campaign import install_semantic_network_v091
    install_semantic_network_v091(engine,registry)
    from .explanatory_synthesis_v092_campaign import install_explanatory_synthesis_v092
    install_explanatory_synthesis_v092(engine,registry)
    from .operational_convergence_v093 import install_operational_convergence_v093
    install_operational_convergence_v093(engine,registry)
    from .integral_patrimony_v094 import install_integral_patrimony_v094
    install_integral_patrimony_v094(engine,registry)
    from .structural_generalization_v095 import install_structural_generalization_v095
    install_structural_generalization_v095(engine,registry)
