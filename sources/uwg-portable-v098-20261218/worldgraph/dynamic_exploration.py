"""Bounded autonomous exploration coordinated through the canonical UWG runtime.

This capability plans from existing graph/memory evidence, records explicit gaps,
and only acquires external data when the request opts in. Source responses are
sent through the existing ``world.query`` acquisition and comprehension path.
"""
from __future__ import annotations

from datetime import datetime, timezone
from pathlib import Path
from urllib.parse import quote, urlencode
import json, math, re, time

from .contracts import CapabilityDescriptor, DynamicExplorationRequest, KnowledgeGap, PerspectiveTransformation, RelationRecord, WorldGraphRequest, stable_identifier, utc_now
from .exploration import canonical_fingerprint

CATALOG_PATH=Path(__file__).resolve().parent.parent/"REAL_SOURCE_REGISTRY_V0.13.json"

def _read_catalog():
    value=json.loads(CATALOG_PATH.read_text(encoding="utf-8"))
    if value.get("schema_version")!="1.0" or not isinstance(value.get("sources"),list): raise ValueError("Invalid real-source registry schema")
    return value

def _domain_tags(question: str, domain: str) -> set[str]:
    text=(question+" "+domain).casefold()
    groups={
        "biology":{"biology","biological","species","taxon","organism","protein","ncbi","animal","plant","ant","fourmi","bee","abeille"},
        "ecology":{"ecology","ecosystem","species","biodiversity","watershed","ecological","ecologie","Ã©cologie","ecosysteme","ecosystÃ¨me"},
        "medicine":{"medicine","medical","disease","clinical","pubmed","health"},
        "physics":{"physics","physical","temperature","pressure","water","phase","gravity","physics","physique","metrology","measurement"},
        "mathematics":{"math","mathematics","symmetry","automorphism","algebra","theorem","mathematique","mathÃ©matique"},
        "history":{"history","historical","trade","city","period","event","histoire","historique"},
        "geography":{"geography","geographic","river","relief","basin","location","map","geographie","gÃ©ographie","riviere","riviÃ¨re"},
        "environment":{"environment","climate","wildfire","flood","landslide","environnement","climat"},
        "linguistics":{"linguistic","language","symbol","character","culture","linguistique","langue","symbole"},
        "computer_science":{"computer","software","network","algorithm","informatique","reseau","rÃ©seau"},
    }
    tags={tag for tag,terms in groups.items() if any(term in text for term in terms)}
    if domain and domain!="unknown": tags.add(domain.casefold().replace(" ","_"))
    if not tags: tags.add("general")
    tags.add("science") if tags & {"physics","mathematics","biology","ecology","medicine"} else None
    return tags

def _build_url(source: dict, query: str, limit: int) -> str | None:
    kind=source["query_kind"]; q=quote(" ".join(query.split())[:300],safe="")
    if kind=="wikidata_search": params={"action":"wbsearchentities","search":query[:200],"language":"en","format":"json","limit":min(5,limit)}
    elif kind=="gbif_species":
        # The taxonomic match API expects a name, not the full question.
        match=re.search(r"\b[A-Z][a-z-]+\s+[a-z][a-z-]+\b",query)
        params={"scientificName":match.group(0)} if match and "/v2/" in source["endpoint"] else {"name":match.group(0) if match else query[:200]}
    elif kind=="europe_pmc": params={"query":query[:200],"format":"json","pageSize":min(5,limit),"resultType":"core"}
    elif kind=="openalex_works": params={"search":query[:200],"per-page":min(5,limit),"select":"id,doi,title,publication_year,type,authorships,primary_location,biblio,open_access"}
    elif kind=="crossref_works": params={"query.bibliographic":query[:200],"rows":min(5,limit)}
    elif kind=="ncbi_taxonomy": params={"db":"taxonomy","term":query[:200],"retmode":"json","retmax":min(5,limit)}
    elif kind=="nasa_eonet_events": params={"status":"open","limit":min(5,limit),"days":30}
    elif kind=="usgs_water_locations": params={"f":"json","limit":min(5,limit)}
    else: return None
    return source["endpoint"]+"?"+urlencode(params)

def _compose_graph_paths(store, starts, max_depth, operation_budget):
    """Return bounded sequences of explicit edges; never assert a composed fact."""
    queue=[(node_id,[node_id],[]) for node_id in dict.fromkeys(starts)]
    result=[]; operations=0
    while queue and operations<operation_budget:
        node_id,node_path,edge_path=queue.pop(0)
        if len(edge_path)>=max_depth: continue
        for relation in store.traverse(node_id,depth=1):
            operations+=1
            if operations>operation_budget: break
            predicate=str(relation.get("predicate",""))
            if predicate.startswith(("HAS_EXPLORATION","OUTCOME_")) or predicate in {"EXAMINES","REVISES_EXPLORATION_STEP","GROUNDED_ANSWER_REFERENCES","SOURCE_FOR","SOURCE_INTERPRETS_AS"}: continue
            participants=list(dict.fromkeys([relation.get("subject_id"),relation.get("object_id"),*relation.get("participants",[])]))
            for target in participants:
                if not target or target==node_id or target in node_path: continue
                next_edges=[*edge_path,relation["id"]]
                next_nodes=[*node_path,target]
                if len(next_edges)>=2:
                    result.append({"path_type":"composed_relation_sequence","node_ids":next_nodes,"relation_ids":next_edges,"predicates":[(store.get_relation(rid) or {}).get("predicate","unknown") for rid in next_edges],"status":"candidate_traversal","asserted_composite_relation":False,"justification":"A sequence of explicit graph relations connects these records; composition semantics have not been asserted.","context_comparison":"inspect_each_edge_before_composition"})
                queue.append((target,next_nodes,next_edges))
                if len(result)>=operation_budget: break
            if len(result)>=operation_budget: break
    return result,{"operations":operations,"budget":operation_budget,"remaining_frontier":len(queue),"semantic_composition_asserted":False}

def _active_source_profiles(engine, catalog):
    profiles=[]
    for profile in catalog["sources"]:
        engine.store.put_node({"id":profile["id"],"record_type":"source_capability","label":profile["provider"],"domain":profile["domains"][0] if profile["domains"] else "unknown","payload":profile,"epistemic_status":"documented_interface","provenance_ids":[]},"source_capability")
    # These researched connectors are scoped to dynamic exploration. They must
    # not silently expand the legacy/general acquisition allowlist.
    return [p for p in catalog["sources"] if p.get("enabled") and _build_url(p,"test query",1)]

def install_dynamic_exploration(engine, registry):
    catalog=_read_catalog(); profiles=_active_source_profiles(engine,catalog)
    from .doctrine import DIMENSIONS
    canonical_dimension_names=("Objectif","Questionnement","Angle","\u00c9tage","M\u00e9thode","Outils","\u00c9chelle","Lois et structures","Langage et repr\u00e9sentation","Ressources","Contraintes","Informations","D\u00e9pendances","Temporalit\u00e9","V\u00e9rification")
    dimension_questions={canonical_dimension_names[i]:DIMENSIONS[i][1] for i in range(min(len(canonical_dimension_names),len(DIMENSIONS)))}

    def retrieve(ctx,objective,domain,context,start_ids=(),limit=50,preferred_representations=()):
        return registry.invoke("memory.cross_retrieve",ctx,{"question":objective,"objective":objective,"domain":domain,"context":context,"start_record_ids":list(start_ids),"preferred_representations":list(preferred_representations),"precision":"deep","retrieval_limit":limit,"graph_depth":3,"persist":False})

    def dimensions_for(objective, gaps, retrieval):
        text=objective.casefold(); selected={0:"The requested objective frames which evidence is necessary."}
        if gaps: selected[11]="The current graph leaves explicit information gaps."
        if retrieval.get("metrics",{}).get("context_mismatch_records"): selected[2]="Retrieved records include domain/context mismatches that require another perspective."
        if retrieval.get("metrics",{}).get("unique_provenance_ids",0)<2: selected[14]="Known provenance is sparse; independent checks may be needed."
        if any(term in text for term in ("cause","effect","influence","impact","why","pourquoi")):
            selected[1]="The objective asks about direction or explanation; distinguish cause, effect and candidate inference."
            selected[12]="Causal interpretation depends on conditions and independent evidence."
        if any(term in text for term in ("scale","level","system","echelle","niveau","ecosystem","bassin","phase","pressure","temperature")):
            selected[6]="The question mentions levels or systems; inspect only persisted structures at applicable scales."
            selected[3]="A local/global representation distinction may affect the answer."
        if any(term in text for term in ("when","period","date","history","quand","periode","histor")): selected[13]="The question is time-sensitive or historical."
        if any(term in text for term in ("symbol","language","representation","symbole","langage")): selected[8]="Context or representational ambiguity is relevant."
        if any(term in text for term in ("method","measure","compare","methode","mesure","comparer")): selected[4]="The task calls for a method selection based on operations and preconditions."
        if any(term in text for term in ("unit","temperature","pressure","distance","unite")): selected[7]="Physical quantities or structural laws may constrain comparisons."
        selected[10]="Read-only, source access, budget and domain limits apply to this exploration."
        return [{"name":canonical_dimension_names[index],"question":dimension_questions[canonical_dimension_names[index]],"activation_reason":reason,"mandatory":False} for index,reason in selected.items()]

    def source_candidates(objective, domain, limit, preferred_source_ids=()):
        if limit==0: return []
        tags=_domain_tags(objective,domain); ranked=[]
        trail=registry.invoke("native_memory.signal_rank",engine.public_api._context("dynamic-source-trail-ranking"),{"domain":domain,"signal_type":"trail_preference","limit":200,"half_life_days":90})
        trail_scores={item["record_id"]:float(item["preference_score"]) for item in trail.get("ranked",[])}
        for item in profiles:
            overlap=tags.intersection(item.get("domains",[]))
            if not overlap: continue
            url=_build_url(item,objective,item.get("max_results",5))
            if not url: continue
            prior=engine.store.rank_paths(limit=10,domain=domain)
            path_signal=next((x for x in prior if x.get("host")==item["host"]),None)
            trail_score=trail_scores.get(item["id"],0.0)
            query_text=objective.casefold()
            specialization=0
            if item["query_kind"] in {"gbif_species","ncbi_taxonomy"} and any(term in query_text for term in ("species","taxonomy","taxon","ant","fourmi","abeille")): specialization=5
            elif item["query_kind"]=="nasa_eonet_events" and any(term in query_text for term in ("wildfire","flood","landslide","storm","fire","incendie","inondation")): specialization=4
            elif item["query_kind"]=="wikidata_search" and any(term in query_text for term in ("history","historical","event","person","city","historique","histoire")): specialization=2
            preference=100.0 if item["id"] in preferred_source_ids else 0.0
            score=3*len(overlap)+specialization+preference+(1 if item.get("source_role") in {"primary_database_interface","institutional_data_api"} else 0)+(min(1.0,float(path_signal.get("utility",0))) if path_signal else 0)+max(-2.0,min(2.0,trail_score))
            ranked.append({"source_profile_id":item["id"],"provider":item["provider"],"host":item["host"],"domain_overlap":sorted(overlap),"query_url":url,"query_kind":item["query_kind"],"selection_score":score,"requested_preference":item["id"] in preferred_source_ids,"prior_path":path_signal,"collective_preference_score":trail_score,"conditions":item.get("conditions",[]),"access":"explicit opt-in bounded HTTPS GET","independence_group":item["provider"]})
        ranked.sort(key=lambda x:(-x["selection_score"],x["provider"]))
        selected=[]; providers=set()
        for item in ranked:
            if item["provider"] in providers: continue
            selected.append(item); providers.add(item["provider"])
            if len(selected)>=limit: break
        return selected

    def create_gaps(ctx, exploration_id, objective, domain, retrieval, persist=True):
        rows=retrieval.get("records",[]); ids=[x["id"] for x in rows]
        gaps=[]
        if not rows:
            gaps.append(KnowledgeGap(exploration_id=exploration_id,objective=objective,gap_type="no_matching_internal_knowledge",description="No matching representation was retrieved from the current graph.",required_for="Ground an answer in stored knowledge",available_record_ids=[],resolution_conditions=["Acquire or introduce an authorized relevant representation.","Keep absence of stored data distinct from absence in the world."]))
        else:
            provenance=retrieval.get("metrics",{}).get("unique_provenance_ids",0)
            if provenance==0:
                gaps.append(KnowledgeGap(exploration_id=exploration_id,objective=objective,gap_type="insufficient_provenance",description="Relevant graph candidates have no directly referenced provenance IDs.",required_for="Trace claims to consulted evidence",available_record_ids=ids[:50],resolution_conditions=["Acquire source-backed records or attach existing evidence references."]))
            if not any(r.get("memory") in {"method","path"} for r in rows):
                gaps.append(KnowledgeGap(exploration_id=exploration_id,objective=objective,gap_type="method_or_path_unknown",description="No relevant method or prior research path was retrieved.",required_for="Select a method or reuse an access path",available_record_ids=ids[:50],resolution_conditions=["Search sourced method catalog and source capability registry."]))
            if retrieval.get("metrics",{}).get("context_mismatch_records",0):
                gaps.append(KnowledgeGap(exploration_id=exploration_id,objective=objective,gap_type="context_divergence",description="Some retrieved records differ from the requested domain/context.",required_for="Prevent out-of-context reuse",available_record_ids=ids[:50],resolution_conditions=["Find evidence in the requested context or preserve this mismatch."]))
        if persist:
            for item in gaps: ctx.store.put_node(item,"knowledge_gap")
        return [x.model_dump() for x in gaps]

    def discover(ctx,payload):
        raw=dict(payload); resume_id=raw.pop("exploration_id",None); request=DynamicExplorationRequest(**raw)
        retrieval=retrieve(ctx,request.objective,request.domain,request.context,request.start_record_ids,request.record_limit,request.preferred_representations)
        if resume_id:
            prior=ctx.store.get_node(resume_id)
            if not prior or ctx.store.node_kind(resume_id)!="exploration": raise ValueError("Unknown exploration_id")
            exploration_id=resume_id
            exploration={"exploration":prior,"paths":[]}
        else:
            exploration=registry.invoke("ouroboros.start",ctx,{"objective":request.objective,"domain":request.domain,"start_record_ids":request.start_record_ids or [r["id"] for r in retrieval["records"][:8]],"directions":["forward","reverse","cross_domain","upscale","alternate_representation"],"context":{"dynamic_discovery":True,"origin_request_id":ctx.request_id},"open_questions":retrieval.get("open_questions",[])})
            exploration_id=exploration["exploration"]["id"]
        gaps=create_gaps(ctx,exploration_id,request.objective,request.domain,retrieval)
        dimensions=dimensions_for(request.objective,gaps,retrieval)
        methods=registry.invoke("doctrine.methods.search",ctx,{"query":request.objective,"domain":request.domain,"limit":8})
        source_options=source_candidates(request.objective,request.domain,request.source_limit,request.preferred_source_ids)
        # Explicit user-provided graph anchors are part of the retrieval seed,
        # even when their labels do not match the objective terms.
        related_ids=list(dict.fromkeys([*request.start_record_ids,*[r["id"] for r in retrieval["records"] if r.get("id")]]))
        composed_paths,composition_metrics=_compose_graph_paths(ctx.store,related_ids[:20],request.max_depth,request.operation_budget)
        opened=None
        if related_ids:
            opened=registry.invoke("exploration.open_paths",ctx,{"exploration_id":exploration_id,"start_record_ids":related_ids[:20],"operation_budget":request.operation_budget,"max_depth":request.max_depth,"directions":request.directions or ["forward","reverse","reciprocal"]})
        candidates=[]
        for path in composed_paths:
            candidates.append({**path,"label":" â†’ ".join(path["predicates"]),"reason":path["justification"]})
        for dimension in dimensions:
            candidates.append({"path_type":"question_dimension","label":dimension["name"],"reason":dimension["activation_reason"],"status":"candidate","source_ids":[]})
        for method in methods:
            if method.get("selection_score",0)>0:
                candidates.append({"path_type":"method","label":method["label"],"method_id":method["id"],"reason":"Contextual catalog match; historical/documentary status and method preconditions must be checked.","status":"candidate","preconditions":method.get("preconditions",[]),"limitations":method.get("limitations",[])})
        for source in source_options:
            candidates.append({"path_type":"source","label":source["provider"],"source_profile_id":source["source_profile_id"],"reason":"Domain capability overlap: "+", ".join(source["domain_overlap"]),"status":"candidate","query_url":source["query_url"],"conditions":source["conditions"]})
        # Collective trails may reorder existing candidates, but can neither create
        # a route nor turn preference into evidence. Match only explicit candidate
        # identifiers/references; cap the effect so volume cannot overwhelm fit.
        for original_index,candidate in enumerate(candidates):
            candidate["_stable_candidate_id"]=stable_identifier("uwg.dynamic.path.v0.12",exploration_id,original_index,candidate["path_type"],candidate["label"])
        trail=registry.invoke("native_memory.signal_rank",ctx,{"domain":request.domain,"signal_type":"trail_preference","limit":200,"half_life_days":90})
        trail_scores={item["record_id"]:item for item in trail.get("ranked",[])}
        for candidate in candidates:
            refs=list(dict.fromkeys([candidate["_stable_candidate_id"],*candidate.get("node_ids",[]),*candidate.get("relation_ids",[]),
                                     *([candidate["method_id"]] if candidate.get("method_id") else []),
                                     *([candidate["source_profile_id"]] if candidate.get("source_profile_id") else [])]))
            matches=[trail_scores[item] for item in refs if item in trail_scores]
            raw_score=(sum(float(item.get("preference_score",0.0)) for item in matches)/len(matches)) if matches else 0.0
            candidate["collective_route_preference"]={"score":max(-2.0,min(2.0,raw_score)),
                "matched_reference_ids":[item["record_id"] for item in matches],
                "distinct_actor_count":sum(int(item.get("distinct_actor_count",0)) for item in matches),
                "signals":sum(int(item.get("signals",0)) for item in matches),
                "used_for_truth_or_validity":False}
        candidates.sort(key=lambda item:(-float(item.get("collective_route_preference",{}).get("score",0.0)),
                                         item.get("path_type",""),item.get("label","")))
        persisted=[]
        for ordinal,candidate in enumerate(candidates):
            record={"id":candidate.pop("_stable_candidate_id"),"record_type":"dynamic_path_candidate","exploration_id":exploration_id,"objective":request.objective,"domain":request.domain,**candidate,"justification_ids":related_ids[:20],"created_at":utc_now()}
            ctx.store.put_node(record,"dynamic_path_candidate"); persisted.append(record)
        return {"status":"planned","exploration_id":exploration_id,"gaps":gaps,"dimensions":dimensions,"source_candidates":source_options,"method_candidates":[x for x in methods if x.get("selection_score",0)>0],"graph_paths":opened,"composed_relation_paths":composed_paths,"composition_metrics":composition_metrics,"path_candidates":persisted,"collective_route_preference":{"applied":bool(trail.get("ranked")),"truth_effect":False,"consensus_claimed":False,"interpretation":"Bounded preference ordering over explicit existing candidates only."},"retrieved_record_ids":[r["id"] for r in retrieval.get("records",[])],"retrieval_metrics":retrieval.get("metrics",{}),"budgets":{"source_limit":request.source_limit,"record_limit":request.record_limit,"operation_budget":request.operation_budget,"max_depth":request.max_depth,"max_runtime_seconds":request.max_runtime_seconds},"acquisition_performed":False,"limitations":["Path discovery composes existing typed graph edges and registered source capabilities; it does not invent a relation or prove relevance.","Collective trail signals only reorder candidates with explicit matching references; they are not consensus, evidence or scientific validity.","Only source candidates explicitly enabled in the registry are runnable.","Source/API coverage is bounded to implemented adapters and small result limits."]}

    def run(ctx,payload):
        started_at=time.monotonic(); raw=dict(payload); resume_id=raw.pop("exploration_id",None); brody_policy=raw.pop("brody_reorientation_policy",None); request=DynamicExplorationRequest(**raw)
        plan=discover(ctx,{**request.model_dump(),**({"exploration_id":resume_id} if resume_id else {})}); urls=[x["query_url"] for x in plan["source_candidates"][:request.source_limit]] if request.allow_acquisition else []
        acquisition_results=[]; acquired_ids=[]; errors=[]
        if request.allow_acquisition and urls:
            for source_url in urls:
                ctx.checkpoint()
                if time.monotonic()-started_at>request.max_runtime_seconds:
                    errors.append("Configured runtime budget reached before all selected sources were queried."); break
                acquisition_request=WorldGraphRequest(query=request.objective,mode="research",source_urls=[source_url],context={"domain":request.domain,"confront_sources":False,"source_reuse_ttl_days":7,"max_claims":50,"max_relations":100,"max_runtime_seconds":request.max_runtime_seconds})
                profile=next((x for x in profiles if x["id"]==next((p.get("source_profile_id") for p in plan["source_candidates"] if p["query_url"]==source_url),"")),None)
                if profile is None:
                    errors.append({"url":source_url,"error":"Selected source profile is not present in the curated registry."}); continue
                from .acquisition import SourceRegistry
                scoped_registry=SourceRegistry()
                scoped_registry.register(profile["host"],domains=profile.get("domains",[]),access_method=profile.get("access_method","https_get"),source_type="public_api",requests_per_minute=profile.get("requests_per_minute",12),license=profile.get("license","record-specific terms"),provider=profile["provider"],independence_group=profile["provider"],source_role="unassessed")
                old_registry=ctx.metadata.get("source_registry"); old_hosts=ctx.metadata.get("allowed_hosts",set())
                ctx.metadata["source_registry"]=scoped_registry; ctx.metadata["allowed_hosts"]=scoped_registry.hosts()
                try: current=registry.invoke("world.query",ctx,acquisition_request)
                except Exception as exc:
                    from urllib.parse import urlparse
                    failed_host=urlparse(source_url).hostname or ""
                    message=f"{type(exc).__name__}: {exc}"
                    errors.append({"url":source_url,"error":message[:500]})
                    profile=next((x for x in plan["source_candidates"] if x["query_url"]==source_url),None)
                    if failed_host and profile:
                        ctx.store.record_path(failed_host,"failure",0.0,{"exploration_id":plan["exploration_id"],"question":request.objective,"domain":request.domain,"verification":"failed_access","error":message[:300]})
                        if profile: registry.invoke("native_memory.signal",ctx,{"label":"Observed failed source path","referenced_ids":[profile["source_profile_id"]],"context":{"domain":request.domain,"exploration_id":plan["exploration_id"]},"signal_type":"trail_preference","weight":1.0,"outcome":"failure"})
                    continue
                finally:
                    ctx.metadata["source_registry"]=old_registry; ctx.metadata["allowed_hosts"]=old_hosts
                acquisition_results.append(current)
                if current.status in {"ok","partial"}:
                    acquired_ids.extend(x.get("id") for x in [*current.records,*current.evidence,*current.provenance] if x.get("id"))
                    acquired_ids.extend(current.journey.get("new_acquisition_source_ids",[]))
                else:
                    errors.append({"url":source_url,"error":current.answer})
                    from urllib.parse import urlparse
                    failed_host=urlparse(source_url).hostname or ""
                    profile=next((x for x in plan["source_candidates"] if x["query_url"]==source_url),None)
                    if failed_host and profile:
                        ctx.store.record_path(failed_host,"failure",0.0,{"exploration_id":plan["exploration_id"],"question":request.objective,"domain":request.domain,"verification":"failed_access","error":current.answer[:300]})
                        if profile: registry.invoke("native_memory.signal",ctx,{"label":"Observed failed source path","referenced_ids":[profile["source_profile_id"]],"context":{"domain":request.domain,"exploration_id":plan["exploration_id"]},"signal_type":"trail_preference","weight":1.0,"outcome":"failure"})
                source_ids=current.journey.get("new_acquisition_source_ids",[])
                provider=next((x.get("provider") for x in plan["source_candidates"] if x["query_url"]==source_url),"unknown")
                registry.invoke("ouroboros.step",ctx,{"exploration_id":plan["exploration_id"],"operation":"bounded_authorized_source_acquisition","direction":"forward","query":request.objective,"from_ids":request.start_record_ids,"to_ids":source_ids[:20],"input_ids":request.start_record_ids,"output_ids":source_ids,"source_ids":source_ids,"context":{"selected_provider":provider,"acquisition_status":current.status,"external_acquisition_performed":True},"representation":"source_response_candidates","epistemic_status":"asserted_in_source"})
                # Check source dependence and repeated/blocked progress while the exploration is active.
                registry.invoke("anti_ouroboros.analyze",ctx,{"exploration_id":plan["exploration_id"],"source_ids":source_ids})
            acquired_ids=list(dict.fromkeys(acquired_ids))
        exploration_id=plan["exploration_id"]
        # A cache hit is still a real consulted source; count it in the path
        # trace without misreporting it as a new network acquisition.
        all_source_ids=list(dict.fromkeys(source for current in acquisition_results for source in [*current.journey.get("new_acquisition_source_ids",[]),*current.journey.get("reused_source_ids",[])]))
        for current in acquisition_results:
            for source_id in current.journey.get("new_acquisition_source_ids",[]):
                source=ctx.store.get_node(source_id)
                if source:
                    from urllib.parse import urlparse
                    host=urlparse(source.get("uri","")).hostname or ""
                    if host and any(x["host"]==host for x in plan["source_candidates"]):
                        utility=0.65 if current.status=="ok" and current.records else 0.35 if current.status=="partial" else 0.1
                        ctx.store.record_path(host,"success" if utility>=0.6 else "partial",utility,{"exploration_id":exploration_id,"question":request.objective,"domain":request.domain,"source_id":source_id,"verification":"unverified","acquisition_status":current.status,"record_count":len(current.records)})
                        profile=next((x for x in plan["source_candidates"] if x["host"]==host),None)
                        if profile:
                            registry.invoke("native_memory.signal",ctx,{"label":"Observed source-path utility","referenced_ids":[profile["source_profile_id"]],"context":{"domain":request.domain,"exploration_id":exploration_id},"signal_type":"trail_preference","weight":utility,"outcome":"success" if utility>=0.6 else "partial" if current.status=="partial" else "failure"})
        ctx.checkpoint()
        final_retrieval=retrieve(ctx,request.objective,request.domain,request.context,[*request.start_record_ids,*acquired_ids],request.record_limit,request.preferred_representations)
        before=set(plan.get("retrieved_record_ids",[]))
        after_ids={x["id"] for x in final_retrieval.get("records",[])}
        operational_kinds={"dynamic_path_candidate","knowledge_gap","source_capability","exploration","exploration_path","exploration_step","exploration_hypothesis","exploration_outcome","exploration_obstacle","exploration_revision","ouroboros_trace","anti_ouroboros_finding","memory_activation_trace"}
        new_ids=sorted(x["id"] for x in final_retrieval.get("records",[]) if x["id"] not in before and x.get("graph_kind") not in operational_kinds)
        analysis=registry.invoke("anti_ouroboros.analyze",ctx,{"exploration_id":exploration_id,"source_ids":all_source_ids})
        automatic_reroute=None
        stagnation_types={"unproductive_repetition","cognitive_dependency_cycle"}
        if brody_policy is not None and any(item.get("finding_type") in stagnation_types for item in analysis.get("findings",[])):
            automatic_reroute=registry.invoke("dynamic_exploration.resume",ctx,{"exploration_id":exploration_id,"brody_reorientation_policy":brody_policy,"allow_acquisition":request.allow_acquisition,"source_limit":request.source_limit,"record_limit":request.record_limit,"operation_budget":request.operation_budget,"max_depth":request.max_depth,"max_runtime_seconds":request.max_runtime_seconds})
        final_gaps=create_gaps(ctx,exploration_id,request.objective,request.domain,final_retrieval,persist=False)
        progress={"records_before":plan["retrieval_metrics"].get("records_retrieved",0),"records_after":final_retrieval.get("metrics",{}).get("records_retrieved",0),"new_record_ids":new_ids,"new_records_count":len(new_ids),"source_ids":all_source_ids,"sources_attempted":len(acquisition_results),"branches_proposed":len(plan["path_candidates"]),"graph_branches_opened":(plan.get("graph_paths") or {}).get("branch_count",0),"gaps_before":len(plan["gaps"]),"gaps_after":len(final_gaps),"anti_ouroboros_findings":len(analysis.get("findings",[])),"elapsed_seconds":round(time.monotonic()-started_at,3),"quality_not_assessed":True}
        ctx.store.save_event("dynamic_exploration.completed",{"exploration_id":exploration_id,"progress":progress,"allow_acquisition":request.allow_acquisition})
        acquisition_status="not_requested" if not request.allow_acquisition else "ok" if acquisition_results and all(x.status=="ok" for x in acquisition_results) else "partial" if acquisition_results else "failed_or_no_candidate"
        return {"status":"completed_with_candidates" if final_retrieval["records"] else "blocked_insufficient_information","plan":plan,"acquisition":{"performed":bool(acquisition_results),"status":acquisition_status,"responses":[x.model_dump() for x in acquisition_results],"errors":errors},"final_retrieval":final_retrieval,"progress":progress,"anti_ouroboros":analysis,"automatic_reroute":automatic_reroute,"epistemic_boundary":"Acquired statements remain source assertions/candidates; no automatic truth promotion.","limitations":["Candidate relevance and factual correctness require domain-specific evaluation.","A source response may contain metadata rather than evidence answering the objective.","Configured execution limits do not impose a conceptual path limit."]}

    def progress(ctx,payload):
        exploration_id=str(payload.get("exploration_id","")); exploration=ctx.store.get_node(exploration_id)
        if not exploration: raise ValueError("Unknown exploration_id")
        paths=[x for x in ctx.store.list_nodes("dynamic_path_candidate",1000) if x.get("exploration_id")==exploration_id]
        steps=[x for x in ctx.store.list_nodes("exploration_step",1000) if x.get("exploration_id")==exploration_id]
        gaps=[x for x in ctx.store.list_nodes("knowledge_gap",1000) if x.get("exploration_id")==exploration_id]
        return {"exploration_id":exploration_id,"state":exploration.get("status"),"candidate_paths":len(paths),"executed_steps":len(steps),"recorded_gaps":gaps,"open_questions":exploration.get("open_questions",[]),"restart_recoverable":True}

    def reorient(ctx,payload):
        exploration_id=str(payload.get("exploration_id","")); exploration=ctx.store.get_node(exploration_id)
        if not exploration: raise ValueError("Unknown exploration_id")
        options=list(dict.fromkeys(payload.get("options",["change_angle","change_method","change_scale","seek_an_independent_source","suspend","request_human_input"])))
        request=registry.invoke("ouroboros.request_orientation",ctx,{"exploration_id":exploration_id,"question":payload.get("question","Choose a justified next exploration direction"),"options":options,"evidence_ids":payload.get("evidence_ids",[]),"context":{"reason":payload.get("reason","dynamic exploration made insufficient progress"),"current_gaps":[g.get("id") for g in ctx.store.list_nodes("knowledge_gap",1000) if g.get("exploration_id")==exploration_id]}})
        return {"status":"human_orientation_requested","exploration_id":exploration_id,"request":request,"automatic_branch_action":False}

    def reroute_applicability(ctx, action, inputs):
        if action in {"change_angle", "change_direction"}:
            starts=inputs.get("start_record_ids", [])
            return (bool(starts) and all(ctx.store.get_node(x) or ctx.store.get_relation(x) for x in starts),
                    "requires existing graph anchors")
        if action == "change_dimension":
            name=inputs.get("dimension")
            known={item["name"] for item in registry.invoke("doctrine.dimensions",ctx,{})}
            return (name in known, "dimension must be one of the fifteen registered optional questions")
        if action == "change_method":
            operation=inputs.get("operation_id"); method_id=inputs.get("method_id")
            specs=getattr(engine,"cognitive_method_registry",{})
            required=[]
            if operation in specs:
                required=specs[operation].get("inputs",[])
            supplied=inputs.get("operation_inputs",{})
            have_inputs=isinstance(supplied,dict) and all(any(option in supplied for option in str(group).split("|")) for group in required)
            method_ok=not method_id or ctx.store.node_kind(method_id)=="method"
            return (operation in specs and method_ok and have_inputs,
                    "requires a Brody/caller-selected registered operation, its declared inputs, and an optional persisted method identity")
        if action in {"change_scale", "change_granularity"}:
            root=inputs.get("fractal_root_id"); depth=inputs.get("target_depth")
            available=False
            if ctx.store.node_kind(root or "") in {"FractalStructure","FractalLevel"} and isinstance(depth,int) and 0<=depth<=20:
                frontier=[(root,0)]; seen=set()
                while frontier:
                    current,level=frontier.pop(0)
                    if current in seen or level>depth: continue
                    seen.add(current)
                    if level==depth: available=True; break
                    node=ctx.store.get_node(current) or {}
                    frontier.extend((ref,level+1) for ref in node.get("referenced_ids",[]) if ctx.store.node_kind(ref) in {"FractalStructure","FractalLevel"})
            return (available,
                    "requires a persisted explicit fractal root and an available target depth")
        if action == "change_reference_frame":
            point=ctx.store.get_node(str(inputs.get("point_id", "")))
            matrix=inputs.get("matrix"); offset=inputs.get("offset"); target=inputs.get("target_frame")
            coords=(point or {}).get("payload",{}).get("coordinates",{}); axes=list(coords)
            valid=bool(point and ctx.store.node_kind(point["id"])=="PointCloudRecord" and target and axes and len(axes)<=8)
            valid=valid and isinstance(matrix,list) and len(matrix)==len(axes) and all(isinstance(row,list) and len(row)==len(axes) for row in matrix)
            valid=valid and isinstance(offset,list) and len(offset)==len(axes)
            valid=valid and all(isinstance(value,(int,float)) and math.isfinite(float(value)) for row in matrix or [] for value in row)
            valid=valid and all(isinstance(value,(int,float)) and math.isfinite(float(value)) for value in offset or [])
            if valid:
                definitions=point.get("payload",{}).get("dimensions",{})
                valid=all(definitions.get(axis)==definitions.get(axes[0]) for axis in axes)
                valid=valid and math.isfinite(_matrix_determinant(matrix)) and abs(_matrix_determinant(matrix))>=1e-12
            return (bool(valid), "requires one persisted point and explicit finite square affine transform to a named frame")
        if action == "change_representation":
            return (bool(inputs.get("preferred_representations")), "requires caller-selected representation preferences")
        if action == "seek_independent_source":
            ids=inputs.get("preferred_source_ids",[]); known={item["id"] for item in profiles}
            return (bool(ids) and all(item in known for item in ids), "requires registered source profile IDs")
        return (False,"no native executor is registered for this action")

    def execute_reroute(ctx, exploration, action, inputs):
        applicable,condition=reroute_applicability(ctx,action,inputs)
        if not applicable:
            return {"status":"REFUSED_PRECONDITION","action":action,"condition":condition,"executed":False,"scientific_result_inferred":False}
        if action in {"change_angle","change_direction"}:
            direction=str(inputs.get("direction","reciprocal"))
            if direction not in {"forward","reverse","reciprocal"}:
                return {"status":"REFUSED_PRECONDITION","action":action,"condition":"angle must use a registered graph direction","executed":False}
            return {"status":"EXECUTED_GRAPH_RETRAVERSAL","action":action,"direction":direction,"start_record_ids":inputs["start_record_ids"],"executed":True,"output_record_ids":[]}
        if action == "change_dimension":
            definition=next(item for item in registry.invoke("doctrine.dimensions",ctx,{}) if item["name"]==inputs["dimension"])
            query=f"{exploration.get('objective','')} {definition['question']}"
            found=retrieve(ctx,query,exploration.get("domain","unknown"),{"questioning_dimension":definition["name"]},inputs.get("start_record_ids",[]),int(inputs.get("record_limit",50)),inputs.get("preferred_representations",[]))
            return {"status":"EXECUTED_DIMENSIONAL_RETRIEVAL","action":action,"dimension":definition,"records":found.get("records",[]),"output_record_ids":[x["id"] for x in found.get("records",[])],"retrieval_metrics":found.get("metrics",{}),"executed":True,"scientific_result_inferred":False}
        if action == "change_method":
            operation=inputs["operation_id"]; method_id=inputs.get("method_id")
            result=registry.invoke("method.compose",ctx,{"label":f"Brody-directed method reroute: {operation}","steps":[{"step_id":"reroute-method","operation":operation,"inputs":dict(inputs.get("operation_inputs",{}))}],"inputs":{},"context":{"exploration_id":exploration["id"],"method_id":method_id,"selection_authority":"caller_or_brody","external_cognitive_authority_remains_brody":True}})
            outputs=[]
            if result.get("plan",{}).get("id"): outputs.append(result["plan"]["id"])
            return {"status":"EXECUTED_ALLOWLISTED_METHOD" if result.get("status")=="executed_and_checked" else "METHOD_EXECUTION_PARTIAL_OR_FAILED","action":action,"operation_id":operation,"method_id":method_id,"method_execution":result,"output_record_ids":outputs,"executed":True,"scientific_result_inferred":False}
        if action in {"change_scale","change_granularity"}:
            traversal=registry.invoke("memory.fractal_traverse",ctx,{"question":exploration.get("objective",""),"objective":exploration.get("objective",""),"domain":exploration.get("domain","unknown"),"start_record_id":inputs["fractal_root_id"],"max_depth":inputs["target_depth"],"operation_budget":int(inputs.get("operation_budget",256)),"leaf_retrieval_limit":int(inputs.get("leaf_retrieval_limit",100))})
            selected=[row for row in traversal.get("fractal_navigation",{}).get("levels",[]) if row.get("depth")==inputs["target_depth"]]
            out_ids=list(dict.fromkeys([ref for row in selected for ref in row.get("explicit_member_ids",[])]))
            return {"status":"EXECUTED_EXPLICIT_HIERARCHY_TRAVERSAL" if selected else "REFUSED_TARGET_LEVEL_UNAVAILABLE","action":action,"target_depth":inputs["target_depth"],"traversal":traversal,"output_record_ids":out_ids,"executed":bool(selected),"physical_scale_invariance_asserted":False,"membership_inferred":False}
        if action == "change_reference_frame":
            point=ctx.store.get_node(inputs["point_id"]); payload=point["payload"]; axes=list(payload["coordinates"]); matrix=inputs["matrix"]; offset=inputs["offset"]
            definitions=payload.get("dimensions",{})
            axes_compatible=all(definitions.get(axis)==definitions.get(axes[0]) for axis in axes)
            if not axes_compatible:
                return {"status":"REFUSED_PRECONDITION","action":action,"condition":"affine mixing requires identical declared axis dimensions, units and frames","executed":False}
            determinant=_matrix_determinant(matrix)
            if not math.isfinite(determinant) or abs(determinant)<1e-12:
                return {"status":"REFUSED_PRECONDITION","action":action,"condition":"explicit affine transform must be nonsingular","executed":False}
            old=[float(payload["coordinates"][axis]) for axis in axes]
            transformed=[sum(float(matrix[i][j])*old[j] for j in range(len(axes)))+float(offset[i]) for i in range(len(axes))]
            coordinates=dict(zip(axes,transformed)); new_dimensions={axis:{**definitions[axis],"frame":str(inputs["target_frame"])} for axis in axes}
            target=registry.invoke("native_memory.record",ctx,{"category":"point","label":f"{point.get('label','point')} in {inputs['target_frame']}","referenced_ids":[point["id"]],"provenance_ids":point.get("provenance_ids",[]),"epistemic_status":"computed_candidate","context":{"derived_from_point_id":point["id"],"source_frame":definitions[axes[0]].get("frame"),"target_frame":inputs["target_frame"],"explicit_transform_id":inputs.get("transform_id"),"scientific_validity_established":False},"payload":{"coordinates":coordinates,"dimensions":new_dimensions,"space_id":str(inputs["target_frame"]),"axes":axes,"point_origin":"explicit_candidate_frame_transform","transform_matrix":matrix,"transform_offset":offset}})
            ctx.store.put_edge(RelationRecord(subject_id=point["id"],object_id=target["id"],participants=[point["id"],target["id"]],predicate="REFERENCE_FRAME_TRANSFORM_CANDIDATE",semantic={"matrix":matrix,"offset":offset,"source_frame":definitions[axes[0]].get("frame"),"target_frame":inputs["target_frame"],"determinant":determinant},epistemic_status="computed_candidate",uncertainty=0.5,context={"source_preserved":True,"physical_validity_established":False},provenance_ids=point.get("provenance_ids",[])))
            return {"status":"EXECUTED_EXPLICIT_REFERENCE_TRANSFORM","action":action,"source_point_id":point["id"],"target_point":target,"output_record_ids":[target["id"]],"transform":{"matrix":matrix,"offset":offset,"determinant":determinant},"source_preserved":True,"scientific_validity_established":False,"executed":True}
        if action == "change_representation":
            return {"status":"REPRESENTATION_PREFERENCE_APPLIED","action":action,"preferred_representations":inputs["preferred_representations"],"executed":True,"output_record_ids":[]}
        if action == "seek_independent_source":
            return {"status":"REGISTERED_SOURCE_PREFERENCE_APPLIED","action":action,"preferred_source_ids":inputs["preferred_source_ids"],"independence_unverified":True,"executed":True,"output_record_ids":[]}
        return {"status":"REFUSED_UNSUPPORTED","action":action,"executed":False}

    def _matrix_determinant(matrix):
        values=[[float(value) for value in row] for row in matrix]
        if len(values)==1: return values[0][0]
        total=0.0
        for column,value in enumerate(values[0]):
            minor=[row[:column]+row[column+1:] for row in values[1:]]
            total+=((-1.0)**column)*value*_matrix_determinant(minor)
        return total

    registry.register(CapabilityDescriptor(name="anti_ouroboros.reroute_executor",version="0.29",description="Execute a Brody/caller-authorized reroute using registered UWG method, dimension, fractal, graph and point-cloud operations; preserves source records and rejects unmet preconditions",inputs=["exploration", "action", "operation-specific inputs"],outputs=["operation receipt", "canonical record IDs", "applicability status"]),lambda ctx,data:execute_reroute(ctx,data["exploration"],str(data["action"]),dict(data.get("inputs",{}))))

    def perspective(ctx,payload):
        source_id=str(payload.get("source_record_id","")); source=ctx.store.get_node(source_id)
        if not source: raise ValueError("Unknown source_record_id")
        target=str(payload.get("target_representation","")).strip()
        mapping=payload.get("field_mapping",{})
        if not target: raise ValueError("target_representation is required")
        if not isinstance(mapping,dict) or not mapping: return {"status":"INSUFFICIENT_EVIDENCE","source_record_id":source_id,"target_representation":target,"missing":"An explicit field_mapping is required; no mathematical transformation is invented.","automatic_transformation":False}
        def field_value(path):
            value=source
            for part in str(path).split("."):
                if not isinstance(value,dict) or part not in value: return None
                value=value[part]
            return value
        projected={}; missing=[]
        for origin,destination in mapping.items():
            value=field_value(origin)
            if value is None: missing.append(origin)
            else: projected[str(destination)]=value
        if missing: return {"status":"INSUFFICIENT_EVIDENCE","source_record_id":source_id,"target_representation":target,"unavailable_source_fields":missing,"automatic_transformation":False}
        represented=set(str(x).split(".",1)[0] for x in mapping)
        candidates=[key for key in source if key not in {"id","schema_version","contract_name","created_at","updated_at","provenance_ids","evidence_ids"}]
        lost=sorted(set(candidates)-represented)
        record=registry.invoke("native_memory.record",ctx,{"category":"representation","label":str(payload.get("label") or f"{source.get('label',source_id)} as {target}"),"referenced_ids":[source_id],"context":{**source.get("context",{}),"representation":target,"derived_from_representation":source_id},"provenance_ids":source.get("provenance_ids",[]),"epistemic_status":"candidate","payload":{"projection":projected,"target_representation":target,"transformation":"field_projection","source_record_id":source_id,"automatic_equivalence":False}})
        transformation=PerspectiveTransformation(source_record_id=source_id,target_representation=target,transformation=str(payload.get("transformation","field_projection")),field_mapping={str(k):str(v) for k,v in mapping.items()},conditions=list(payload.get("conditions",["Only mapped fields were copied; no domain-specific mathematical transform was performed."])),invariants=list(payload.get("declared_invariants",[])),differences=["Target representation is candidate and retains a link to the original."],information_lost=lost,reversible=not lost,epistemic_status="candidate",provenance_ids=list(source.get("provenance_ids",[])))
        ctx.store.put_node(transformation,"perspective_transformation")
        link=RelationRecord(subject_id=source_id,object_id=record["id"],participants=[source_id,record["id"]],predicate="PERSPECTIVE_PROJECTION_CANDIDATE",semantic={"target_representation":target,"transformation_id":transformation.id,"field_mapping":mapping,"equivalence_asserted":False},epistemic_status="candidate",uncertainty=0.5,context={"information_lost":lost,"reversible":not lost},provenance_ids=list(source.get("provenance_ids",[])),evidence_ids=list(source.get("evidence_ids",[])))
        ctx.store.put_edge(link)
        return {"status":"candidate_projection_created","source_record_id":source_id,"target_record":record,"transformation":transformation.model_dump(),"relation":link.model_dump(),"source_preserved":ctx.store.get_node(source_id) is not None,"automatic_identity":False}

    def resume(ctx,payload):
        exploration_id=str(payload.get("exploration_id","")); prior=ctx.store.get_node(exploration_id)
        if not prior: raise ValueError("Unknown exploration_id")
        prior_continuum_id=payload.get("continuum_context_id")
        if prior_continuum_id is not None and (not isinstance(prior_continuum_id,str) or not prior_continuum_id.strip()
                or ctx.store.node_kind(prior_continuum_id)!="ContinuumContext"):
            raise ValueError("continuum_context_id must reference an existing ContinuumContext before resume starts")
        review_id=str(payload.get("review_id", ""))
        orientation=payload.get("orientation")
        if prior.get("status") in {"paused","blocked"} and not review_id and not (isinstance(orientation,str) and orientation.strip()):
            raise ValueError("A paused or blocked exploration requires a recorded human review or an explicit caller-supplied orientation")
        selected_alternative=payload.get("selected_alternative")
        reorientation_policy=payload.get("brody_reorientation_policy")
        automatic_policy_selection=None
        if selected_alternative is None and reorientation_policy is not None:
            if not isinstance(reorientation_policy,dict) or not reorientation_policy.get("policy_id") or reorientation_policy.get("decision_authority")!="Brody":
                raise ValueError("brody_reorientation_policy requires a policy_id and decision_authority='Brody'")
            order=reorientation_policy.get("action_order")
            inputs_by_action=reorientation_policy.get("inputs_by_action",{})
            if not isinstance(order,list) or not order or not isinstance(inputs_by_action,dict):
                raise ValueError("Brody policy requires a non-empty action_order and inputs_by_action object")
            current_options=registry.invoke("anti_ouroboros.reorient",ctx,{"exploration_id":exploration_id}).get("recommendations",[])
            for action in order:
                option=next((item for item in current_options if item.get("action")==action),None)
                if option is None: continue
                action_inputs=dict(inputs_by_action.get(action,{}) or {})
                action_inputs.setdefault("start_record_ids",list(prior.get("start_record_ids",[])))
                is_applicable,_=reroute_applicability(ctx,action,action_inputs)
                if is_applicable:
                    selected_alternative=option
                    payload={**payload,"reroute_inputs":action_inputs}
                    automatic_policy_selection={"policy_id":reorientation_policy["policy_id"],"decision_authority":"Brody","authority_verified":False,"selection":"first applicable action in caller-provided Brody policy order","selected_action":action}
                    break
            if selected_alternative is None:
                return {"status":"no_admissible_brody_reroute","exploration_id":exploration_id,"policy_id":reorientation_policy["policy_id"],"candidate_actions":[item.get("action") for item in current_options],"preflight":{action:reroute_applicability(ctx,action,dict(inputs_by_action.get(action,{}) or {})) for action in order},"alternative_executed":False,"reason":"No current recommendation satisfies the supplied operation preconditions."}
        reroute={}
        reroute_basis=[]
        executor_receipt=None
        if selected_alternative is not None:
            if not isinstance(selected_alternative,dict):
                raise ValueError("selected_alternative must be a recommendation object returned by anti_ouroboros.reorient")
            recommendations=registry.invoke("anti_ouroboros.reorient",ctx,{"exploration_id":exploration_id}).get("recommendations",[])
            reroute_basis=list(registry.invoke("anti_ouroboros.analyze",ctx,{"exploration_id":exploration_id}).get("findings",[]))
            signature=json.dumps(selected_alternative,ensure_ascii=False,sort_keys=True,separators=(",",":"))
            if signature not in {json.dumps(item,ensure_ascii=False,sort_keys=True,separators=(",",":")) for item in recommendations}:
                raise ValueError("selected_alternative must exactly match a current persisted anti-Ouroboros recommendation")
            action=selected_alternative.get("action")
            if action=="request_human_review":
                review=registry.invoke("ouroboros.request_orientation",ctx,{"exploration_id":exploration_id,"question":"Choose an alternative exploration route; existing history is preserved.","options":[json.dumps(item,ensure_ascii=False,sort_keys=True) for item in recommendations],"evidence_ids":payload.get("evidence_ids",[])})
                return {"status":"human_orientation_requested","exploration_id":exploration_id,"review":review,"alternative_executed":False}
            if action=="change_direction":
                direction=selected_alternative.get("direction")
                if direction not in {"forward","reverse","reciprocal","cross_domain","upscale","alternate_representation"}:
                    raise ValueError("The selected direction is not registered")
                reroute["directions"]=[direction]
                orientation=orientation or f"apply recommended exploration direction: {direction}"
            elif action=="change_representation":
                representations=payload.get("preferred_representations",[])
                if not isinstance(representations,list) or not representations:
                    raise ValueError("change_representation requires explicit preferred_representations from the caller")
                reroute["preferred_representations"]=representations
                orientation=orientation or "apply caller-selected representation preferences"
            elif action=="seek_independent_source":
                source_ids=payload.get("preferred_source_ids",[])
                known={item["id"] for item in profiles}
                if not isinstance(source_ids,list) or not source_ids or any(item not in known for item in source_ids):
                    raise ValueError("seek_independent_source requires explicit registered source profile IDs")
                reroute["preferred_source_ids"]=source_ids[:5]
                orientation=orientation or "seek caller-selected alternative provider; independence remains unverified"
            elif action in {"change_method","change_dimension","change_granularity","change_scale","change_angle","change_reference_frame"}:
                executor_inputs=dict(payload.get("reroute_inputs") or {})
                executor_inputs.setdefault("start_record_ids",list(prior.get("start_record_ids",[])))
                executor_receipt=registry.invoke("anti_ouroboros.reroute_executor",ctx,{"exploration":prior,"action":action,"inputs":executor_inputs})
                if not executor_receipt.get("executed"):
                    return {"status":executor_receipt.get("status","REFUSED_PRECONDITION"),"exploration_id":exploration_id,"selected_alternative":selected_alternative,"executor":executor_receipt,"alternative_executed":False,"history_preserved":True}
                reroute["start_record_ids"]=list(dict.fromkeys([*prior.get("start_record_ids",[]),*executor_receipt.get("output_record_ids",[]),*executor_inputs.get("start_record_ids",[])]))
                if action=="change_angle":
                    reroute["directions"]=[executor_receipt["direction"]]
                    orientation=orientation or f"Brody-directed change of exploration angle: {executor_receipt['direction']}"
                elif action=="change_dimension":
                    orientation=orientation or f"Brody-directed optional dimension: {executor_receipt['dimension']['name']}"
                elif action=="change_method":
                    orientation=orientation or f"Brody-directed allowlisted method operation: {executor_receipt['operation_id']}"
                elif action in {"change_scale","change_granularity"}:
                    orientation=orientation or f"Brody-directed explicit fractal depth: {executor_receipt['target_depth']}"
                elif action=="change_reference_frame":
                    orientation=orientation or f"Brody-directed explicit reference frame: {executor_inputs['target_frame']}"
            else:
                return {"status":"orientation_candidate_not_executable","exploration_id":exploration_id,"selected_alternative":selected_alternative,"alternative_executed":False,"limitation":"No registered operation currently implements this recommendation; no scale change is inferred."}
        reload_receipt=None
        if payload.get("reload_pack") is not None:
            reload_receipt=registry.invoke("memory.session_reload_verify",ctx,{"pack":payload["reload_pack"]})
            if reload_receipt.get("status")!="RELOAD_CONTEXT_VERIFIED" or reload_receipt.get("exploration_id")!=exploration_id or not reload_receipt.get("resume_allowed"):
                raise ValueError("SRL reload context is stale, invalid, or belongs to another exploration")
        resume_orientation=orientation if isinstance(orientation,str) and orientation.strip() else ("continue from persisted frontier" if prior.get("status")=="active" else "")
        resumed=registry.invoke("ouroboros.resume",ctx,{"exploration_id":exploration_id,"orientation":resume_orientation,"review_id":review_id,"decision":payload.get("decision",""),"reason":"Dynamic exploration resumed using persisted graph state","actor":payload.get("actor","human_review" if review_id else "caller_supplied")})
        reload_context={"srl_reload":{"session_id":reload_receipt.get("session_id"),"reload_zone":reload_receipt.get("reload_zone"),"pack_sha256":reload_receipt.get("pack_sha256"),"verified_record_ids":reload_receipt.get("verified_record_ids",[]),"context_summary":reload_receipt.get("context_summary",{}),"context_consumed":True}} if reload_receipt else {}
        anchors=reload_receipt.get("resume_anchor_ids",[]) if reload_receipt else []
        prior_step_ids={item["id"] for item in ctx.store.list_nodes("exploration_step",1000) if item.get("exploration_id")==exploration_id}
        prior_outcomes=[item for item in ctx.store.list_nodes("exploration_outcome",1000) if item.get("exploration_id")==exploration_id]
        result=run(ctx,{"objective":prior.get("objective",""),"domain":prior.get("domain","unknown"),"context":{**dict(prior.get("context") or {}),**reload_context},"exploration_id":exploration_id,"start_record_ids":list(dict.fromkeys([*prior.get("start_record_ids",[]),*anchors,*payload.get("start_record_ids",[])])),"allow_acquisition":bool(payload.get("allow_acquisition",False)),"source_limit":int(payload.get("source_limit",2)),"record_limit":int(payload.get("record_limit",50)),"operation_budget":int(payload.get("operation_budget",64)),"max_depth":int(payload.get("max_depth",3)),"max_runtime_seconds":int(payload.get("max_runtime_seconds",45)),**reroute})
        reroute_receipt=None
        if selected_alternative is not None:
            all_steps=[item for item in ctx.store.list_nodes("exploration_step",1000) if item.get("exploration_id")==exploration_id]
            new_steps=[item for item in all_steps if item["id"] not in prior_step_ids]
            outcomes=[item for item in ctx.store.list_nodes("exploration_outcome",1000) if item.get("exploration_id")==exploration_id]
            prior_contribution={kind:sum(kind in item.get("contribution_types",[]) for item in prior_outcomes) for kind in ("new_information","new_evidence","new_relation","new_interpretation","representation_change","precision_gain","uncertainty_reduced","uncertainty_increased","refutation_candidate","repetition","blocked","inconclusive")}
            after_contribution={kind:sum(kind in item.get("contribution_types",[]) for item in outcomes) for kind in prior_contribution}
            contribution_delta={kind:after_contribution[kind]-prior_contribution[kind] for kind in prior_contribution}
            reroute_receipt={"record_type":"anti_ouroboros_reroute","id":stable_identifier("worldgraph.anti_ouroboros_reroute",exploration_id,resumed["revision"]["id"],canonical_fingerprint(json.dumps(selected_alternative,sort_keys=True))),"exploration_id":exploration_id,"objective":prior.get("objective",""),"basis_finding_ids":[item.get("id") for item in reroute_basis],"selected_alternative":selected_alternative,"brody_policy_selection":automatic_policy_selection,"executor_receipt":executor_receipt,"orientation":resume_orientation,"authorized_inputs":{"directions":reroute.get("directions",[]),"preferred_representations":reroute.get("preferred_representations",[]),"preferred_source_ids":reroute.get("preferred_source_ids",[]),"allow_acquisition":bool(payload.get("allow_acquisition",False))},"previous_step_ids":sorted(prior_step_ids),"new_step_ids":[item["id"] for item in new_steps],"previous_result":{"status":prior.get("status"),"step_count":len(prior_step_ids),"outcome_contributions":prior_contribution},"resumed_result":{"status":result.get("status"),"step_count":len(all_steps),"outcome_contributions":after_contribution,"progress":result.get("progress",{})},"contribution_delta":contribution_delta,"productive_contribution_observed":any(value>0 for key,value in contribution_delta.items() if key not in {"repetition","blocked","inconclusive"}),"epistemic_circularity_inferred":False,"history_preserved":True,"created_at":utc_now()}
            ctx.store.put_node(reroute_receipt,"anti_ouroboros_reroute")
            ctx.store.put_edge(RelationRecord(subject_id=exploration_id,object_id=reroute_receipt["id"],participants=[exploration_id,reroute_receipt["id"]],predicate="HAS_ANTI_OUROBOROS_REROUTE",semantic={"action":selected_alternative.get("action"),"history_preserved":True,"productive_contribution_observed":reroute_receipt["productive_contribution_observed"],"epistemic_circularity_inferred":False},epistemic_status="candidate",uncertainty=0.0,context={"new_step_count":len(new_steps)}))
            for finding in reroute_basis:
                if finding.get("id"):
                    ctx.store.put_edge(RelationRecord(subject_id=reroute_receipt["id"],object_id=finding["id"],participants=[reroute_receipt["id"],finding["id"]],predicate="RESPONDS_TO_ANTI_OUROBOROS_FINDING",semantic={"classification":finding.get("classification")},epistemic_status="candidate",uncertainty=0.0))
            ctx.store.save_event("anti_ouroboros.reroute_executed",reroute_receipt)
        continuum_receipt=None
        if prior_continuum_id is not None:
            observed_ids=list(dict.fromkeys([exploration_id,*anchors,*((reload_receipt or {}).get("verified_record_ids",[]))]))[:500]
            observed_ids=[item for item in observed_ids if ctx.store.get_node(item) is not None]
            continuum_receipt=registry.invoke("memory.continuum_resume",ctx,{
                "prior_context_id":prior_continuum_id,
                "label":f"Resume state for exploration {exploration_id}",
                "reason":"Caller requested an explicit Continuum continuation after exploration resume",
                "event_ids":observed_ids,
                "current_state":{"exploration_id":exploration_id,"objective":prior.get("objective",""),
                    "domain":prior.get("domain","unknown"),"resume_status":result.get("status"),
                    "progress":result.get("progress",{}),
                    "retrieved_record_ids":[item.get("id") for item in result.get("final_retrieval",{}).get("records",[]) if item.get("id")],
                    "reload_pack_sha256":(reload_receipt or {}).get("pack_sha256"),
                    "decision_authority":"caller","automatic_reintegration":False}})
        result["resumed_from_exploration_id"]=exploration_id; result["resume_revision"]=resumed.get("revision"); result["anti_ouroboros_reroute"]=reroute_receipt; result["brody_policy_selection"]=automatic_policy_selection; result["srl_reload_consumed"]=reload_receipt; result["continuum_resume_consumed"]=continuum_receipt; return result

    handlers={"dynamic_exploration.discover":discover,"dynamic_exploration.run":run,"dynamic_exploration.progress":progress,"dynamic_exploration.reorient":reorient,"dynamic_exploration.resume":resume,"dynamic_exploration.perspective":perspective}
    descriptions={"dynamic_exploration.discover":"Identify graph knowledge gaps, optional questioning dimensions, methods and bounded source/path candidates","dynamic_exploration.run":"Plan and optionally execute bounded allowlisted source acquisitions through the canonical research pipeline","dynamic_exploration.progress":"Retrieve persisted dynamic exploration progress, gaps and candidate paths","dynamic_exploration.reorient":"Request a contextual human orientation while preserving the exploration history","dynamic_exploration.resume":"Resume a persisted exploration using verified SRL anchors; optionally consume an explicitly selected prior ContinuumContext","dynamic_exploration.perspective":"Create a provenance-linked explicit field projection without inventing mathematical transformations"}
    for name,handler in handlers.items(): registry.register(CapabilityDescriptor(name=name,version="0.12",description=descriptions[name]),handler)

