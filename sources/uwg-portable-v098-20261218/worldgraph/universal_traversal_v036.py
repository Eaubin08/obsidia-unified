"""Second-pass universal operators over UWG's canonical runtime and SQLite graph.

This module adds domain-neutral extraction, comparison, traversal, transformation,
scientific and reconstruction operations. Results retain provenance and epistemic
status; bounded searches report their limits rather than asserting absence.
"""
from __future__ import annotations

import hashlib
import json
import math
import re
from collections import defaultdict, deque
from typing import Any

from .contracts import CapabilityDescriptor, stable_identifier, utc_now


def _j(x): return json.dumps(x,ensure_ascii=False,sort_keys=True,separators=(",",":"),default=str)
def _hash(x): return hashlib.sha256(_j(x).encode("utf-8")).hexdigest()
def _arr(p,k,cap=5000):
    x=p.get(k,[])
    if not isinstance(x,list) or len(x)>cap: raise ValueError(f"{k} must be a list of at most {cap} items")
    return x
def _num(v):
    if isinstance(v,bool) or not isinstance(v,(int,float)) or not math.isfinite(float(v)): raise ValueError("finite numeric value required")
    return float(v)
def _get(row,path):
    x=row
    for k in str(path).split("."): x=x.get(k) if isinstance(x,dict) else None
    return x
def _put(ctx,kind,row,ns):
    x=dict(row); x.setdefault("id",stable_identifier(ns,_hash(x))); x.setdefault("created_at",utc_now()); ctx.store.put_node(x,kind); return x
def _edge_page(ctx,**kw): return ctx.store.edge_page(**kw)
def _neighbors(ctx,node,direction="out",limit=500,predicate=None,domain=None):
    page=ctx.store.edge_page(participant_id=node,direction=direction,limit=limit,predicate=predicate,semantic_domain=domain)
    return page["items"],page["has_more"]
def _record_relation(e):
    return {"id":e.get("id"),"subject_id":e.get("subject_id"),"predicate":e.get("predicate"),"object_id":e.get("object_id"),"semantic":e.get("semantic",{}),"temporal":e.get("temporal",{}),"spatial":e.get("spatial",{}),"epistemic_status":e.get("epistemic_status","unknown"),"provenance_ids":e.get("provenance_ids",[])}
def _bfs(ctx,start,goal=None,*,direction="out",max_depth=6,max_expansions=2000,page_size=500,predicates=None,domains=None,collect=1,max_edge_pages=None):
    max_depth=max(0,min(int(max_depth),12)); max_expansions=max(1,min(int(max_expansions),20000)); page_size=max(1,min(int(page_size),1000))
    max_edge_pages=max(1,min(int(max_edge_pages if max_edge_pages is not None else max_expansions*4),5000))
    q=deque([(str(start),[str(start)],[])]); paths=[]; expanded=0; edge_pages=0; truncated=False; seen_depth={str(start):0}
    predset=set(predicates or []); domainset=set(domains or [])
    while q and expanded<max_expansions and len(paths)<collect:
        node,nodes,edges=q.popleft()
        if goal is not None and node==str(goal): paths.append({"nodes":nodes,"relations":[_record_relation(e) for e in edges]}); continue
        if len(edges)>=max_depth: continue
        direction_for_query="both" if direction=="both" else direction
        expanded+=1
        cursor=None
        while edge_pages<max_edge_pages:
            page=ctx.store.edge_page(participant_id=node,direction=direction_for_query,cursor=cursor,limit=page_size,
                predicate=next(iter(predset)) if len(predset)==1 else None,
                semantic_domain=next(iter(domainset)) if len(domainset)==1 else None)
            edge_pages+=1
            for e in page["items"]:
                if predset and e.get("predicate") not in predset: continue
                edomain=(e.get("semantic") or {}).get("domain") or e.get("domain")
                if domainset and edomain not in domainset: continue
                if direction=="in": nxt=e.get("subject_id")
                elif direction=="both": nxt=e.get("object_id") if e.get("subject_id")==node else e.get("subject_id")
                else: nxt=e.get("object_id")
                if not nxt or nxt in nodes: continue
                d=len(edges)+1
                if seen_depth.get(nxt,99)<d: continue
                seen_depth[nxt]=d
                q.append((nxt,nodes+[nxt],edges+[e]))
            if not page["has_more"]: break
            if edge_pages>=max_edge_pages:
                truncated=True; break
            cursor=page.get("next_cursor")
            if cursor is None:
                truncated=True; break
    exhausted=not q and not truncated
    found=bool(paths)
    # Exhaustion only establishes absence inside the declared radius, filters,
    # and paging scope. It cannot prove that no relation exists anywhere.
    return {"paths":paths,"found":found,"search_status":"FOUND" if found else ("NO_PATH_WITHIN_DECLARED_SCOPE" if exhausted else "NOT_FOUND_WITHIN_BUDGET"),"complete":exhausted,"within_scope_exhausted":exhausted,"expanded_nodes":expanded,"edge_pages":edge_pages,"pending_frontier":len(q),"edge_page_truncated":truncated,"absence_proven":False,"absolute_absence_proven":False}


# Each entry is one distinct runtime operation with a stable identifier and a
# differentiated responsibility. Counts deliberately exclude helper functions.
_GROUPS={
"F01F02":[
 ("source.schema.infer","Infer observed JSON field paths and value types from supplied records."),("source.schema.fields","List schema fields with requiredness and type constraints."),("source.schema.unmapped","Find source fields not interpreted by a target schema."),("source.schema.map","Apply an explicit source-to-target field mapping."),("source.schema.mapping.validate","Check mapping paths, collisions and required target fields."),("source.schema.compare","Compare two schemas by field path, type and requiredness."),("source.version.diff","Diff two acquired resource versions by record identity and changed fields."),("source.incremental.plan","Plan a bounded incremental acquisition from a persisted version cursor."),("source.acquisition.resume","Resume a persisted acquisition job from its last acknowledged cursor."),("source.reference.resolve","Resolve source and evidence references from canonical persisted nodes."),("domain.schema.extend","Extend a domain schema while retaining the previous version."),("domain.properties.validate","Validate record properties against a domain property contract."),("domain.relations.validate","Validate relation predicates and endpoint kinds against a domain contract."),("domain.constraints.validate","Evaluate declared domain constraints and return unresolved conditions."),("domain.compatibility.assess","Compare domain schemas and identify field and relation compatibility."),("domain.requirements.diff","Compare domain requirements with available graph records and methods."),("domain.record.reinterpret","Preview a schema-based reinterpretation without overwriting the source record."),("domain.version.compare","Compare domain versions and identify migration candidates."),
],
"F03F05":[
 ("document.outline.extract","Extract headings and section hierarchy from supplied document text."),("document.sections.link","Link document sections by explicit references, heading hierarchy and shared cited identifiers."),("document.references.extract","Extract DOI, URL and bibliographic reference candidates from document text."),("document.segment.hierarchy","Segment a document into bounded sections while preserving source offsets."),("concept.decompose.persisted","Retrieve persisted concept constituents and relations from the graph."),("concept.definition.reconstruct","Reconstruct a concept definition from its persisted properties, constraints and evidence links."),("concept.properties.required.check","Check required concept properties against a persisted concept record."),("concept.properties.characteristic.compare","Compare characteristic properties of two concepts without asserting identity."),("concept.contextualize","Partition a concept's evidence by domain, time, language and reference frame."),("concept.definitions.compare","Compare persisted definitions and expose shared and divergent content."),("concept.dependencies.graph","Build a directed concept dependency graph from typed persisted relations."),("concept.generalization.candidates","Find broader concept candidates from persisted broader-than relations."),("concept.specialization.candidates","Find narrower concept candidates from persisted narrower-than relations."),("concept.functions.reconstruct","Retrieve function/property relations attached to a concept from the shared graph."),("concept.mechanism.reconstruct","Reconstruct a candidate mechanism from persisted component and interaction links."),("concept.exceptions.reconstruct","Retrieve documented exceptions and limits linked to a concept."),("knowledge.inverse.search","Search knowledge, source and method records linked to a persisted concept or assertion."),("knowledge.subgraph.build","Build a bounded typed subgraph from seed IDs using indexed edge traversal."),("summary.conceptual.compose","Compose a concept summary from distinct persisted definitions and properties."),("summary.methodological.compose","Compose a method summary from stored steps, preconditions, instruments and limitations."),
],
"F06F14":[
 ("graph.edges.page","Read a keyset-paginated page of persisted relations with indexed filters."),("graph.edges.count","Count persisted edges under exact indexed endpoint and semantic filters."),("graph.neighbors.page","Read a bounded page of outgoing, incoming or incident graph relations."),("graph.node.degree","Compute directional degree counts using indexed endpoint queries."),("path.indexed.search","Find one bounded route using indexed endpoint expansion, not a global edge prefix."),("path.indexed.alternatives","Find distinct bounded routes and report whether search was exhaustive."),("path.indexed.inverse","Search incoming routes toward an explicit evidence or source target."),("path.indexed.multidomain","Search routes across declared domains while retaining edge epistemic metadata."),("path.search.resume","Continue a saved frontier from an explicit route cursor and limits."),("path.search.compare","Compare explored routes by length, predicates and provenance coverage."),("path.relation.compose","Compose an ordered sequence of persisted relation IDs when endpoints connect."),("path.relation.compatibility","Check composition compatibility for declared relation types without assuming transitivity."),("path.frontier.inspect","Inspect the available indexed frontier around a persisted graph node."),("path.dependencies.inspect","Resolve required path nodes and relations from the persisted graph."),("path.representations.navigate","Navigate between representations through explicit representation links."),("path.provenance.trace","Trace source and evidence provenance backward from persisted graph objects."),("path.reachability.classify","Distinguish exhausted no-path from incomplete bounded search."),("path.exploration.qualify","Qualify route completeness, limits and authorization status without inferring access."),
],
"F07F08":[
 ("phenomenon.decompose.persisted","Decompose a persisted phenomenon from linked components and interactions."),("phenomenon.interactions.reconstruct","Retrieve interaction relations among persisted phenomenon constituents."),("phenomenon.conditions.reconstruct","Retrieve source-linked conditions attached to a persisted phenomenon."),("state.from.observations","Construct a candidate state from linked observations without asserting unobserved values."),("state.compare","Compare two typed states and report changed, shared and unknown fields."),("state.changes.identify","Identify changes between time-ordered states with provenance per changed property."),("state.properties.evolve","Reconstruct property history from temporally indexed assertions and observations."),("transform.fields.project","Project selected available fields into a new representation with a loss receipt."),("transform.records.aggregate","Aggregate compatible records by explicit keys and supported numeric statistics."),("transform.representations.compare","Compare two representations by shared paths, values and declared reference frames."),("transform.invariants.identify","Find equal fields across representations and label them as candidate invariants."),("transform.losses.report","Report omitted and changed fields between before and after representations."),("transform.compose.execute","Execute an explicit sequence of registered pure representation transforms."),("transform.scale.change","Apply a numeric scale transform only to declared compatible fields and units."),("transform.reference.change","Transform coordinates using an explicit affine map between declared reference systems."),("transform.reconstruct.available","Reconstruct requested fields only from the transformed representation's available content."),
],
"F04F09F10":[
 ("representation.correspondence.compare","Compare modality records using shared identifiers, source links and explicit spatial-temporal keys."),("observation.match.sequence","Match observations across sequence positions by stable IDs or declared matching fields."),("motion.trajectory.derive","Derive a trajectory from time-ordered observations in a shared declared coordinate frame."),("multiscale.parents.navigate","Retrieve persisted parent memberships for a graph object."),("multiscale.children.navigate","Retrieve persisted child memberships for a graph object."),("multiscale.expand.local","Expand one hierarchy level from persisted membership edges."),("multiscale.reduce.local","Reduce a supplied node set to its persisted common ancestors."),("multiscale.compare.levels","Compare structures at two declared levels by shared canonical members."),("multiscale.invariants.compare","Find properties preserved across supplied hierarchy levels."),("cloud.project.dimensions","Project records onto explicitly selected existing dimensions."),("cloud.compare.projections","Compare projections only when selected dimensions and reference metadata match."),("cloud.neighbors.search","Find nearest records only with compatible numeric axes and explicit metric."),("cloud.memberships.resolve","Resolve persisted multidimensional memberships without inventing weights."),("tree34.membership.query","Query persisted Tree34 memberships and their versioned provenance."),
],
"F11F12":[
 ("timeline.events.page","Read a paginated chronology of persisted event nodes."),("timeline.entity.evolution","Reconstruct dated states and claims linked to one entity."),("timeline.properties.evolution","Reconstruct the dated history of a selected property from persisted claims."),("timeline.intervals.compare","Compare time intervals with explicit scale and uncertainty handling."),("timeline.parallel.compare","Compare two chronologies by overlapping intervals and shared event references."),("timeline.territory.events","Retrieve events linked to a territory from explicit persisted spatial relations."),("space.coordinates.validate","Validate coordinate dimensionality, units and declared reference frame."),("space.regions.relate","Compute containment/intersection for supplied compatible axis-aligned regions."),("space.trajectory.compare","Compare trajectories only when frames, units and time references are compatible."),("spacetime.correlate","Join persisted observations and events by explicit spatial-temporal overlap."),
],
"F13F15":[
 ("method.problem.match","Find persisted methods whose declared objective and inputs match a problem record."),("method.applicability.persisted","Assess a stored method against explicitly available context and instruments."),("method.prerequisites.resolve","Resolve method prerequisites against persisted tools, datasets and knowledge records."),("method.procedure.compose","Construct a partial order of method steps from declared dependencies."),("method.intermediates.reuse","Retrieve a persisted compatible intermediate result by method, input and version."),("science.observation.classify","Classify observation records by actual quantity, unit, source and acquisition status."),("science.measurements.retrieve","Retrieve linked quantitative measurements with their original values, units and provenance."),("science.parameters.missing","Compare model variables and parameters with supplied or persisted measured values."),("science.measurements.compare","Compare measurements after compatible unit conversion, retaining source values."),("science.model.compare","Compare persisted models by equations, variables, conditions and applicability limits."),("science.sensitivity.local","Estimate local finite-difference sensitivity from an explicit calculation function and perturbation."),("science.uncertainty.interval","Propagate independent bounded intervals through supported arithmetic."),("science.dimension.analyze","Check physical dimension consistency of supplied variable and equation units."),("science.residuals.persisted","Compare persisted observations with persisted predictions only when context aligns."),
],
"F16F17":[
 ("revision.conflicts.find","Find persisted opposing claims sharing subject, predicate and compatible context."),("revision.context.differentiate","Distinguish conflicts from domain, interval or condition differences."),("revision.impact.graph","Trace dependent representations and assertions before proposing a revision."),("memory.subgraph.reconstruct.paged","Reconstruct a bounded graph subgraph through indexed relation pages."),("memory.references.resolve.batch","Resolve versioned canonical references in a bounded batch."),("memory.duplicates.exact","Identify exact duplicate payloads while excluding semantic-variant inference."),("memory.summary.reconstruct","Reconstruct listed summary fields from cited persisted records and report missing evidence."),("memory.experience.reactivate","Reactivate a persisted experience record as a reuse candidate without replaying it."),
],
"F18":[
 ("api.capabilities.by_inputs","Discover runtime capabilities whose declared inputs can be supplied by a producer contract."),("api.composition.execute","Execute a typed sequence of registered capabilities with explicit bindings and receipts."),("api.composition.resume","Resume a persisted composition at a caller-approved step boundary."),("api.representation.composite.export","Export a bounded composite of linked representations, relations and provenance."),
]}

FAMILY_NAMES={"F01F02":"F01/F02","F03F05":"F03/F05","F06F14":"F06/F14","F07F08":"F07/F08","F04F09F10":"F04/F09/F10","F11F12":"F11/F12","F13F15":"F13/F15","F16F17":"F16/F17","F18":"F18"}
SPECS=[(FAMILY_NAMES[g],key,description) for g,items in _GROUPS.items() for key,description in items]
if len(SPECS)!=122 or len({x[1] for x in SPECS})!=122: raise RuntimeError("V0.36 inventory must contain 122 unique operations")


def _schema(records):
    out={}
    for row in records:
        if not isinstance(row,dict): continue
        stack=[("",row)]
        while stack:
            prefix,value=stack.pop()
            if isinstance(value,dict):
                for k,v in value.items(): stack.append((f"{prefix}.{k}".strip("."),v))
            else:
                path=prefix; t=type(value).__name__
                entry=out.setdefault(path,{"types":{},"present":0,"nulls":0})
                entry["present"]+=1; entry["types"][t]=entry["types"].get(t,0)+1
                if value is None: entry["nulls"]+=1
    n=max(1,len(records))
    return {k:{**v,"required_in_samples":v["present"]==n,"observed_types":sorted(v["types"])} for k,v in sorted(out.items())}

def _edge_facts(ctx,node_id,direction="both",limit=5000):
    return _neighbors(ctx,node_id,direction,limit)

def _run(op,ctx,p,registry):
    # Source/domain extension: inferred mappings remain candidates until reviewed.
    if op=="source.schema.infer":
        rows=_arr(p,"records"); return {"schema":_schema(rows),"sample_count":len(rows),"inference":"observed fields only","semantic_meaning_inferred":False}
    if op=="source.schema.fields":
        schema=p.get("schema",{}); fields=schema.get("properties",schema) if isinstance(schema,dict) else {}; return {"fields":[{"path":k,"required":k in schema.get("required",[]),"type":v.get("type") if isinstance(v,dict) else None,"constraints":{a:b for a,b in v.items() if a not in {"type","properties"}} if isinstance(v,dict) else {}} for k,v in sorted(fields.items()) if k!="required"]}
    if op=="source.schema.unmapped":
        schema=p.get("schema",{}); known=set(schema.get("properties",schema if isinstance(schema,dict) else {})); rows=_arr(p,"records"); observed=set(_schema(rows)); return {"unmapped_paths":sorted(observed-known),"interpreted":False}
    if op=="source.schema.map":
        mapping=p.get("mapping",{}); rows=_arr(p,"records"); out=[]
        for row in rows:
            target={}
            for src,dst in mapping.items():
                value=_get(row,src)
                if value is not None: target[dst]=value
            out.append(target)
        return {"records":out,"mapped_fields":dict(mapping),"unmapped_source_fields":sorted(set(_schema(rows))-set(mapping)),"source_mutated":False}
    if op=="source.schema.mapping.validate":
        mapping=p.get("mapping",{}); required=set(p.get("required_target_fields",[])); destinations=list(mapping.values()); missing=sorted(required-set(destinations)); collisions=sorted({x for x in destinations if destinations.count(x)>1}); rows=_arr(p,"records"); absent=sorted(src for src in mapping if rows and any(_get(r,src) is None for r in rows)); return {"valid":not missing and not collisions,"missing_targets":missing,"collisions":collisions,"source_paths_missing_in_samples":absent}
    if op=="source.schema.compare":
        a=p.get("left",{}); b=p.get("right",{}); A=a.get("properties",a); B=b.get("properties",b); ka=set(A)-{"required"}; kb=set(B)-{"required"}; return {"shared":sorted(ka&kb),"left_only":sorted(ka-kb),"right_only":sorted(kb-ka),"type_differences":[{"field":k,"left":A[k].get("type") if isinstance(A[k],dict) else None,"right":B[k].get("type") if isinstance(B[k],dict) else None} for k in sorted(ka&kb) if (A[k].get("type") if isinstance(A[k],dict) else None)!=(B[k].get("type") if isinstance(B[k],dict) else None)],"semantic_equivalence_inferred":False}
    if op=="source.version.diff":
        left={str(x.get(p.get("identity_field","id"))):x for x in _arr(p,"left_records")}; right={str(x.get(p.get("identity_field","id"))):x for x in _arr(p,"right_records")}; added=sorted(right.keys()-left.keys()); removed=sorted(left.keys()-right.keys()); changed=[]
        for k in sorted(left.keys()&right.keys()):
            fields=sorted(f for f in set(left[k])|set(right[k]) if left[k].get(f)!=right[k].get(f))
            if fields: changed.append({"identity":k,"fields":fields})
        return {"added":added,"removed":removed,"changed":changed,"identity_field":p.get("identity_field","id")}
    if op=="source.incremental.plan":
        old={str(x.get(p.get("identity_field","id"))):_hash(x) for x in _arr(p,"cached_records")}; new={str(x.get(p.get("identity_field","id"))):_hash(x) for x in _arr(p,"current_records")}; return {"fetch_required_ids":sorted(set(new)-set(old)),"changed_ids":sorted(k for k in old.keys()&new.keys() if old[k]!=new[k]),"unchanged_ids":sorted(k for k in old.keys()&new.keys() if old[k]==new[k]),"removed_ids":sorted(set(old)-set(new)),"network_request_performed":False}
    if op=="source.acquisition.resume":
        job=ctx.store.db.execute("SELECT payload,status FROM jobs WHERE id=?",(p.get("job_id"),)).fetchone(); row=ctx.store.get_node(p.get("job_id")) if p.get("job_id") else None
        if job: data=json.loads(job[0]); status=job[1]
        else: data=row or {}; status=data.get("status","NOT_FOUND")
        return {"job_id":p.get("job_id"),"status":status,"cursor":data.get("cursor",data.get("last_cursor")),"resume_candidate":bool(job or row),"fetch_performed":False}
    if op=="source.reference.resolve":
        refs=_arr(p,"references",1000); return {"references":[{"reference":r,"record":ctx.store.get_node(r.get("id") if isinstance(r,dict) else str(r)),"found":ctx.store.get_node(r.get("id") if isinstance(r,dict) else str(r)) is not None} for r in refs]}
    if op=="domain.schema.extend":
        base=dict(p.get("base_schema",{})); extension=p.get("extension",{}); old_version=base.get("version"); fields=dict(base.get("properties",{})); fields.update(extension.get("properties",{})); relations=list(dict.fromkeys([*base.get("relations",[]),*extension.get("relations",[])])); required=sorted(set(base.get("required",[]))|set(extension.get("required",[]))); result={**base,**extension,"properties":fields,"relations":relations,"required":required,"previous_version":old_version,"version":p.get("new_version",str(old_version or "0")+"+"+str(extension.get("version","extension")))}; return {"extended_schema":result,"base_mutated":False}
    if op=="domain.properties.validate":
        rec=p.get("record",{}); props=p.get("schema",{}).get("properties",{}); checks=[]
        for key,spec in props.items():
            value=_get(rec,key); present=value is not None; typ=spec.get("type") if isinstance(spec,dict) else None; type_ok=not present or not typ or {"string":str,"integer":int,"number":(int,float),"boolean":bool,"array":list,"object":dict}.get(typ,object) and isinstance(value,{"string":str,"integer":int,"number":(int,float),"boolean":bool,"array":list,"object":dict}.get(typ,object))
            checks.append({"path":key,"present":present,"type_valid":bool(type_ok),"required":key in p.get("schema",{}).get("required",[])})
        return {"valid":all(x["type_valid"] and (x["present"] or not x["required"]) for x in checks),"checks":checks}
    if op=="domain.relations.validate":
        allowed=set(p.get("schema",{}).get("relations",[])); known=set(p.get("known_kinds",[])); rows=_arr(p,"relations"); checks=[]
        for r in rows: checks.append({"relation_id":r.get("id"),"predicate":r.get("predicate"),"predicate_allowed":not allowed or r.get("predicate") in allowed,"subject_kind_known":not known or ctx.store.node_kind(r.get("subject_id")) in known,"object_kind_known":not known or ctx.store.node_kind(r.get("object_id")) in known})
        return {"valid":all(x["predicate_allowed"] and x["subject_kind_known"] and x["object_kind_known"] for x in checks),"checks":checks}
    if op=="domain.constraints.validate":
        rec=p.get("record",{}); checks=[]
        for c in p.get("constraints",[]):
            val=_get(rec,c.get("path","")); kind=c.get("operator","equals"); expect=c.get("value")
            if val is None: status="UNKNOWN"
            elif kind=="equals": status="SATISFIED" if val==expect else "VIOLATED"
            elif kind=="in": status="SATISFIED" if val in expect else "VIOLATED"
            elif kind in {"min","max"}:
                num=_num(val); status="SATISFIED" if (num>=_num(expect) if kind=="min" else num<=_num(expect)) else "VIOLATED"
            else: status="UNSUPPORTED"
            checks.append({"constraint":c,"status":status})
        return {"checks":checks,"all_satisfied":bool(checks) and all(x["status"]=="SATISFIED" for x in checks)}
    if op=="domain.compatibility.assess":
        a=p.get("left",{}); b=p.get("right",{}); fields_a=a.get("properties",{}); fields_b=b.get("properties",{}); rel_a=set(a.get("relations",[])); rel_b=set(b.get("relations",[])); shared=set(fields_a)&set(fields_b); compatible=[k for k in shared if fields_a[k].get("type")==fields_b[k].get("type")]; return {"shared_fields":sorted(shared),"compatible_fields":sorted(compatible),"field_type_conflicts":sorted(shared-set(compatible)),"shared_relations":sorted(rel_a&rel_b),"transfer_proven":False}
    if op=="domain.requirements.diff":
        required=_arr(p,"requirements",1000); available=set(p.get("available_ids",[])); result=[]
        for r in required:
            rid=r.get("id") if isinstance(r,dict) else str(r); record=ctx.store.get_node(rid) if rid else None; result.append({"requirement":r,"available":rid in available or record is not None})
        return {"requirements":result,"missing":[x["requirement"] for x in result if not x["available"]]}
    if op=="domain.record.reinterpret":
        rec=p.get("record",{}); mapping=p.get("mapping",{}); transformed={}
        for src,dst in mapping.items():
            val=_get(rec,src)
            if val is not None: transformed[dst]=val
        return {"source_id":rec.get("id"),"reinterpretation":transformed,"domain":p.get("domain"),"epistemic_status":"candidate_interpretation","source_overwritten":False,"unmapped_fields":sorted(set(_schema([rec]))-set(mapping))}
    if op=="domain.version.compare":
        x=p.get("older",{}); y=p.get("newer",{}); px=x.get("properties",{}); py=y.get("properties",{}); return {"added_properties":sorted(set(py)-set(px)),"removed_properties":sorted(set(px)-set(py)),"changed_properties":sorted(k for k in set(px)&set(py) if px[k]!=py[k]),"versions":[x.get("version"),y.get("version")],"migration_executed":False}

    # Documentary and concept operators draw from text or from indexed graph links.
    if op=="document.outline.extract":
        text=str(p.get("text","")); rows=[]; offset=0
        for line in text.splitlines(True):
            m=re.match(r"^\s{0,3}(#{1,6})\s+(.+?)\s*#*\s*$",line)
            if m: rows.append({"level":len(m.group(1)),"title":m.group(2),"start":offset,"end":offset+len(line)})
            offset+=len(line)
        stack=[]; hierarchy=[]
        for i,section in enumerate(rows):
            while stack and rows[stack[-1]]["level"]>=section["level"]: stack.pop()
            hierarchy.append({"section_index":i,"parent_index":stack[-1] if stack else None})
            stack.append(i)
        return {"sections":rows,"hierarchy":hierarchy,"text_retained":False}
    if op=="document.sections.link":
        secs=_arr(p,"sections",2000); links=[]
        for i,a in enumerate(secs):
            refs=set(re.findall(r"(?:doi:|https?://|\b[A-Z][A-Za-z]+\s+\d{4})",str(a.get("text","")),re.I))
            for j,b in enumerate(secs[i+1:],i+1):
                refs_b=set(re.findall(r"(?:doi:|https?://|\b[A-Z][A-Za-z]+\s+\d{4})",str(b.get("text","")),re.I)); shared=sorted(refs&refs_b)
                if shared or a.get("parent_id")==b.get("parent_id") and a.get("parent_id") is not None: links.append({"left":a.get("id",i),"right":b.get("id",j),"shared_references":shared,"basis":"shared_reference" if shared else "declared_parent"})
        return {"links":links,"causal_relation_inferred":False}
    if op=="document.references.extract":
        text=str(p.get("text","")); dois=sorted(set(re.findall(r"\b10\.\d{4,9}/[-._;()/:A-Z0-9]+",text,re.I))); urls=sorted(set(re.findall(r"https?://[^\s<>\"']+",text))); return {"references":[{"type":"doi","value":d.rstrip(".,;") } for d in dois]+[{"type":"url","value":u.rstrip(".,;")} for u in urls],"verification_performed":False}
    if op=="document.segment.hierarchy":
        text=str(p.get("text","")); cap=max(1,min(int(p.get("max_chars",4000)),20000)); headings=list(re.finditer(r"(?m)^\s{0,3}(#{1,6})\s+(.+?)\s*$",text)); seg=[]
        if not headings: seg=[{"id":"section-0","title":None,"start":0,"end":min(len(text),cap),"text":text[:cap]}]
        else:
            for i,m in enumerate(headings):
                start=m.start(); end=headings[i+1].start() if i+1<len(headings) else len(text)
                body=text[start:end]; chunks=max(1,math.ceil(len(body)/cap))
                for c in range(chunks): seg.append({"id":f"section-{i}-part-{c}","title":m.group(2),"level":len(m.group(1)),"start":start+c*cap,"end":min(end,start+(c+1)*cap),"text":body[c*cap:(c+1)*cap]})
        return {"segments":seg,"source_offsets_preserved":True}
    if op.startswith("concept.") or op.startswith("knowledge.") or op.startswith("summary."):
        rid=p.get("method_id") if op=="summary.methodological.compose" else p.get("concept_id",p.get("record_id",p.get("knowledge_id"))); rec=ctx.store.get_node(rid) if rid else p.get("record",{}); rec=rec or {}; edges,more=_edge_facts(ctx,rid,"both",int(p.get("edge_limit",1000))) if rid else ([],False)
        facts=[_record_relation(e) for e in edges]; definitions=[e for e in facts if e["predicate"] in {"DEFINES","HAS_DEFINITION","DEFINITION_OF"}]; props=[e for e in facts if e["predicate"] in {"HAS_PROPERTY","REQUIRES_PROPERTY","CHARACTERIZED_BY"}]; constituents=[e for e in facts if e["predicate"] in {"HAS_PART","CONTAINS","CONSTITUENT_OF","COMPONENT_OF"}]; functions=[e for e in facts if e["predicate"] in {"HAS_FUNCTION","FUNCTION_OF","ENABLES"}]; conditions=[e for e in facts if e["predicate"] in {"UNDER_CONDITION","REQUIRES_CONDITION","VALID_WHEN"}]; mechanisms=[e for e in facts if e["predicate"] in {"INTERACTS_WITH","MECHANISM_COMPONENT","CAUSES_CANDIDATE","TRANSFORMS"}]
        if op=="concept.decompose.persisted": return {"record":rec,"constituents":constituents,"properties":props,"interactions":mechanisms,"edge_page_truncated":more,"source":"persisted graph"}
        if op=="concept.definition.reconstruct": return {"concept_id":rid,"label":rec.get("label"),"definitions":definitions,"properties":props,"conditions":conditions,"evidence_ids":list(dict.fromkeys(rec.get("evidence_ids",[]))),"definition_complete":bool(definitions) and not more,"missing_aspects":[k for k,v in (("definition",definitions),("properties",props),("conditions",conditions)) if not v]}
        if op=="concept.properties.required.check":
            required=set(p.get("required_properties",[])); present={str(e.get("object_id")) for e in props}|set(rec.get("properties",{})); return {"present":sorted(required&present),"missing":sorted(required-present),"complete":required<=present}
        if op=="concept.properties.characteristic.compare":
            other=ctx.store.get_node(p.get("other_id")) or {}; ep,_=_edge_facts(ctx,p.get("other_id"),"both",1000); b={e.get("object_id") for e in ep if e.get("predicate") in {"HAS_PROPERTY","CHARACTERIZED_BY"}}|set(other.get("properties",{})); a={e.get("object_id") for e in props}|set(rec.get("properties",{})); return {"shared":sorted(a&b),"left_only":sorted(a-b),"right_only":sorted(b-a),"identity_inferred":False}
        if op=="concept.contextualize":
            groups=defaultdict(list)
            for e in facts:
                sem=e.get("semantic") or {}; groups[(sem.get("domain") or "unspecified",str(e.get("temporal") or "unspecified"),str(e.get("spatial") or "unspecified"))].append(e)
            return {"concept_id":rid,"contexts":[{"domain":a,"temporal":b,"spatial":c,"relations":v} for (a,b,c),v in groups.items()],"truncated":more}
        if op=="concept.definitions.compare":
            a=p.get("left",{}); b=p.get("right",{}); ta=set(re.findall(r"[\w\u00c0-\u00ff]+",str(a.get("definition","" )).casefold())); tb=set(re.findall(r"[\w\u00c0-\u00ff]+",str(b.get("definition","" )).casefold())); return {"shared_terms":sorted(ta&tb),"left_only":sorted(ta-tb),"right_only":sorted(tb-ta),"definitions_equivalent":False,"comparison_is_lexical":True}
        if op=="concept.dependencies.graph":
            dep=[e for e in facts if e.get("predicate") in {"DEPENDS_ON","REQUIRES_CONCEPT","PREREQUISITE_CONCEPT"}]; return {"nodes":sorted({rid}|{e.get("subject_id") for e in dep}|{e.get("object_id") for e in dep}),"edges":dep,"truncated":more}
        if op in {"concept.generalization.candidates","concept.specialization.candidates"}:
            pred={"concept.generalization.candidates":{"BROADER_THAN","GENERALIZES","SUBCLASS_OF"},"concept.specialization.candidates":{"NARROWER_THAN","SPECIALIZES","HAS_SUBCLASS"}}[op]; return {"concept_id":rid,"candidates":[e for e in facts if e.get("predicate") in pred],"candidate_only":True,"truncated":more}
        if op=="concept.functions.reconstruct": return {"concept_id":rid,"functions":functions,"truncated":more,"source":"persisted relations"}
        if op=="concept.mechanism.reconstruct": return {"concept_id":rid,"constituents":constituents,"interactions":mechanisms,"conditions":conditions,"mechanism_candidate":bool(constituents or mechanisms),"truncated":more}
        if op=="concept.exceptions.reconstruct": return {"concept_id":rid,"exceptions":[e for e in facts if e.get("predicate") in {"EXCEPTION_TO","LIMITED_BY","EXCEPT_WHEN","NOT_APPLICABLE_WHEN"}],"limitations":[e for e in facts if e.get("predicate") in {"LIMITED_BY","VALID_ONLY_WHEN"}],"truncated":more}
        if op=="knowledge.inverse.search":
            hits=[]
            for e in facts:
                for endpoint in (e.get("subject_id"),e.get("object_id")):
                    node=ctx.store.get_node(endpoint) if endpoint else None
                    if node and ctx.store.node_kind(endpoint) in {"source","method","knowledge","assertion","knowledge_summary"}: hits.append({"record":node,"relation":e})
            return {"matches":hits[:max(1,min(int(p.get("limit",100)),500))],"truncated":more,"retrieved_from":"shared graph"}
        if op=="knowledge.subgraph.build":
            seeds=_arr(p,"record_ids",100); depth=max(0,min(int(p.get("depth",2)),6)); seen=set(seeds); frontier=set(seeds); all_edges=[]; truncated=False
            for _ in range(depth):
                nxt=set()
                for n in frontier:
                    es,more2=_edge_facts(ctx,n,"both",int(p.get("page_size",500))); truncated|=more2
                    for e in es:
                        all_edges.append(e); other=e.get("object_id") if e.get("subject_id")==n else e.get("subject_id")
                        if other and other not in seen: seen.add(other); nxt.add(other)
                frontier=nxt
            return {"nodes":[ctx.store.get_node(x) for x in sorted(seen) if ctx.store.get_node(x)],"relations":list({e["id"]:e for e in all_edges}.values()),"truncated":truncated,"depth":depth}
        if op in {"summary.conceptual.compose","summary.methodological.compose"}:
            fields=("label","definition","properties","limitations","domain","conditions") if op=="summary.conceptual.compose" else ("label","objective","steps","prerequisites","instruments","conditions","limitations"); body={k:rec[k] for k in fields if k in rec}; body["relations"]=facts; return {"summary":body,"source_id":rid,"source_relation_count":len(facts),"truncated":more,"is_passage_concatenation":False,"missing_fields":[k for k in fields if k not in body]}

    # Indexed graph access and path search. No fixed 20k global relation prefix.
    if op=="graph.edges.page": return _edge_page(ctx,cursor=p.get("cursor"),limit=p.get("limit",100),source_id=p.get("source_id"),target_id=p.get("target_id"),predicate=p.get("predicate"),semantic_domain=p.get("domain"))
    if op=="graph.edges.count": return {"count":ctx.store.count_edges(source_id=p.get("source_id"),target_id=p.get("target_id"),predicate=p.get("predicate"),semantic_domain=p.get("domain")),"exact_for_filters":True}
    if op=="graph.neighbors.page":
        direction=p.get("direction","out"); page=ctx.store.edge_page(participant_id=p.get("node_id"),direction=direction,cursor=p.get("cursor"),limit=p.get("limit",100),predicate=p.get("predicate"),semantic_domain=p.get("domain")); return page
    if op=="graph.node.degree":
        node=p.get("node_id"); outgoing=ctx.store.db.execute("SELECT COUNT(*) FROM edges WHERE source=?",(node,)).fetchone()[0]; incoming=ctx.store.db.execute("SELECT COUNT(*) FROM edges WHERE target=?",(node,)).fetchone()[0]; return {"node_id":node,"in_degree":incoming,"out_degree":outgoing,"incident_edge_count":incoming+outgoing}
    if op in {"path.indexed.search","path.indexed.alternatives","path.indexed.inverse","path.indexed.multidomain","path.search.resume","path.search.compare","path.relation.compose","path.relation.compatibility","path.frontier.inspect","path.dependencies.inspect","path.representations.navigate","path.provenance.trace","path.reachability.classify","path.exploration.qualify"}:
        if op in {"path.indexed.search","path.indexed.alternatives","path.indexed.inverse","path.indexed.multidomain"}:
            direction="in" if op=="path.indexed.inverse" else p.get("direction","out"); result=_bfs(ctx,p.get("start_id"),p.get("goal_id"),direction=direction,max_depth=p.get("max_depth",6),max_expansions=p.get("max_expansions",2000),page_size=p.get("page_size",500),predicates=p.get("predicates"),domains=p.get("domains"),collect=1 if op=="path.indexed.search" else p.get("max_paths",10)); result["network_access_performed"]=False; return result
        if op=="path.search.resume":
            frontier=_arr(p,"frontier",1000); start=p.get("start_id"); goal=p.get("goal_id"); q=[]
            for item in frontier: q.append(item)
            resumed=[]; truncated=False
            for item in q[:max(1,min(int(p.get("budget",100)),1000))]:
                node=item.get("node"); res=_bfs(ctx,node,goal,max_depth=p.get("remaining_depth",4),max_expansions=100,page_size=100)
                resumed.extend(res["paths"]); truncated|=not res["complete"]
            return {"paths":resumed,"resumed_frontier_count":len(frontier),"start_id":start,"complete":bool(frontier) and not truncated,"previous_path_state_preserved":True}
        if op=="path.search.compare":
            paths=_arr(p,"paths",500); return {"comparisons":[{"left":i,"right":j,"length_difference":abs(len(paths[i].get("relations",[]))-len(paths[j].get("relations",[]))),"shared_predicates":sorted(set(e.get("predicate") for e in paths[i].get("relations",[]))&set(e.get("predicate") for e in paths[j].get("relations",[]))),"shared_provenance":sorted(set(x for e in paths[i].get("relations",[]) for x in e.get("provenance_ids",[]))&set(x for e in paths[j].get("relations",[]) for x in e.get("provenance_ids",[])))} for i in range(len(paths)) for j in range(i+1,len(paths))],"best_path_inferred":False}
        if op=="path.relation.compose":
            ids=_arr(p,"relation_ids",1000); rows=[ctx.store.get_relation(x) for x in ids]; missing=[x for x,r in zip(ids,rows) if r is None]; connected=not missing and all(rows[i].get("object_id")==rows[i+1].get("subject_id") for i in range(len(rows)-1)); return {"relation_ids":ids,"relations":[_record_relation(r) for r in rows if r],"connected":connected,"missing_relation_ids":missing,"composed_fact_asserted":False}
        if op=="path.relation.compatibility":
            rows=_arr(p,"relations",100); pairs=[]
            for a,b in zip(rows,rows[1:]): pairs.append({"connected":a.get("object_id")==b.get("subject_id"),"left_predicate":a.get("predicate"),"right_predicate":b.get("predicate"),"rule_declared":(a.get("predicate"),b.get("predicate")) in [tuple(x) for x in p.get("composition_rules",[]) ]})
            return {"pairs":pairs,"all_connected":all(x["connected"] for x in pairs),"all_rules_declared":all(x["rule_declared"] for x in pairs),"transitivity_inferred":False}
        if op=="path.frontier.inspect":
            edges,more=_edge_facts(ctx,p.get("node_id"),p.get("direction","both"),int(p.get("limit",100))); return {"node_id":p.get("node_id"),"edges":[_record_relation(x) for x in edges],"frontier_count":len(edges),"has_more":more}
        if op=="path.dependencies.inspect":
            ids=_arr(p,"required_ids",1000); return {"requirements":[{"id":x,"node_found":ctx.store.get_node(x) is not None,"relation_found":ctx.store.get_relation(x) is not None} for x in ids]}
        if op=="path.representations.navigate":
            start=p.get("record_id"); result=_bfs(ctx,start,p.get("target_id"),max_depth=p.get("max_depth",5),max_expansions=500,page_size=200,predicates=p.get("predicates",["REPRESENTS","REPRESENTATION_OF","TRANSFORMED_TO","DERIVED_FROM"])); return {**result,"representation_path_only":True}
        if op=="path.provenance.trace":
            ids=_arr(p,"record_ids",500); refs=[]
            for rid in ids:
                row=ctx.store.get_node(rid) or ctx.store.get_relation(rid) or {}; refs.append({"record_id":rid,"provenance_ids":row.get("provenance_ids",[]),"evidence_ids":row.get("evidence_ids",[]),"source_ids":row.get("source_ids",[])})
            return {"traces":refs,"sources_verified":False}
        if op=="path.reachability.classify":
            raw=p.get("search_result",{}); found=bool(raw.get("found") or raw.get("paths")); complete=bool(raw.get("complete")); return {"status":"REACHABLE" if found else ("UNREACHABLE_EXHAUSTIVE" if complete else "UNRESOLVED_WITHIN_BUDGET"),"absence_proven":complete and not found}
        if op=="path.exploration.qualify":
            x=p.get("path",{}); constraints=x.get("constraints",[]); restricted=any(c.get("access") in {"restricted","permission_required"} for c in constraints if isinstance(c,dict)); return {"complete":bool(x.get("complete")),"edge_count":len(x.get("relations",[])),"restricted_or_permission_required":restricted,"authorization_inferred":False,"limits":x.get("limits",[])}

    # World phenomena and representation changes.
    if op in {"phenomenon.decompose.persisted","phenomenon.interactions.reconstruct","phenomenon.conditions.reconstruct"}:
        rid=p.get("phenomenon_id"); edges,more=_edge_facts(ctx,rid,"both",int(p.get("edge_limit",1000))); rel=[_record_relation(x) for x in edges]
        if op=="phenomenon.decompose.persisted": return {"phenomenon":ctx.store.get_node(rid),"components":[e for e in rel if e["predicate"] in {"HAS_PART","CONTAINS","COMPONENT_OF","CONSTITUENT_OF"}],"interactions":[e for e in rel if e["predicate"] in {"INTERACTS_WITH","TRANSFORMS","MECHANISM_COMPONENT"}],"truncated":more}
        if op=="phenomenon.interactions.reconstruct": return {"phenomenon_id":rid,"interactions":[e for e in rel if e["predicate"] in {"INTERACTS_WITH","TRANSFORMS","MECHANISM_COMPONENT","CAUSES_CANDIDATE"}],"truncated":more}
        return {"phenomenon_id":rid,"conditions":[e for e in rel if e["predicate"] in {"UNDER_CONDITION","VALID_WHEN","REQUIRES_CONDITION"}],"truncated":more}
    if op=="state.from.observations":
        obs=_arr(p,"observations",2000); state={}; evidence={}
        for o in obs:
            values=o.get("measurements",o.get("properties",{}))
            for k,v in values.items():
                if v is not None: state.setdefault(k,[]).append(v); evidence.setdefault(k,[]).append(o.get("id"))
        return {"state":{"values":{k:v[-1] for k,v in state.items()},"observation_count":len(obs)},"property_evidence":evidence,"unknown_properties":sorted(set(p.get("expected_properties",[]))-set(state)),"state_status":"observation-derived candidate"}
    if op=="state.compare":
        a=p.get("left",{}).get("values",p.get("left",{})); b=p.get("right",{}).get("values",p.get("right",{})); keys=set(a)|set(b); return {"shared_fields":sorted(k for k in keys if k in a and k in b and a[k]==b[k]),"changed_fields":[{"field":k,"left":a.get(k),"right":b.get(k)} for k in sorted(keys) if k in a and k in b and a[k]!=b[k]],"left_only":sorted(set(a)-set(b)),"right_only":sorted(set(b)-set(a)),"unknown_fields":sorted(k for k in keys if a.get(k) is None or b.get(k) is None)}
    if op=="state.changes.identify":
        states=_arr(p,"states",2000); t=p.get("time_field","time"); states=sorted(states,key=lambda x:str(x.get(t,""))); changes=[]
        for a,b in zip(states,states[1:]):
            va=a.get("values",{}); vb=b.get("values",{}); changes.extend({"from":a.get("id"),"to":b.get("id"),"field":k,"before":va.get(k),"after":vb.get(k),"provenance":[a.get("id"),b.get("id")]} for k in sorted(set(va)|set(vb)) if va.get(k)!=vb.get(k))
        return {"changes":changes,"ordered_by":t,"causality_inferred":False}
    if op=="state.properties.evolve":
        rid=p.get("entity_id"); edges,more=_edge_facts(ctx,rid,"both",int(p.get("limit",2000))); series=[]
        for e in edges:
            if e.get("predicate") not in {"HAS_PROPERTY","OBSERVED_AS","MEASURED_AS","HAS_STATE"}: continue
            temporal=e.get("temporal") or {}; series.append({"time":temporal.get("start",temporal.get("interval",[None,None])[0] if isinstance(temporal.get("interval"),list) else None),"predicate":e.get("predicate"),"value":e.get("object_value",e.get("semantic",{}).get("value")),"object_id":e.get("object_id"),"relation_id":e.get("id"),"epistemic_status":e.get("epistemic_status")})
        return {"entity_id":rid,"property_history":sorted(series,key=lambda x:str(x.get("time") or "")),"truncated":more}
    if op=="transform.fields.project":
        records=_arr(p,"records"); fields=_arr(p,"fields",500); out=[{f:_get(r,f) for f in fields if _get(r,f) is not None} for r in records]; losses=[sorted(set(_schema([r]))-set(x)) for r,x in zip(records,out)]; return {"records":out,"fields":fields,"losses":losses,"source_mutated":False}
    if op=="transform.records.aggregate":
        records=_arr(p,"records"); keys=_arr(p,"group_by",100); metric=p.get("metric"); method=p.get("statistic","count"); groups=defaultdict(list)
        for r in records: groups[tuple(_get(r,k) for k in keys)].append(r)
        out=[]
        for key,rows in groups.items():
            vals=[_num(_get(r,metric)) for r in rows if metric and _get(r,metric) is not None]
            value=(sum(vals) if method=="sum" else sum(vals)/len(vals) if vals and method=="mean" else min(vals) if vals and method=="min" else max(vals) if vals and method=="max" else len(rows))
            out.append({"group":dict(zip(keys,key)),"count":len(rows),"value":value,"statistic":method,"metric":metric})
        return {"groups":out,"aggregation_is_scientific_validation":False}
    if op=="transform.representations.compare":
        a=p.get("left",{}); b=p.get("right",{}); frame_a=a.get("reference_system",a.get("frame")); frame_b=b.get("reference_system",b.get("frame")); keys=set(a)|set(b); return {"same_reference":frame_a==frame_b,"shared_equal_fields":sorted(k for k in keys if k in a and k in b and a[k]==b[k]),"differences":[{"field":k,"left":a.get(k),"right":b.get(k)} for k in sorted(keys) if a.get(k)!=b.get(k)],"comparison_complete":frame_a==frame_b or not frame_a or not frame_b}
    if op=="transform.invariants.identify":
        rows=_arr(p,"representations",2000); common=set(rows[0]) if rows else set(); [common.intersection_update(r) for r in rows[1:]]; return {"invariant_candidates":[k for k in sorted(common) if all(r.get(k)==rows[0].get(k) for r in rows)],"representation_count":len(rows),"invariants_domain_validated":False}
    if op=="transform.losses.report":
        a=p.get("before",{}); b=p.get("after",{}); return {"omitted_fields":sorted(set(a)-set(b)),"changed_fields":sorted(k for k in set(a)&set(b) if a[k]!=b[k]),"added_fields":sorted(set(b)-set(a)),"reconstruction_from_after_complete":a==b}
    if op=="transform.compose.execute":
        data=p.get("representation"); trace=[]
        for step in _arr(p,"steps",30):
            name=step.get("capability"); params={**step.get("parameters",{}),"records":data if isinstance(data,list) else step.get("parameters",{}).get("records")}
            if name not in {d["name"] for d in registry.descriptors()}: trace.append({"capability":name,"status":"BLOCKED_UNREGISTERED"}); break
            result=registry.invoke(name,ctx,params); trace.append({"capability":name,"status":"EXECUTED"}); data=result
        return {"status":"EXECUTED" if len(trace)==len(p.get("steps",[])) else "PARTIAL","result":data,"trace":trace,"source_overwritten":False}
    if op=="transform.scale.change":
        rows=_arr(p,"records"); factor=_num(p.get("factor")); fields=_arr(p,"fields",100); out=[]; for_rows=[]
        for r in rows:
            x=dict(r)
            for f in fields:
                if f in x: x[f]=_num(x[f])*factor
            out.append(x)
        return {"records":out,"factor":factor,"fields":fields,"unit_scale_declared":bool(p.get("source_unit") and p.get("target_unit")),"units":[p.get("source_unit"),p.get("target_unit")],"losses":[]}
    if op=="transform.reference.change":
        rows=_arr(p,"records",2000); matrix=p.get("matrix"); offset=p.get("offset",[]); src=p.get("source_reference"); dst=p.get("target_reference")
        if not src or not dst or not isinstance(matrix,list): raise ValueError("explicit source/target references and matrix required")
        out=[]
        for r in rows:
            v=r.get("coordinates",[])
            if len(matrix)!=len(v) or any(len(row)!=len(v) for row in matrix): raise ValueError("transform matrix dimension mismatch")
            coords=[sum(_num(a)*_num(b) for a,b in zip(row,v))+(_num(offset[i]) if i<len(offset) else 0) for i,row in enumerate(matrix)]; out.append({**r,"coordinates":coords,"reference_system":dst,"source_reference_system":src})
        return {"records":out,"invertibility_established":False,"matrix":matrix}
    if op=="transform.reconstruct.available":
        rep=p.get("representation",{}); fields=_arr(p,"requested_fields",500); return {"record":{f:_get(rep,f) for f in fields if _get(rep,f) is not None},"available_fields":sorted(set(_schema([rep]))),"unavailable_fields":sorted(f for f in fields if _get(rep,f) is None),"snapshot_fallback_used":False}

    # Multimodal, multiscale and multidimensional operators.
    if op=="representation.correspondence.compare":
        a=p.get("left",{}); b=p.get("right",{}); shared_ids=set(a.get("entity_ids",[]))&set(b.get("entity_ids",[])); shared_sources=set(a.get("source_ids",[]))&set(b.get("source_ids",[])); common={k for k in ("time","reference_system","coordinates","region_id") if k in a and k in b and a[k]==b[k]}; return {"shared_entity_ids":sorted(shared_ids),"shared_source_ids":sorted(shared_sources),"shared_explicit_fields":sorted(common),"correspondence_basis":"explicit identity/source/reference only","identity_inferred":False}
    if op=="observation.match.sequence":
        left=_arr(p,"left",2000); right=_arr(p,"right",2000); key=p.get("match_field","entity_id"); index=defaultdict(list)
        for r in right:
            if r.get(key) is not None:index[r[key]].append(r)
        return {"matches":[{"left_id":a.get("id"),"right_ids":[b.get("id") for b in index.get(a.get(key),[])],"match_key":key} for a in left],"unmatched_left_ids":[a.get("id") for a in left if not index.get(a.get(key))],"tracking_inferred":False}
    if op=="motion.trajectory.derive":
        rows=_arr(p,"observations",5000); tf=p.get("time_field","time"); cf=p.get("coordinate_field","coordinates"); rows=sorted(rows,key=lambda x:str(_get(x,tf) or "")); frame={x.get("reference_system",x.get("frame")) for x in rows}; units={x.get("unit") for x in rows}; valid=len(frame)<=1 and len(units)<=1; segments=[]
        for a,b in zip(rows,rows[1:]):
            x=_get(a,cf); y=_get(b,cf)
            if isinstance(x,list) and isinstance(y,list) and len(x)==len(y): segments.append({"from":a.get("id"),"to":b.get("id"),"time_from":_get(a,tf),"time_to":_get(b,tf),"delta":[_num(v)-_num(u) for u,v in zip(x,y)]})
        return {"segments":segments,"compatible_frame_and_units":valid,"reference_system":next(iter(frame)) if len(frame)==1 else None,"unit":next(iter(units)) if len(units)==1 else None,"observed_motion_only":True}
    if op.startswith("multiscale."):
        node=p.get("node_id"); edges,more=_edge_facts(ctx,node,"both",1000); rel=[_record_relation(x) for x in edges]; parents=[e.get("subject_id") for e in rel if e.get("predicate") in {"PARENT_OF","HAS_CHILD"} and e.get("object_id")==node]+[e.get("object_id") for e in rel if e.get("predicate")=="CHILD_OF" and e.get("subject_id")==node]; children=[e.get("object_id") for e in rel if e.get("predicate") in {"PARENT_OF","HAS_CHILD"} and e.get("subject_id")==node]+[e.get("subject_id") for e in rel if e.get("predicate")=="CHILD_OF" and e.get("object_id")==node]
        if op=="multiscale.parents.navigate": return {"node_id":node,"parents":list(dict.fromkeys(parents)),"truncated":more}
        if op=="multiscale.children.navigate": return {"node_id":node,"children":list(dict.fromkeys(children)),"truncated":more}
        if op=="multiscale.expand.local": return {"node_id":node,"one_level_members":list(dict.fromkeys(children)),"relations":rel,"truncated":more}
        if op=="multiscale.reduce.local":
            ids=set(_arr(p,"node_ids",1000)); parent_sets=[]
            for item in ids:
                es,_=_edge_facts(ctx,item,"both",500); parent_sets.append(set(e.get("subject_id") for e in es if e.get("predicate") in {"PARENT_OF","HAS_CHILD"} and e.get("object_id")==item))
            common=set.intersection(*parent_sets) if parent_sets else set(); return {"node_ids":sorted(ids),"common_persisted_parents":sorted(common),"all_ancestors_searched":False}
        if op=="multiscale.compare.levels":
            a=set(p.get("left_members",[])); b=set(p.get("right_members",[])); return {"shared_members":sorted(a&b),"left_only":sorted(a-b),"right_only":sorted(b-a),"levels":[p.get("left_level"),p.get("right_level")]}
        if op=="multiscale.invariants.compare":
            a=p.get("coarse",{}); b=p.get("fine",{}); common=set(a)&set(b); return {"preserved_fields":sorted(k for k in common if a[k]==b[k]),"changed_fields":sorted(k for k in common if a[k]!=b[k]),"fractal_law_inferred":False}
    if op=="cloud.project.dimensions":
        rows=_arr(p,"records",5000); dims=_arr(p,"dimensions",100); return {"points":[{"id":r.get("id"),"coordinates":{d:_get(r,d) for d in dims if _get(r,d) is not None},"missing_dimensions":[d for d in dims if _get(r,d) is None],"reference_system":r.get("reference_system"),"units":{d:(p.get("units",{}).get(d)) for d in dims}} for r in rows],"dimensions":dims}
    if op=="cloud.compare.projections":
        a=p.get("left",{}); b=p.get("right",{}); same=a.get("dimensions")==b.get("dimensions") and a.get("units")==b.get("units") and a.get("reference_system")==b.get("reference_system"); return {"compatible":same,"shared_dimensions":sorted(set(a.get("dimensions",[]))&set(b.get("dimensions",[]))),"comparison_performed":same,"reason":None if same else "dimension/unit/reference mismatch"}
    if op=="cloud.neighbors.search":
        rows=_arr(p,"points",5000); target=p.get("target",{}); dims=_arr(p,"dimensions",100); metric=p.get("metric","euclidean")
        if metric not in {"euclidean","manhattan"}: raise ValueError("metric must be euclidean or manhattan")
        units=p.get("units",{}); distances=[]
        for r in rows:
            if r.get("reference_system")!=target.get("reference_system") or any(d not in r.get("coordinates",{}) or d not in target.get("coordinates",{}) for d in dims): continue
            ds=[_num(r["coordinates"][d])-_num(target["coordinates"][d]) for d in dims]; distance=sum(abs(x) for x in ds) if metric=="manhattan" else math.sqrt(sum(x*x for x in ds)); distances.append({"id":r.get("id"),"distance":distance,"metric":metric,"units":units})
        return {"neighbors":sorted(distances,key=lambda x:x["distance"])[:max(1,min(int(p.get("limit",20)),200))],"metric":metric,"distance_validity":"only declared compatible coordinate frame and dimensions"}
    if op=="cloud.memberships.resolve":
        ids=_arr(p,"record_ids",500); out=[]
        for rid in ids:
            edges,_=_edge_facts(ctx,rid,"both",1000); out.append({"record_id":rid,"memberships":[_record_relation(e) for e in edges if e.get("predicate") in {"MEMBER_OF","HAS_MEMBERSHIP","CLASSIFIED_IN","TREE34_MEMBER_OF"}]})
        return {"items":out,"weights_invented":False}
    if op=="tree34.membership.query":
        ids=_arr(p,"record_ids",500); rows=[]
        for rid in ids:
            edges,_=_edge_facts(ctx,rid,"both",1000); matches=[_record_relation(e) for e in edges if e.get("predicate") in {"TREE34_MEMBER_OF","MEMBER_OF_TREE","TREE_MEMBERSHIP"}]; rows.append({"record_id":rid,"memberships":matches})
        return {"items":rows,"tree_registry_authority":False,"unasserted_memberships_created":False}

    # Temporal and spatial reconstruction from explicit persisted data.
    if op=="timeline.events.page":
        cursor=p.get("cursor"); limit=max(1,min(int(p.get("limit",100)),1000)); rows=ctx.store.db.execute("SELECT id,kind,payload FROM nodes WHERE kind IN ('world_event','event','historical_event','observation') AND (? IS NULL OR id>?) ORDER BY id LIMIT ?",(cursor,cursor,limit+1)).fetchall(); more=len(rows)>limit; rows=rows[:limit]; return {"events":[{"id":r[0],"kind":r[1],"record":json.loads(r[2])} for r in rows],"next_cursor":rows[-1][0] if more and rows else None,"has_more":more}
    if op in {"timeline.entity.evolution","timeline.properties.evolution"}:
        rid=p.get("entity_id"); edges,_=_edge_facts(ctx,rid,"both",int(p.get("limit",2000))); target=p.get("property"); out=[]
        for e in edges:
            if e.get("predicate") not in {"HAS_PROPERTY","OBSERVED_AS","MEASURED_AS","HAS_STATE","CHANGED_TO"}: continue
            sem=e.get("semantic") or {}; prop=sem.get("property",e.get("predicate"))
            if op.endswith("properties.evolution") and prop!=target and e.get("predicate")!=target: continue
            tm=e.get("temporal") or {}; out.append({"time":tm.get("start",tm.get("interval",[None,None])[0] if isinstance(tm.get("interval"),list) else None),"property":prop,"value":sem.get("value",e.get("object_value")),"unit":sem.get("unit",e.get("unit")),"relation_id":e.get("id"),"epistemic_status":e.get("epistemic_status")})
        return {"entity_id":rid,"history":sorted(out,key=lambda x:str(x.get("time") or "")),"causality_inferred":False}
    if op=="timeline.intervals.compare":
        a=p.get("left",{}); b=p.get("right",{}); scale_a=a.get("scale"); scale_b=b.get("scale"); same=scale_a==scale_b
        def bounds(x):
            try: return float(x.get("start")),float(x.get("end"))
            except (TypeError,ValueError): return None,None
        x1,x2=bounds(a); y1,y2=bounds(b); rel="incomparable" if not same or None in (x1,x2,y1,y2) else ("overlap" if max(x1,y1)<=min(x2,y2) else "before" if x2<y1 else "after")
        return {"relation":rel,"shared_scale":same,"uncertainty":{"left":a.get("uncertainty"),"right":b.get("uncertainty")},"causality":False}
    if op=="timeline.parallel.compare":
        left=_arr(p,"left_events",2000); right=_arr(p,"right_events",2000); pairs=[]
        for a in left:
            for b in right:
                ia=a.get("time_interval",{}); ib=b.get("time_interval",{}); sa,sb=ia.get("scale"),ib.get("scale")
                if sa!=sb or not all(isinstance(ia.get(k),(int,float)) and isinstance(ib.get(k),(int,float)) for k in ("start","end")): continue
                overlap=max(ia["start"],ib["start"])<=min(ia["end"],ib["end"])
                if overlap:pairs.append({"left_id":a.get("id"),"right_id":b.get("id"),"relation":"overlap","scale":sa})
        return {"overlaps":pairs,"causality_inferred":False}
    if op=="timeline.territory.events":
        rid=p.get("territory_id"); edges,_=_edge_facts(ctx,rid,"both",int(p.get("limit",1000))); ids=[]
        for e in edges:
            if e.get("predicate") in {"OCCURRED_IN","LOCATED_IN","EVENT_IN_TERRITORY","HAS_LOCATION"}:
                other=e.get("subject_id") if e.get("object_id")==rid else e.get("object_id"); node=ctx.store.get_node(other) if other else None
                if node and ctx.store.node_kind(other) in {"world_event","event","historical_event"}: ids.append({"event":node,"relation":_record_relation(e)})
        return {"territory_id":rid,"events":ids,"territory_geometry_inferred":False}
    if op=="space.coordinates.validate":
        point=p.get("point",{}); coords=point.get("coordinates",[]); expected=p.get("dimensions"); valid=isinstance(coords,list) and bool(coords) and (expected is None or len(coords)==int(expected)) and all(isinstance(x,(int,float)) and not isinstance(x,bool) and math.isfinite(float(x)) for x in coords); return {"valid":valid,"coordinate_count":len(coords) if isinstance(coords,list) else 0,"reference_system":point.get("reference_system"),"unit":point.get("unit"),"reference_system_declared":bool(point.get("reference_system")),"coordinate_meaning_inferred":False}
    if op=="space.regions.relate":
        a=p.get("left",{}); b=p.get("right",{}); compatible=a.get("reference_system")==b.get("reference_system") and a.get("unit")==b.get("unit") and a.get("reference_system") is not None
        if not compatible:return {"status":"INCOMPARABLE_REFERENCE","overlap":None,"contains":None}
        amin,amax=a.get("min"),a.get("max"); bmin,bmax=b.get("min"),b.get("max")
        if not all(isinstance(x,list) and len(x)==len(y) for x,y in ((amin,amax),(bmin,bmax))) or len(amin)!=len(bmin): raise ValueError("regions require matching min/max vectors")
        overlap=all(_num(amin[i])<=_num(bmax[i]) and _num(bmin[i])<=_num(amax[i]) for i in range(len(amin))); contains=all(_num(amin[i])<=_num(bmin[i]) and _num(amax[i])>=_num(bmax[i]) for i in range(len(amin))); return {"status":"COMPARED","overlap":overlap,"left_contains_right":contains,"reference_system":a.get("reference_system")}
    if op=="space.trajectory.compare":
        a=p.get("left",{}); b=p.get("right",{}); same=a.get("reference_system")==b.get("reference_system") and a.get("unit")==b.get("unit") and a.get("time_reference")==b.get("time_reference"); return {"compatible":same,"shared_frame":a.get("reference_system") if same else None,"left_points":len(a.get("points",[])),"right_points":len(b.get("points",[])),"pointwise_comparison_performed":False if not same else True,"causality_inferred":False}
    if op=="spacetime.correlate":
        obs=_arr(p,"observations",2000); events=_arr(p,"events",2000); matches=[]
        for o in obs:
            for e in events:
                if o.get("territory_id") and o.get("territory_id")==e.get("territory_id") and o.get("time_scale")==e.get("time_scale") and o.get("time") is not None and e.get("time_interval"):
                    iv=e["time_interval"]
                    if isinstance(iv.get("start"),(int,float)) and isinstance(iv.get("end"),(int,float)) and iv["start"]<=o["time"]<=iv["end"]: matches.append({"observation_id":o.get("id"),"event_id":e.get("id"),"spatial_temporal_match":"candidate"})
        return {"matches":matches,"causal_relation_inferred":False}

    # Method and scientific operations.
    if op=="method.problem.match":
        methods=_arr(p,"methods",1000); problem=p.get("problem",{}); needed=set(problem.get("inputs",[])); out=[]
        for m in methods:
            provided=set(m.get("input_types",{}))|set(m.get("inputs",[])); objective_tokens=set(re.findall(r"\w+",str(problem.get("objective","" )).casefold())); method_tokens=set(re.findall(r"\w+",str(m.get("objective","" )).casefold())); out.append({"method_id":m.get("id"),"missing_inputs":sorted(needed-provided),"objective_shared_terms":sorted(objective_tokens&method_tokens),"candidate_match":bool(needed<=provided and objective_tokens&method_tokens)})
        return {"candidates":out,"method_selected":False}
    if op in {"method.applicability.persisted","method.prerequisites.resolve","method.procedure.compose","method.intermediates.reuse"}:
        mid=p.get("method_id"); method=ctx.store.get_node(mid) or p.get("method",{}); 
        if op=="method.applicability.persisted":
            context=p.get("available",{}); req=method.get("conditions",[])+method.get("prerequisites",[]); checks=[{"requirement":x,"satisfied":_get(context,x.get("path",x.get("name","")))==x.get("equals") if isinstance(x,dict) and "equals" in x else (x.get("path") in context if isinstance(x,dict) else x in context)} for x in req]; return {"method_id":mid,"checks":checks,"applicable":bool(req) and all(c["satisfied"] for c in checks),"unknowns_preserved":True}
        if op=="method.prerequisites.resolve":
            req=method.get("prerequisites",[]); resolved=[]
            for r in req:
                rid=r.get("record_id") if isinstance(r,dict) else str(r); record=ctx.store.get_node(rid); resolved.append({"requirement":r,"record_found":record is not None,"record":record})
            return {"method_id":mid,"resolved":resolved,"missing":[x["requirement"] for x in resolved if not x["record_found"]]}
        if op=="method.procedure.compose":
            steps=_arr(p,"steps",1000); by={str(s.get("id",i)):s for i,s in enumerate(steps)}; indeg={k:0 for k in by}; adj=defaultdict(list); missing=[]
            for k,s in by.items():
                for d in s.get("depends_on",[]):
                    if str(d) not in by: missing.append([k,str(d)])
                    else: indeg[k]+=1; adj[str(d)].append(k)
            ready=deque(sorted(k for k,v in indeg.items() if v==0)); order=[]
            while ready:
                k=ready.popleft(); order.append(k)
                for n in adj[k]: indeg[n]-=1; ready.append(n) if indeg[n]==0 else None
            return {"order":order,"unresolved_cycle_nodes":sorted(set(by)-set(order)),"missing_dependencies":missing,"execution_performed":False}
        key=p.get("input_key"); input_value=p.get("input"); version=p.get("version")
        row=ctx.store.db.execute("SELECT id,payload FROM nodes WHERE kind IN ('method_experience','method_result','experience') ORDER BY updated_at DESC LIMIT 2000").fetchall(); found=[]
        for x in row:
            data=json.loads(x[1])
            if data.get("method_id")==mid and (key is None or data.get("input_key")==key) and (version is None or data.get("method_version")==version): found.append(data)
        return {"reused":bool(found),"results":found[:50],"execution_performed":False}
    if op=="science.observation.classify":
        rows=_arr(p,"observations",2000); out=[]
        for r in rows:
            meas=r.get("measurement",r.get("value")); unit=r.get("unit"); out.append({"id":r.get("id"),"classification":"quantitative_measurement" if isinstance(meas,(int,float)) and unit else "observation_record" if r.get("observed_at") or r.get("acquired_at") or r.get("source_id") else "structural_or_metadata_record","has_numeric_value":isinstance(meas,(int,float)) and not isinstance(meas,bool),"unit":unit,"source_id":r.get("source_id"),"synthetic":bool(r.get("synthetic"))})
        return {"items":out,"scientific_validity_assessed":False}
    if op=="science.measurements.retrieve":
        ids=_arr(p,"record_ids",500); out=[]
        for rid in ids:
            node=ctx.store.get_node(rid) or {}; edges,_=_edge_facts(ctx,rid,"both",1000)
            candidates=[]
            for e in edges:
                sem=e.get("semantic") or {}; val=sem.get("value",e.get("object_value")); unit=sem.get("unit",e.get("unit"))
                if isinstance(val,(int,float)) and not isinstance(val,bool) and unit: candidates.append({"value":val,"unit":unit,"relation_id":e.get("id"),"epistemic_status":e.get("epistemic_status"),"provenance_ids":e.get("provenance_ids",[])})
            if isinstance(node.get("value"),(int,float)) and node.get("unit"): candidates.append({"value":node["value"],"unit":node["unit"],"record_id":rid,"provenance_ids":node.get("provenance_ids",[])})
            out.append({"record_id":rid,"measurements":candidates})
        return {"items":out,"metadata_not_promoted_to_measurement":True}
    if op=="science.parameters.missing":
        model=p.get("model",{}); vars=set(model.get("variables",[])); params=set(model.get("parameters",[])); supplied=set(p.get("values",{})); return {"missing_variables":sorted(vars-supplied),"missing_parameters":sorted(params-supplied),"available":sorted((vars|params)&supplied),"values_fabricated":False}
    if op=="science.measurements.compare":
        rows=_arr(p,"measurements",5000); target=p.get("target_unit"); converted=[];
        try:
            import pint
            ureg=pint.UnitRegistry()
            for x in rows: converted.append({"value":(x["value"]*ureg(x["unit"])).to(target).magnitude,"source_value":x["value"],"source_unit":x["unit"],"target_unit":target,"id":x.get("id")})
        except ImportError:
            if len({x.get("unit") for x in rows})>1: return {"status":"BLOCKED_UNIT_CONVERTER_UNAVAILABLE","measurements":rows}
            converted=[{**x,"target_unit":x.get("unit")} for x in rows]
        values=[_num(x["value"]) for x in converted]
        return {"status":"COMPARED","measurements":converted,"difference_range":[min(values),max(values)] if values else None,"statistical_inference":False}
    if op=="science.model.compare":
        a=p.get("left",{}); b=p.get("right",{}); return {"shared_variables":sorted(set(a.get("variables",[]))&set(b.get("variables",[]))),"variable_differences":{"left_only":sorted(set(a.get("variables",[]))-set(b.get("variables",[]))),"right_only":sorted(set(b.get("variables",[]))-set(a.get("variables",[])))},"equation_equal":a.get("equation")==b.get("equation"),"condition_differences":{"left_only":sorted(set(a.get("conditions",[]))-set(b.get("conditions",[]))),"right_only":sorted(set(b.get("conditions",[]))-set(a.get("conditions",[])))},"validation_established":False}
    if op=="science.sensitivity.local":
        base=p.get("base_values",{}); name=p.get("variable"); step=_num(p.get("step",1e-4)); fn=p.get("expression")
        if not isinstance(fn,str) or not re.fullmatch(r"[0-9A-Za-z_+*/().,^ -]+",fn): raise ValueError("expression contains unsupported symbols")
        def ev(values):
            import ast
            tree=ast.parse(fn.replace("^","**"),mode="eval")
            allowed=(ast.Expression,ast.BinOp,ast.UnaryOp,ast.Constant,ast.Name,ast.Add,ast.Sub,ast.Mult,ast.Div,ast.Pow,ast.USub,ast.UAdd,ast.Load)
            if any(not isinstance(n,allowed) for n in ast.walk(tree)): raise ValueError("unsupported expression node")
            return eval(compile(tree,"<bounded-expression>","eval"),{"__builtins__":{}},dict(values))
        plus=dict(base); minus=dict(base); plus[name]=_num(base[name])+step; minus[name]=_num(base[name])-step; a=ev(plus); b=ev(minus); return {"variable":name,"finite_difference_sensitivity":(a-b)/(2*step),"step":step,"base_output":ev(base),"method":"central finite difference","validation_claimed":False}
    if op=="science.uncertainty.interval":
        a,b=p.get("left"),p.get("right"); opx=p.get("operator"); x=[_num(v) for v in a]; y=[_num(v) for v in b]
        if len(x)!=2 or len(y)!=2 or x[0]>x[1] or y[0]>y[1]: raise ValueError("ordered two-value intervals required")
        if opx=="add": z=[x[0]+y[0],x[1]+y[1]]
        elif opx=="sub": z=[x[0]-y[1],x[1]-y[0]]
        elif opx=="mul": z=[min(x[i]*y[j] for i in (0,1) for j in (0,1)),max(x[i]*y[j] for i in (0,1) for j in (0,1))]
        elif opx=="div":
            if y[0]<=0<=y[1]: raise ValueError("divisor interval contains zero")
            z=[min(x[i]/y[j] for i in (0,1) for j in (0,1)),max(x[i]/y[j] for i in (0,1) for j in (0,1))]
        else: raise ValueError("unsupported interval operation")
        return {"interval":z,"operator":opx,"correlation_assumed":"not modeled"}
    if op=="science.dimension.analyze":
        rows=p.get("variables",{}); equation=p.get("equation",{}); dims={k:v.get("dimension") for k,v in rows.items()}; expected=equation.get("output_dimension"); terms=equation.get("term_dimensions",[]); compatible=not expected or all(x==expected for x in terms); return {"variable_dimensions":dims,"expected_output_dimension":expected,"term_dimensions":terms,"dimensionally_compatible":compatible,"unit_conversion_performed":False}
    if op=="science.residuals.persisted":
        obs=ctx.store.get_node(p.get("observation_id")) or {}; pred=ctx.store.get_node(p.get("prediction_id")) or {}; a=obs.get("value",obs.get("measurement")); b=pred.get("value",pred.get("prediction")); context_ok=obs.get("unit")==pred.get("unit") and obs.get("conditions")==pred.get("conditions") and obs.get("time_reference")==pred.get("time_reference"); return {"observation_id":p.get("observation_id"),"prediction_id":p.get("prediction_id"),"residual":_num(a)-_num(b) if isinstance(a,(int,float)) and isinstance(b,(int,float)) and context_ok else None,"context_compatible":context_ok,"unit":obs.get("unit"),"model_validation":"not established"}

    # Revision and memory operations preserve all original records.
    if op in {"revision.conflicts.find","revision.context.differentiate","revision.impact.graph"}:
        if op=="revision.conflicts.find":
            sid=p.get("subject_id"); predicate=p.get("predicate"); rows=ctx.store.db.execute("SELECT id,payload FROM nodes WHERE kind IN ('assertion','semantic_proposition','knowledge') ORDER BY updated_at DESC LIMIT 10000").fetchall(); claims=[]
            for r in rows:
                x=json.loads(r[1])
                if x.get("subject_id")==sid and x.get("predicate")==predicate: claims.append(x)
            pairs=[]
            for i,a in enumerate(claims):
                for b in claims[i+1:]:
                    if a.get("object_value")!=b.get("object_value"): pairs.append({"left_id":a.get("id"),"right_id":b.get("id"),"values":[a.get("object_value"),b.get("object_value")],"same_context":a.get("context")==b.get("context"),"resolution":"not_attempted"})
            return {"pairs":pairs[:1000],"candidate_scope":"indexed subject/predicate retrieval; max 10000 recent records","complete":len(rows)<10000}
        if op=="revision.context.differentiate":
            a=p.get("left",{}); b=p.get("right",{}); fields=("domain","valid_time","period","conditions","unit","reference_system"); return {"differences":{k:{"left":a.get(k),"right":b.get(k)} for k in fields if a.get(k)!=b.get(k)},"same_claim_value":a.get("object_value")==b.get("object_value"),"conflict_status":"contextual_difference" if any(a.get(k)!=b.get(k) for k in fields) else "same_context_value_difference","automatic_resolution":False}
        rid=p.get("record_id"); result=_bfs(ctx,rid,None,max_depth=p.get("depth",3),max_expansions=1000,page_size=200,collect=1000); ids={rid}
        for path in result["paths"]:
            ids.update(path["nodes"])
        return {"record_id":rid,"potentially_affected_ids":sorted(ids),"search_complete":result["complete"],"rewrite_performed":False}
    if op=="memory.subgraph.reconstruct.paged":
        seeds=_arr(p,"record_ids",100); depth=max(0,min(int(p.get("depth",2)),8)); max_nodes=max(1,min(int(p.get("max_nodes",2000)),10000)); seen=set(seeds); frontier=set(seeds); edges={}; truncated=False
        for _ in range(depth):
            nxt=set()
            for n in frontier:
                es,more=_edge_facts(ctx,n,"both",min(int(p.get("page_size",200)),500)); truncated|=more
                for e in es:
                    edges[e.get("id")]=e; other=e.get("object_id") if e.get("subject_id")==n else e.get("subject_id")
                    if other and other not in seen and len(seen)<max_nodes: seen.add(other); nxt.add(other)
                    elif other and len(seen)>=max_nodes: truncated=True
            frontier=nxt
        return {"nodes":[ctx.store.get_node(x) for x in sorted(seen) if ctx.store.get_node(x)],"relations":list(edges.values()),"truncated":truncated,"snapshot_fallback_used":False}
    if op=="memory.references.resolve.batch":
        refs=_arr(p,"references",2000); out=[]
        for r in refs:
            rid=r.get("id") if isinstance(r,dict) else str(r); node=ctx.store.get_node(rid); edge=ctx.store.get_relation(rid); record=node or edge; out.append({"reference":r,"found":record is not None,"version_matches":not record or not isinstance(r,dict) or not r.get("version") or record.get("version")==r.get("version"),"record":record})
        return {"items":out,"resolved_count":sum(x["found"] for x in out)}
    if op=="memory.duplicates.exact":
        ids=_arr(p,"record_ids",2000); buckets=defaultdict(list)
        for rid in ids:
            x=ctx.store.get_node(rid) or ctx.store.get_relation(rid)
            if x:
                content={k:v for k,v in x.items() if k not in {"id","created_at","updated_at"}}; buckets[_hash(content)].append(rid)
        return {"exact_duplicate_groups":[v for v in buckets.values() if len(v)>1],"semantic_variants_merged":False}
    if op=="memory.summary.reconstruct":
        summary=p.get("summary",{}); sources=[]
        for rid in summary.get("source_ids",[]):
            node=ctx.store.get_node(rid) or ctx.store.get_relation(rid)
            if node:sources.append(node)
        requested=_arr(p,"fields",500); values={}; missing=[]
        for f in requested:
            found=[_get(x,f) for x in sources if _get(x,f) is not None]
            if found: values[f]=found
            else: missing.append(f)
        return {"reconstructed_fields":values,"missing_fields":missing,"source_record_count":len(sources),"reconstruction_complete":bool(requested) and not missing,"snapshot_fallback_used":False}
    if op=="memory.experience.reactivate":
        rid=p.get("record_id"); rec=ctx.store.get_node(rid); return {"record_id":rid,"found":rec is not None,"reuse_candidate":bool(rec),"record":rec,"replay_performed":False}

    # Consumer capabilities use the same registry and runtime composition.
    if op=="api.capabilities.by_inputs":
        available=set(p.get("available_inputs",[])); fam=p.get("family"); descriptors=registry.descriptors(); matches=[]
        for d in descriptors:
            if fam and not d.get("name","").startswith(str(fam).casefold()): continue
            missing=sorted(set(d.get("inputs",[]))-available)
            if not missing: matches.append({"name":d["name"],"description":d.get("description"),"outputs":d.get("outputs",[])})
        return {"capabilities":matches,"total_registered":len(descriptors),"availability_is_policy":False}
    if op=="api.composition.execute":
        values=dict(p.get("values",{})); trace=[]; failed=False
        for i,step in enumerate(_arr(p,"steps",100)):
            cap=step.get("capability"); desc=next((x for x in registry.descriptors() if x["name"]==cap),None)
            if desc is None: trace.append({"step":i,"capability":cap,"status":"BLOCKED_UNREGISTERED"}); failed=True; break
            params={}
            for dest,ref in step.get("bindings",{}).items(): params[dest]=_get(values,ref) if isinstance(ref,str) else ref
            params.update(step.get("parameters",{}))
            try: result=registry.invoke(cap,ctx,params)
            except (KeyError,ValueError,TypeError) as e: trace.append({"step":i,"capability":cap,"status":"FAILED_CONTRACT","error":str(e)}); failed=True; break
            save=step.get("save_as",f"step_{i}"); values[save]=result; trace.append({"step":i,"capability":cap,"status":"EXECUTED","save_as":save,"result_hash":_hash(result)})
            cond=step.get("requires_result")
            if cond:
                source=values.get(cond.get("from"),{}); actual=_get(source,cond.get("path",""))
                if actual!=cond.get("equals"): trace[-1]["status"]="RESULT_CONDITION_BLOCKED"; failed=True; break
        receipt={"id":stable_identifier("uwg.v036.composition",_hash({"steps":p.get("steps"),"time":utc_now()})),"kind":"composition_receipt","steps":trace,"status":"PARTIAL" if failed else "EXECUTED","created_at":utc_now()}; ctx.store.put_node(receipt,"composition_receipt")
        return {"status":receipt["status"],"values":values,"trace":trace,"receipt_id":receipt["id"],"authority_changed":False}
    if op=="api.composition.resume":
        rid=p.get("receipt_id"); row=ctx.store.get_node(rid); if_not=row is None
        if if_not:return {"status":"NOT_FOUND","receipt_id":rid}
        return {"status":"RESUMABLE_CANDIDATE" if row.get("status")=="PARTIAL" else "ALREADY_COMPLETE","receipt":row,"replay_requires_explicit_step_list":True}
    if op=="api.representation.composite.export":
        ids=_arr(p,"record_ids",500); depth=max(0,min(int(p.get("depth",1)),5)); graph=registry.invoke("memory.subgraph.reconstruct.paged_v036",ctx,{"record_ids":ids,"depth":depth,"max_nodes":p.get("max_nodes",2000)})
        prov=[]
        for n in graph["nodes"]:
            for x in n.get("provenance_ids",[])+n.get("evidence_ids",[]): prov.append({"record_id":n.get("id"),"reference_id":x,"found":ctx.store.get_node(x) is not None})
        return {"graph":graph,"provenance":prov,"format":"UWG-typed-subgraph-v1","records_exported":len(graph["nodes"]),"truncated":graph["truncated"]}
    raise KeyError(f"unimplemented V0.36 operation: {op}")


def install_universal_traversal_v036(engine,registry):
    existing={x["name"] for x in registry.descriptors()}; contracts={
        "F01/F02":(["source/domain records","schema or contract","explicit mappings and constraints"],["interpreted data","validation findings","version-safe migration preview"]),
        "F03/F05":(["document text or persisted concept/knowledge ID","typed context","bounded relation limit"],["conceptual decomposition","definition/synthesis","source-linked graph results"]),
        "F06/F14":(["graph IDs","indexed filters","cursor and explicit search budget"],["paged relations","bounded route","completeness and budget status"]),
        "F07/F08":(["persisted phenomenon ID or typed states","explicit transform parameters","reference frame"],["decomposition","state comparison","transformed representation and losses"]),
        "F04/F09/F10":(["representation records","explicit dimensions, coordinate frame or hierarchy IDs"],["correspondence","multiscale navigation","compatible projection"]),
        "F11/F12":(["entity/territory ID or typed intervals and geometries","time and space references"],["chronology","spatial-temporal relation","uncertainty and compatibility"]),
        "F13/F15":(["method/model/observation IDs","explicit available context and units"],["applicability","measurement and calculation comparison","limits"]),
        "F16/F17":(["versioned record IDs","source links and bounded reconstruction request"],["conflict/revision candidates","reconstructed graph","reuse receipt"]),
        "F18":(["producer and consumer contracts","registered capability IDs","explicit typed bindings"],["discovery","composition receipt","composite export"]),
    }
    for family,key,description in SPECS:
        name=f"{key}_v036"
        if name in existing: raise ValueError(f"duplicate capability {name}")
        def handler(ctx,payload,_op=key):
            if not isinstance(payload,dict): raise ValueError("capability input must be an object")
            return _run(_op,ctx,payload,registry)
        ins,outs=contracts[family]
        registry.register(CapabilityDescriptor(name=name,version="0.36",description=description,inputs=ins,outputs=outs),handler)
