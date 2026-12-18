"""V0.38 domain-neutral operators and resumable knowledge workflows.

Operators share the canonical runtime and graph. Network acquisition is never
implicit; resumable ingestion only materializes a caller-authorized local stage.
Epistemic candidates remain candidates and bounded searches report their scope.
"""
from __future__ import annotations

import ast
import hashlib
import json
import math
import statistics
from collections import defaultdict, deque
from typing import Any

from .contracts import CapabilityDescriptor, stable_identifier, utc_now
from .v038_operation_contracts import OPERATION_FIELD_CONTRACTS
from .advanced_expansion_v037 import _edges, _get_facts, _list, _num, _other, _walk, _record_relation, _safe_eval, _run as _run_v037
from .universal_traversal_v036 import _bfs


_SPECS_BY_FAMILY={
"F01":[
 ("world.gaps.identify","Identify missing knowledge aspects by comparing a persisted record and its indexed graph facts with an explicit target schema."),
 ("source.cached.search","Search locally persisted sources and linked knowledge before planning a new acquisition."),
 ("source.acquisition.compare","Compare available source candidates by access status, format, freshness and declared reuse conditions."),
 ("source.content.reuse","Reuse an already acquired source record and resolve its persisted knowledge links without fetching."),
 ("source.acquisition.stage","Persist a resumable local acquisition stage with cursor, source reference and authorized structured records."),
 ("source.acquisition.resume.execute","Continue a staged authorized local acquisition from its persisted cursor and materialize the next bounded batch."),
 ("source.gap.reactivate","Reactivate persisted knowledge-gap records and their prior acquisition paths."),
 ("source.freshness.assess","Assess recorded source timestamps and content hashes without making a network request."),
],
"F02":[
 ("domain.structure.adapt","Adapt a record into a versioned domain structure through an explicit mapping while retaining unknown fields."),
 ("domain.extension.validate","Validate a proposed domain extension for key collisions, missing units and relation constraints."),
 ("domain.field.interpret.candidate","Interpret fields under a declared context and retain mappings as unverified candidates."),
 ("domain.relations.map","Map predicates through an explicit versioned mapping without merging relation identities."),
 ("domain.schema.infer.compatibility","Infer observed schema types and compare them with a target contract without guessing semantics."),
 ("domain.memberships.reconcile","Reconcile simultaneous persisted domain memberships and expose unresolved membership conflicts."),
],
"F03":[
 ("document.argument.structure","Structure explicit claims, supporting passages and conclusion references by source offsets."),
 ("document.claims.evidence.link","Resolve explicit source and evidence identifiers for extracted claim candidates."),
 ("document.definition.extract","Extract bounded definition-pattern candidates with exact source locators."),
 ("document.mechanism.extract","Extract explicit mechanism steps and arrows as candidates while preserving passage offsets."),
 ("document.exceptions.extract","Extract explicit exception and limitation passages as source-linked candidates."),
 ("document.dependencies.extract","Extract declared prerequisite and dependency statements between document sections."),
 ("document.synthesis.structured","Build a structured multi-section synthesis with claims, methods, conditions and open questions."),
],
"F04":[
 ("multimodal.observations.associate","Associate multimodal observations only by explicit identity, source or temporal-spatial keys."),
 ("image.regions.reconcile","Validate consumer-supplied image region bounds and match regions by stable identifiers."),
 ("diagram.components.graph","Convert supplied diagram components and links into a typed candidate subgraph."),
 ("chart.axes.series.bind","Bind chart series to declared axes, units and scale metadata, reporting unresolved bindings."),
 ("modality.sequence.align","Align multimodal sequence elements by exact timestamps and stable object identifiers."),
],
"F05":[
 ("concept.definition.deepen.persisted","Deepen a persisted concept view with linked definitions, properties, functions, conditions and evidence."),
 ("concept.definition.sources.compare","Compare source-linked definitions and preserve provenance and divergent contexts."),
 ("concept.property.provenance.resolve","Resolve provenance references for persisted concept properties and report missing evidence records."),
 ("concept.exception.scope","Qualify exceptions by explicit domain, interval, condition and source context."),
 ("concept.generalization.test","Test candidate generalization against declared property inclusion without asserting ontology truth."),
 ("concept.functional.chain","Reconstruct a chain from concept functions to explicitly linked mechanisms and outcomes."),
 ("concept.evidence.gap.plan","Create a targeted evidence plan for missing definition aspects using persisted source and method paths."),
],
"F06":[
 ("relation.conditional.evaluate","Evaluate typed relation conditions against an explicit context and retain unknown conditions."),
 ("relation.compose.nary","Compose an ordered n-ary relation chain only when consecutive endpoints and declared relation rules match."),
 ("relation.provenance.independence","Compare provenance lineage identifiers without inferring independence when lineage is incomplete."),
 ("relation.negation.reconcile","Reconcile positive and negative candidate relations under identical explicit context."),
 ("relation.context.compatibility","Assess relation compatibility across temporal, spatial, domain and symbolic contexts."),
 ("relation.transitivity.qualify","Apply transitivity only to explicitly declared transitive predicates and return the rule provenance."),
],
"F07":[
 ("phenomenon.reconstruct.knowledge","Reconstruct a phenomenon structure from linked concepts, states, laws, models and observations."),
 ("system.state.variables.resolve","Resolve persisted system state variables with values, units and observation provenance."),
 ("system.transition.conditions.resolve","Resolve conditions attached to state transitions and report missing endpoints."),
 ("system.transformations.sequence","Reconstruct a bounded ordered transformation sequence from temporal and relation links."),
 ("system.flows.balance.assess","Assess supplied flow balances only when quantities and compatible units are available."),
 ("model.explanatory.classify","Classify a persisted model by its recorded equations, variables, assumptions and executable status."),
 ("phenomenon.observations.map","Map persisted observations to a phenomenon by explicit relation and shared context."),
],
"F08":[
 ("transform.scale.typed","Rescale declared numeric fields while preserving units, scale metadata and loss receipts."),
 ("transform.angle.coordinates","Rotate declared planar coordinates by an explicit angle and preserve the source frame."),
 ("transform.reference.affine","Apply a declared affine coordinate transformation with dimension and frame checks."),
 ("transform.level.project","Project a graph to a declared structural level while preserving retained edge identities."),
 ("transform.granularity.collapse","Collapse records at a declared key and statistic and report members and omitted fields."),
 ("transform.dimensions.select.losses","Select explicit dimensions and enumerate every omitted coordinate and unit."),
 ("transform.relations.project","Project typed relations to a selected node set without fabricating transitive edges."),
 ("transform.conditions.apply","Apply a condition set to representation records and retain undecidable conditions."),
 ("transform.inverse.assess","Assess whether a declared transform is invertible from its explicit matrix or field mapping."),
],
"F09":[
 ("fractal.path.navigate.persisted","Navigate persisted parent-child membership relations one bounded level at a time."),
 ("fractal.zoom.expand.persisted","Expand a persisted structure to the next available level with pagination receipts."),
 ("fractal.zoom.reduce.persisted","Reduce a supplied node set to common persisted ancestors without assuming a single parent."),
 ("fractal.membership.overlap","Compare multiscale memberships and report exact shared and divergent members."),
 ("fractal.structure.reconstruct","Reconstruct a multiscale structure from persisted membership edges and report incomplete branches."),
],
"F10":[
 ("cloud.axes.qualify","Qualify multidimensional axes by type, unit, reference frame and missingness."),
 ("cloud.projections.compare.cross","Compare projections with explicit shared dimensions and compatible coordinate metadata."),
 ("cloud.proximity.partial","Find comparable point pairs over shared compatible dimensions and report excluded axes."),
 ("tree34.context.join","Join persisted Tree34 memberships with event or concept records without assigning weights."),
 ("cloud.groups.density","Identify connected density groups using a caller-declared metric and threshold."),
],
"F11":[
 ("timeline.intervals.reconcile","Reconcile event intervals across explicit time scales and uncertainty bounds."),
 ("timeline.event.relations.resolve","Resolve direct temporal, period and predecessor relations for persisted events."),
 ("timeline.state.at","Reconstruct the recorded state of an entity at a requested interval from valid claims."),
 ("timeline.knowledge.evolution","Reconstruct dated versions of a concept, method or model from persisted revision links."),
 ("timeline.trajectory.correlate","Correlate trajectories by shared time references while preserving unmatched points."),
],
"F12":[
 ("space.relations.reconstruct","Reconstruct persisted spatial containment, intersection and adjacency relations."),
 ("space.events.reconstruct","Retrieve events and periods linked to an explicit geographic region."),
 ("spacetime.states.compare","Compare entity states only across compatible temporal and spatial reference frames."),
 ("space.reference.normalize","Normalize coordinates only when a declared transform and source-target frames are supplied."),
],
"F13":[
 ("method.historical.lookup","Retrieve preserved historical method records and their original definitions and provenance."),
 ("method.reciprocity.evaluate","Evaluate a proposed reciprocal relation without assuming symmetry or reversibility."),
 ("method.mirror.compare","Compare a structure with an explicitly constructed mirror representation and list changed roles."),
 ("method.ouroboros.dependencies","Trace persisted method and knowledge dependencies and identify cycles as candidates."),
 ("method.invariants.verify","Check declared invariants across method outputs and preserve counterexamples."),
 ("method.transfer.conditions","Compare historical method conditions with a target context and report unresolved transfer limits."),
],
"F14":[
 ("path.source.discover.persisted","Discover cached source paths connected to a knowledge gap using local graph search."),
 ("path.cache.resume","Resume a persisted path cursor and retrieve its next locally available page."),
 ("path.acquisition.plan","Plan authorized acquisition alternatives from cached source records and stated access constraints."),
 ("path.route.alternatives.deep","Find bounded alternative routes with indexed edge paging and explicit completeness."),
 ("path.open.question.resolve","Resolve open questions against available graph records and return remaining requirements."),
 ("path.access.qualify.reuse","Qualify source reuse from recorded access and license conditions; unknown is not permission."),
],
"F15":[
 ("science.matrix.rref","Compute a reduced row echelon form for a bounded explicit matrix using local SymPy."),
 ("science.function.domain.assess","Assess symbolic expression domain restrictions using a safe declared-symbol parser."),
 ("science.optimize.bounded","Search a bounded scalar interval for a local numeric optimum and report grid resolution."),
 ("science.integrate.simpson","Integrate sampled values on a uniform grid using a bounded composite Simpson method."),
 ("science.ode.euler.system","Integrate a declared small ODE system with explicit Euler steps and error limitations."),
 ("science.timeseries.autocorrelation","Compute bounded lagged autocorrelation for a uniformly sampled numeric series."),
 ("science.distribution.distance","Compare empirical distributions using an explicit deterministic Wasserstein-1 distance."),
 ("science.uncertainty.correlated.propagate","Propagate a declared covariance matrix through a local finite-difference Jacobian."),
 ("science.parameters.extract.persisted","Extract model parameter declarations and measured candidates from persisted relations."),
 ("science.units.verify.strict","Verify dimensions only when both units parse and are compatible in the local Pint registry."),
 ("science.model.observation.residuals","Compute residuals for time-, unit- and condition-aligned observations and predictions."),
 ("science.convergence.estimate.rate","Estimate empirical convergence order from explicit error and step-size sequences."),
],
"F16":[
 ("knowledge.representations.confront","Confront representations linked to one persisted object and retain unmatched evidence."),
 ("knowledge.sources.independence.assess","Assess recorded source-origin overlap without counting derivative sources as independent."),
 ("knowledge.contradictions.contextual","Find competing claims only under matching declared context and validity interval."),
 ("revision.prepare.conditional","Prepare a versioned revision candidate with explicit unmet conditions and affected links."),
 ("revision.affected.exact","Identify directly affected persisted relations and representations before revision."),
 ("revision.unknown.retain","Retain unresolved alternatives as distinct candidates with their provenance and limits."),
],
"F17":[
 ("memory.subgraph.exact.rebuild","Rebuild a bounded subgraph from canonical persisted nodes and paginated edge pages."),
 ("memory.condensed.expand.provenance","Expand a condensed record from available canonical references and report missing sources."),
 ("memory.canonical.lookup.deep","Resolve versioned canonical IDs and contextual variants without merging records."),
 ("memory.restart.rehydrate","Rehydrate requested persisted records in a fresh runtime context and verify link availability."),
 ("memory.reuse.plan","Build a reuse plan from persisted knowledge, methods, results and explicit access constraints."),
 ("memory.loss.receipt","Create a loss receipt comparing original, condensed and reconstructed structures."),
],
"F18":[
 ("composite.acquisition.close_gap","Compose gap identification, cached source discovery, access qualification and local acquisition staging."),
 ("composite.explanation.compare","Compose two structured concept explanations and report missing and divergent components."),
 ("composite.consumer.prepare","Build a consumer-ready typed subgraph, contract summary and provenance map."),
 ("composite.science.reanalyze","Compose model parameter resolution, strict unit checks, calculation or blocked prerequisites."),
 ("composite.revision.propagate","Compose conflict qualification, exact impact retrieval and a conditional revision candidate."),
 ("composite.dataset.interpret","Compose schema inference, compatibility assessment and a non-destructive interpretation preview."),
 ("composite.g3.reconstruct","Compose G1 records, G2 relations and G3 contextual properties with completeness status."),
 ("composite.method.select","Compose method retrieval, prerequisite matching and conditional transfer assessment."),
 ("composite.uncertainty.report","Compose measurement alignment, uncertainty propagation and explicit residual limitations."),
 ("composite.spacetime.context","Compose event, interval, territory, Tree34 and multidimensional membership retrieval."),
],
}

FAMILY_NAMES={"F01":"F01","F02":"F02","F03":"F03","F04":"F04","F05":"F05","F06":"F06","F07":"F07","F08":"F08","F09":"F09","F10":"F10","F11":"F11","F12":"F12","F13":"F13","F14":"F14","F15":"F15","F16":"F16","F17":"F17","F18":"F18"}
SPECS=[(FAMILY_NAMES[f],key,desc) for f,items in _SPECS_BY_FAMILY.items() for key,desc in items]
if len(SPECS)!=120 or len({x[1] for x in SPECS})!=120: raise RuntimeError("V0.38 operation inventory must contain 120 unique entries")

# Business contracts are explicit for the cross-family workflows and persisted
# operations where ambiguity could otherwise promote an invocation to a result.
_CONTRACTS={
 "source.acquisition.stage":(["source_id: persisted source reference","records: authorized local records","authorized_local_processing: true","optional job_id, cursor, batch_size"],["job_id","STAGED or BLOCKED","cursor","network_access=false"]),
 "source.acquisition.resume.execute":(["job_id: persisted staged job","optional batch_size"],["materialized_ids","cursor_before","cursor_after","remaining_records","complete","network_access=false"]),
 "world.gaps.identify":(["record_id","required_aspects","optional edge_limit"],["available_aspects","missing_aspects","search_truncated","execution_status","business_status"]),
 "concept.definition.deepen.persisted":(["concept_id","optional edge_limit"],["persisted concept","definition aspects","missing aspects","provenance","business status"]),
 "path.route.alternatives.deep":(["start_id","goal_id","optional max_depth, page_size, edge_page_budget"],["routes","cursor and boundary receipts","completeness scope","absolute_absence_proven=false"]),
 "science.units.verify.strict":(["left_unit","right_unit"],["compatible only when both units parse","unknown units remain incomparable"]),
 "composite.acquisition.close_gap":(["record_id or query","required_aspects","optional authorized local records and explicit processing permission"],["gap","cached source candidates","staging receipt if permitted","business status"]),
 "composite.explanation.compare":(["left_id","right_id"],["structured explanations","shared and divergent sections","missing parts","business status"]),
 "composite.consumer.prepare":(["record_ids","optional depth"],["typed subgraph","provenance map","contract summary","business status"]),
 "composite.science.reanalyze":(["model_id or query","optional expression_id, values, conditions, units, output_unit, target_unit, capitalize_result"],["model and expression lookup","prerequisite report","dimension assessment","calculation if applicable","non-empirical qualification","business status"]),
 "composite.revision.propagate":(["record_id","subject_id and predicate","optional changes and evidence_ids"],["conflicts","exact impact","conditional revision candidate","no automatic update"]),
 "composite.dataset.interpret":(["records","schema","record","mapping"],["schema assessment","non-persistent interpretation preview","business status"]),
 "composite.g3.reconstruct":(["record_id","optional edge_limit"],["G1 record","G2 relations","G3 context","missing parts","business status"]),
 "composite.method.select":(["objective","context","available_instruments"],["candidate methods","applicability assessments","business status"]),
 "composite.uncertainty.report":(["observations","predictions","optional expression, values, covariance"],["residuals","uncertainty result","missing parts","business status"]),
 "composite.spacetime.context":(["event_id","optional edge_limit"],["event, period, territory, entities, concepts","Tree34 memberships","multidimensional memberships","uncertainty and no-causality flags"]),
}

_DEEPENED_CONTRACTS={
 "composite.concept.explain":(["concept_id","optional edge_limit and limit"],["identity","definitions","properties","constituents","functions","relations","conditions","mechanisms","exceptions","methods","representations","provenance","parts_present","missing_parts","execution_status","business_status"]),
 "composite.law.calculate":(["model_id or query","optional expression_id","values with numeric value and unit","conditions","optional output_unit, target_unit, capitalize_result"],["law_or_model","expression","variables","parameters","condition assessment","dimension_check","calculation if prerequisites are met","result qualification","missing_parts","execution_status","business_status","empirical_validation"]),
 "composite.phenomenon.reconstruct":(["phenomenon_id","optional edge_limit, depth and budget"],["phenomenon","constituents","states","interactions","variables","conditions","transformations","laws_and_models","observations","parts_present","missing_parts","truncated","execution_status","business_status"]),
 "composite.event.context":(["event_id","optional edge_limit"],["event","periods","territories","entities","concepts","historical_relations","Tree34 memberships","multidimensional representations","uncertainty_preserved","causality_inferred","missing_parts","execution_status","business_status"]),
}


def _facts(ctx,rid,limit=3000):
    limit=max(1,min(int(limit),10000)); out=[]; cursor=None; page_size=min(500,limit); max_pages=20
    while len(out)<limit and max_pages:
        page=ctx.store.edge_page(participant_id=str(rid),direction="both",cursor=cursor,limit=min(page_size,limit-len(out)))
        out.extend(page["items"]); max_pages-=1
        if not page["has_more"]: return out,False
        cursor=page.get("next_cursor")
        if cursor is None: return out,True
    return out,bool(max_pages==0 and len(out)>=limit)


def _walk_records(ctx,ids,depth=2,budget=500):
    return _walk(ctx,[str(x) for x in ids if x],depth,budget,edge_page_budget=max(1,min(int(budget)*4,2000)))


def _predicate(e): return e.get("predicate")
def _sem(e): return e.get("semantic") or {}
def _value(e): return _sem(e).get("value",e.get("object_value"))
def _unit(e): return _sem(e).get("unit",e.get("unit"))
def _canon(v): return json.dumps(v,ensure_ascii=False,sort_keys=True,default=str)


def _path(row,path):
    value=row
    for key in str(path).split("."): value=value.get(key) if isinstance(value,dict) else None
    return value


def _status(result,*,complete=False,missing=None):
    missing=missing or []
    result["execution_status"]="EXECUTED"
    result["business_status"]="BUSINESS_RESULT_COMPLETE" if complete and not missing else ("PREREQUISITES_MISSING" if missing else "PARTIAL_RESULT")
    result["missing_parts"]=missing
    return result


def _put(ctx,kind,payload,namespace):
    row=dict(payload); row.setdefault("id",stable_identifier(namespace,_canon(row))); row.setdefault("created_at",utc_now()); ctx.store.put_node(row,kind); return row


def _typed_unit_dimension(unit):
    if not unit: return None
    try:
        import pint
        u=pint.UnitRegistry()
        return str((1*u(unit)).dimensionality)
    except Exception: return None


def _run(op,ctx,p,registry):
    # F01: local source reuse and resumable, explicitly authorized local staging.
    if op=="world.gaps.identify":
        rid=p.get("record_id"); rec=ctx.store.get_node(rid) or {}; edges,trunc=_facts(ctx,rid,p.get("edge_limit",2000)) if rid else ([],False)
        available=set(rec)|{e.get("predicate") for e in edges}; required=_list(p,"required_aspects",100)
        missing=[x for x in required if x not in available and not any(e.get("predicate")==x for e in edges)]
        return _status({"record_id":rid,"available_aspects":sorted(str(x) for x in available if x),"missing_aspects":missing,"linked_source_ids":list(dict.fromkeys(rec.get("source_ids",[])+[s for e in edges for s in e.get("provenance_ids",[])])),"search_truncated":trunc},complete=not missing and not trunc,missing=missing+(["edge_page_truncated"] if trunc else []))
    if op=="source.cached.search":
        query=str(p.get("query","")).strip(); kinds=["source","evidence","knowledge","knowledge_summary","scientific_acquisition_job"]
        hits=ctx.store.search(query,limit=max(1,min(int(p.get("limit",100)),500)),kinds=kinds) if query else []
        return {"cached_records":hits,"network_request_performed":False,"query":query,"result_status":"FOUND" if hits else "NO_CACHED_MATCH"}
    if op=="source.acquisition.compare":
        sources=_list(p,"sources",500); scored=[]
        for s in sources:
            access=s.get("access_conditions",{}); terms=access.get("reuse",access.get("license_status")) if isinstance(access,dict) else access
            scored.append({"source_id":s.get("id"),"format":s.get("media_type",s.get("format")),"status":s.get("status"),"content_hash":s.get("content_hash"),"freshness":s.get("updated_at",s.get("published_at")),"reuse_terms":terms,"access_known":terms not in (None,"","unknown"),"acquisition_performed":False})
        return {"candidates":scored,"ranking":"declared status then recency; no permission inferred"}
    if op=="source.content.reuse":
        sid=p.get("source_id"); source=ctx.store.get_node(sid) if sid else None; edges,trunc=_facts(ctx,sid,5000) if sid else ([],False); conditions=(source or {}).get("access_conditions",{}); allowed=(source or {}).get("allowed") is True; reuse=allowed and (conditions.get("reuse_allowed") is True if isinstance(conditions,dict) and "reuse_allowed" in conditions else bool(p.get("reuse_authorized") is True))
        links=[_record_relation(e) for e in edges if e.get("predicate") in {"SOURCE_FOR","EVIDENCE_FOR","DERIVED_FROM","HAS_SOURCE"}]
        return {"source":source,"linked_records":links,"reuse_status":"REUSE_ALLOWED_BY_RECORDED_POLICY" if reuse else "PREREQUISITES_MISSING","authorization_inferred":False,"truncated":trunc,"fetch_performed":False}
    if op=="source.acquisition.stage":
        sid=str(p.get("source_id","")); records=_list(p,"records",5000); cursor=max(0,min(int(p.get("cursor",0)),len(records))); job_id=str(p.get("job_id") or stable_identifier("uwg-v038-acquisition-stage",sid,_canon(records)))
        if not sid or p.get("authorized_local_processing") is not True: return {"status":"BLOCKED","reason":"source reference and explicit local-processing authorization are required","network_access":False}
        ctx.store.save_job(job_id,"staged",{"source_id":sid,"records":records,"cursor":cursor,"authorized_local_processing":True,"batch_size":max(1,min(int(p.get("batch_size",25)),250)),"network_access":False})
        return {"job_id":job_id,"status":"STAGED","cursor":cursor,"record_count":len(records),"network_access":False}
    if op=="source.acquisition.resume.execute":
        job_id=p.get("job_id"); row=ctx.store.db.execute("SELECT payload,status FROM jobs WHERE id=?",(job_id,)).fetchone()
        if not row: return {"status":"PREREQUISITES_MISSING","job_id":job_id,"reason":"persisted local acquisition stage not found"}
        data=json.loads(row[0]);
        if not data.get("authorized_local_processing"): return {"status":"BLOCKED","reason":"stage lacks explicit local-processing authorization","network_access":False}
        records=data.get("records",[]); cursor=max(0,min(int(data.get("cursor",0)),len(records))); batch=max(1,min(int(p.get("batch_size",data.get("batch_size",25))),250)); chunk=records[cursor:cursor+batch]; persisted=[]
        for item in chunk:
            record=item.get("record",item); kind=str(item.get("kind",record.get("kind","acquired_record"))); record=dict(record)
            if "id" not in record: record["id"]=stable_identifier("uwg-v038-acquired-local-record",data["source_id"],cursor+len(persisted),_canon(record))
            record.setdefault("source_ids",[data["source_id"]]); record.setdefault("acquisition_status","source_linked_candidate"); ctx.store.put_node(record,kind); persisted.append(record["id"])
            for edge in item.get("relations",[]):
                if isinstance(edge,dict) and edge.get("subject_id") and edge.get("object_id") and edge.get("predicate"): ctx.store.put_edge(edge)
        next_cursor=cursor+len(chunk); status="completed" if next_cursor>=len(records) else "staged"; data["cursor"]=next_cursor; ctx.store.save_job(job_id,status,data)
        return {"status":"EXECUTED" if chunk else "ALREADY_COMPLETE","job_id":job_id,"materialized_ids":persisted,"cursor_before":cursor,"cursor_after":next_cursor,"remaining_records":max(0,len(records)-next_cursor),"complete":next_cursor>=len(records),"network_access":False}
    if op=="source.gap.reactivate":
        gid=p.get("gap_id"); gap=ctx.store.get_node(gid) if gid else None
        if not gap and p.get("query"): hits=ctx.store.search(str(p["query"]),limit=100,kinds=["knowledge_gap"]); gap=next(iter(hits),None)
        paths=[]
        if gap:
            for pid in gap.get("candidate_path_ids",[]): paths.append({"id":pid,"record":ctx.store.get_node(pid)})
        return {"gap":gap,"candidate_paths":paths,"reactivation_status":"AVAILABLE" if gap else "NOT_FOUND","acquisition_started":False}
    if op=="source.freshness.assess":
        items=_list(p,"sources",1000); rows=[]
        for s in items:
            age=s.get("age_days"); maximum=s.get("max_age_days"); rows.append({"source_id":s.get("id"),"freshness":"STALE" if isinstance(age,(int,float)) and isinstance(maximum,(int,float)) and age>maximum else "WITHIN_DECLARED_WINDOW" if age is not None and maximum is not None else "UNKNOWN","age_days":age,"content_hash_present":bool(s.get("content_hash"))})
        return {"items":rows,"current_fetch_performed":False}

    # F02: dynamic schemas remain candidates; unknown fields are preserved.
    if op.startswith("domain."):
        schema=p.get("schema",{}); record=p.get("record",{})
        if op=="domain.structure.adapt":
            mapping=p.get("mapping",{}); adapted={dst:_path(record,src) for src,dst in mapping.items() if _path(record,src) is not None}; return {"adapted":adapted,"unmapped":sorted(set(record)-set(mapping)),"schema_version":p.get("schema_version",schema.get("version")),"interpretation":"candidate","source_mutated":False}
        if op=="domain.extension.validate":
            base=schema.get("properties",{}); ext=p.get("extension",{}); new=ext.get("properties",{}); collisions=sorted(set(base)&set(new)); unitless=sorted(k for k,v in new.items() if v.get("type") in {"number","integer"} and not v.get("unit") and v.get("physical_quantity")); relations=ext.get("relations",[]); return {"valid":not collisions and not unitless,"collisions":collisions,"unit_missing":unitless,"relation_duplicates":sorted(set(relations)&set(schema.get("relations",[]))),"persisted":False}
        if op=="domain.field.interpret.candidate":
            fields=_list(p,"field_paths",500); mapping=p.get("mapping",{}); return {"interpretations":[{"field":f,"candidate_meaning":mapping.get(f),"domain":p.get("domain"),"status":"candidate" if mapping.get(f) else "uninterpreted"} for f in fields],"semantic_mapping_verified":False}
        if op=="domain.relations.map":
            mapping=p.get("mapping",{}); rows=_list(p,"relations",2000); out=[]
            for r in rows: out.append({**r,"predicate":mapping.get(r.get("predicate"),r.get("predicate")),"original_predicate":r.get("predicate"),"mapping_status":"mapped_candidate" if r.get("predicate") in mapping else "unchanged"})
            return {"relations":out,"source_relations_mutated":False}
        if op=="domain.schema.infer.compatibility":
            rows=_list(p,"records",5000); observed=defaultdict(set)
            def visit(prefix,value):
                if isinstance(value,dict):
                    for k,v in value.items(): visit(f"{prefix}.{k}".strip("."),v)
                else: observed[prefix].add(type(value).__name__)
            for row in rows: visit("",row)
            expected=schema.get("properties",{}); diff={k:{"observed":sorted(v),"expected":expected.get(k,{}).get("type")} for k,v in observed.items() if k in expected and expected[k].get("type") and not _matches_type(v,expected[k]["type"])}
            return {"observed_schema":{k:sorted(v) for k,v in observed.items()},"incompatibilities":diff,"unknown_paths":sorted(set(observed)-set(expected)),"meaning_inferred":False}
        if op=="domain.memberships.reconcile":
            rid=p.get("record_id"); edges,_=_facts(ctx,rid,5000) if rid else ([],False); memberships=[_record_relation(e) for e in edges if e.get("predicate") in {"MEMBER_OF","CLASSIFIED_IN","TREE34_MEMBER_OF","IN_DOMAIN"}]; return {"record_id":rid,"memberships":memberships,"simultaneous_membership_allowed":True,"conflicts":[]}

    # F03: deterministic extraction yields locatable candidates, not verified claims.
    if op.startswith("document."):
        text=str(p.get("text","")); source=p.get("source_id"); lines=text.splitlines(); loc=[]; offset=0
        for i,line in enumerate(lines): loc.append((i,offset,offset+len(line),line)); offset+=len(line)+1
        if op=="document.argument.structure":
            claims=[{"text":line.strip(),"line":i+1,"start":a,"end":b,"source_id":source,"status":"candidate"} for i,a,b,line in loc if line.strip() and not line.lstrip().startswith("#")]
            refs=_list(p,"references",500); return {"claims":claims[:1000],"references":refs,"conclusion_ids":_list(p,"conclusion_ids",200),"support_links_verified":False}
        if op=="document.claims.evidence.link":
            claims=_list(p,"claims",1000); return {"links":[{"claim_id":c.get("id"),"evidence_id":e,"resolved":bool(ctx.store.get_node(e))} for c in claims for e in c.get("evidence_ids",[])],"missing_evidence_ids":sorted({e for c in claims for e in c.get("evidence_ids",[]) if not ctx.store.get_node(e)}),"claim_validation":"not_performed"}
        if op=="document.definition.extract":
            import re
            matches=[]
            for i,a,b,line in loc:
                for m in re.finditer(r"\b([\wÀ-ÿ -]{1,100}?)\s+(?:is|are|est|sont|désigne|signifie)\s+([^.;\n]{3,300})",line,re.I): matches.append({"term":m.group(1).strip(),"candidate_definition":m.group(2).strip(),"source_id":source,"line":i+1,"offset":[a+m.start(),a+m.end()],"status":"extracted_candidate"})
            return {"definitions":matches,"completeness":"passage-pattern-only","unseen_content_claimed":False}
        if op=="document.mechanism.extract":
            import re
            rows=[]
            for i,a,b,line in loc:
                m=re.search(r"([\wÀ-ÿ -]{1,80})\s*(?:->|→|leads to|produces|transforms into)\s*([\wÀ-ÿ -]{1,80})",line,re.I)
                if m: rows.append({"input":m.group(1).strip(),"output":m.group(2).strip(),"line":i+1,"source_offset":[a+m.start(),a+m.end()],"causal_status":"reported_in_passage_candidate"})
            return {"steps":rows,"conditions":_list(p,"conditions",100),"mechanism_validation":"not_performed"}
        if op=="document.exceptions.extract":
            import re
            needles=("except","unless","limitation","exception","however","sauf","limite","exception")
            return {"exceptions":[{"text":line.strip(),"line":i+1,"offset":[a,b],"source_id":source,"status":"candidate"} for i,a,b,line in loc if any(n in line.casefold() for n in needles)],"absence_proven":True}
        if op=="document.dependencies.extract":
            sections=_list(p,"sections",2000); deps=[]
            for s in sections:
                for req in s.get("prerequisites",[]): deps.append({"section_id":s.get("id"),"prerequisite":req,"relation":"requires_candidate"})
            return {"dependencies":deps,"only_explicit_prerequisites_used":True}
        if op=="document.synthesis.structured":
            sections=_list(p,"sections",500); claims=[c for s in sections for c in s.get("claims",[])]; methods=[m for s in sections for m in s.get("methods",[])]; conditions=[x for s in sections for x in s.get("conditions",[])]; questions=[q for s in sections for q in s.get("open_questions",[])]; return {"synthesis":{"section_ids":[s.get("id") for s in sections],"claims":claims,"methods":methods,"conditions":conditions,"open_questions":questions},"text_concatenated":False,"omitted_sections":[]}

    # F04: represent multimodal items only from observed or consumer-supplied data.
    if op.startswith(("multimodal.","image.","diagram.","chart.","modality.")):
        if op=="multimodal.observations.associate":
            rows=_list(p,"observations",5000); groups=defaultdict(list)
            for r in rows:
                key=(r.get("object_id"),r.get("source_id"),r.get("time"),r.get("spatial_reference"))
                if any(x is not None for x in key): groups[_canon(key)].append(r)
            return {"associations":[{"explicit_key":json.loads(k),"observations":v} for k,v in groups.items() if len(v)>1],"unmatched":[r for r in rows if sum(x is not None for x in (r.get("object_id"),r.get("source_id"),r.get("time"),r.get("spatial_reference")))==0],"identity_inferred":False}
        if op=="image.regions.reconcile":
            regions=_list(p,"regions",5000); checked=[]
            for r in regions:
                box=r.get("bbox",[]); valid=len(box)==4 and all(isinstance(x,(int,float)) for x in box) and box[0]<=box[2] and box[1]<=box[3]
                checked.append({"id":r.get("id"),"valid_bounds":valid,"object_id":r.get("object_id"),"confidence":r.get("confidence"),"label_source":"consumer_supplied"})
            return {"regions":checked,"recognition_performed":False}
        if op=="diagram.components.graph":
            nodes=_list(p,"components",2000); links=_list(p,"links",5000); ids={n.get("id") for n in nodes}; valid=[r for r in links if r.get("source") in ids and r.get("target") in ids]; invalid=[r for r in links if r not in valid]; return {"nodes":[{"id":n.get("id"),"kind":"diagram_component","properties":n} for n in nodes],"relations":[{"subject_id":r["source"],"predicate":r.get("predicate","CONNECTED_TO"),"object_id":r["target"],"epistemic_status":"diagram_link_candidate"} for r in valid],"invalid_links":invalid}
        if op=="chart.axes.series.bind":
            axes={x.get("id"):x for x in _list(p,"axes",100)}; out=[]
            for s in _list(p,"series",1000):
                axis=axes.get(s.get("axis_id")); compatible=bool(axis) and bool(axis.get("unit")) and bool(s.get("unit")) and _typed_unit_dimension(axis.get("unit"))==_typed_unit_dimension(s.get("unit")) and _typed_unit_dimension(axis.get("unit")) is not None
                out.append({"series_id":s.get("id"),"axis_id":s.get("axis_id"),"compatible":compatible,"status":"BOUND" if compatible else "PREREQUISITES_MISSING","unit":s.get("unit"),"axis_unit":axis.get("unit") if axis else None})
            return {"bindings":out,"all_compatible":bool(out) and all(x["compatible"] for x in out)}
        if op=="modality.sequence.align":
            streams=_list(p,"streams",100); keyed=[]
            for stream in streams:
                keyed.append({x.get("time"):x for x in stream.get("items",[]) if x.get("time") is not None})
            common=set.intersection(*(set(x) for x in keyed)) if keyed else set(); return {"aligned":[{"time":t,"items":[x[t] for x in keyed]} for t in sorted(common,key=str)],"unmatched_counts":[len(set(x)-common) for x in keyed],"matching_rule":"exact timestamp"}

    # F05: concept deepening extracts only persisted facts and explicit evidence.
    if op.startswith("concept."):
        rid=p.get("concept_id",p.get("record_id")); rec=ctx.store.get_node(rid) or {}; edges,trunc=_facts(ctx,rid,p.get("edge_limit",5000)) if rid else ([],False)
        definitions=[e for e in edges if e.get("predicate") in {"DEFINES","HAS_DEFINITION","DEFINITION_OF"}]; props=[e for e in edges if e.get("predicate") in {"HAS_PROPERTY","CHARACTERIZED_BY","REQUIRES_PROPERTY"}]; parts=[e for e in edges if e.get("predicate") in {"HAS_PART","CONTAINS","COMPONENT_OF","CONSTITUENT_OF"}]; funcs=[e for e in edges if e.get("predicate") in {"HAS_FUNCTION","FUNCTION_OF","ENABLES"}]; conditions=[e for e in edges if e.get("predicate") in {"UNDER_CONDITION","VALID_WHEN","REQUIRES_CONDITION"}]; limits=[e for e in edges if e.get("predicate") in {"EXCEPTION_TO","LIMITED_BY","NOT_APPLICABLE_WHEN","VALID_ONLY_WHEN"}]
        if op=="concept.definition.deepen.persisted":
            methods=registry.invoke("method.applicable.search_v037",ctx,{"objective":rec.get("label",rid),"limit":50}); reps=registry.invoke("graph.representations.relate_v037",ctx,{"record_ids":[rid]})
            missing=[name for name,rows in (("definitions",definitions),("properties",props),("constituents",parts),("functions",funcs),("conditions",conditions),("exceptions",limits)) if not rows]
            return {"concept_id":rid,"label":rec.get("label"),"definitions":definitions,"properties":props,"constituents":parts,"functions":funcs,"relations":[_record_relation(e) for e in edges],"conditions":conditions,"mechanisms":[e for e in edges if e.get("predicate") in {"INTERACTS_WITH","TRANSFORMS","MECHANISM_COMPONENT"}],"exceptions":limits,"methods":methods.get("methods",[]),"representations":reps.get("links",[]),"provenance_ids":sorted({s for e in edges for s in e.get("provenance_ids",[])}),"missing_parts":missing,"truncated":trunc,"business_status":"PARTIAL_RESULT" if missing or trunc else "BUSINESS_RESULT_COMPLETE"}
        if op=="concept.definition.sources.compare":
            defs=_list(p,"definitions",1000); return {"comparisons":[{"left_source":a.get("source_id"),"right_source":b.get("source_id"),"same_text":a.get("text")==b.get("text"),"context_equal":a.get("context")==b.get("context"),"shared_provenance":sorted(set(a.get("provenance_ids",[]))&set(b.get("provenance_ids",[]))),"equivalence_inferred":False} for i,a in enumerate(defs) for b in defs[i+1:]],"definition_count":len(defs)}
        if op=="concept.property.provenance.resolve":
            props_in=_list(p,"properties",2000); return {"properties":[{"property":x,"provenance":[{"id":sid,"found":bool(ctx.store.get_node(sid))} for sid in x.get("provenance_ids",[])],"source_ids":x.get("source_ids",[])} for x in props_in],"unresolved_ids":sorted({sid for x in props_in for sid in x.get("provenance_ids",[]) if not ctx.store.get_node(sid)})}
        if op=="concept.exception.scope":
            return {"exceptions":[{"relation":_record_relation(e),"scope":{"domain":_sem(e).get("domain"),"interval":e.get("temporal"),"conditions":_sem(e).get("conditions")},"scope_complete":bool(e.get("temporal") or _sem(e).get("conditions") or _sem(e).get("domain"))} for e in limits],"truncated":trunc}
        if op=="concept.generalization.test":
            parent=set(p.get("parent_properties",[])); child=set(p.get("child_properties",[])); required=set(p.get("required_parent_properties",[])); return {"observed_child_properties":sorted(child),"parent_properties_preserved":sorted(parent&child),"child_missing_parent_properties":sorted(parent-child),"requirements_missing":sorted(required-child),"test_scope":"explicit supplied property sets","taxonomy_truth_proven":False}
        if op=="concept.functional.chain":
            chain=[]
            for e in edges:
                if e.get("predicate") in {"HAS_FUNCTION","ENABLES","INTERACTS_WITH","TRANSFORMS","PRODUCES"}: chain.append({"from":e.get("subject_id"),"predicate":e.get("predicate"),"to":e.get("object_id"),"relation_id":e.get("id"),"status":e.get("epistemic_status","unknown")})
            return {"functional_links":chain,"chain_composable":all(x["to"]==y["from"] for x,y in zip(chain,chain[1:])),"causality_inferred":False,"truncated":trunc}
        if op=="concept.evidence.gap.plan":
            required=_list(p,"required_aspects",100); present={"definition":bool(definitions),"property":bool(props),"constituent":bool(parts),"function":bool(funcs),"condition":bool(conditions),"exception":bool(limits)}; missing=[x for x in required if not present.get(x,False)]; return {"concept_id":rid,"missing_aspects":missing,"candidate_sources":ctx.store.search(str(rec.get("label",rid)),limit=20,kinds=["source"]),"acquisition_required":bool(missing),"access_authorized":False}

    # F06: relation semantics and contextual composition remain explicit.
    if op.startswith("relation."):
        rows=_list(p,"relations",2000)
        if op=="relation.conditional.evaluate":
            context=p.get("context",{}); out=[]
            for r in rows:
                cond=r.get("conditions",_sem(r).get("conditions",[])); unknown=[c for c in cond if c not in context and not (isinstance(c,dict) and c.get("key") in context)]; violated=[c for c in cond if isinstance(c,dict) and c.get("key") in context and context[c["key"]]!=c.get("value")]; out.append({"relation_id":r.get("id"),"applicable":not unknown and not violated,"unknown_conditions":unknown,"violated_conditions":violated})
            return {"evaluations":out,"overall_applicable":bool(out) and all(x["applicable"] for x in out)}
        if op=="relation.compose.nary":
            start=p.get("start_id"); current=start; nodes=[start]; accepted=[]; rejected=[]; allowed=set(p.get("allowed_predicates",[]))
            for r in rows:
                if r.get("subject_id")!=current or allowed and r.get("predicate") not in allowed: rejected.append(r.get("id")); continue
                accepted.append(r.get("id")); current=r.get("object_id"); nodes.append(current)
            return {"nodes":nodes,"relation_ids":accepted,"rejected_relation_ids":rejected,"composed":len(accepted)==len(rows),"transitivity_inferred":False}
        if op=="relation.provenance.independence":
            a=set(p.get("left_sources",[])); b=set(p.get("right_sources",[])); origins_left=set(p.get("left_origins",[])); origins_right=set(p.get("right_origins",[])); common=a&b; common_origins=origins_left&origins_right; known=bool(a and b and all(ctx.store.get_node(x) for x in a|b)); return {"shared_source_ids":sorted(common),"shared_origin_ids":sorted(common_origins),"independence":"NOT_INDEPENDENT" if common or common_origins else "UNKNOWN" if not known else "NOT_ESTABLISHED","independence_proven":False}
        if op=="relation.negation.reconcile":
            positives=_list(p,"positive_relations",1000); negatives=_list(p,"negative_relations",1000); rows_out=[]
            for a in positives:
                for b in negatives:
                    same=all(a.get(k)==b.get(k) for k in ("subject_id","predicate","object_id","context","temporal","spatial"));
                    if same: rows_out.append({"positive_id":a.get("id"),"negative_id":b.get("id"),"status":"CONFLICT_CANDIDATE","resolution":"not_attempted"})
            return {"conflicts":rows_out,"unmatched_positive":len(positives),"unmatched_negative":len(negatives)}
        if op=="relation.context.compatibility":
            pairs=[]
            for i,a in enumerate(rows):
                for b in rows[i+1:]:
                    pairs.append({"left_id":a.get("id"),"right_id":b.get("id"),"temporal_compatible":_overlap(a.get("temporal"),b.get("temporal")),"spatial_frame_equal":(a.get("spatial") or {}).get("reference_frame")== (b.get("spatial") or {}).get("reference_frame"),"domain_equal":_sem(a).get("domain")==_sem(b).get("domain")})
            return {"pairs":pairs}
        if op=="relation.transitivity.qualify":
            pred=p.get("predicate"); allowed=set(p.get("declared_transitive_predicates",[])); chain=_list(p,"relations",100); continuous=all(a.get("object_id")==b.get("subject_id") for a,b in zip(chain,chain[1:])); return {"predicate":pred,"transitive_rule_declared":pred in allowed,"chain_continuous":continuous,"composite_relation_candidate":chain[0].get("subject_id") if chain and pred in allowed and continuous else None,"result_status":"CANDIDATE" if chain and pred in allowed and continuous else "PREREQUISITES_MISSING","new_relation_persisted":False}

    # F07 persisted phenomenon and model reconstruction.
    if op.startswith("phenomenon.") or op.startswith("system.") or op.startswith("model."):
        rid=p.get("phenomenon_id",p.get("system_id",p.get("model_id",p.get("record_id")))); graph=_walk_records(ctx,[rid] if rid else [],p.get("depth",3),p.get("budget",1000)); nodes=graph["nodes"]; rel=graph["relations"]
        if op=="phenomenon.reconstruct.knowledge":
            grouped=defaultdict(list)
            kinds={"concept","scientific_model","explanatory_model","observation","world_state","world_event","knowledge","mathematical_expression"}
            for n in nodes:
                kind=ctx.store.node_kind(n["id"])
                if kind in kinds: grouped[kind].append(n)
            expected=["constituents","states","interactions","conditions","transformations","laws_or_models","observations"]
            present={"constituents":any(r.get("predicate") in {"HAS_PART","CONTAINS","COMPONENT_OF"} for r in rel),"states":bool(grouped.get("world_state")),"interactions":any(r.get("predicate") in {"INTERACTS_WITH","AFFECTS"} for r in rel),"conditions":any(r.get("predicate") in {"UNDER_CONDITION","VALID_WHEN"} for r in rel),"transformations":any(r.get("predicate") in {"TRANSFORMS","CHANGED_TO"} for r in rel),"laws_or_models":bool(grouped.get("explanatory_model") or grouped.get("scientific_model") or grouped.get("mathematical_expression")),"observations":bool(grouped.get("observation"))}
            missing=[x for x in expected if not present[x]]; return {"phenomenon_id":rid,"constituents":[r for r in rel if r.get("predicate") in {"HAS_PART","CONTAINS","COMPONENT_OF"}],"interactions":[r for r in rel if r.get("predicate") in {"INTERACTS_WITH","AFFECTS"}],"conditions":[r for r in rel if r.get("predicate") in {"UNDER_CONDITION","VALID_WHEN"}],"transformations":[r for r in rel if r.get("predicate") in {"TRANSFORMS","CHANGED_TO"}],"records_by_kind":dict(grouped),"missing_parts":missing,"search_complete":graph["complete"],"business_status":"PARTIAL_RESULT" if missing or not graph["complete"] else "BUSINESS_RESULT_COMPLETE"}
        if op=="system.state.variables.resolve":
            vars=[]
            for e in rel:
                sem=e.get("semantic") or {}
                if e.get("predicate") in {"HAS_PROPERTY","HAS_VARIABLE","MEASURED_AS","OBSERVED_AS"}: vars.append({"relation":e,"variable":sem.get("variable",sem.get("property",e["predicate"])),"value":sem.get("value",e.get("object_value")),"unit":sem.get("unit",e.get("unit"))})
            return {"variables":vars,"graph_search_complete":graph["complete"],"unrecorded_values_fabricated":False}
        if op=="system.transition.conditions.resolve":
            transitions=[r for r in rel if r.get("predicate") in {"TRANSITIONS_TO","CHANGED_TO","TRANSFORMS"}]; out=[]
            for t in transitions:
                source=t.get("subject_id"); out.append({"transition":t,"conditions":[r for r in rel if r.get("subject_id")==source and r.get("predicate") in {"UNDER_CONDITION","VALID_WHEN","REQUIRES_CONDITION"}]})
            return {"transitions":out,"missing_transition_endpoints":[r.get("id") for r in transitions if not ctx.store.get_node(r.get("object_id"))]}
        if op=="system.transformations.sequence":
            transformations=[r for r in rel if r.get("predicate") in {"TRANSFORMS","CHANGED_TO"}]; temporal=lambda r:str((r.get("temporal") or {}).get("start", "")); ordered=sorted(transformations,key=temporal); return {"transformations":ordered,"sequence_composable":all(a.get("object_id")==b.get("subject_id") for a,b in zip(ordered,ordered[1:])),"ordering_basis":"recorded temporal start; missing times sort first","causality_inferred":False}
        if op=="system.flows.balance.assess":
            inflows=[_num(x.get("value")) for x in _list(p,"inflows",1000) if isinstance(x.get("value"),(int,float))]; outflows=[_num(x.get("value")) for x in _list(p,"outflows",1000) if isinstance(x.get("value"),(int,float))]; iu={x.get("unit") for x in p.get("inflows",[]) if x.get("unit")}; ou={x.get("unit") for x in p.get("outflows",[]) if x.get("unit")}; compatible=bool(iu and ou and len(iu|ou)==1); return {"inflow_total":sum(inflows) if compatible else None,"outflow_total":sum(outflows) if compatible else None,"difference":sum(inflows)-sum(outflows) if compatible else None,"units_compatible":compatible,"status":"EXECUTED" if compatible else "PREREQUISITES_MISSING"}
        if op=="model.explanatory.classify":
            model=ctx.store.get_node(rid) or {}; equations=model.get("equations",model.get("equation")); executable=bool(equations and model.get("variables") is not None and model.get("conditions") is not None); return {"model_id":rid,"classification":"calculable_candidate" if executable else "descriptive_or_incomplete","equations_present":bool(equations),"variables_declared":model.get("variables") is not None,"conditions_declared":model.get("conditions") is not None,"simulation_implemented":False,"validation":model.get("validation_status","unknown")}
        if op=="phenomenon.observations.map":
            obs=[n for n in nodes if ctx.store.node_kind(n["id"])=="observation"]; relations=[r for r in rel if r.get("predicate") in {"OBSERVES","OBSERVED_AS","MEASURES","EVIDENCE_FOR"}]; return {"observations":obs,"observation_relations":relations,"unlinked_observations":[x["id"] for x in obs if not any(x["id"] in {r.get("subject_id"),r.get("object_id")} for r in relations)],"search_complete":graph["complete"]}

    # F08 concrete transformations with domain, loss and reversibility reports.
    if op.startswith("transform."):
        if op=="transform.scale.typed":
            records=_list(p,"records",5000); fields=_list(p,"fields",100); factor=_num(p.get("factor")); dimensions=p.get("dimensions",{}); changed=[]; omitted=[]
            for r in records:
                out=dict(r)
                for f in fields:
                    if isinstance(out.get(f),(int,float)) and not isinstance(out[f],bool): out[f]=out[f]*factor; changed.append(f)
                    else: omitted.append(f)
                out["_uwg_scale"]={"factor":factor,"source_units":{f:p.get("units",{}).get(f) for f in fields},"dimension_metadata":dimensions};
            return {"records":records,"scaled_fields":sorted(set(changed)),"non_numeric_or_missing_fields":sorted(set(omitted)),"unit_conversion_performed":False,"reversible_if_factor_nonzero":factor!=0}
        if op=="transform.angle.coordinates":
            theta=math.radians(_num(p.get("degrees"))); c,s=math.cos(theta),math.sin(theta); rows=_list(p,"points",5000); out=[]
            for r in rows:
                xy=r.get("coordinates",[])
                if len(xy)!=2 or any(not isinstance(x,(int,float)) for x in xy): raise ValueError("each point must contain two numeric coordinates")
                x,y=xy; out.append({**r,"source_coordinates":xy,"coordinates":[c*x-s*y,s*x+c*y],"transformation":"planar_rotation","angle_degrees":p.get("degrees"),"frame":r.get("frame",p.get("frame"))})
            return {"points":out,"origin":p.get("origin",[0,0]),"invertible":True,"information_lost":[]}
        if op=="transform.reference.affine":
            matrix=p.get("matrix"); offset=p.get("offset",[]); points=_list(p,"points",10000); source=p.get("source_frame"); target=p.get("target_frame")
            if not isinstance(matrix,list) or not source or not target: raise ValueError("matrix and explicit source/target frames required")
            out=[]
            for point in points:
                vec=point.get("coordinates",[])
                if len(matrix)!=len(vec) or any(len(row)!=len(vec) for row in matrix): raise ValueError("affine matrix shape mismatch")
                new=[sum(_num(a)*_num(b) for a,b in zip(row,vec))+(_num(offset[i]) if i<len(offset) else 0) for i,row in enumerate(matrix)]; out.append({**point,"source_coordinates":vec,"coordinates":new,"frame":target})
            return {"points":out,"source_frame":source,"target_frame":target,"inverse_available":False,"matrix_inverse_not_computed":True}
        if op=="transform.level.project":
            nodes=_list(p,"nodes",5000); relations=_list(p,"relations",10000); levels={n.get("id"):n.get("level") for n in nodes}; wanted=p.get("level"); keep={rid for rid,level in levels.items() if level==wanted}; edges=[r for r in relations if r.get("subject_id") in keep and r.get("object_id") in keep]; return {"node_ids":sorted(keep),"relations":edges,"omitted_node_ids":sorted(set(levels)-keep),"transitive_edges_fabricated":False}
        if op=="transform.granularity.collapse":
            rows=_list(p,"records",10000); key=p.get("group_by"); field=p.get("value_field"); agg=p.get("aggregation","count"); groups=defaultdict(list)
            for r in rows: groups[_canon(_path(r,key))].append(r)
            out=[]
            for k,items in groups.items():
                vals=[_num(_path(x,field)) for x in items if _path(x,field) is not None] if field else []
                if agg=="sum": val=sum(vals) if vals else None
                elif agg=="mean": val=statistics.mean(vals) if vals else None
                elif agg=="min": val=min(vals) if vals else None
                elif agg=="max": val=max(vals) if vals else None
                elif agg=="count": val=len(items)
                else: raise ValueError("aggregation must be count, sum, mean, min or max")
                out.append({"group_key":json.loads(k),"value":val,"member_ids":[x.get("id") for x in items],"unit":items[0].get("unit") if items else None})
            return {"groups":out,"aggregation":agg,"source_count":len(rows),"reversible":False}
        if op=="transform.dimensions.select.losses":
            dims=_list(p,"dimensions",100); rows=_list(p,"records",5000); out=[]
            for r in rows:
                source=r.get("coordinates",r); out.append({"id":r.get("id"),"coordinates":{d:_path(source,d) for d in dims if _path(source,d) is not None},"units":{d:r.get("units",{}).get(d) for d in dims},"lost_dimensions":sorted(set(source)-set(dims)) if isinstance(source,dict) else []})
            return {"points":out,"selected_dimensions":dims,"lost_information_reported":True}
        if op=="transform.relations.project":
            ids=set(_list(p,"node_ids",10000)); rels=_list(p,"relations",20000); keep=[r for r in rels if r.get("subject_id") in ids and r.get("object_id") in ids]; boundary=[r for r in rels if (r.get("subject_id") in ids) != (r.get("object_id") in ids)]; return {"relations":keep,"boundary_relations":boundary,"omitted_relations":len(rels)-len(keep)-len(boundary),"transitive_relations_inferred":False}
        if op=="transform.conditions.apply":
            records=_list(p,"records",5000); conditions=_list(p,"conditions",500); context=p.get("context",{}); out=[]
            for r in records:
                unknown=[]; failed=[]
                for c in conditions:
                    key=c.get("field"); expected=c.get("value")
                    if key not in r and key not in context: unknown.append(c)
                    elif (r.get(key,context.get(key))==expected) != (c.get("operator","equals")=="not_equals"): failed.append(c)
                out.append({"record_id":r.get("id"),"applicable":not unknown and not failed,"unknown":unknown,"failed":failed})
            return {"records":out,"applicable_ids":[x["record_id"] for x in out if x["applicable"]]}
        if op=="transform.inverse.assess":
            matrix=p.get("matrix"); mapping=p.get("mapping");
            if matrix is not None:
                try:
                    import sympy as sp
                    M=sp.Matrix(matrix); invertible=M.rows==M.cols and M.det()!=0; rank=int(M.rank())
                except Exception: invertible=False; rank=None
                return {"invertible":invertible,"rank":rank,"dimension":len(matrix),"proof_basis":"matrix rank and determinant when available"}
            mapping=mapping or {}; invertible=len(set(mapping.values()))==len(mapping) and set(mapping)==set(mapping.values()); return {"invertible":invertible,"mapping_injective":len(set(mapping.values()))==len(mapping),"field_coverage_complete":set(mapping)==set(mapping.values()),"proof_basis":"field mapping only"}

    # F09 and F10: multi-scale and multidimensional operations use declared membership/axes.
    if op.startswith(("fractal.","cloud.","tree34.")):
        if op=="fractal.path.navigate.persisted":
            rid=p.get("node_id"); direction=p.get("direction","both"); es,trunc=_facts(ctx,rid,p.get("limit",2000)); preds={"parents":{"PARENT_OF","HAS_CHILD"},"children":{"PARENT_OF","HAS_CHILD"},"both":{"PARENT_OF","HAS_CHILD","MEMBER_OF","HAS_MEMBERSHIP"}}.get(direction,{"PARENT_OF","HAS_CHILD"}); result=[]
            for e in es:
                if e.get("predicate") not in preds: continue
                if direction=="parents": target=e.get("subject_id") if e.get("object_id")==rid else None
                elif direction=="children": target=e.get("object_id") if e.get("subject_id")==rid else None
                else: target=_other(e,rid)
                if target: result.append({"id":target,"relation":_record_relation(e)})
            return {"node_id":rid,"direction":direction,"related":result,"truncated":trunc}
        if op=="fractal.zoom.expand.persisted": return _walk_records(ctx,[p.get("node_id")],1,p.get("budget",500))
        if op=="fractal.zoom.reduce.persisted":
            ids=_list(p,"node_ids",1000); parents=[]
            for rid in ids:
                es,_=_facts(ctx,rid,2000); parents.append({_other(e,rid) for e in es if e.get("predicate") in {"PARENT_OF","HAS_CHILD"} and e.get("object_id")==rid})
            return {"common_parents":sorted(set.intersection(*parents)) if parents else [],"node_count":len(ids),"ancestors_exhaustive":False}
        if op=="fractal.membership.overlap":
            groups=_list(p,"memberships",1000); sets=[set(x.get("member_ids",[])) for x in groups]; shared=sorted(set.intersection(*sets)) if sets else []; union=set.union(*sets) if sets else set(); return {"shared_members":shared,"union_size":len(union),"jaccard":len(shared)/len(union) if union else None,"weights_invented":False}
        if op=="fractal.structure.reconstruct":
            roots=_list(p,"root_ids",100); result=_walk_records(ctx,roots,p.get("depth",5),p.get("budget",1000)); membership=[r for r in result["relations"] if r.get("predicate") in {"PARENT_OF","HAS_CHILD","MEMBER_OF","HAS_MEMBERSHIP"}]; return {"structure":result,"membership_relations":membership,"incomplete_branches":result["frontier"]}
        if op=="cloud.axes.qualify":
            axes=_list(p,"axes",100); return {"axes":[{"name":a.get("name"),"value_type":a.get("value_type"),"unit":a.get("unit"),"unit_dimension":_typed_unit_dimension(a.get("unit")),"frame":a.get("frame"),"qualified":bool(a.get("name") and a.get("value_type") and (a.get("value_type")!="physical" or _typed_unit_dimension(a.get("unit")) is not None))} for a in axes]}
        if op=="cloud.projections.compare.cross":
            a=p.get("left",{}); b=p.get("right",{}); da=set(a.get("dimensions",[])); db=set(b.get("dimensions",[])); shared=da&db; compatible=a.get("reference_system")==b.get("reference_system") and all(a.get("units",{}).get(d)==b.get("units",{}).get(d) for d in shared); return {"shared_dimensions":sorted(shared),"left_only":sorted(da-db),"right_only":sorted(db-da),"compatible":compatible and bool(shared),"distance_computed":False}
        if op=="cloud.proximity.partial":
            rows=_list(p,"points",5000); dims=_list(p,"dimensions",100); tol=p.get("tolerance"); units=p.get("units",{}); pairs=[]
            for i,a in enumerate(rows):
                for b in rows[i+1:]:
                    common=[d for d in dims if d in a.get("coordinates",{}) and d in b.get("coordinates",{}) and units.get(d)];
                    if not common: continue
                    if a.get("reference_system")!=b.get("reference_system"): continue
                    dist=math.sqrt(sum((_num(a["coordinates"][d])-_num(b["coordinates"][d]))**2 for d in common)); pairs.append({"left":a.get("id"),"right":b.get("id"),"distance":dist,"dimensions_used":common,"excluded_dimensions":sorted(set(dims)-set(common)),"within_tolerance":dist<=_num(tol) if tol is not None else None})
            return {"pairs":pairs,"metric":"euclidean over shared declared compatible axes"}
        if op=="tree34.context.join":
            ids=_list(p,"record_ids",500); rows=[]
            for rid in ids:
                es,_=_facts(ctx,rid,2000); trees=[_record_relation(e) for e in es if e.get("predicate") in {"TREE34_MEMBER_OF","MEMBER_OF_TREE","TREE_MEMBERSHIP"}]; rows.append({"record_id":rid,"tree_memberships":trees,"record":ctx.store.get_node(rid)})
            return {"items":rows,"weights_assigned":False,"tree_authority":False}
        if op=="cloud.groups.density":
            points=_list(p,"points",2000); dims=_list(p,"dimensions",20); eps=_num(p.get("epsilon")); minimum=max(1,min(int(p.get("min_points",2)),100)); labels={}; cluster=0
            def distance(a,b):
                if a.get("reference_system")!=b.get("reference_system"): return None
                if any(a.get("units",{}).get(d)!=b.get("units",{}).get(d) or d not in a.get("coordinates",{}) or d not in b.get("coordinates",{}) for d in dims): return None
                return math.sqrt(sum((_num(a["coordinates"][d])-_num(b["coordinates"][d]))**2 for d in dims))
            for i,pt in enumerate(points):
                if pt.get("id") in labels: continue
                neighbors=[x for x in points if distance(pt,x) is not None and distance(pt,x)<=eps]
                if len(neighbors)<minimum: labels[pt.get("id")]=-1; continue
                cluster+=1; q=deque(neighbors); labels[pt.get("id")]=cluster
                while q:
                    x=q.popleft(); xid=x.get("id")
                    if xid in labels and labels[xid]!=-1: continue
                    labels[xid]=cluster
                    near=[y for y in points if distance(x,y) is not None and distance(x,y)<=eps]
                    if len(near)>=minimum: q.extend(y for y in near if y.get("id") not in labels)
            return {"labels":labels,"noise_ids":[k for k,v in labels.items() if v==-1],"metric":"explicit Euclidean","epsilon":eps,"scientific_classes_inferred":False}

    # F11/F12 interval and spatial reconstruction.
    if op.startswith(("timeline.","space.","spacetime.")):
        if op=="timeline.intervals.reconcile":
            rows=_list(p,"intervals",5000); pairs=[]
            for i,a in enumerate(rows):
                for b in rows[i+1:]:
                    same=a.get("scale")==b.get("scale"); ab=a.get("bounds",[]); bb=b.get("bounds",[]); rel="incomparable"
                    if same and len(ab)==2 and len(bb)==2: rel="overlap" if max(ab[0],bb[0])<=min(ab[1],bb[1]) else "before" if ab[1]<bb[0] else "after"
                    pairs.append({"left":a.get("id"),"right":b.get("id"),"relation":rel,"scale_equal":same,"uncertainty":[a.get("uncertainty"),b.get("uncertainty")],"causality_inferred":False})
            return {"pairs":pairs}
        if op=="timeline.event.relations.resolve":
            rid=p.get("event_id"); es,trunc=_facts(ctx,rid,p.get("limit",3000)); return {"event_id":rid,"relations":[_record_relation(e) for e in es if e.get("predicate") in {"BEFORE","AFTER","DURING","OVERLAPS","CONTEMPORARY_WITH","PART_OF_PERIOD"}],"truncated":trunc}
        if op=="timeline.state.at":
            rid=p.get("entity_id"); t=p.get("time"); es,trunc=_facts(ctx,rid,p.get("limit",5000)); claims=[]
            for e in es:
                temporal=e.get("temporal") or {}; interval=temporal.get("interval",[None,None]); start=temporal.get("start",interval[0] if isinstance(interval,list) and len(interval)>0 else None); end=temporal.get("end",interval[1] if isinstance(interval,list) and len(interval)>1 else None)
                if e.get("predicate") in {"HAS_PROPERTY","HAS_STATE","OBSERVED_AS","MEASURED_AS"} and (t is None or start is None or start<=t and (end is None or t<=end)): claims.append(_record_relation(e))
            return {"entity_id":rid,"time":t,"state_claims":claims,"truncated":trunc,"state_complete":False}
        if op=="timeline.knowledge.evolution":
            rid=p.get("record_id"); es,trunc=_facts(ctx,rid,p.get("limit",5000)); versions=[_record_relation(e) for e in es if e.get("predicate") in {"REVISED_TO","PREVIOUS_VERSION","SUPERSEDES","EVOLVED_TO"}]; return {"record_id":rid,"version_relations":versions,"truncated":trunc,"chronology_complete":not trunc and bool(versions)}
        if op=="timeline.trajectory.correlate":
            a={x.get("time"):x for x in _list(p,"left",10000)}; b={x.get("time"):x for x in _list(p,"right",10000)}; same=p.get("left_reference")==p.get("right_reference") and p.get("left_units")==p.get("right_units"); common=sorted(set(a)&set(b),key=str) if same else []; return {"matches":[{"time":t,"left":a[t],"right":b[t]} for t in common],"left_unmatched":sorted(set(a)-set(common),key=str),"right_unmatched":sorted(set(b)-set(common),key=str),"compatible":same}
        if op=="space.relations.reconstruct":
            rid=p.get("record_id"); es,trunc=_facts(ctx,rid,p.get("limit",5000)); rel=[_record_relation(e) for e in es if e.get("spatial") or e.get("predicate") in {"CONTAINS_REGION","INTERSECTS","ADJACENT_TO","LOCATED_IN","NEAR"}]; return {"record_id":rid,"spatial_relations":rel,"truncated":trunc,"coordinates_invented":False}
        if op=="space.events.reconstruct":
            rid=p.get("region_id"); es,trunc=_facts(ctx,rid,p.get("limit",5000)); events=[]
            for e in es:
                other=_other(e,rid); node=ctx.store.get_node(other) if other else None
                if node and ctx.store.node_kind(other) in {"world_event","event","historical_event","world_period"}: events.append({"record":node,"relation":_record_relation(e)})
            return {"region_id":rid,"events_and_periods":events,"truncated":trunc}
        if op=="spacetime.states.compare":
            a=p.get("left",{}); b=p.get("right",{}); compatible=a.get("time_scale")==b.get("time_scale") and a.get("spatial_frame")==b.get("spatial_frame") and a.get("units")==b.get("units"); return {"compatible":compatible,"shared_fields":sorted(k for k in set(a)&set(b) if a[k]==b[k]) if compatible else [],"differences":{k:[a.get(k),b.get(k)] for k in set(a)|set(b) if a.get(k)!=b.get(k)} if compatible else {},"reason":None if compatible else "time/spatial frame or unit mismatch"}
        if op=="space.reference.normalize":
            return registry.invoke("transform.reference.affine_v038",ctx,{"matrix":p.get("matrix"),"offset":p.get("offset",[]),"points":p.get("points",[]),"source_frame":p.get("source_frame"),"target_frame":p.get("target_frame")})

    # F13/F14 historical methods and open path operations.
    if op.startswith(("method.","path.")):
        if op=="method.historical.lookup":
            query=str(p.get("query","")); rows=ctx.store.search(query,limit=max(1,min(int(p.get("limit",100)),500)),kinds=["method","method_experience","cognitive_method_experience"]); return {"methods":rows,"historical_records_preserved":True,"execution_performed":False}
        if op=="method.reciprocity.evaluate":
            forward=p.get("forward",{}); reverse=p.get("reverse",{}); inverse_match=forward.get("subject_id")==reverse.get("object_id") and forward.get("object_id")==reverse.get("subject_id"); pred=forward.get("predicate")==reverse.get("predicate"); return {"endpoint_reversal_matches":inverse_match,"predicate_equal":pred,"reciprocal_relation_candidate":inverse_match and pred,"symmetry_proven":False,"reversibility_proven":False}
        if op=="method.mirror.compare":
            source=p.get("source",{}); mirror=p.get("mirror",{}); mapping=p.get("role_mapping",{}); checks=[]
            for left,right in mapping.items(): checks.append({"source_role":left,"mirror_role":right,"source_value":source.get(left),"mirror_value":mirror.get(right),"matches":source.get(left)==mirror.get(right)})
            return {"role_checks":checks,"all_mapped_roles_match":bool(checks) and all(x["matches"] for x in checks),"mirror_equivalence_inferred":False}
        if op=="method.ouroboros.dependencies":
            result=_walk_records(ctx,_list(p,"record_ids",100),p.get("depth",6),p.get("budget",1500)); graph=defaultdict(list)
            for e in result["relations"]:
                if e.get("predicate") in {"DEPENDS_ON","REQUIRES","USES","PREREQUISITE"}: graph[e.get("subject_id")].append(e.get("object_id"))
            cycles=_find_cycles(graph,max_nodes=500,max_work=5000); return {"dependency_graph":{k:v for k,v in graph.items()},"cycles":cycles,"search_complete":result["complete"],"legitimate_world_cycles_removed":False}
        if op=="method.invariants.verify":
            rows=_list(p,"outputs",1000); invariants=_list(p,"invariants",1000); failures=[]
            for inv in invariants:
                key=inv.get("field"); vals=[_path(x,key) for x in rows]
                if not vals or any(x!=vals[0] for x in vals[1:]): failures.append({"invariant":inv,"values":vals})
            return {"verified_on_supplied_outputs":[x for x in invariants if x not in [f["invariant"] for f in failures]],"counterexamples":failures,"general_law_proven":False}
        if op=="method.transfer.conditions":
            method=p.get("method",{}); target=p.get("target",{}); conditions=_list(method,"conditions",500); unknown=[x for x in conditions if x not in target.get("conditions",[])]; missing_tools=sorted(set(method.get("instruments",[]))-set(target.get("instruments",[]))); return {"conditions_satisfied":not unknown,"unresolved_conditions":unknown,"missing_instruments":missing_tools,"transfer_status":"CANDIDATE" if not unknown and not missing_tools else "PREREQUISITES_MISSING","transfer_validated":False}
        if op=="path.source.discover.persisted":
            gap=p.get("gap",{}); query=gap.get("objective",gap.get("description",p.get("query",""))); sources=ctx.store.search(query,limit=max(1,min(int(p.get("limit",100)),500)),kinds=["source"]); return {"sources":sources,"source_paths":[{"source_id":s.get("id"),"uri":s.get("uri"),"access_conditions":s.get("access_conditions")} for s in sources],"network_request_performed":False}
        if op=="path.cache.resume":
            cursor=p.get("cursor"); limit=max(1,min(int(p.get("limit",100)),1000)); row=ctx.store.db.execute("SELECT id,host,outcome,utility,payload FROM paths WHERE (? IS NULL OR id>?) ORDER BY id LIMIT ?",(cursor,cursor,limit+1)).fetchall(); more=len(row)>limit; row=row[:limit]; return {"paths":[{"id":x[0],"host":x[1],"outcome":x[2],"utility":x[3],"payload":json.loads(x[4])} for x in row],"next_cursor":row[-1][0] if more and row else None,"has_more":more}
        if op=="path.acquisition.plan":
            sources=_list(p,"sources",500); paths=[]
            for s in sources:
                access=s.get("access_conditions",{}); authorized=s.get("allowed") is True and (access.get("consultation_allowed") is True if isinstance(access,dict) and "consultation_allowed" in access else p.get("explicitly_authorized_source_ids",[]) and s.get("id") in p["explicitly_authorized_source_ids"])
                paths.append({"source_id":s.get("id"),"format":s.get("media_type"),"authorized_for_consultation":bool(authorized),"reuse_terms_known":bool(access),"network_fetch_planned":bool(authorized and p.get("allow_network_fetch") is True)})
            return {"alternatives":paths,"fetch_executed":False,"access_permission_inferred":False}
        if op=="path.route.alternatives.deep":
            return _bfs(ctx,p.get("start_id"),p.get("goal_id"),direction=p.get("direction","both"),max_depth=p.get("max_depth",8),max_expansions=p.get("budget",3000),page_size=p.get("page_size",300),collect=p.get("max_paths",10),max_edge_pages=p.get("edge_page_budget",3000))
        if op=="path.open.question.resolve":
            questions=_list(p,"questions",500); resolved=[]
            for q in questions:
                query=str(q.get("query",q.get("question",""))); hits=ctx.store.search(query,limit=max(1,min(int(p.get("limit_per_question",20)),100)),kinds=q.get("kinds")); resolved.append({"question":q,"candidate_records":hits,"resolved":bool(hits)})
            return {"questions":resolved,"remaining":[x["question"] for x in resolved if not x["resolved"]]}
        if op=="path.access.qualify.reuse":
            source=p.get("source",{}); terms=source.get("access_conditions",{}); explicit=p.get("reuse_authorized") is True; policy=terms.get("reuse_allowed") if isinstance(terms,dict) else None; status="AUTHORIZED_BY_RECORDED_POLICY" if policy is True else "AUTHORIZED_BY_CALLER" if explicit else "PREREQUISITES_MISSING" if policy is None else "RESTRICTED"; return {"status":status,"license":source.get("license"),"conditions":terms,"reuse_authorized":status.startswith("AUTHORIZED"),"access_bypass":False}

    # F15 bounded local scientific methods.
    if op.startswith("science."):
        if op=="science.matrix.rref":
            try: import sympy as sp
            except ImportError: return {"status":"BLOCKED","dependency":"sympy"}
            rows=_list(p,"matrix",100); cols=max((len(r) for r in rows),default=0)
            if len(rows)>100 or cols>100 or any(len(r)!=cols for r in rows): raise ValueError("matrix must be rectangular and at most 100x100")
            m=sp.Matrix(rows); rref,pivots=m.rref(); return {"rref":[[str(x) for x in row] for row in rref.tolist()],"pivot_columns":list(pivots),"rank":len(pivots),"matrix_shape":[m.rows,m.cols]}
        if op=="science.function.domain.assess":
            from .universal_representation_v034 import _safe_sympy
            try: import sympy as sp
            except ImportError: return {"status":"BLOCKED","dependency":"sympy"}
            symbols=_list(p,"variables",50); expr=_safe_sympy(p.get("expression",""),symbols); var=sp.Symbol(str(p.get("variable",symbols[0] if symbols else "x"))); singular=sp.singularities(expr,var); return {"expression":str(expr),"variable":str(var),"singularities":str(singular),"domain":"symbolic result; real-domain restrictions require review"}
        if op=="science.optimize.bounded":
            lo=_num(p.get("lower")); hi=_num(p.get("upper")); objective=p.get("expression"); variable=p.get("variable","x"); fixed=p.get("fixed_values",{}); points=max(3,min(int(p.get("points",1001)),10001)); maximize=p.get("sense","minimize")=="maximize"; values=[]
            for i in range(points):
                x=lo+(hi-lo)*i/(points-1); value=_safe_eval(objective,{**fixed,variable:x}); values.append((x,value))
            best=(max if maximize else min)(values,key=lambda x:x[1]); return {"candidate_x":best[0],"candidate_value":best[1],"interval":[lo,hi],"grid_points":points,"method":"uniform grid; local/discrete candidate, not global proof"}
        if op=="science.integrate.simpson":
            xs=[_num(x) for x in _list(p,"x",100000)]; ys=[_num(y) for y in _list(p,"y",100000)]
            if len(xs)!=len(ys) or len(xs)<3 or len(xs)%2==0: raise ValueError("Simpson 1/3 requires an odd number of paired samples >=3")
            steps=[xs[i+1]-xs[i] for i in range(len(xs)-1)]
            if not steps or max(steps)-min(steps)>1e-10*max(1,abs(steps[0])): raise ValueError("uniform x spacing required")
            h=steps[0]; val=h/3*(ys[0]+ys[-1]+4*sum(ys[1:-1:2])+2*sum(ys[2:-1:2])); return {"integral":val,"method":"composite Simpson 1/3","sample_count":len(xs),"error_estimate":"not computed"}
        if op=="science.ode.euler.system":
            y=dict(p.get("initial",{})); derivs=p.get("derivatives",{}); t=_num(p.get("start",0)); end=_num(p.get("end")); step=_num(p.get("step"));
            if step<=0 or end<t or step>max(1,end-t): raise ValueError("invalid bounded Euler interval or step")
            max_steps=max(1,min(int(p.get("max_steps",10000)),100000)); trajectory=[{"time":t,"state":dict(y)}]; count=0
            while t<end and count<max_steps:
                dt=min(step,end-t); rates={k:_safe_eval(expr,{**y,"t":t}) for k,expr in derivs.items()}; y={k:y[k]+dt*rates[k] for k in y if k in rates}; t+=dt; count+=1; trajectory.append({"time":t,"state":dict(y)})
            return {"trajectory":trajectory,"steps":count,"complete":t>=end,"method":"explicit Euler","numerical_validation":"not performed"}
        if op=="science.timeseries.autocorrelation":
            x=[_num(v) for v in _list(p,"values",100000)]; lag=max(1,min(int(p.get("lag",1)),max(1,len(x)-1))); mean=statistics.mean(x) if x else 0; centered=[v-mean for v in x]; denom=sum(v*v for v in centered); corr=sum(centered[i]*centered[i-lag] for i in range(lag,len(x)))/denom if denom else None; return {"count":len(x),"lag":lag,"autocorrelation":corr,"uniform_sampling_assumed":bool(p.get("uniform_sampling"))}
        if op=="science.distribution.distance":
            a=sorted(_num(x) for x in _list(p,"left",100000)); b=sorted(_num(x) for x in _list(p,"right",100000));
            if not a or not b: return {"status":"PREREQUISITES_MISSING","distance":None}
            n=max(len(a),len(b)); qa=[a[min(len(a)-1,int((i+.5)*len(a)/n))] for i in range(n)]; qb=[b[min(len(b)-1,int((i+.5)*len(b)/n))] for i in range(n)]; return {"distance":sum(abs(x-y) for x,y in zip(qa,qb))/n,"metric":"empirical Wasserstein-1 approximation","sample_sizes":[len(a),len(b)]}
        if op=="science.uncertainty.correlated.propagate":
            expr=p.get("expression"); values=p.get("values",{}); covariance=p.get("covariance",{}); names=list(values); step=_num(p.get("relative_step",1e-5)); grad=[]
            for name in names:
                x=_num(values[name]); h=max(abs(x)*step,step); lo=dict(values); hi=dict(values); lo[name]-=h; hi[name]+=h; grad.append((_safe_eval(expr,hi)-_safe_eval(expr,lo))/(2*h))
            if len(covariance)!=len(names) or any(len(r)!=len(names) for r in covariance): return {"status":"PREREQUISITES_MISSING","reason":"square covariance matrix matching values required","gradient":grad}
            var=sum(grad[i]*_num(covariance[i][j])*grad[j] for i in range(len(names)) for j in range(len(names))); return {"value":_safe_eval(expr,values),"gradient":dict(zip(names,grad)),"variance":var,"standard_uncertainty":math.sqrt(max(0,var)),"linearization":"local first-order"}
        if op=="science.parameters.extract.persisted":
            ids=_list(p,"model_ids",100); parameters=[]
            for mid in ids:
                model=ctx.store.get_node(mid) or {}; parameters.extend({"model_id":mid,"name":x,"declaration":"model record"} for x in model.get("parameters",[])); edges,_=_facts(ctx,mid,2000)
                for e in edges:
                    sem=e.get("semantic") or {}; name=sem.get("parameter",sem.get("variable"))
                    if name: parameters.append({"model_id":mid,"name":name,"relation_id":e.get("id"),"value":sem.get("value",e.get("object_value")),"unit":sem.get("unit",e.get("unit")),"provenance_ids":e.get("provenance_ids",[])})
            unique={_canon(x):x for x in parameters}; return {"parameters":list(unique.values()),"values_fabricated":False}
        if op=="science.units.verify.strict":
            a=p.get("left_unit"); b=p.get("right_unit"); da=_typed_unit_dimension(a); db=_typed_unit_dimension(b); compatible=da is not None and db is not None and da==db; return {"compatible":compatible,"left_dimension":da,"right_dimension":db,"status":"EXECUTED" if compatible else "PREREQUISITES_MISSING","unknown_units_treated_compatible":False}
        if op=="science.model.observation.residuals":
            preds={x.get("time"):x for x in _list(p,"predictions",10000)}; observations=_list(p,"observations",10000); out=[]
            for o in observations:
                q=preds.get(o.get("time")); compatible=bool(q) and o.get("unit")==q.get("unit") and o.get("conditions")==q.get("conditions") and o.get("reference_frame")==q.get("reference_frame"); out.append({"observation_id":o.get("id"),"prediction_id":q.get("id") if q else None,"residual":_num(o["value"])-_num(q["value"]) if compatible else None,"compatible":compatible})
            return {"residuals":out,"unmatched_observations":[x["observation_id"] for x in out if not x["compatible"]],"model_validation":"not established"}
        if op=="science.convergence.estimate.rate":
            h=[_num(x) for x in _list(p,"step_sizes",10000)]; e=[abs(_num(x)) for x in _list(p,"errors",10000)]
            if len(h)!=len(e) or len(h)<3: return {"status":"PREREQUISITES_MISSING","reason":"at least three paired positive step/error samples required"}
            estimates=[]
            for i in range(len(h)-1):
                if h[i]>0 and h[i+1]>0 and e[i]>0 and e[i+1]>0 and h[i]!=h[i+1]: estimates.append(math.log(e[i+1]/e[i])/math.log(h[i+1]/h[i]))
            return {"local_orders":estimates,"mean_order":statistics.mean(estimates) if estimates else None,"empirical_convergence_proof":False}

    # F16 conflict handling; no automatic resolution.
    if op.startswith(("knowledge.representations.","knowledge.sources.","knowledge.contradictions.","revision.")):
        if op=="knowledge.representations.confront":
            rid=p.get("record_id"); result=registry.invoke("graph.representations.relate_v037",ctx,{"record_ids":[rid]}); links=result.get("links",[]); return {"record_id":rid,"representations":links,"unlinked_candidates":_list(p,"representations",500),"complete":bool(links) and not result.get("page_truncated")}
        if op=="knowledge.sources.independence.assess":
            ids=_list(p,"source_ids",1000); rows=[ctx.store.get_node(x) for x in ids]; origins=[set((r or {}).get("parent_source_ids",[]))|set((r or {}).get("origin_ids",[])) for r in rows]; common=set.intersection(*origins) if origins else set(); ids_shared=set.intersection(*[set((r or {}).get("id",x) for x in ids) for r in rows]) if rows else set(); status="NOT_INDEPENDENT" if common or ids_shared else "UNKNOWN" if any(not r for r in rows) or any(not x for x in origins) else "INDEPENDENCE_NOT_ESTABLISHED"; return {"source_ids":ids,"common_origins":sorted(common),"status":status,"independence_asserted":False}
        if op=="knowledge.contradictions.contextual":
            claims=_list(p,"claims",5000); pairs=[]
            for i,a in enumerate(claims):
                for b in claims[i+1:]:
                    same=all(a.get(k)==b.get(k) for k in ("subject_id","predicate","unit","domain","conditions","temporal")); diff=a.get("object_value",a.get("value"))!=b.get("object_value",b.get("value"));
                    if same and diff: pairs.append({"left_id":a.get("id"),"right_id":b.get("id"),"values":[a.get("object_value",a.get("value")),b.get("object_value",b.get("value"))],"status":"CONTRADICTION_CANDIDATE"})
            return {"pairs":pairs,"resolution":"not_attempted"}
        if op=="revision.prepare.conditional":
            rid=p.get("record_id"); original=ctx.store.get_node(rid) if rid else None; changes=p.get("changes",{}); deps,_=_facts(ctx,rid,3000) if rid else ([],False); missing=_list(p,"unmet_conditions",500); candidate={"id":stable_identifier("uwg-v038-revision-candidate",rid,_canon(changes),utc_now()),"record_id":rid,"previous_version":(original or {}).get("version"),"changes":changes,"evidence_ids":_list(p,"evidence_ids",500),"dependencies":[e.get("id") for e in deps],"unmet_conditions":missing,"status":"candidate"}; return {"revision_candidate":candidate,"stored_as_candidate":False,"automatic_replacement":False,"business_status":"PREREQUISITES_MISSING" if missing else "PARTIAL_RESULT"}
        if op=="revision.affected.exact":
            rid=p.get("record_id"); edges,trunc=_facts(ctx,rid,p.get("limit",5000)); return {"record_id":rid,"directly_affected_relations":[_record_relation(e) for e in edges],"affected_record_ids":sorted({_other(e,rid) for e in edges if _other(e,rid)}),"page_truncated":trunc,"transitive_impact_claimed":False}
        if op=="revision.unknown.retain":
            alternatives=_list(p,"alternatives",1000); return {"alternatives":alternatives,"distinct_ids_preserved":len({x.get("id") for x in alternatives if x.get("id")})==len([x for x in alternatives if x.get("id")]),"decision_made":False,"provenance_missing":[x.get("id") for x in alternatives if not x.get("provenance_ids")]}

    # F17 reconstructs only canonical graph content and reports losses.
    if op.startswith("memory."):
        if op=="memory.subgraph.exact.rebuild":
            result=_walk_records(ctx,_list(p,"record_ids",200),p.get("depth",4),p.get("budget",2000)); missing=[x for x in p.get("record_ids",[]) if not ctx.store.get_node(x)]; return {"graph":result,"missing_seed_ids":missing,"snapshot_fallback_used":False,"business_status":"PARTIAL_RESULT" if missing or not result["complete"] else "BUSINESS_RESULT_COMPLETE"}
        if op=="memory.condensed.expand.provenance":
            summary=p.get("summary",{}); ids=_list(p,"source_ids",1000); rows=[{"id":x,"record":ctx.store.get_node(x)} for x in ids]; return {"summary":summary,"source_records":rows,"missing_source_ids":[x["id"] for x in rows if not x["record"]],"unsupported_text_generated":False}
        if op=="memory.canonical.lookup.deep":
            refs=_list(p,"references",1000); out=[]
            for ref in refs:
                rid=ref.get("canonical_id",ref.get("id")) if isinstance(ref,dict) else str(ref); row=ctx.store.get_node(rid); out.append({"reference":ref,"canonical_record":row,"variant_ids":(row or {}).get("variant_ids",[]),"resolved":row is not None})
            return {"items":out,"records_merged":False}
        if op=="memory.restart.rehydrate":
            ids=_list(p,"record_ids",1000); checks=[]
            for rid in ids:
                row=ctx.store.get_node(rid); edges,trunc=_facts(ctx,rid,1000) if row else ([],False); checks.append({"record_id":rid,"record_available":row is not None,"kind":ctx.store.node_kind(rid),"linked_relations":len(edges),"truncated":trunc})
            return {"checks":checks,"runtime_request_id":ctx.request_id,"fresh_process_claimed":p.get("fresh_process",False)}
        if op=="memory.reuse.plan":
            ids=_list(p,"record_ids",500); rows=[]
            for rid in ids:
                rec=ctx.store.get_node(rid); es,_=_facts(ctx,rid,1000) if rec else ([],False); rows.append({"id":rid,"available":rec is not None,"kind":ctx.store.node_kind(rid),"related_method_ids":[_other(e,rid) for e in es if e.get("predicate") in {"METHOD_APPLIES_TO","EXPERIENCE_OF"}],"access_constraints":(rec or {}).get("access_conditions")})
            return {"reuse_candidates":rows,"execution_performed":False}
        if op=="memory.loss.receipt":
            before=p.get("original",{}); condensed=p.get("condensed",{}); rebuilt=p.get("reconstructed",{}); return {"original_to_condensed_omitted":sorted(set(before)-set(condensed)),"condensed_to_rebuilt_missing":sorted(set(condensed)-set(rebuilt)),"changed_after_rebuild":{k:[condensed.get(k),rebuilt.get(k)] for k in set(condensed)&set(rebuilt) if condensed[k]!=rebuilt[k]},"exact_reconstruction":before==rebuilt}

    # F18 composites call registered V0.36/V0.37/V0.38 operators and classify
    # business completion separately from technical invocation.
    if op.startswith("composite."):
        if op=="composite.acquisition.close_gap":
            gap=registry.invoke("world.gaps.identify_v038",ctx,p); paths=registry.invoke("path.source.discover.persisted_v038",ctx,{"gap":{"objective":p.get("query",p.get("objective",""))}}); authorized=[s for s in paths["sources"] if s.get("allowed") is True]; stage=None
            if authorized and p.get("authorized_local_processing") is True and p.get("records"): stage=registry.invoke("source.acquisition.stage_v038",ctx,{"source_id":authorized[0]["id"],"records":p["records"],"authorized_local_processing":True,"job_id":p.get("job_id")})
            missing=gap.get("missing_aspects",[]); return {"gap":gap,"sources":paths["sources"],"authorized_sources":len(authorized),"staging":stage,"execution_status":"EXECUTED","business_status":"BUSINESS_RESULT_COMPLETE" if not missing else "PREREQUISITES_MISSING","external_fetch_performed":False}
        if op=="composite.explanation.compare":
            a=registry.invoke("composite.concept.explain_v037",ctx,{"concept_id":p.get("left_id")}); b=registry.invoke("composite.concept.explain_v037",ctx,{"concept_id":p.get("right_id")}); keys=("definitions","properties","constituents","functions","conditions","mechanisms","exceptions","methods","representations"); return {"left":a,"right":b,"shared_sections":[k for k in keys if a.get(k) and b.get(k)],"missing_left":a.get("missing_parts",[]),"missing_right":b.get("missing_parts",[]),"business_status":"BUSINESS_RESULT_COMPLETE" if a.get("business_status")==b.get("business_status")=="BUSINESS_RESULT_COMPLETE" else "PARTIAL_RESULT"}
        if op=="composite.consumer.prepare":
            graph=registry.invoke("knowledge.subgraph.build_v036",ctx,{"record_ids":_list(p,"record_ids",100),"depth":p.get("depth",2)}); descriptors=registry.descriptors(); return {"subgraph":graph,"contract_summary":{"runtime_operations":len(descriptors),"record_ids":_list(p,"record_ids",100)},"provenance_map":[{"record_id":n.get("id"),"source_ids":n.get("source_ids",[]),"evidence_ids":n.get("evidence_ids",[])} for n in graph.get("nodes",[])],"business_status":"PARTIAL_RESULT" if graph.get("truncated") else "BUSINESS_RESULT_COMPLETE"}
        if op=="composite.science.reanalyze": return registry.invoke("composite.law.calculate_v037",ctx,p)
        if op=="composite.revision.propagate":
            conflict=registry.invoke("revision.conflicts.find_v036",ctx,{"subject_id":p.get("subject_id"),"predicate":p.get("predicate")}); impact=registry.invoke("revision.affected.exact_v038",ctx,{"record_id":p.get("record_id")}); rev=registry.invoke("revision.prepare.conditional_v038",ctx,{"record_id":p.get("record_id"),"changes":p.get("changes",{}),"evidence_ids":p.get("evidence_ids",[]),"unmet_conditions":p.get("unmet_conditions",[])}); return {"conflicts":conflict,"impact":impact,"revision":rev,"execution_status":"EXECUTED","business_status":"PREREQUISITES_MISSING" if rev["business_status"]=="PREREQUISITES_MISSING" else "PARTIAL_RESULT","automatic_update":False}
        if op=="composite.dataset.interpret":
            schema=registry.invoke("domain.schema.infer.compatibility_v038",ctx,{"records":p.get("records",[]),"schema":p.get("schema",{})}); preview=registry.invoke("domain.structure.adapt_v038",ctx,{"record":p.get("record",{}),"mapping":p.get("mapping",{}),"schema":p.get("schema",{}),"schema_version":p.get("schema_version")}); return {"schema_assessment":schema,"interpretation_preview":preview,"business_status":"PARTIAL_RESULT" if schema.get("incompatibilities") else "BUSINESS_RESULT_COMPLETE","persisted":False}
        if op=="composite.g3.reconstruct":
            rid=p.get("record_id"); g1=ctx.store.get_node(rid); g2,_=_facts(ctx,rid,p.get("edge_limit",3000)) if rid else ([],False); g3={"domain":(g1 or {}).get("domain"),"temporal":(g1 or {}).get("temporal"),"spatial":(g1 or {}).get("spatial"),"epistemic_status":(g1 or {}).get("epistemic_status")}; missing=[]
            if not g1: missing.append("G1_record")
            if not g2: missing.append("G2_relations")
            if not any(g3.values()): missing.append("G3_context")
            return {"G1":g1,"G2_relations":[_record_relation(e) for e in g2],"G3_context":g3,"missing_parts":missing,"business_status":"PARTIAL_RESULT" if missing else "BUSINESS_RESULT_COMPLETE"}
        if op=="composite.method.select":
            found=registry.invoke("method.applicable.search_v037",ctx,{"objective":p.get("objective",""),"limit":p.get("limit",100)}); assessed=[]
            for item in found.get("methods",[]): assessed.append(registry.invoke("method.applicability.persisted_v036",ctx,{"method_id":item.get("id"),"context":p.get("context",{}),"available_instruments":p.get("available_instruments",[])}))
            return {"methods":found.get("methods",[]),"assessments":assessed,"execution_status":"EXECUTED","business_status":"PARTIAL_RESULT" if not assessed else "BUSINESS_RESULT_COMPLETE"}
        if op=="composite.uncertainty.report":
            residuals=registry.invoke("science.model.observation.residuals_v038",ctx,{"observations":p.get("observations",[]),"predictions":p.get("predictions",[])}); propagated=registry.invoke("science.uncertainty.correlated.propagate_v038",ctx,{"expression":p.get("expression"),"values":p.get("values",{}),"covariance":p.get("covariance",[])}) if p.get("expression") else {"status":"PREREQUISITES_MISSING"}; missing=[] if residuals["residuals"] and propagated.get("standard_uncertainty") is not None else ["aligned measurements or covariance inputs"]; return {"residuals":residuals,"uncertainty":propagated,"execution_status":"EXECUTED","business_status":"PREREQUISITES_MISSING" if missing else "BUSINESS_RESULT_COMPLETE","missing_parts":missing}
        if op=="composite.spacetime.context":
            event=registry.invoke("composite.event.context_v037",ctx,{"event_id":p.get("event_id"),"event_ids":[p.get("event_id")] if p.get("event_id") else []}); tree=registry.invoke("tree34.context.join_v038",ctx,{"record_ids":[p.get("event_id")] if p.get("event_id") else []}); cloud=registry.invoke("cloud.memberships.resolve_v036",ctx,{"record_ids":[p.get("event_id")] if p.get("event_id") else []}); missing=[] if event.get("period") and event.get("territory") else ["period_or_territory_link"]; return {"event_context":event,"tree34":tree,"multidimensional_memberships":cloud,"execution_status":"EXECUTED","business_status":"PREREQUISITES_MISSING" if missing else "PARTIAL_RESULT","missing_parts":missing}

    raise ValueError(f"No V0.38 implementation for {op}")


def _matches_type(observed, expected):
    mapping={"string":{"str"},"number":{"int","float"},"integer":{"int"},"boolean":{"bool"},"array":{"list"},"object":{"dict"}}
    return observed<=mapping.get(expected,set())


def _overlap(a,b):
    if not isinstance(a,dict) or not isinstance(b,dict) or a.get("scale")!=b.get("scale"): return "INCOMPARABLE"
    aa=a.get("interval",[a.get("start"),a.get("end")]); bb=b.get("interval",[b.get("start"),b.get("end")]);
    if not isinstance(aa,list) or not isinstance(bb,list) or len(aa)!=2 or len(bb)!=2 or None in aa+bb: return "UNKNOWN"
    return "OVERLAP" if max(aa[0],bb[0])<=min(aa[1],bb[1]) else "DISJOINT"


def _find_cycles(graph,max_nodes=500,max_work=5000):
    cycles=[]; work=0
    for origin in list(graph)[:max_nodes]:
        stack=[(origin,[origin])]
        while stack and work<max_work and len(cycles)<100:
            node,path=stack.pop(); work+=1
            for nxt in graph.get(node,[]):
                if nxt==origin and len(path)>1: cycles.append(path+[origin])
                elif nxt not in path and len(path)<8: stack.append((nxt,path+[nxt]))
    return {"cycles":[list(x) for x in sorted({tuple(x) for x in cycles})],"complete":work<max_work and len(cycles)<100,"work":work}


def install_universal_deepening_v038(engine,registry):
    existing={x["name"] for x in registry.descriptors()}
    for family,key,description in SPECS:
        name=f"{key}_v038"
        if name in existing: raise ValueError(f"duplicate V0.38 capability: {name}")
        def handler(ctx,payload,_op=key):
            if not isinstance(payload,dict): raise ValueError("V0.38 request payload must be an object")
            return _run(_op,ctx,payload,registry)
        extracted=OPERATION_FIELD_CONTRACTS[key]
        inputs,outputs=_CONTRACTS.get(key,(
            [f"recognized field: {field}" for field in extracted["inputs"]] or ["empty object accepted; operation uses persisted context"],
            [f"conditional result field: {field}" for field in extracted["outputs"]] or [f"operation-specific result for {key}"]))
        if key in _CONTRACTS:
            inputs=[*inputs,"other accepted fields are limited to those read by the handler; requiredness is branch-specific"]
        registry.register(CapabilityDescriptor(name=name,version="0.38",description=description,
            inputs=inputs,outputs=outputs),handler)
    # Replace descriptors in place for the four existing V0.37 composites.
    # Their IDs and business responsibilities remain unchanged.
    existing_descriptors={d["name"]:d for d in registry.descriptors()}
    for key,(inputs,outputs) in _DEEPENED_CONTRACTS.items():
        name=f"{key}_v037"; prior=existing_descriptors[name]
        def deepened(ctx,payload,_op=key):
            if not isinstance(payload,dict): raise ValueError("composition input must be an object")
            return _run_v037(_op,ctx,payload,registry)
        registry.register(CapabilityDescriptor(name=name,version=prior.get("version","0.37"),description=prior["description"]+" V0.38 deepening: business completeness requires required parts and prerequisites.",inputs=inputs,outputs=outputs),deepened,replace=True)
