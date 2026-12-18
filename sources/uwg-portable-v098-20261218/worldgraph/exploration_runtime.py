"""Ouroboros exploration capabilities registered on the existing runtime."""
from __future__ import annotations

import json

from .contracts import (
    AntiOuroborosFinding, CapabilityDescriptor, ExplorationObstacle, ExplorationOutcome,
    ExplorationPath, ExplorationRecord, ExplorationRevision, ExplorationStep,
    HypothesisRecord, OuroborosTrace, RelationRecord, HumanReviewRequest,
    stable_identifier, utc_now,
)
from .exploration import canonical_fingerprint, dependency_lineage, reciprocal_candidate, relation_cycles, reorientation_options, step_dependency_cycles


def install_exploration_capabilities(engine, registry):
    """Install the exploration lifecycle into the one canonical CapabilityRegistry."""
    def get_exploration(exploration_id):
        record=engine.store.get_node(exploration_id)
        if not record or engine.store.node_kind(exploration_id)!="exploration": raise ValueError(f"Unknown exploration: {exploration_id}")
        return record

    def persist(record,kind,event):
        engine.store.put_node(record,kind)
        value=record.model_dump(); engine.store.save_event(event,value)
        engine.events.emit({"type":event,"record_id":value.get("id"),"exploration_id":value.get("exploration_id")})
        return value

    def link(source_id,target_id,predicate,*,context=None,provenance_ids=None):
        relation=RelationRecord(id=stable_identifier("worldgraph.exploration_link",source_id,predicate,target_id),subject_id=source_id,object_id=target_id,participants=[source_id,target_id],predicate=predicate,epistemic_status="observed",uncertainty=0.0,context=context or {},provenance_ids=provenance_ids or [])
        engine.store.put_edge(relation)
        engine.events.emit({"type":"exploration.graph_linked","relation_id":relation.id,"source_id":source_id,"target_id":target_id,"predicate":predicate})
        return relation

    def start(ctx,payload):
        objective=str(payload.get("objective","")).strip()
        if not objective: raise ValueError("objective is required")
        starts=list(dict.fromkeys(str(item) for item in payload.get("start_record_ids",[]) if str(item)))
        missing=[item for item in starts if not engine.store.get_node(item) and not engine.store.get_relation(item)]
        if missing: raise ValueError("Unknown start record IDs: "+", ".join(missing))
        exploration=ExplorationRecord(objective=objective,domain=str(payload.get("domain","unknown")),context=dict(payload.get("context",{})),start_record_ids=starts,open_questions=list(payload.get("open_questions",[])),directions_explored=[])
        engine.store.put_node(exploration,"exploration")
        paths=[]
        for direction in list(dict.fromkeys(payload.get("directions",["forward"]))):
            if direction not in {"forward","reverse","reciprocal","upscale","downscale","cross_domain","alternate_representation"}: raise ValueError(f"Unsupported exploration direction: {direction}")
            path=ExplorationPath(exploration_id=exploration.id,label=f"{direction} exploration of {objective[:100]}",direction=direction,start_record_ids=starts,domain=exploration.domain,context={"orientation":"candidate_direction"})
            engine.store.put_node(path,"exploration_path"); link(exploration.id,path.id,"HAS_EXPLORATION_PATH")
            paths.append(path)
        exploration.path_ids=[item.id for item in paths]; exploration.directions_explored=[item.direction for item in paths]; exploration.updated_at=utc_now()
        engine.store.put_node(exploration,"exploration"); engine.store.save_event("ouroboros.exploration_started",{"exploration":exploration.model_dump(),"path_ids":exploration.path_ids})
        return {"exploration":exploration.model_dump(),"paths":[item.model_dump() for item in paths],"runtime":"central","graph":"shared_sqlite"}
    registry.register(CapabilityDescriptor(name="ouroboros.start",description="Start a structured exploration in the shared graph",inputs=["objective","domain","start_record_ids","directions"],outputs=["ExplorationRecord","ExplorationPath"]),start)

    def get_trace(ctx,payload):
        exploration=get_exploration(payload["exploration_id"])
        paths=[item for item in engine.store.list_nodes("exploration_path",1000) if item.get("exploration_id")==exploration["id"]]
        steps=[item for item in engine.store.list_nodes("exploration_step",1000) if item.get("exploration_id")==exploration["id"]]
        outcomes=[item for item in engine.store.list_nodes("exploration_outcome",1000) if item.get("exploration_id")==exploration["id"]]
        obstacles=[item for item in engine.store.list_nodes("exploration_obstacle",1000) if item.get("exploration_id")==exploration["id"]]
        revisions=[item for item in engine.store.list_nodes("exploration_revision",1000) if item.get("exploration_id")==exploration["id"]]
        findings=[item for item in engine.store.list_nodes("anti_ouroboros_finding",1000) if item.get("exploration_id")==exploration["id"]]
        for collection in (paths,steps,outcomes,obstacles,revisions,findings): collection.sort(key=lambda item:item.get("created_at",""))
        trace=OuroborosTrace(id=stable_identifier("worldgraph.ouroboros_trace",exploration["id"],exploration.get("updated_at")),exploration_id=exploration["id"],path_ids=[item["id"] for item in paths],step_ids=[item["id"] for item in steps],dependency_roots=sorted(set(dependency_lineage(engine.store,exploration.get("source_ids",[]))["root_source_ids"])),outcome_ids=[item["id"] for item in outcomes],obstacle_ids=[item["id"] for item in obstacles],revision_ids=[item["id"] for item in revisions],resume_status=exploration["status"])
        trace_data=persist(trace,"ouroboros_trace","ouroboros.trace_created"); link(exploration["id"],trace.id,"HAS_OUROBOROS_TRACE")
        return {"exploration":exploration,"trace":trace_data,"paths":paths,"steps":steps,"outcomes":outcomes,"obstacles":obstacles,"revisions":revisions,"findings":findings}
    registry.register(CapabilityDescriptor(name="ouroboros.trace",description="Retrieve structured exploration trajectories and dependencies",inputs=["exploration_id"],outputs=["OuroborosTrace","paths","steps","outcomes","obstacles"]),get_trace)

    def create_hypothesis(ctx,payload):
        exploration=get_exploration(payload["exploration_id"])
        sources=list(dict.fromkeys(payload.get("source_ids",[]))); basis=list(dict.fromkeys(payload.get("basis_ids",[])))
        if any(engine.store.node_kind(source)!="source" for source in sources): raise ValueError("Every source_id must refer to a persisted source record")
        if any(not engine.store.get_node(item) and not engine.store.get_relation(item) for item in basis): raise ValueError("basis_ids must refer to persisted graph records")
        hypothesis=HypothesisRecord(exploration_id=exploration["id"],statement=payload["statement"],basis_ids=basis,source_ids=sources,status=payload.get("status","candidate"),uncertainty=float(payload.get("uncertainty",0.7)),context=dict(payload.get("context",{})))
        persist(hypothesis,"exploration_hypothesis","ouroboros.hypothesis_recorded")
        exploration["hypothesis_ids"].append(hypothesis.id); exploration["hypothesis_ids"]=list(dict.fromkeys(exploration["hypothesis_ids"])); exploration["updated_at"]=utc_now(); engine.store.put_node(exploration,"exploration")
        link(exploration["id"],hypothesis.id,"HAS_EXPLORATION_HYPOTHESIS",context={"epistemic_status":hypothesis.status},provenance_ids=sources)
        for basis_id in basis: link(hypothesis.id,basis_id,"HYPOTHESIS_BASED_ON",context={"status":hypothesis.status},provenance_ids=sources)
        for source_id in sources: link(hypothesis.id,source_id,"HYPOTHESIS_REFERENCED_SOURCE",context={"status":hypothesis.status},provenance_ids=sources)
        return hypothesis.model_dump()
    registry.register(CapabilityDescriptor(name="ouroboros.hypothesis",description="Persist a scoped hypothesis without promotion",inputs=["exploration_id","statement","basis_ids","source_ids"],outputs=["HypothesisRecord"]),create_hypothesis)

    def record_obstacle(ctx,payload):
        exploration=get_exploration(payload["exploration_id"]); code=str(payload.get("code","unspecified")).strip() or "unspecified"
        blocking_ids=list(dict.fromkeys(payload.get("blocking_ids",[])))
        if any(not engine.store.get_node(item) and not engine.store.get_relation(item) for item in blocking_ids): raise ValueError("blocking_ids must reference persisted graph records")
        previous=[]
        for item in engine.store.list_nodes("exploration_obstacle",1000):
            owner=engine.store.get_node(item.get("exploration_id","")) or {}
            if item.get("code")==code and item.get("status")=="open" and owner.get("domain")==exploration.get("domain"): previous.append(item)
        obstacle=ExplorationObstacle(exploration_id=exploration["id"],code=code,description=str(payload.get("description","")),blocking_ids=blocking_ids,repeated_count=len(previous)+1,resolution_options=list(payload.get("resolution_options",[])),context=dict(payload.get("context",{})))
        persist(obstacle,"exploration_obstacle","ouroboros.obstacle_recorded")
        exploration["obstacle_ids"].append(obstacle.id); exploration["obstacle_ids"]=list(dict.fromkeys(exploration["obstacle_ids"])); exploration["updated_at"]=utc_now(); engine.store.put_node(exploration,"exploration")
        link(exploration["id"],obstacle.id,"HAS_EXPLORATION_OBSTACLE",context={"code":code,"repeated_count":obstacle.repeated_count})
        return {"obstacle":obstacle.model_dump(),"repeated":len(previous)>0,"matching_obstacle_ids":[item["id"] for item in previous]}
    registry.register(CapabilityDescriptor(name="ouroboros.obstacle",description="Record exploration barriers and repeated blockers in the shared graph"),record_obstacle)

    def add_step(ctx,payload):
        exploration=get_exploration(payload["exploration_id"])
        if exploration["status"] not in {"active","paused","blocked"}: raise ValueError("Cannot append a step to a terminal exploration")
        operation=str(payload.get("operation","inspect")); direction=str(payload.get("direction","forward")); query=str(payload.get("query",""))
        from_ids=list(dict.fromkeys(payload.get("from_ids",[]))); to_ids=list(dict.fromkeys(payload.get("to_ids",[]))); relation_ids=list(dict.fromkeys(payload.get("relation_ids",[])))
        for item_id in [*from_ids,*to_ids,*payload.get("input_ids",[]),*payload.get("output_ids",[])]:
            if not engine.store.get_node(item_id) and not engine.store.get_relation(item_id): raise ValueError(f"Unknown referenced graph record: {item_id}")
        for relation_id in relation_ids:
            if not engine.store.get_relation(relation_id): raise ValueError(f"Unknown relation_id: {relation_id}")
        source_ids=list(dict.fromkeys(payload.get("source_ids",[])))
        if any(engine.store.node_kind(item)!="source" for item in source_ids): raise ValueError("source_ids must refer to persisted sources")
        prior_step_ids={item["id"] for item in engine.store.list_nodes("exploration_step",1000) if item.get("exploration_id")==exploration["id"]}
        if any(item not in prior_step_ids for item in payload.get("depends_on_step_ids",[])): raise ValueError("depends_on_step_ids must reference prior steps in this exploration; use ouroboros.dependencies to revise a declared dependency graph")
        path=engine.store.get_node(str(payload.get("path_id",""))) if payload.get("path_id") else None
        if path and path.get("exploration_id")!=exploration["id"]: raise ValueError("path_id belongs to another exploration")
        fingerprint=canonical_fingerprint(json.dumps({"operation":operation,"direction":direction,"query":query,"from":from_ids,"to":to_ids,"relations":relation_ids,"scale":payload.get("scale"),"representation":payload.get("representation")},ensure_ascii=False,sort_keys=True))
        prior_steps=engine.store.list_nodes("exploration_step",1000)
        earlier=[item for item in prior_steps if item.get("exploration_id")==exploration["id"] and item.get("context",{}).get("fingerprint")==fingerprint]
        historical=[]
        for item in prior_steps:
            if item.get("exploration_id")==exploration["id"] or item.get("context",{}).get("fingerprint")!=fingerprint: continue
            previous_exploration=engine.store.get_node(item.get("exploration_id","")) or {}
            if previous_exploration.get("domain")==exploration.get("domain") and canonical_fingerprint(previous_exploration.get("objective"))==canonical_fingerprint(exploration.get("objective")): historical.append(item)
        step=ExplorationStep(exploration_id=exploration["id"],path_id=str(payload.get("path_id","")),operation=operation,direction=direction,query=query,from_ids=from_ids,to_ids=to_ids,relation_ids=relation_ids,source_ids=source_ids,hypothesis_ids=list(dict.fromkeys(payload.get("hypothesis_ids",[]))),input_ids=list(dict.fromkeys(payload.get("input_ids",[]))),output_ids=list(dict.fromkeys(payload.get("output_ids",[]))),depends_on_step_ids=list(dict.fromkeys(payload.get("depends_on_step_ids",[]))),scale=str(payload.get("scale","unspecified")),representation=str(payload.get("representation","unspecified")),context={**dict(payload.get("context",{})),"fingerprint":fingerprint,"exact_content_fingerprint":True},obstacle_ids=list(dict.fromkeys(payload.get("obstacle_ids",[]))),epistemic_status=str(payload.get("epistemic_status","candidate")))
        persist(step,"exploration_step","ouroboros.step_recorded")
        path=engine.store.get_node(step.path_id) if step.path_id else None
        if not path:
            path=ExplorationPath(exploration_id=exploration["id"],label=f"{direction}: {query[:100] or operation}",direction=direction,start_record_ids=from_ids,domain=exploration["domain"],scale=step.scale,context={"generated_by_step":step.id})
            engine.store.put_node(path,"exploration_path"); link(exploration["id"],path.id,"HAS_EXPLORATION_PATH"); path=path.model_dump()
        path["steps"].append(step.id); path["steps"]=list(dict.fromkeys(path["steps"])); path["end_record_ids"]=to_ids; engine.store.put_node(path,"exploration_path")
        link(path["id"],step.id,"HAS_EXPLORATION_STEP")
        for record_id in list(dict.fromkeys([*from_ids,*to_ids,*relation_ids,*source_ids,*step.hypothesis_ids,*step.input_ids,*step.output_ids,*step.obstacle_ids])):
            link(step.id,record_id,"EXAMINES",context={"direction":direction,"operation":operation})
        exploration["path_ids"]=list(dict.fromkeys([*exploration["path_ids"],path["id"]])); exploration["directions_explored"]=list(dict.fromkeys([*exploration["directions_explored"],direction])); exploration["source_ids"]=list(dict.fromkeys([*exploration["source_ids"],*source_ids])); exploration["updated_at"]=utc_now(); engine.store.put_node(exploration,"exploration")
        previous_outputs={item_id for prior in engine.store.list_nodes("exploration_step",1000) if prior["exploration_id"]==exploration["id"] and prior["id"]!=step.id for item_id in prior.get("output_ids",[])}
        new_outputs=[item for item in step.output_ids if item not in previous_outputs]
        repeated=bool(earlier or historical) and not new_outputs
        uncertainty_before=payload.get("uncertainty_before"); uncertainty_after=payload.get("uncertainty_after"); metric_context=dict(payload.get("metric_context",{}))
        if (uncertainty_before is None)!=(uncertainty_after is None): raise ValueError("uncertainty_before and uncertainty_after must be supplied together")
        if uncertainty_before is not None and not metric_context.get("measure"): raise ValueError("metric_context.measure is required for an uncertainty comparison")
        if payload.get("result_kind")=="refutation_candidate":
            has_contradiction=any((engine.store.get_relation(item) or {}).get("predicate") in {"CONTRADICTS","CONTRADICTION_CANDIDATE"} for item in step.input_ids+step.output_ids)
            has_refuting_evidence=any((engine.store.get_node(item) or {}).get("stance") in {"refutes","contradicts"} for item in step.input_ids+step.output_ids)
            if not (has_contradiction or has_refuting_evidence): raise ValueError("refutation_candidate requires a persisted contradiction relation or refuting evidence")
        if repeated: classification="repetition"; contributions=[]; justification="An identical normalized operation, direction, graph references, scale and representation already exists in this or an equivalent prior exploration."
        elif step.obstacle_ids and not new_outputs: classification="blocked"; contributions=["obstacle_recorded"]; justification="The step recorded a blocker without a new output representation."
        elif uncertainty_before is not None and uncertainty_after<uncertainty_before: classification="uncertainty_reduced"; contributions=["uncertainty_reduced"]; justification="The caller supplied a lower value for the same explicitly named uncertainty measure; this is a recorded measure, not an inferred truth judgment."
        elif uncertainty_before is not None and uncertainty_after>uncertainty_before: classification="uncertainty_increased"; contributions=["uncertainty_increased"]; justification="The caller supplied a higher value for the same explicitly named uncertainty measure."
        elif new_outputs:
            kinds={engine.store.node_kind(item) for item in new_outputs}; relation_outputs={item for item in new_outputs if engine.store.get_relation(item)}
            if payload.get("result_kind")=="refutation_candidate": classification="refutation_candidate"; contributions=["refutation_candidate"]
            elif relation_outputs: classification="new_relation"; contributions=["new_relation"]
            elif "evidence" in kinds: classification="new_evidence"; contributions=["new_evidence"]
            elif step.scale!="unspecified" or step.representation!="unspecified": classification="representation_change"; contributions=["representation_change"]
            else: classification="new_information"; contributions=["new_information"]
            justification="Graph record identifiers were first linked to this exploration trace; this does not assert that the records were created in this step or validated as true."
        else: classification="inconclusive"; contributions=[]; justification="No new graph output was recorded; this is not evidence that the hypothesis is false."
        outcome=ExplorationOutcome(exploration_id=exploration["id"],step_id=step.id,classification=classification,contribution_types=contributions,new_record_ids=new_outputs,reused_record_ids=list(dict.fromkeys([*step.input_ids,*step.from_ids])),source_ids=source_ids,obstacle_ids=step.obstacle_ids,uncertainty_before=uncertainty_before,uncertainty_after=uncertainty_after,justification=justification,provenance_ids=source_ids,novelty_scope="first_linked_to_exploration_trace",epistemic_status="candidate",metric_context=metric_context)
        persist(outcome,"exploration_outcome","ouroboros.outcome_recorded"); exploration["outcome_ids"].append(outcome.id); exploration["outcome_ids"]=list(dict.fromkeys(exploration["outcome_ids"])); exploration["updated_at"]=utc_now(); engine.store.put_node(exploration,"exploration"); link(exploration["id"],outcome.id,"HAS_EXPLORATION_OUTCOME")
        link(step.id,outcome.id,"HAS_EXPLORATION_OUTCOME")
        for record_id in list(dict.fromkeys([*outcome.new_record_ids,*outcome.reused_record_ids,*outcome.source_ids,*outcome.obstacle_ids])): link(outcome.id,record_id,"OUTCOME_REFERENCES",context={"classification":classification})
        finding=None
        if repeated:
            finding=AntiOuroborosFinding(exploration_id=exploration["id"],finding_type="repeated_path",classification="unproductive_repeat_candidate",record_ids=[item["id"] for item in [*earlier,*historical]]+[step.id],source_ids=source_ids,repeated_fingerprint=fingerprint,explanation="Exact normalized path fingerprint repeats; natural-language paraphrase equivalence is not inferred.",recommendations=reorientation_options(exploration,repeated=True))
            persist(finding,"anti_ouroboros_finding","anti_ouroboros.finding_recorded")
        return {"step":step.model_dump(),"path":path,"outcome":outcome.model_dump(),"repetition_finding":finding.model_dump() if finding else None,"new_record_ids":new_outputs}
    registry.register(CapabilityDescriptor(name="ouroboros.step",description="Append a graph-linked exploration step and classify its observed contribution",inputs=["exploration_id","operation","direction","query","input_ids","output_ids"],outputs=["ExplorationStep","ExplorationOutcome"]),add_step)

    def declare_step_dependencies(ctx,payload):
        exploration=get_exploration(payload["exploration_id"]); step_ids=list(dict.fromkeys(payload.get("step_ids",[])))
        if not step_ids: raise ValueError("step_ids are required")
        updates=[]
        all_steps={item["id"]:item for item in engine.store.list_nodes("exploration_step",1000) if item.get("exploration_id")==exploration["id"]}
        for step_id in step_ids:
            if step_id not in all_steps: raise ValueError(f"Unknown exploration step: {step_id}")
        for step_id,dependencies in payload.get("dependencies",{}).items():
            if step_id not in step_ids: raise ValueError("dependency keys must be included in step_ids")
            dependencies=list(dict.fromkeys(dependencies))
            if any(dependency not in all_steps for dependency in dependencies): raise ValueError("All declared dependencies must reference steps in this exploration")
            before=dict(all_steps[step_id]); after={**before,"depends_on_step_ids":dependencies}
            revision=ExplorationRevision(exploration_id=exploration["id"],reason="Declared reasoning dependency update",decision="dependency_annotation",actor=str(payload.get("actor","system")),affected_record_ids=[step_id,*dependencies])
            engine.store.put_node(after,"exploration_step"); engine.store.put_node(revision,"exploration_revision"); engine.store.save_event("ouroboros.step_dependency_declared",{"before":before,"after":after,"revision":revision.model_dump()}); link(exploration["id"],revision.id,"HAS_EXPLORATION_REVISION"); link(revision.id,step_id,"REVISES_EXPLORATION_STEP"); all_steps[step_id]=after
            updates.append({"step_id":step_id,"depends_on_step_ids":dependencies,"revision_id":revision.id})
        cycles=step_dependency_cycles(list(all_steps.values()))
        return {"updated_dependencies":updates,"cognitive_dependency_cycles":cycles,"classification":"cognitive_circularity_candidate" if cycles else "no_declared_dependency_cycle","history_preserved":True,"automatic_resolution":False}
    registry.register(CapabilityDescriptor(name="ouroboros.dependencies",description="Record explicit reasoning dependencies between steps with revision history"),declare_step_dependencies)

    def reciprocal(ctx,payload):
        exploration=get_exploration(payload["exploration_id"]); relation=engine.store.get_relation(payload["relation_id"])
        if not relation: raise ValueError("Unknown relation_id")
        candidate=reciprocal_candidate(relation)
        source_ids=[item for item in relation.get("provenance_ids",[]) if engine.store.node_kind(item)=="source"]
        step_result=add_step(ctx,{"exploration_id":exploration["id"],"operation":"reciprocal_exploration","direction":"reciprocal","query":payload.get("query",f"Explore {candidate['source_id']} toward {candidate['target_id']}"),"from_ids":[candidate["source_id"]],"to_ids":[candidate["target_id"]],"relation_ids":[relation["id"]],"source_ids":source_ids,"input_ids":[relation["id"]],"scale":payload.get("scale","unspecified"),"representation":payload.get("representation","unspecified"),"context":{"reciprocal_candidate":candidate,"direction_not_assumed_symmetric":True}})
        return {"candidate":candidate,"step":step_result}
    registry.register(CapabilityDescriptor(name="exploration.reciprocal",description="Explore a typed relation from its opposite endpoint without assuming symmetry",inputs=["exploration_id","relation_id"],outputs=["directional reciprocal candidate"]),reciprocal)

    def fractal(ctx,payload):
        exploration=get_exploration(payload["exploration_id"]); source_ids=list(dict.fromkeys(payload.get("from_record_ids",[]))); target_ids=list(dict.fromkeys(payload.get("to_record_ids",[])))
        if not source_ids or not target_ids: raise ValueError("from_record_ids and to_record_ids must be explicit")
        all_ids=[*source_ids,*target_ids]
        missing=[item for item in all_ids if not engine.store.get_node(item) and not engine.store.get_relation(item)]
        if missing: raise ValueError("Unknown scale-comparison record IDs: "+", ".join(missing))
        def signature(item_id):
            record=engine.store.get_node(item_id) or engine.store.get_relation(item_id) or {}
            edges=engine.store.traverse(item_id,depth=1)
            return {"id":item_id,"kind":engine.store.node_kind(item_id) or "relation","domain":record.get("domain") or record.get("semantic",{}).get("domain","unknown"),"record_type":record.get("record_type",record.get("entity_type",record.get("predicate","unknown"))),"relation_predicates":sorted(item.get("predicate","") for item in edges),"property_keys":sorted(key for key in record if key not in {"id","schema_version","contract_name","label","content","definition","source_excerpt"})}
        left=[signature(item) for item in source_ids]; right=[signature(item) for item in target_ids]
        common=set.intersection(*(set(item["relation_predicates"]) for item in [*left,*right])) if left and right else set()
        comparison={"from_scale":str(payload.get("from_scale","unspecified")),"to_scale":str(payload.get("to_scale","unspecified")),"from_structures":left,"to_structures":right,"shared_relation_predicates":sorted(common),"structural_overlap_candidate":bool(common),"equivalence_asserted":False,"invariance_assumed":False,"conditions":list(payload.get("conditions",[])),"epistemic_status":"candidate" if common else "insufficient_evidence"}
        candidate_relations=[]
        if common:
            for source_id in source_ids[:20]:
                for target_id in target_ids[:20]:
                    relation=RelationRecord(id=stable_identifier("worldgraph.multiscale_candidate",exploration["id"],source_id,target_id,comparison["from_scale"],comparison["to_scale"]),subject_id=source_id,object_id=target_id,participants=[source_id,target_id],predicate="MULTISCALE_STRUCTURAL_CORRESPONDENCE",semantic={"comparison":comparison},compatibility_conditions=[*comparison["conditions"],"Structural overlap does not establish semantic equivalence or scale invariance."],epistemic_status="candidate",uncertainty=0.6,context={"from_scale":comparison["from_scale"],"to_scale":comparison["to_scale"],"equivalence_asserted":False})
                    engine.store.put_edge(relation); candidate_relations.append(relation.id)
        step_result=add_step(ctx,{"exploration_id":exploration["id"],"operation":"scale_comparison","direction":"upscale" if payload.get("to_scale")=="global" else "downscale","query":payload.get("query","Compare explicit graph structures across scales"),"from_ids":source_ids,"to_ids":target_ids,"relation_ids":candidate_relations,"input_ids":all_ids,"output_ids":candidate_relations,"scale":comparison["to_scale"],"representation":payload.get("representation","graph_structure"),"context":{"scale_comparison":comparison}})
        exploration["scale_transitions"].append({"from":comparison["from_scale"],"to":comparison["to_scale"],"step_id":step_result["step"]["id"],"relation_ids":candidate_relations}); exploration["updated_at"]=utc_now(); engine.store.put_node(exploration,"exploration")
        return {"comparison":comparison,"candidate_relation_ids":candidate_relations,"step":step_result}
    registry.register(CapabilityDescriptor(name="exploration.fractal",description="Compare explicitly supplied structures across levels without assuming invariance",inputs=["exploration_id","from_record_ids","to_record_ids","from_scale","to_scale"],outputs=["multiscale comparison candidate"]),fractal)

    def analyze(ctx,payload):
        exploration=get_exploration(payload["exploration_id"]); steps=[item for item in engine.store.list_nodes("exploration_step",1000) if item.get("exploration_id")==exploration["id"]]; obstacles=[item for item in engine.store.list_nodes("exploration_obstacle",1000) if item.get("exploration_id")==exploration["id"]]
        sources=list(dict.fromkeys([*exploration.get("source_ids",[]),*payload.get("source_ids",[])])); lineage=dependency_lineage(engine.store,sources)
        findings=[]
        if lineage.get("source_dependency_cycles"):
            findings.append(AntiOuroborosFinding(exploration_id=exploration["id"],finding_type="source_dependency_cycle",classification="source_lineage_cycle_needs_review",record_ids=sources,source_ids=sources,dependency_roots=lineage["root_source_ids"],explanation=lineage["reason"],recommendations=[{"action":"inspect_source_lineage","reason":"Resolve or annotate the declared source dependency cycle; no source was discarded."}]))
        if lineage["shared_root_ids"]:
            findings.append(AntiOuroborosFinding(exploration_id=exploration["id"],finding_type="dependent_source_confirmation",classification="independent_corroboration_unverified",record_ids=sources,source_ids=sources,dependency_roots=lineage["root_source_ids"],explanation=lineage["reason"],recommendations=reorientation_options(exploration,source_lineage=lineage)))
        dependency_cycles=step_dependency_cycles(steps)
        for cycle in dependency_cycles:
            findings.append(AntiOuroborosFinding(exploration_id=exploration["id"],finding_type="cognitive_dependency_cycle",classification="cognitive_circularity_candidate",record_ids=cycle,explanation="Exploration steps form a cycle in their declared depends_on_step_ids; inspect reasoning provenance. This does not classify world relations.",recommendations=reorientation_options(exploration,repeated=True)))
        edge_limit=max(1,min(int(payload.get("edge_limit",500)),5000)); edge_count=engine.store.db.execute("SELECT COUNT(*) FROM edges").fetchone()[0]
        relational=relation_cycles(engine.store,limit=edge_limit)
        touched=set(exploration.get("start_record_ids",[]))|{value for step in steps for value in [*step.get("from_ids",[]),*step.get("to_ids",[])]}
        relevant_cycles=[item for item in relational if touched.intersection(item["node_ids"]) or not touched]
        for cycle in relevant_cycles:
            findings.append(AntiOuroborosFinding(exploration_id=exploration["id"],finding_type="relational_cycle",classification="relational_cycle_not_cognitive_by_default",record_ids=cycle["node_ids"],explanation=cycle["interpretation"],recommendations=[]))
        fingerprints={}; repeated_hypotheses=[]
        for item in steps: fingerprints.setdefault(item.get("context",{}).get("fingerprint",""),[]).append(item["id"])
        repeated_paths=[ids for fingerprint,ids in fingerprints.items() if fingerprint and len(ids)>1]
        by_obstacle={}
        for item in engine.store.list_nodes("exploration_obstacle",1000):
            owner=engine.store.get_node(item.get("exploration_id","")) or {}
            if owner.get("domain")==exploration.get("domain"): by_obstacle.setdefault(item["code"],[]).append(item)
        repeated_obstacles={code:[item["id"] for item in items] for code,items in by_obstacle.items() if len(items)>1}
        hypotheses=[item for item in engine.store.list_nodes("exploration_hypothesis",1000) if item.get("exploration_id")==exploration["id"]]
        hypothesis_groups={}
        for item in hypotheses: hypothesis_groups.setdefault(canonical_fingerprint(item["statement"]),[]).append(item["id"])
        repeated_hypotheses=[ids for ids in hypothesis_groups.values() if len(ids)>1]
        if repeated_paths or repeated_obstacles or repeated_hypotheses:
            findings.append(AntiOuroborosFinding(exploration_id=exploration["id"],finding_type="unproductive_repetition",classification="repetition_candidate",record_ids=list(dict.fromkeys([item for group in [*repeated_paths,*repeated_obstacles.values(),*repeated_hypotheses] for item in group])),repeated_fingerprint=";".join(sorted(set(fingerprints))),explanation="Repeated exact path fingerprints, obstacle codes or normalized hypothesis statements were found. Paraphrase equivalence is not inferred.",recommendations=reorientation_options(exploration,repeated=True)))
        stored=[]
        for item in findings:
            item.id=stable_identifier("worldgraph.anti_ouroboros_finding",exploration["id"],item.finding_type,*sorted(item.record_ids),item.repeated_fingerprint)
            if not engine.store.get_node(item.id): persist(item,"anti_ouroboros_finding","anti_ouroboros.finding_recorded")
            else: item=engine.store.get_node(item.id)
            stored.append(item.model_dump() if hasattr(item,"model_dump") else item)
        for item in stored: link(exploration["id"],item["id"],"HAS_ANTI_OUROBOROS_FINDING",context={"classification":item["classification"]})
        return {"exploration_id":exploration["id"],"findings":stored,"source_lineage":lineage,"three_document_paths":lineage["document_path_count"]>=3,"independent_corroboration":lineage["independent_corroboration"],"relational_cycles":relevant_cycles,"relational_cycle_scan":{"edges_scanned":min(edge_count,edge_limit),"edges_available":edge_count,"truncated":edge_count>edge_limit},"cognitive_dependency_cycles":dependency_cycles,"repeated_path_groups":repeated_paths,"repeated_obstacles":repeated_obstacles,"repeated_hypotheses":repeated_hypotheses,"automatic_relation_deletion":False,"automatic_epistemic_promotion":False}
    registry.register(CapabilityDescriptor(name="anti_ouroboros.analyze",description="Analyze source ancestry, exploration dependency cycles, relational cycles and repeated exploration patterns",inputs=["exploration_id","source_ids","edge_limit"],outputs=["AntiOuroborosFinding","lineage","cycle analysis"]),analyze)

    def evaluate(ctx,payload):
        exploration=get_exploration(payload["exploration_id"]); steps=[item for item in engine.store.list_nodes("exploration_step",1000) if item.get("exploration_id")==exploration["id"]]
        outcomes=[item for item in engine.store.list_nodes("exploration_outcome",1000) if item.get("exploration_id")==exploration["id"]]
        contributions={kind:sum(kind in item.get("contribution_types",[]) for item in outcomes) for kind in ("new_information","new_evidence","new_relation","new_interpretation","representation_change","precision_gain","uncertainty_reduced","uncertainty_increased","refutation_candidate","obstacle_recorded")}
        return {"exploration_id":exploration["id"],"outcomes":outcomes,"step_count":len(steps),"contribution_counts":contributions,"result_classifications":{name:sum(item.get("classification")==name for item in outcomes) for name in ("new_information","new_evidence","new_relation","new_interpretation","representation_change","precision_gain","uncertainty_reduced","uncertainty_increased","refutation_candidate","repetition","blocked","inconclusive")},"progress_policy":"qualitative_categories_no_universal_numeric_threshold","useful_negative_result_counts":contributions["refutation_candidate"],"limitations":["Novelty means first linked to this trajectory unless otherwise stated; it does not prove creation in the current step.","Progress categories do not infer a truth verdict."]}
    registry.register(CapabilityDescriptor(name="ouroboros.evaluate",description="Evaluate exploration contribution categories without a universal progress score"),evaluate)

    def orient(ctx,payload):
        exploration=get_exploration(payload["exploration_id"]); result=analyze(ctx,{"exploration_id":exploration["id"],"source_ids":payload.get("source_ids",[])})
        recommendations=[]
        for finding in result["findings"]: recommendations.extend(finding.get("recommendations",[]))
        if not recommendations: recommendations=reorientation_options(exploration)
        prior=[item for item in engine.store.list_nodes("anti_ouroboros_finding",1000) if item.get("exploration_id")==exploration["id"] for item in item.get("recommendations",[])]
        signatures={canonical_fingerprint(json.dumps(item,sort_keys=True)) for item in prior}
        unique=[]
        for option in recommendations:
            signature=canonical_fingerprint(json.dumps(option,sort_keys=True))
            if all(canonical_fingerprint(json.dumps(old,sort_keys=True))!=signature for old in unique): unique.append({**option,"previously_proposed":signature in signatures,"execution_status":"not_executed"})
        return {"exploration_id":exploration["id"],"recommendations":unique,"automatic_reorientation":False,"basis_finding_ids":[item["id"] for item in result["findings"]],"reason":"Prior options remain inspectable; repeated path execution requires a newly recorded step and is flagged instead of being silently relaunched."}
    registry.register(CapabilityDescriptor(name="anti_ouroboros.reorient",description="Propose bounded alternate exploration directions from persisted findings"),orient)

    def pause_for_review(ctx,payload):
        exploration=get_exploration(payload["exploration_id"])
        options=list(dict.fromkeys(payload.get("options",["explore_reciprocal","change_scale","seek_independent_source","suspend_exploration"])))
        if len(options)<2: raise ValueError("Human review requires at least two orientation options")
        request=registry.invoke("human.review",ctx,HumanReviewRequest(question=str(payload.get("question") or "Choose the next exploration orientation; previous evidence and obstacles are preserved."),options=options,evidence_ids=list(dict.fromkeys(payload.get("evidence_ids",[])))).model_dump())
        exploration["status"]="paused"; exploration["decision_log"].append({"review_id":request["id"],"status":"pending","options":options,"basis_record_ids":list(dict.fromkeys(payload.get("basis_record_ids",[]))),"created_at":utc_now()}); exploration["updated_at"]=utc_now(); engine.store.put_node(exploration,"exploration"); engine.store.save_event("ouroboros.exploration_paused",{"exploration_id":exploration["id"],"review_id":request["id"]})
        engine.store.put_node(request,"human_review"); link(exploration["id"],request["id"],"REQUIRES_HUMAN_ORIENTATION",context={"status":"pending"},provenance_ids=request.get("evidence_ids",[]))
        return {"exploration":exploration,"review_request":request,"history_preserved":True}
    registry.register(CapabilityDescriptor(name="ouroboros.request_orientation",description="Pause an exploration and request a human direction while preserving its trace"),pause_for_review)

    def resume(ctx,payload):
        exploration=get_exploration(payload["exploration_id"]); review_id=str(payload.get("review_id","")); decision=str(payload.get("decision",""))
        if review_id:
            review=engine.store.get_review(review_id)
            if not review or review.get("status")!="answered": raise ValueError("The referenced human review must be answered before resume")
            if decision and decision!=review.get("decision"): raise ValueError("Resume decision does not match the recorded human decision")
            decision=review["decision"]
        if exploration["status"] not in {"paused","blocked","active"}: raise ValueError("Only active, paused or blocked explorations can resume")
        if exploration["status"] in {"paused","blocked"} and not (decision or payload.get("orientation")): raise ValueError("A paused or blocked exploration needs a recorded human decision or explicit orientation")
        before=exploration["status"]; orientation=str(payload.get("orientation") or decision)
        previous=engine.store.list_nodes("exploration_revision",1000); prior_revision=next((item["id"] for item in reversed(previous) if item.get("exploration_id")==exploration["id"]),"")
        revision=ExplorationRevision(exploration_id=exploration["id"],previous_revision_id=prior_revision,reason=str(payload.get("reason","Resume after pause/block")),decision=orientation,actor=str(payload.get("actor","human")),affected_record_ids=list(dict.fromkeys(payload.get("affected_record_ids",[]))),evidence_ids=list(dict.fromkeys(payload.get("evidence_ids",[]))))
        persist(revision,"exploration_revision","ouroboros.exploration_resumed")
        link(exploration["id"],revision.id,"HAS_EXPLORATION_REVISION",context={"decision":orientation});
        exploration["status"]="active"; exploration["decision_log"].append({"revision_id":revision.id,"previous_status":before,"decision":orientation,"actor":revision.actor,"at":utc_now()}); exploration["updated_at"]=utc_now(); engine.store.put_node(exploration,"exploration")
        if review_id:
            review["exploration_id"]=exploration["id"]; engine.store.save_review(review); engine.store.put_node(review,"human_review")
        return {"exploration":exploration,"revision":revision.model_dump(),"history_preserved":True}
    registry.register(CapabilityDescriptor(name="ouroboros.resume",description="Resume a paused exploration from persisted trace and a recorded orientation"),resume)

    def stop(ctx,payload):
        exploration=get_exploration(payload["exploration_id"]); status=str(payload.get("status","blocked")); reason=str(payload.get("reason","")).strip()
        if status not in {"blocked","completed","refuted","abandoned"}: raise ValueError("status must be blocked, completed, refuted or abandoned")
        if not reason: raise ValueError("A stop reason is required and remains in the exploration history")
        prior=[item for item in engine.store.list_nodes("exploration_revision",1000) if item.get("exploration_id")==exploration["id"]]; previous_revision=prior[-1]["id"] if prior else ""
        revision=ExplorationRevision(exploration_id=exploration["id"],previous_revision_id=previous_revision,reason=reason,decision=status,actor=str(payload.get("actor","worldgraph")))
        persist(revision,"exploration_revision","ouroboros.exploration_stopped")
        before=exploration["status"]; exploration["status"]=status; exploration["stop_reason"]=reason; exploration["decision_log"].append({"event":"stopped","revision_id":revision.id,"previous_status":before,"status":status,"reason":reason,"actor":str(payload.get("actor","worldgraph")),"at":utc_now()}); exploration["updated_at"]=utc_now(); engine.store.put_node(exploration,"exploration"); engine.store.save_event("ouroboros.exploration_stopped",exploration); link(exploration["id"],revision.id,"HAS_EXPLORATION_REVISION",context={"reason":reason})
        return {"exploration":exploration,"revision":revision.model_dump(),"history_preserved":True,"resumable":status=="blocked"}
    registry.register(CapabilityDescriptor(name="ouroboros.stop",description="Persist a reasoned exploration stop without deleting its trajectory"),stop)

    def list_explorations(ctx,payload):
        records=engine.store.list_nodes("exploration",max(0,min(int(payload.get("limit",100)),500)))
        query=str(payload.get("query","")).casefold().strip(); status=payload.get("status"); domain=payload.get("domain")
        filtered=[item for item in records if (not query or query in item.get("objective","").casefold()) and (not status or item.get("status")==status) and (not domain or item.get("domain")==domain)]
        return filtered
    registry.register(CapabilityDescriptor(name="ouroboros.list",description="Retrieve resumable exploration records from the shared graph"),list_explorations)

    def lineage(ctx,payload):
        ids=list(dict.fromkeys(payload.get("source_ids",[])))
        if any(engine.store.node_kind(item)!="source" for item in ids): raise ValueError("All source_ids must reference persisted source records")
        return dependency_lineage(engine.store,ids,int(payload.get("limit",200)))
    registry.register(CapabilityDescriptor(name="provenance.lineage",description="Trace declared source ancestry without asserting independent corroboration"),lineage)

    def find_obstacles(ctx,payload):
        records=engine.store.list_nodes("exploration_obstacle",max(0,min(int(payload.get("limit",500)),1000)))
        code=payload.get("code"); query=str(payload.get("query","")).casefold()
        return [item for item in records if (not code or item.get("code")==code) and (not query or query in item.get("description","").casefold())]
    registry.register(CapabilityDescriptor(name="ouroboros.obstacles.search",description="Search prior exploration obstacles and their recorded options"),find_obstacles)

