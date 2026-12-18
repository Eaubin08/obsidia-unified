"""Native-memory operations integrated into the single RuntimeEngine graph."""
from __future__ import annotations
import math, json
from .contracts import CapabilityDescriptor, RelationRecord, RevisionRecord, identifier, stable_identifier, utc_now
from . import native_memory_contracts as native_contracts

KINDS={
 "representation":"MemoryRepresentation", "dimension":"DimensionDefinition", "fractal":"FractalStructure",
 "fractal_level":"FractalLevel", "point":"PointCloudRecord", "projection":"PointCloudProjection",
 "symbol":"SymbolRecord", "symbol_interpretation":"SymbolInterpretation", "ars":"ARSRepresentation",
 "ard":"ARDState", "continuum_context":"ContinuumContext", "continuum_transition":"ContinuumTransition",
 "branch":"CognitiveBranch", "method_memory":"MethodMemoryRecord", "path_memory":"PathMemoryRecord",
 "collective_signal":"CollectiveSignal", "memory_revision":"MemoryRevision", "retention":"MemoryRetentionDecision",
 "activation":"NativeMemoryActivationRecord",
}

def install_native_memory(engine, registry):
    def record(ctx, data):
        category=data.get("category", "representation")
        if category not in KINDS: raise ValueError(f"Unsupported native memory category: {category}")
        payload=dict(data.get("payload") or {})
        if category=="point":
            coordinates=payload.get("coordinates")
            axes=payload.get("dimensions")
            if not isinstance(coordinates,dict) or not coordinates or not isinstance(axes,dict) or set(coordinates)!=set(axes):
                raise ValueError("point coordinates require a matching named dimensions definition")
            if any(not isinstance(value,(int,float)) or not math.isfinite(float(value)) for value in coordinates.values()):
                raise ValueError("point coordinates must be finite numeric values")
            if any(not isinstance(definition,dict) or not definition.get("unit") for definition in axes.values()):
                raise ValueError("each point dimension requires a declared unit")
            if not payload.get("space_id"): raise ValueError("point requires a declared coordinate space_id")
        if category=="symbol" and not (payload.get("form") or payload.get("notation")):
            raise ValueError("symbol record requires form or notation")
        if category=="collective_signal" and float(payload.get("weight",data.get("weight",1.0)))<0:
            raise ValueError("signal weight must be non-negative")
        refs=list(dict.fromkeys(data.get("referenced_ids") or []))
        for ref in refs:
            if ctx.store.get_node(ref) is None: raise ValueError(f"Referenced graph record does not exist: {ref}")
        dimension_names=list(dict.fromkeys((data.get("context") or {}).get("questioning_dimensions",[])))
        dimension_records={item.get("name"):item for item in ctx.store.list_nodes("exploration_dimension",100)}
        missing_dimensions=[name for name in dimension_names if name not in dimension_records]
        if missing_dimensions: raise ValueError("Unknown optional doctrine dimension(s): "+", ".join(missing_dimensions))
        prior=ctx.store.get_node(data.get("revision_of", "")) if data.get("revision_of") else None
        if data.get("revision_of") and prior is None: raise ValueError("revision_of must reference an existing record")
        item=getattr(native_contracts,KINDS[category])(id=data.get("id") or identifier(),representation_type=category,label=data.get("label", ""),referenced_ids=refs,context=dict(data.get("context") or {}),provenance_ids=list(data.get("provenance_ids") or []),epistemic_status=data.get("epistemic_status", "candidate"),valid_time=dict(data.get("valid_time") or {}),revision_of=data.get("revision_of", ""),payload=payload)
        ctx.store.put_node(item,KINDS[category])
        for ref in refs:
            rel=RelationRecord(subject_id=item.id,object_id=ref,predicate="NATIVE_MEMORY_REFERENCES",participants=[item.id,ref],semantic={"representation":category},epistemic_status="candidate",context={"shared_graph":True})
            ctx.store.put_edge(rel)
        for name in dimension_names:
            dim=dimension_records[name]
            ctx.store.put_edge(RelationRecord(subject_id=item.id,object_id=dim["id"],predicate="EXAMINED_UNDER_OPTIONAL_DIMENSION",participants=[item.id,dim["id"]],semantic={"question":dim.get("question"),"mandatory":False},epistemic_status="observed",uncertainty=0.0,context={"sequence_required":False},provenance_ids=dim.get("provenance_ids",[])))
        if item.revision_of:
            revision=RevisionRecord(record_id=item.revision_of,previous=prior,revised=item.model_dump(),reason=data.get("revision_reason", "native memory revision"),actor=data.get("actor", "runtime"))
            ctx.store.save_revision(revision)
            ctx.store.put_edge(RelationRecord(subject_id=item.id,object_id=item.revision_of,predicate="REVISES_WITHOUT_ERASING",participants=[item.id,item.revision_of],epistemic_status="candidate",context={"reason":revision.reason}))
        ctx.store.save_event("native_memory.recorded",{"record_id":item.id,"category":category,"epistemic_status":item.epistemic_status})
        return {**item.model_dump(),"kind":KINDS[category],"status":"stored_in_shared_graph"}

    def fetch(ctx,data):
        item=ctx.store.get_node(data["id"])
        return item if item and (not data.get("kind") or ctx.store.node_kind(data["id"])==data["kind"]) else None
    def list_kind(ctx,data): return ctx.store.list_nodes(data["kind"],data.get("limit",100))
    def project(ctx,data):
        ids=data.get("point_ids") or []
        axes=data.get("axes") or []
        if len(axes)<1 or len(set(axes))!=len(axes): raise ValueError("projection axes must be a non-empty unique list")
        points=[]
        dimension_reference=None
        for pid in ids:
            point=ctx.store.get_node(pid)
            if not point or ctx.store.node_kind(pid)!="PointCloudRecord": raise ValueError(f"Not a point-cloud record: {pid}")
            coords=point.get("payload",{}).get("coordinates",{})
            space=point.get("payload",{}).get("space_id")
            dims=point.get("payload",{}).get("dimensions",{})
            if any(axis not in coords for axis in axes): raise ValueError(f"Point {pid} lacks declared projection coordinates")
            if dimension_reference is None: dimension_reference={axis:dims.get(axis) for axis in axes}
            elif any(dims.get(axis)!=dimension_reference[axis] for axis in axes): raise ValueError("Points have incompatible axis definitions/units")
            points.append({"point_id":pid,"coordinates":{axis:coords[axis] for axis in axes},"dimensions":dimension_reference,"space_id":space})
        spaces={p["space_id"] for p in points}
        if len(spaces)>1: raise ValueError("Points from different coordinate spaces cannot share a projection without an explicit transform")
        metric=data.get("metric","euclidean")
        if metric!="euclidean": raise ValueError("Only the explicitly implemented euclidean metric is supported")
        return record(ctx,{"category":"projection","label":data.get("label","point cloud projection"),"referenced_ids":ids,"context":data.get("context",{}),"payload":{"axes":axes,"dimensions":dimension_reference or {},"space_id":next(iter(spaces),None),"metric":metric,"points":points,"source_preserved":True}})
    def neighbors(ctx,data):
        pid=data["point_id"]; point=ctx.store.get_node(pid)
        if not point or ctx.store.node_kind(pid)!="PointCloudRecord": raise ValueError("point_id must identify a point-cloud record")
        axes=data.get("axes") or list(point.get("payload",{}).get("coordinates",{}))
        source=point["payload"]; coords=source.get("coordinates",{}); space=source.get("space_id")
        if not axes or any(a not in coords for a in axes): raise ValueError("Requested axes are not present on point")
        ranked=[]
        for other in ctx.store.list_nodes("PointCloudRecord",data.get("scan_limit",500)):
            if other["id"]==pid: continue
            p=other.get("payload",{}); c=p.get("coordinates",{})
            if p.get("space_id")!=space or any(a not in c for a in axes): continue
            if any(p.get("dimensions",{}).get(a)!=source.get("dimensions",{}).get(a) for a in axes): continue
            if any(not isinstance(coords[a],(int,float)) or not isinstance(c[a],(int,float)) for a in axes): continue
            distance=math.sqrt(sum((float(coords[a])-float(c[a]))**2 for a in axes))
            ranked.append({"point_id":other["id"],"distance":distance,"space_id":space,"axes":axes,"is_semantic_evidence":False})
        ranked.sort(key=lambda x:x["distance"])
        return ranked[:max(0,min(data.get("limit",10),100))]
    def compare_points(ctx,data):
        """Compare persisted, compatible point records and retain a sourced delta.

        This is a measurement comparison, not a physical state-transition or
        causal model. A temporal interpretation requires explicit timestamps.
        """
        left_id,right_id=str(data.get("left_point_id","")),str(data.get("right_point_id",""))
        left,right=ctx.store.get_node(left_id),ctx.store.get_node(right_id)
        if not left or not right or ctx.store.node_kind(left_id)!="PointCloudRecord" or ctx.store.node_kind(right_id)!="PointCloudRecord":
            raise ValueError("left_point_id and right_point_id must identify persisted PointCloudRecord objects")
        a,b=left.get("payload",{}),right.get("payload",{})
        if not a.get("space_id") or a.get("space_id")!=b.get("space_id"):
            raise ValueError("point comparison requires one explicit shared coordinate space")
        ca,cb=a.get("coordinates",{}),b.get("coordinates",{}); da,db=a.get("dimensions",{}),b.get("dimensions",{})
        axes=list(data.get("axes") or sorted(set(ca)&set(cb)))
        if not axes or len(set(axes))!=len(axes): raise ValueError("comparison axes must be nonempty and unique")
        deltas={}; omitted=[]
        for axis in axes:
            if axis not in ca or axis not in cb: omitted.append({"axis":axis,"reason":"axis_missing"}); continue
            if da.get(axis)!=db.get(axis): omitted.append({"axis":axis,"reason":"dimension_unit_or_frame_mismatch"}); continue
            definition=da.get(axis)
            if (not isinstance(definition,dict) or
                not all(isinstance(definition.get(key),str) and definition[key].strip() and "\ufffd" not in definition[key]
                        for key in ("dimension","unit","frame"))):
                omitted.append({"axis":axis,"reason":"dimension_unit_or_frame_not_well_formed"}); continue
            if not isinstance(ca[axis],(int,float)) or not isinstance(cb[axis],(int,float)):
                omitted.append({"axis":axis,"reason":"non_numeric_value"}); continue
            deltas[axis]={"before":ca[axis],"after":cb[axis],"delta":float(cb[axis])-float(ca[axis]),"dimension":da[axis]}
        if not deltas: raise ValueError("no axes have compatible numeric values and identical unit/frame definitions")
        same_source=bool(set(left.get("provenance_ids",[])) & set(right.get("provenance_ids",[])))
        point_origins={a.get("point_origin"),b.get("point_origin")}
        observed=left.get("epistemic_status")==right.get("epistemic_status")=="observed" and point_origins=={"real_persisted_observation"}
        record={"id":stable_identifier("uwg.v029.point-comparison",left_id,right_id,axes),
                "record_type":"multidimensional_observation_comparison_v029","left_point_id":left_id,"right_point_id":right_id,
                "axes":axes,"coordinate_space_id":a["space_id"],"deltas":deltas,"omitted_axes":omitted,
                "comparison_status":"OBSERVED_DATA_COMPARISON" if observed else "CANDIDATE_DATA_COMPARISON",
                "temporal_order_established":False,"causality_established":False,"simulation_performed":False,
                "shared_source_origin":same_source,"independent_confirmation":False,
                "provenance_ids":list(dict.fromkeys([*left.get("provenance_ids",[]),*right.get("provenance_ids",[])])),
                "epistemic_status":"computed_from_persisted_measurements" if observed else "computed_candidate",
                "conditions":["Both records share the same declared coordinate space.","Only axes with identical dimension/unit/frame definitions are compared."],
                "context":{"historical_adaptation":"multidimensional retrieval and world-state delta contracts",
                           "not_a_causal_claim":True,"not_a_physical_transition_model":True}}
        ctx.store.put_node(record,"PointCloudComparisonV029")
        edge=RelationRecord(subject_id=left_id,object_id=right_id,participants=[left_id,right_id,record["id"]],predicate="MEASUREMENT_DELTA_COMPUTED",semantic={"comparison_id":record["id"],"axes":axes,"deltas":deltas},epistemic_status="computed" if observed else "candidate",context={"temporal_order_established":False,"causality_established":False,"shared_source_origin":same_source},provenance_ids=record["provenance_ids"])
        ctx.store.put_edge(edge)
        record["relation_id"]=edge.id
        ctx.store.put_node(record,"PointCloudComparisonV029")
        ctx.store.save_event("native_memory.pointcloud_compared",{"comparison_id":record["id"],"left_point_id":left_id,"right_point_id":right_id,"axes":axes,"status":record["comparison_status"]})
        return {"status":record["comparison_status"],"comparison":record,"measurement_delta_relation":edge.model_dump(),
                "contribution":{"type":"quantitative_delta","comparison_id":record["id"],"deltas":deltas,"consumer":"caller_selected_problem",
                                "causal_claim":False,"temporal_claim":False},"source_records_preserved":True}
    def clusters(ctx,data):
        radius=float(data.get("radius",-1)); axes=data.get("axes") or []
        if radius<0 or not math.isfinite(radius): raise ValueError("clusters requires a finite non-negative radius")
        if not axes: raise ValueError("clusters requires named axes")
        points=ctx.store.list_nodes("PointCloudRecord",max(0,min(int(data.get("scan_limit",500)),500)))
        by_space={}
        for item in points:
            p=item.get("payload",{}); c=p.get("coordinates",{}); d=p.get("dimensions",{})
            if all(a in c and isinstance(c[a],(int,float)) for a in axes):
                by_space.setdefault((p.get("space_id"),tuple((a,json.dumps(d.get(a),sort_keys=True)) for a in axes)),[]).append((item["id"],c))
        groups=[]
        for (space,_),items in by_space.items():
            unseen={pid for pid,_ in items}; coords=dict(items)
            while unseen:
                seed=unseen.pop(); component={seed}; frontier=[seed]
                while frontier:
                    current=frontier.pop()
                    for other in list(unseen):
                        distance=math.sqrt(sum((float(coords[current][a])-float(coords[other][a]))**2 for a in axes))
                        if distance<=radius: unseen.remove(other); component.add(other); frontier.append(other)
                groups.append({"space_id":space,"point_ids":sorted(component),"size":len(component),"cluster_type":"geometric_proximity_candidate"})
        return {"axes":axes,"radius":radius,"metric":"euclidean","groups":groups,"semantic_claim":False,"scan_limit":min(int(data.get("scan_limit",500)),500)}
    def compare_fractal(ctx,data):
        left=ctx.store.get_node(data["left_id"]); right=ctx.store.get_node(data["right_id"])
        if not left or not right or ctx.store.node_kind(data["left_id"])!="FractalStructure" or ctx.store.node_kind(data["right_id"])!="FractalStructure": raise ValueError("both IDs must identify FractalStructure records")
        a=set(left.get("referenced_ids",[])); b=set(right.get("referenced_ids",[])); common=sorted(a&b)
        result={"left_id":data["left_id"],"right_id":data["right_id"],"shared_member_ids":common,"left_only_ids":sorted(a-b),"right_only_ids":sorted(b-a),"structural_overlap":len(common)/max(1,len(a|b)),"equivalence_claimed":False,"epistemic_status":"candidate"}
        rel=RelationRecord(subject_id=data["left_id"],object_id=data["right_id"],participants=[data["left_id"],data["right_id"]],predicate="MULTISCALE_STRUCTURAL_OVERLAP_CANDIDATE",semantic=result,epistemic_status="candidate",uncertainty=1.0-result["structural_overlap"],context={"comparison_conditions":data.get("context",{}),"similarity_is_not_equivalence":True})
        ctx.store.put_edge(rel); result["relation_id"]=rel.id
        return result
    def validate_fractal_hierarchy(ctx,data):
        """Check an explicitly supplied nested-membership fractal contract.

        The historical P2 formulation describes successively nested sets.
        This validator checks only that declared set relation; it does not
        infer memberships from graph proximity or certify a scientific model.
        """
        levels=data.get("levels")
        if not isinstance(levels,list) or len(levels)<2:
            raise ValueError("nested fractal validation requires at least two explicit levels")
        normalized=[]
        for index,level in enumerate(levels):
            if not isinstance(level,dict) or not isinstance(level.get("members"),list):
                raise ValueError("each fractal level must explicitly declare a members list")
            members=level["members"]
            if any(not isinstance(member,str) or not member for member in members):
                raise ValueError("fractal member references must be non-empty strings")
            if len(members)!=len(set(members)):
                raise ValueError("fractal level members must be unique")
            normalized.append({"level":level.get("level",index),"members":set(members)})
        checks=[]
        for outer,inner in zip(normalized,normalized[1:]):
            missing=sorted(inner["members"]-outer["members"])
            checks.append({"outer_level":outer["level"],"inner_level":inner["level"],
                           "subset_holds":not missing,"members_outside_parent":missing,
                           "relation":"inner_members_subset_of_previous_level"})
        valid=all(item["subset_holds"] for item in checks)
        return {"status":"NESTED_MEMBERSHIP_VALID" if valid else "NESTED_MEMBERSHIP_NOT_VALID",
                "definition":"explicit_nested_set_membership","checks":checks,
                "mathematical_scope":"set inclusion over caller-declared members only",
                "scientific_validity_established":False,"membership_inferred":False}
    def transition(ctx,data):
        prior=ctx.store.get_node(data["from_context_id"])
        if prior is None or ctx.store.node_kind(data["from_context_id"])!="ContinuumContext": raise ValueError("from_context_id must be an existing ContinuumContext")
        new=record(ctx,{"category":"continuum_context","label":data.get("label", "continuum context"),"referenced_ids":list(data.get("referenced_ids",[])),"context":data.get("context",{}),"payload":data.get("state",{})})
        edge=record(ctx,{"category":"continuum_transition","label":data.get("reason", "context transition"),"referenced_ids":[data["from_context_id"],new["id"]],"payload":{"from_id":data["from_context_id"],"to_id":new["id"],"reason":data.get("reason", ""),"branch_id":data.get("branch_id", "")}})
        return {"context":new,"transition":edge,"history_preserved":True}
    def compare_continuum(ctx,data):
        """Compare two persisted Continuum contexts without scoring divergence."""
        before=ctx.store.get_node(data["before_id"]); after=ctx.store.get_node(data["after_id"])
        if not before or ctx.store.node_kind(data["before_id"])!="ContinuumContext":
            raise ValueError("before_id must reference a ContinuumContext")
        if not after or ctx.store.node_kind(data["after_id"])!="ContinuumContext":
            raise ValueError("after_id must reference a ContinuumContext")
        a=before.get("payload",{}); b=after.get("payload",{})
        def diff(left,right,prefix=""):
            out=[]
            keys=sorted(set(left) | set(right)) if isinstance(left,dict) and isinstance(right,dict) else []
            if not isinstance(left,dict) or not isinstance(right,dict):
                if left!=right: out.append({"path":prefix or "$","before":left,"after":right})
                return out
            for key in keys:
                path=f"{prefix}.{key}" if prefix else str(key)
                if key not in left: out.append({"path":path,"before":None,"after":right[key]})
                elif key not in right: out.append({"path":path,"before":left[key],"after":None})
                elif isinstance(left[key],dict) and isinstance(right[key],dict): out.extend(diff(left[key],right[key],path))
                elif left[key]!=right[key]: out.append({"path":path,"before":left[key],"after":right[key]})
            return out
        before_events=list(before.get("referenced_ids",[])); after_events=list(after.get("referenced_ids",[]))
        common=[event for event in before_events if event in set(after_events)]
        return {"status":"CONTEXTS_COMPARED","before_id":data["before_id"],"after_id":data["after_id"],
                "state_changes":diff(a,b),"event_ids_added_in_after":[event for event in after_events if event not in set(before_events)],
                "event_ids_removed_in_after":[event for event in before_events if event not in set(after_events)],
                "common_event_ids":common,"historical_divergence_value":{"status":"NOT_INTERPRETED","before":before.get("payload",{}).get("divergence"),"after":after.get("payload",{}).get("divergence")},
                "actions_replayed":False,"history_overwritten":False,"semantic_improvement_established":False}
    def signal(ctx,data):
        # Signal scores affect search preference only, never epistemic status.
        weight=float(data.get("weight",1.0))
        if weight<0: raise ValueError("signal weight must be non-negative")
        outcome=data.get("outcome","preference")
        if outcome not in {"success","partial","failure","preference"}: raise ValueError("signal outcome must be success, partial, failure or preference")
        event=record(ctx,{"category":"collective_signal","label":data.get("label", "trail signal"),"referenced_ids":data.get("referenced_ids",[]),"context":data.get("context",{}),"payload":{"signal_type":data.get("signal_type","trail_preference"),"weight":weight,"outcome":outcome,"observation_count":1,"truth_effect":False,"created_at":utc_now()}})
        return event
    def signal_rank(ctx,data):
        from datetime import datetime, timezone
        half_life=max(1.0,min(float(data.get("half_life_days",90)),3650.0)); now=datetime.now(timezone.utc); totals={}
        for item in ctx.store.list_nodes("CollectiveSignal",data.get("scan_limit",1000)):
            p=item.get("payload",{})
            if p.get("signal_type")!=data.get("signal_type","trail_preference"): continue
            if data.get("domain") and item.get("context",{}).get("domain")!=data["domain"]: continue
            for ref in item.get("referenced_ids",[]):
                value=totals.setdefault(ref,{"record_id":ref,"preference_score":0.0,"signals":0,"positive_signals":0,"negative_signals":0,"_actors":set(),"actorless_signals":0})
                try: stamp=datetime.fromisoformat(str(p.get("created_at",item.get("created_at",utc_now()))).replace("Z","+00:00")); stamp=stamp.replace(tzinfo=timezone.utc) if stamp.tzinfo is None else stamp
                except ValueError: stamp=now
                decay=2**(-max(0.0,(now-stamp).total_seconds()/86400)/half_life)
                base=float(p.get("weight",0))*decay; outcome=p.get("outcome","preference")
                contribution=-base if outcome=="failure" else base*(0.25 if outcome=="partial" else 1.0)
                value["preference_score"]+=contribution; value["signals"]+=1
                value["negative_signals"]+=int(outcome=="failure"); value["positive_signals"]+=int(outcome in {"success","partial","preference"})
                actor=item.get("context",{}).get("actor_id")
                if isinstance(actor,str) and actor: value["_actors"].add(actor)
                else: value["actorless_signals"]+=1
        ranked=[]
        for value in totals.values():
            actors=sorted(value.pop("_actors"))
            ranked.append({**value,"distinct_actor_count":len(actors),"distinct_actor_ids":actors,
                           "actor_counts_are_consensus":False,"actors_are_independent_evidence":False})
        ranked.sort(key=lambda x:(-x["preference_score"],-x["positive_signals"],x["negative_signals"]))
        return {"status":"preference_only","truth_effect":False,"decay":{"method":"exponential_half_life","half_life_days":half_life},"ranked":ranked[:data.get("limit",20)],"interpretation":"Distinct actor counts describe recorded route preferences only; no consensus, independence, truth or scientific support is inferred."}
    def reactivate(ctx,data):
        old=ctx.store.get_node(data["id"])
        if old is None: raise ValueError("Unknown memory record")
        kind=ctx.store.node_kind(data["id"])
        inferred=next((key for key,value in KINDS.items() if value==kind),"representation")
        new=record(ctx,{"category":data.get("category",inferred),"label":old.get("label",""),"referenced_ids":old.get("referenced_ids",[]),"context":{**old.get("context",{}),"reactivated_from":data["id"]},"provenance_ids":old.get("provenance_ids",[]),"epistemic_status":old.get("epistemic_status","candidate"),"payload":old.get("payload",{}),"revision_of":data["id"],"revision_reason":data.get("reason","reactivation"),"actor":data.get("actor","human")})
        return new
    handlers={"native_memory.record":record,"native_memory.get":fetch,"native_memory.list":list_kind,"native_memory.project":project,"native_memory.neighbors":neighbors,"native_memory.compare_points":compare_points,"native_memory.clusters":clusters,"native_memory.compare_fractal":compare_fractal,"native_memory.validate_fractal_hierarchy":validate_fractal_hierarchy,"native_memory.continuum_transition":transition,"native_memory.compare_continuum":compare_continuum,"native_memory.signal":signal,"native_memory.signal_rank":signal_rank,"native_memory.reactivate":reactivate}
    descriptions={"native_memory.record":"Persist typed native-memory representations in the canonical graph","native_memory.get":"Retrieve a native-memory representation by stable ID","native_memory.list":"List persisted records by typed representation","native_memory.project":"Create a named-axis point-cloud projection in the shared graph","native_memory.neighbors":"Measure geometric proximity only within a declared coordinate space","native_memory.compare_points":"Compare compatible persisted quantitative observations and record an attributed delta without causal or temporal promotion","native_memory.clusters":"Group points by bounded geometric proximity without semantic claims","native_memory.compare_fractal":"Compare explicit shared membership across structures without asserting equivalence","native_memory.validate_fractal_hierarchy":"Check explicit nested member sets against the historical fractal subset contract","native_memory.continuum_transition":"Persist a context transition while retaining prior state","native_memory.compare_continuum":"Compare persisted context states and event references without replay or invented divergence scoring","native_memory.signal":"Record a bio-inspired route preference signal; it cannot change truth status","native_memory.signal_rank":"Rank route preferences from accumulated signals without scoring truth","native_memory.reactivate":"Create a traceable active revision from an older memory record"}
    for name,handler in handlers.items(): registry.register(CapabilityDescriptor(name=name,version="0.10",description=descriptions[name]),handler)
