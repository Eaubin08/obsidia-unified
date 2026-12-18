"""V0.39 convergence operators for UWG's four forms of knowledge.

New handlers share the existing runtime and SQLite graph. Local-source
operations never fetch implicitly; graph conclusions preserve their declared
scope; relation proposals require explicit endpoints and provenance.
"""
from __future__ import annotations

import csv
import hashlib
import io
import json
import math
import re
from collections import defaultdict, deque
from typing import Any

from .contracts import CapabilityDescriptor, stable_identifier, utc_now
from .advanced_expansion_v037 import _list, _record_relation, _other, _num
from .universal_deepening_v038 import _facts, _walk_records
from .v039_operation_contracts import OPERATION_FIELD_CONTRACTS


_GROUPS={
"F01":[
 ("source.cache.by_domain","Retrieve locally cached source records and linked knowledge by declared domain; no network access."),
 ("source.links.resolve.bundle","Reconstruct source, evidence, knowledge, and locator links from persisted graph relations."),
 ("source.format.detect.structured","Detect structured content format from supplied bytes or declared media type without interpreting its meaning."),
 ("source.reuse.license.assess","Assess recorded consultation and reuse conditions separately; unknown terms never grant permission."),
 ("source.knowledge.bundle.build","Build a provenance-bearing reusable bundle from a persisted source and its linked records."),
],
"F02":[
 ("domain.records.classify.dynamic","Classify records against a domain schema while preserving unknown properties and membership candidates."),
 ("domain.extension.reconcile.candidate","Reconcile a proposed domain extension with an existing schema and return conflicts and a versioned candidate."),
 ("domain.constraints.evaluate.records","Evaluate declared domain constraints against records and preserve unknown conditions."),
],
"F03":[
 ("document.citations.resolve.local","Resolve explicit cited record IDs against the shared graph and report unresolved references."),
 ("document.claim.graph.candidates","Build candidate claim nodes and support links from explicit claim/evidence inputs."),
 ("document.synthesis.compose.structured","Compose a section-aware synthesis from explicit claims, methods, conditions, and open questions."),
],
"F04":[
 ("image.metadata.inspect.bytes","Read image format, dimensions, and color mode from supplied bytes using a local image library."),
 ("image.region.validate.geometry","Validate supplied image-region bounds and coordinate frame without identifying depicted objects."),
 ("diagram.topology.compare","Compare supplied diagram component/link graphs using exact identifiers and edge roles."),
 ("sequence.observations.track.explicit","Track observations across frames only through stable IDs or caller-declared correspondence fields."),
],
"F05":[
 ("knowledge.world.concept.bridge","Resolve a persisted world record into linked concepts, definitions, properties, and source-backed knowledge."),
 ("concept.methods.applications.retrieve","Retrieve methods explicitly linked to a concept and their persisted application records."),
 ("concept.phenomena.retrieve","Retrieve phenomena linked to a concept through explicit relations and preserve relation provenance."),
 ("concept.deepening.path.plan","Plan further concept research from its missing aspects, linked methods, source paths, and evidence."),
 ("concept.definitions.qualify.context","Qualify a definition by persisted domain, period, language, conditions, and evidence."),
],
"F06":[
 ("relation.candidate.construct.evidence","Construct a persisted candidate relation only from explicit endpoints, predicate, and resolvable evidence."),
 ("relation.provenance.resolve.graph","Resolve relation provenance IDs to their source and evidence records, retaining missing IDs."),
 ("relation.chain.compose.typed","Compose an ordered relation chain when endpoints and declared composition rules agree."),
 ("relation.conflicts.retrieve.contextual","Retrieve conflicting relation candidates under a matching explicit context and validity interval."),
 ("relation.scope.compare.records","Compare relation scope across domain, time, place, conditions, and epistemic status."),
],
"F07":[
 ("phenomenon.fourform.reconstruct","Reconstruct a phenomenon's linked concepts, methods, sources, states, and representations."),
 ("state.observations.reconstruct.persisted","Build candidate state variables from persisted quantitative observations and relation provenance."),
 ("system.interactions.graph.reconstruct","Build a bounded interaction/dependency graph from explicit persisted system relations."),
 ("model.structure.inspect.persisted","Inspect persisted model equations, variables, assumptions, conditions, and execution classification."),
 ("transformation.sequence.reconstruct.persisted","Reconstruct an explicitly linked transformation sequence with temporal and provenance boundaries."),
],
"F08":[
 ("representation.text.to.graph.candidates","Transform supplied text claim spans into a candidate graph while preserving offsets and epistemic status."),
 ("representation.graph.to.symbolic.structure","Project a typed graph into a symbolic structure from explicit node and relation mappings."),
 ("representation.cross.compare.persisted","Compare persisted representations of a shared record and expose exact correspondences and losses."),
 ("representation.transform.receipt.persist","Persist a transform receipt with source, output, invariants, losses, and reversibility assessment."),
 ("representation.invariants.verify.exact","Verify caller-declared candidate invariants across original and transformed representations."),
],
"F09":[
 ("multiscale.exploration.stage.persisted","Persist a resumable multiscale graph exploration with frontier, cursor, depth, and budget."),
 ("multiscale.exploration.resume.persisted","Continue a persisted multiscale exploration from its active keyset cursor and frontier."),
 ("multiscale.leaves.resolve.canonical","Resolve terminal members of a persisted hierarchy with explicit completeness boundaries."),
 ("multiscale.structures.overlap.persisted","Compare persisted hierarchical memberships and return exact shared and divergent branches."),
],
"F10":[
 ("cloud.persisted.project.typed","Project persisted point records onto declared compatible dimensions and retain excluded axes."),
 ("cloud.profiles.compare.multidomain","Compare point profiles over explicitly shared compatible dimensions without semantic equivalence claims."),
 ("cloud.dimension.distance.strict","Compute distance only for shared numeric dimensions, units, and reference systems."),
 ("cloud.outlier.explain.fields","Explain a candidate outlier by its declared coordinates and peer-range differences."),
],
"F11":[
 ("timeline.entity.state.reconstruct","Reconstruct an entity's dated states from persisted temporal claims and observations."),
 ("timeline.concept.version.path","Reconstruct dated concept/model revisions from explicit version and predecessor links."),
 ("timeline.parallel.events.compare","Compare two event sequences by interval overlap and shared references without causal inference."),
 ("timeline.chronology.gaps.identify","Identify uncovered intervals inside a declared chronology range and time scale."),
],
"F12":[
 ("space.relations.path.reconstruct","Reconstruct persisted containment and adjacency paths between declared regions."),
 ("space.containment.resolve.hierarchy","Resolve region containment ancestors and descendants from explicit spatial relations."),
 ("space.trajectory.resume.persisted","Resume a persisted trajectory scan from its keyset cursor and time/frame filters."),
 ("space.reference.compatibility.assess","Assess coordinate-reference compatibility from explicit coordinate systems and units."),
],
"F13":[
 ("method.preconditions.resolve.graph","Resolve method preconditions, instruments, domains, and evidence from persisted relations."),
 ("method.transfer.compare.contexts","Compare method application and target contexts; transfer remains conditional until all required conditions match."),
 ("method.contracts.compatibility.check","Check input/output contracts for composable method operations and report unmatched fields."),
 ("method.experience.retrieve.applications","Retrieve persisted method experiences with conditions, outcomes, and limitations."),
],
"F14":[
 ("path.exploration.stage.persisted","Persist a resumable keyset graph search with frontier, active node, cursor, and limits."),
 ("path.exploration.resume.persisted","Continue a graph search from its saved cursor and return only newly discovered paths and nodes."),
 ("path.open.dependencies.resolve.graph","Resolve open path dependencies against available records and identify missing source or method links."),
 ("path.knowledge.accessible.resolve","Resolve knowledge records reachable from a path and the methods declared necessary to exploit them."),
],
"F15":[
 ("science.symbolic.system.solve.bounded","Solve a bounded explicit linear symbolic system with local SymPy and return unresolved symbols."),
 ("science.expression.evaluate.typed","Evaluate an allowlisted expression from explicit finite typed values and declared output units."),
 ("science.model.conditions.assess.persisted","Assess model application conditions against persisted observations and caller-supplied context."),
 ("science.measurement.series.align.context","Align measurement series only on compatible time, unit, reference, and conditions."),
 ("science.calculations.compare.provenance","Compare calculation records by expression, inputs, units, engine, and source lineage."),
 ("science.residuals.qualify.limits","Qualify residuals by alignment, domain, uncertainty, sample count, and non-validation limits."),
],
"F16":[
 ("knowledge.relation.gaps.identify.forms","Identify missing relation types needed to connect world, concept, method, and path records."),
 ("knowledge.relation.gap.plan.sources","Plan source and method retrieval for relation gaps without asserting the missing relation."),
 ("relation.candidate.reintegrate.reviewed","Reintegrate a candidate relation only after explicit review state and resolvable provenance are supplied."),
 ("knowledge.source.corroboration.resolve.lineage","Resolve independent-origin lineage for supporting sources without counting derivative records twice."),
 ("revision.dependencies.reconstruct.impact","Reconstruct directly affected relations and representations for a conditional revision candidate."),
],
"F17":[
 ("knowledge.canonical.subgraph.rebuild.paged","Rebuild a typed subgraph from canonical records using all successive indexed pages within a declared budget."),
 ("knowledge.condensation.reconstruct.references","Reconstruct a condensed representation only from its listed canonical references and report losses."),
 ("knowledge.provenance.trace.transitive","Trace source/evidence lineage through persisted derivation links with cycle and budget reporting."),
 ("knowledge.losses.propagate.transforms","Propagate known representation losses through a declared sequence of transforms."),
 ("knowledge.chain.reactivate.persisted","Reactivate an incomplete knowledge chain from persisted intermediate records and unresolved dependencies."),
],
"F18":[
 ("knowledge.forms.explore.composed","Traverse world, concept, method, and path forms for one persisted record and report substantive content."),
 ("composite.world.to.method","Compose world record retrieval, concept links, and applicable methods with conditions and evidence."),
 ("composite.concept.to.paths","Compose concept structure, missing aspects, source paths, and methods for deepening."),
 ("composite.method.to.world","Compose a method with its phenomena, observations, domains, and source-backed applications."),
 ("composite.path.to.knowledge","Compose a persisted path with reachable knowledge, evidence, and exploitation methods."),
 ("composite.document.lifecycle","Compose supplied document segmentation, claim candidates, citation resolution, synthesis, and inverse references."),
 ("composite.domain.unknown.exercise.deep","Exercise an unanticipated domain through schema, properties, relations, concepts, methods, and representations."),
 ("interface.contract.compatibility.typed","Check operation input/output compatibility by declared contract fields without executing side effects."),
 ("interface.result.export.typed","Export a bounded typed result and provenance links in a consumer-neutral structure."),
],
}
FAMILY_NAMES={f:f for f in _GROUPS}
SPECS=[(f,k,d) for f,items in _GROUPS.items() for k,d in items]
if len(SPECS)!=84 or len({k for _,k,_ in SPECS})!=84: raise RuntimeError("V0.39 requires 84 distinct operation responsibilities")


def _facts(ctx,rid,limit=4000,predicates=None,direction="both"):
    out=[]; cursor=None; budget=max(1,min(int(limit),10000)); page_size=min(500,budget); pages=0
    while len(out)<budget and pages<40:
        page=ctx.store.edge_page(participant_id=str(rid),direction=direction,cursor=cursor,limit=min(page_size,budget-len(out)))
        rows=page["items"]
        if predicates is None: out.extend(rows)
        else: out.extend(e for e in rows if e.get("predicate") in predicates)
        pages+=1
        if not page["has_more"]: return out,False
        cursor=page.get("next_cursor")
        if not cursor: return out,True
    return out,True


def _record_relation(e):
    return {k:e.get(k) for k in ("id","subject_id","object_id","predicate","semantic","temporal","spatial","epistemic_status","provenance_ids","evidence_ids")}


def _status(result,missing=None,complete=False,blocked=False):
    missing=missing or []
    result["execution_status"]="EXECUTED" if not blocked else "BLOCKED"
    result["business_status"]="BLOCKED" if blocked else "BUSINESS_RESULT_COMPLETE" if complete and not missing else "PREREQUISITES_MISSING" if missing else "PARTIAL_RESULT"
    result["missing_parts"]=missing
    return result


def _get_node(ctx,rid): return ctx.store.get_node(str(rid)) if rid else None


def _put(ctx,kind,row,namespace):
    data=dict(row); data.setdefault("id",stable_identifier(namespace,json.dumps(data,sort_keys=True,default=str))); data.setdefault("created_at",utc_now()); ctx.store.put_node(data,kind); return data


def _bridge(ctx,rid,limit=1500):
    node=_get_node(ctx,rid)
    if not node: return {"record":None,"forms":{},"missing_forms":["world_record","conceptual_knowledge","methodological_knowledge","knowledge_paths"],"truncated":False}
    edges,truncated=_facts(ctx,rid,limit)
    ids=list(dict.fromkeys([_other(e,rid) for e in edges if _other(e,rid)])); related={x:_get_node(ctx,x) for x in ids}
    forms={"world_record":{"record":node,"relations":[_record_relation(e) for e in edges]},"conceptual_knowledge":[],"methodological_knowledge":[],"knowledge_paths":[],"sources_and_evidence":[]}
    for rid2,record in related.items():
        kind=ctx.store.node_kind(rid2)
        item={"record":record,"relation":next((_record_relation(e) for e in edges if _other(e,rid)==rid2),None)}
        if kind in {"concept","knowledge","knowledge_summary","explanatory_model","scientific_model","mathematical_expression"} or (record and record.get("definition")): forms["conceptual_knowledge"].append(item)
        if kind in {"method","method_experience","cognitive_method_experience"}: forms["methodological_knowledge"].append(item)
        if kind in {"source","evidence","exploration_path","PathMemoryRecord","dynamic_path_candidate"}: forms["knowledge_paths"].append(item)
        if kind in {"source","evidence"}: forms["sources_and_evidence"].append(item)
    missing=[key for key,items in forms.items() if key!="world_record" and not items]
    return {"record":node,"forms":forms,"missing_forms":missing,"truncated":truncated,"semantic_links_inferred":False}


def _path_page(ctx,job_id,batch_pages=4):
    row=ctx.store.db.execute("SELECT payload,status FROM jobs WHERE id=?",(job_id,)).fetchone()
    if not row: return {"status":"PREREQUISITES_MISSING","job_id":job_id,"reason":"persisted search state missing"}
    state=json.loads(row[0]); frontier=deque(state.get("frontier",[])); seen=set(state.get("seen",[])); goal=state.get("goal_id"); current=state.get("current_node"); cursor=state.get("cursor"); paths=state.get("paths",[]); pages=0; found=state.get("found",False)
    max_pages=max(1,min(int(batch_pages),100)); page_size=max(1,min(int(state.get("page_size",100)),500)); max_depth=max(0,min(int(state.get("max_depth",5)),12)); depth=state.get("depth",{})
    while pages<max_pages and (current or frontier) and not found:
        if current is None:
            current=frontier.popleft()
            if current["id"]==goal:
                paths.append(current["path"]); found=True; break
            if current["depth"]>=max_depth: current=None; cursor=None; continue
        page=ctx.store.edge_page(participant_id=current["id"],direction=state.get("direction","both"),cursor=cursor,limit=page_size,predicate=state.get("predicate"))
        pages+=1
        for edge in page["items"]:
            nxt=_other(edge,current["id"])
            if not nxt or nxt in seen: continue
            seen.add(nxt); depth[nxt]=current["depth"]+1
            path={"nodes":[*current["path"]["nodes"],nxt],"relations":[*current["path"]["relations"],_record_relation(edge)]}
            if nxt==goal: paths.append(path); found=True; break
            frontier.append({"id":nxt,"depth":current["depth"]+1,"path":path})
        if found: break
        if page["has_more"]: cursor=page.get("next_cursor")
        else: current=None; cursor=None
    if found: current=None; cursor=None
    state.update({"frontier":list(frontier),"seen":sorted(seen),"current_node":current,"cursor":cursor,"paths":paths,"depth":depth,"found":found,"pages_total":int(state.get("pages_total",0))+pages})
    done=found or (not frontier and current is None)
    ctx.store.save_job(job_id,"completed" if done else "paused",state)
    return {"job_id":job_id,"paths":paths,"new_pages":pages,"pages_total":state["pages_total"],"frontier_count":len(frontier),"cursor":cursor,"complete_within_declared_scope":done,"status":"FOUND" if found else "NO_PATH_WITHIN_DECLARED_SCOPE" if done else "PARTIAL_RESULT","absolute_absence_proven":False,"resumable":not done}


def _run(op,ctx,p,registry):
    # F01 source and path knowledge.
    if op=="source.cache.by_domain":
        domain=str(p.get("domain","")); rows=ctx.store.search(domain,limit=max(1,min(int(p.get("limit",100)),500)),kinds=["source","evidence","knowledge","knowledge_summary"]) if domain else []
        matches=[x for x in rows if x.get("domain")==domain or domain in x.get("domains",[]) or x.get("semantic",{}).get("domain")==domain]
        return {"records":matches,"domain":domain,"network_requested":False,"search_scope":"local index and exact domain match"}
    if op=="source.links.resolve.bundle":
        rid=p.get("source_id"); facts,trunc=_facts(ctx,rid,p.get("limit",3000)) if rid else ([],False)
        links=[_record_relation(e) for e in facts if e.get("predicate") in {"SOURCE_FOR","EVIDENCE_FOR","DERIVED_FROM","HAS_SOURCE","CITES","SUPPORTS"}]
        records={}
        for e in links:
            for endpoint in (e.get("subject_id"),e.get("object_id")):
                if endpoint: records[endpoint]=_get_node(ctx,endpoint)
        return {"source":_get_node(ctx,rid),"links":links,"linked_records":records,"truncated":trunc,"provenance_inferred":False}
    if op=="source.format.detect.structured":
        raw=p.get("content",b""); raw=raw.encode() if isinstance(raw,str) else bytes(raw) if isinstance(raw,(bytes,bytearray)) else b""; head=raw[:4096].lstrip(); declared=str(p.get("media_type","")).lower(); fmt="unknown"
        if declared: fmt=next((x for x,terms in {"json":("json",),"xml":("xml",),"html":("html",),"csv":("csv","comma-separated"),"tsv":("tab-separated",),"rdf":("rdf","turtle","n-triples")}.items() if any(t in declared for t in terms)),"unknown")
        if fmt=="unknown" and head:
            if head[:1] in (b"{",b"["):
                try: json.loads(head.decode("utf-8")); fmt="json"
                except Exception: pass
            if fmt=="unknown" and (head.startswith(b"<?xml") or re.match(rb"<([A-Za-z][\w:-]*)(\s|>)",head)): fmt="xml-or-html"
            if fmt=="unknown" and b"\t" in head and b"," not in head: fmt="tsv-candidate"
            if fmt=="unknown" and b"," in head: fmt="csv-candidate"
        return {"format":fmt,"declared_media_type":declared or None,"bytes_inspected":len(raw),"semantic_interpretation_performed":False}
    if op=="source.reuse.license.assess":
        source=p.get("source") or _get_node(ctx,p.get("source_id")); access=(source or {}).get("access_conditions",{}); terms=(access.get("reuse_allowed") if isinstance(access,dict) else None)
        if terms is True: status="AUTHORIZED_BY_RECORDED_POLICY"
        elif terms is False: status="RESTRICTED"
        elif p.get("explicit_permission") is True: status="AUTHORIZED_BY_EXPLICIT_CALLER_PERMISSION"
        else: status="PREREQUISITES_MISSING"
        return {"source_id":(source or {}).get("id"),"consultation_status":(source or {}).get("status"),"reuse_status":status,"license":(source or {}).get("license"),"conditions":access,"permission_inferred":False}
    if op=="source.knowledge.bundle.build":
        base=_run("source.links.resolve.bundle",ctx,p,registry); ids=list(base["linked_records"]); rows=[base["linked_records"][x] for x in ids if base["linked_records"][x]]; return {"bundle":{"source":base["source"],"linked_records":rows,"relations":base["links"]},"record_count":len(rows),"truncated":base["truncated"],"reuse_status":_run("source.reuse.license.assess",ctx,{"source":base["source"],"explicit_permission":p.get("explicit_permission")},registry).get("reuse_status")}

    # F02 dynamically versioned domain structures.
    if op.startswith("domain."):
        if op=="domain.contract.persist.candidate":
            schema=dict(p.get("schema",{})); domain=str(p.get("domain",schema.get("domain",""))); version=str(p.get("version",schema.get("version","candidate")))
            if not domain: return _status({"domain":domain},["domain"])
            prior=ctx.store.search(domain,limit=100,kinds=["domain_schema_v039"]); schema.update({"id":stable_identifier("uwg-v039-domain-schema",domain,version),"domain":domain,"version":version,"previous_schema_ids":[x["id"] for x in prior],"status":"candidate","provenance_ids":p.get("provenance_ids",[])})
            ctx.store.put_node(schema,"domain_schema_v039"); return {"schema_id":schema["id"],"domain":domain,"version":version,"previous_versions":schema["previous_schema_ids"],"persisted_candidate":True,"semantic_review_required":True}
        if op=="domain.contract.retrieve.versioned":
            domain=str(p.get("domain","")); version=p.get("version"); rows=ctx.store.search(domain,limit=max(1,min(int(p.get("limit",200)),500)),kinds=["domain_schema_v039","domain_schema_v032"]); matches=[x for x in rows if x.get("domain")==domain and (version is None or x.get("version")==version)]; return {"schemas":matches,"selected":matches[0] if matches else None,"exact_version_requested":version,"not_found_is_global_claim":False}
        if op=="domain.records.classify.dynamic":
            schema=p.get("schema",{}); props=schema.get("properties",{}); required=set(schema.get("required",[])); out=[]
            for rec in _list(p,"records",2000):
                present=set(rec); recognized=present&set(props); missing=sorted(required-present); unknown=sorted(present-set(props)); out.append({"record_id":rec.get("id"),"recognized_fields":sorted(recognized),"unknown_fields":unknown,"missing_required":missing,"classification":"compatible_candidate" if not missing else "partial_candidate","source_record_mutated":False})
            return {"items":out,"domain":schema.get("domain"),"schema_version":schema.get("version"),"unknowns_preserved":True}
        if op=="domain.extension.reconcile.candidate":
            base=p.get("schema",{}); ext=p.get("extension",{}); bp=base.get("properties",{}); ep=ext.get("properties",{}); common=set(bp)&set(ep); changed={k:[bp[k],ep[k]] for k in common if bp[k]!=ep[k]}; rel0=set(base.get("relations",[])); rel1=set(ext.get("relations",[])); result={**base,"properties":{**bp,**ep},"relations":sorted(rel0|rel1),"version":p.get("version"),"previous_version":base.get("version"),"status":"candidate","provenance_ids":p.get("provenance_ids",[])}; return {"candidate_schema":result,"property_conflicts":changed,"added_relations":sorted(rel1-rel0),"removed_fields":[],"persisted":False,"semantic_merge_performed":False}
        if op=="domain.constraints.evaluate.records":
            constraints=_list(p,"constraints",500); results=[]
            for rec in _list(p,"records",2000):
                checks=[]
                for c in constraints:
                    key=c.get("field"); value=rec.get(key); opx=c.get("operator"); bound=c.get("value"); known=value is not None; ok=None
                    if known:
                        if opx=="equals": ok=value==bound
                        elif opx=="in": ok=value in bound
                        elif opx=="present": ok=True
                        elif opx=="min": ok=isinstance(value,(int,float)) and value>=bound
                        elif opx=="max": ok=isinstance(value,(int,float)) and value<=bound
                    checks.append({"constraint":c,"satisfied":ok,"status":"CHECKED" if ok is not None else "UNKNOWN"})
                results.append({"record_id":rec.get("id"),"checks":checks,"all_satisfied":bool(checks) and all(x["satisfied"] is True for x in checks),"unknown_count":sum(x["satisfied"] is None for x in checks)})
            return {"records":results,"constraints_executed":True}

    # F03 documentary structures and claim candidates.
    if op=="document.sections.build.markdown":
        text=str(p.get("text","")); matches=list(re.finditer(r"(?m)^(#{1,6})\s+(.+?)\s*$",text)); sections=[]
        for i,m in enumerate(matches): sections.append({"id":f"section-{i}","title":m.group(2),"level":len(m.group(1)),"start":m.start(),"end":matches[i+1].start() if i+1<len(matches) else len(text),"parent_section":next((f"section-{j}" for j in range(i-1,-1,-1) if len(matches[j].group(1))<len(m.group(1))),None)})
        return {"sections":sections,"source_length":len(text),"offsets_preserved":True,"content_consumed":bool(text)}
    if op=="document.claims.extract.candidates":
        text=str(p.get("text","")); rows=[]
        for m in re.finditer(r"[^.!?\n]+[.!?]?",text):
            s=m.group().strip()
            if not s or s.startswith("#"): continue
            neg=bool(re.search(r"\b(no|not|never|neither|aucun|aucune|pas|jamais)\b",s,re.I)); rows.append({"text":s,"start":m.start()+len(m.group())-len(m.group().lstrip()),"end":m.start()+len(m.group().rstrip()),"negation_candidate":neg,"epistemic_status":"extracted_candidate","truth_verified":False})
            if len(rows)>=max(1,min(int(p.get("limit",500)),2000)): break
        return {"claims":rows,"source_id":p.get("source_id"),"extraction_method":"sentence segmentation and negation cue detection","corroboration_performed":False}
    if op=="document.citations.resolve.local":
        refs=list(dict.fromkeys(_list(p,"references",1000))); return {"references":[{"reference":r,"record":_get_node(ctx,r),"resolved":_get_node(ctx,r) is not None} for r in refs],"unresolved":[r for r in refs if not _get_node(ctx,r)],"network_requested":False}
    if op=="document.claim.graph.candidates":
        rows=_list(p,"claims",1000); created=[]
        for i,c in enumerate(rows):
            claim=dict(c); claim.setdefault("id",stable_identifier("uwg-v039-document-claim",p.get("source_id"),i,claim.get("text"))); claim.update({"record_type":"document_claim_candidate","source_id":p.get("source_id"),"epistemic_status":"candidate","truth_verified":False}); ctx.store.put_node(claim,"document_claim_candidate"); created.append(claim["id"])
            evid=c.get("evidence_id")
            if evid and _get_node(ctx,evid): ctx.store.put_edge({"id":stable_identifier("uwg-v039-claim-evidence",claim["id"],evid),"subject_id":claim["id"],"object_id":evid,"predicate":"SUPPORTED_BY_CANDIDATE_EVIDENCE","epistemic_status":"candidate","provenance_ids":[p.get("source_id")] if p.get("source_id") else []})
        return {"claim_ids":created,"claims_created":len(created),"evidence_links_created":sum(bool(c.get("evidence_id") and _get_node(ctx,c.get("evidence_id"))) for c in rows),"promoted_to_assertion":False}
    if op=="document.synthesis.compose.structured":
        claims=_list(p,"claims",1000); methods=_list(p,"methods",300); conditions=_list(p,"conditions",500); questions=_list(p,"open_questions",500); sections=defaultdict(list)
        for c in claims: sections[c.get("section_id","unlocated")].append(c)
        return {"synthesis":{"title":p.get("title"),"section_claims":dict(sections),"methods":methods,"conditions":conditions,"open_questions":questions},"claim_count":len(claims),"passage_concatenation":False,"unconsulted_content_included":False,"loss_report":{"source_claims":len(claims),"included_claims":len(claims)}}

    # F04 observed multimodal structures; no model-based recognition is claimed.
    if op=="image.metadata.inspect.bytes":
        raw=p.get("image_bytes",b""); raw=raw.encode() if isinstance(raw,str) else bytes(raw) if isinstance(raw,(bytes,bytearray)) else b""
        try:
            from PIL import Image
            im=Image.open(io.BytesIO(raw)); result={"format":im.format,"width":im.width,"height":im.height,"mode":im.mode,"metadata_keys":sorted(str(k) for k in im.info)}; status="EXECUTED"
        except Exception as exc: result={"error_type":type(exc).__name__,"dimensions":None}; status="BLOCKED"
        return {**result,"status":status,"bytes_inspected":len(raw),"object_recognition_performed":False}
    if op=="image.region.validate.geometry":
        w=_num(p.get("image_width")); h=_num(p.get("image_height")); regions=_list(p,"regions",5000); out=[]
        for r in regions:
            x1,y1,x2,y2=[_num(r.get(k)) for k in ("x1","y1","x2","y2")]; ok=0<=x1<=x2<=w and 0<=y1<=y2<=h; out.append({"region_id":r.get("id"),"valid":ok,"area":(x2-x1)*(y2-y1) if ok else None,"frame":p.get("coordinate_frame","pixel origin top-left")})
        return {"regions":out,"all_valid":all(x["valid"] for x in out),"recognition_claimed":False}
    if op=="diagram.topology.compare":
        def canon(g): return {(str(e.get("source")),str(e.get("role")),str(e.get("target"))) for e in _list(g,"edges",20000)}
        a,b=p.get("left",{}),p.get("right",{}); ea,eb=canon(a),canon(b); nodesa=set(a.get("nodes",[])); nodesb=set(b.get("nodes",[])); return {"shared_edges":sorted(ea&eb),"left_only_edges":sorted(ea-eb),"right_only_edges":sorted(eb-ea),"shared_nodes":sorted(nodesa&nodesb),"topological_equivalence":ea==eb and nodesa==nodesb,"semantic_equivalence_inferred":False}
    if op=="sequence.observations.track.explicit":
        frames=_list(p,"frames",1000); key=str(p.get("correspondence_field","object_id")); tracks=defaultdict(list); unmatched=[]
        for frame in frames:
            for obs in _list(frame,"observations",10000):
                oid=obs.get(key)
                if oid is None: unmatched.append({"frame":frame.get("time"),"observation":obs}); continue
                tracks[str(oid)].append({"time":frame.get("time"),"observation":obs})
        return {"tracks":dict(tracks),"unmatched":unmatched,"identity_basis":key,"motion_inferred":False}

    # F05 concept/world/method/path bridges.
    if op=="knowledge.world.concept.bridge": return _bridge(ctx,p.get("record_id"),p.get("edge_limit",2000))
    if op in {"concept.methods.applications.retrieve","concept.phenomena.retrieve","concept.deepening.path.plan","concept.definitions.qualify.context"}:
        rid=p.get("concept_id"); rec=_get_node(ctx,rid); edges,trunc=_facts(ctx,rid,p.get("edge_limit",3000)) if rid else ([],False)
        if op=="concept.methods.applications.retrieve":
            ids={_other(e,rid) for e in edges if e.get("predicate") in {"METHOD_APPLIES_TO","USES_METHOD","HAS_METHOD","DOCUMENTED_BY_METHOD"}}; methods=[{"record":_get_node(ctx,x),"relations":[_record_relation(e) for e in edges if _other(e,rid)==x]} for x in ids if _get_node(ctx,x) and ctx.store.node_kind(x) in {"method","cognitive_method_experience","method_experience"}]; return {"concept":rec,"methods":methods,"truncated":trunc}
        if op=="concept.phenomena.retrieve":
            ids={_other(e,rid) for e in edges if e.get("predicate") in {"EXPLAINS","MANIFESTS_AS","INSTANCE_OF_PHENOMENON","RELATES_TO_PHENOMENON"}}; return {"concept":rec,"phenomena":[{"record":_get_node(ctx,x),"relation":_record_relation(e)} for e in ids for e in edges if _other(e,rid)==x and _get_node(ctx,x)],"truncated":trunc,"relation_inferred":False}
        if op=="concept.deepening.path.plan":
            missing=_list(p,"missing_aspects",100); methods=registry.invoke("method.applicable.search_v037",ctx,{"objective":(rec or {}).get("label",rid or ""),"limit":50}) if rec else {"methods":[]}; sources=registry.invoke("source.cached.search_v038",ctx,{"query":(rec or {}).get("label",rid or ""),"limit":50}); return {"concept_id":rid,"missing_aspects":missing,"candidate_methods":methods.get("methods",[]),"cached_sources":sources.get("cached_records",[]),"acquisition_started":False,"plan_status":"PARTIAL_RESULT" if rec else "PREREQUISITES_MISSING"}
        return {"concept":rec,"definitions":[_record_relation(e) for e in edges if e.get("predicate") in {"DEFINES","HAS_DEFINITION","DEFINITION_OF"}],"context_partitions":{"domain":(rec or {}).get("domain"),"period":(rec or {}).get("period"),"language":(rec or {}).get("language"),"conditions":(rec or {}).get("conditions",[])},"evidence_ids":(rec or {}).get("evidence_ids",[]),"truncated":trunc}

    # F06 relations. Candidate creation never promotes truth.
    if op=="relation.candidate.construct.evidence":
        a=p.get("subject_id"); b=p.get("object_id"); pred=p.get("predicate"); ev=_list(p,"evidence_ids",500); src=_list(p,"source_ids",500); missing=[f"node:{x}" for x in (a,b) if not _get_node(ctx,x)]+[f"evidence:{x}" for x in ev if not _get_node(ctx,x)]+[f"source:{x}" for x in src if not _get_node(ctx,x)]
        if not a or not b or not pred: missing.extend(x for x,v in (("subject_id",a),("object_id",b),("predicate",pred)) if not v)
        edge={"id":stable_identifier("uwg-v039-relation-candidate",a,pred,b,ev,src),"subject_id":a,"object_id":b,"predicate":pred,"semantic":p.get("semantic",{}),"epistemic_status":"candidate","provenance_ids":src,"evidence_ids":ev,"context":p.get("context",{}),"compatibility_conditions":p.get("conditions",[])}
        if missing: return _status({"candidate":edge,"persisted":False},list(dict.fromkeys(missing)))
        if p.get("persist_candidate") is True: ctx.store.put_edge(edge)
        return {"candidate":edge,"persisted":p.get("persist_candidate") is True,"epistemic_status":"candidate","truth_demonstrated":False,"execution_status":"EXECUTED","business_status":"PARTIAL_RESULT","missing_parts":[]}
    if op=="relation.provenance.resolve.graph":
        relation=p.get("relation") or {}; ids=list(dict.fromkeys([*relation.get("provenance_ids",[]),*relation.get("evidence_ids",[])])); rows=[{"id":x,"record":_get_node(ctx,x),"kind":ctx.store.node_kind(x)} for x in ids]; return {"relation_id":relation.get("id"),"lineage":rows,"missing_ids":[x["id"] for x in rows if x["record"] is None],"independent_origins":None if any(x["record"] is None for x in rows) else list(dict.fromkeys((x["record"] or {}).get("origin_id",x["id"]) for x in rows))}
    if op=="relation.chain.compose.typed":
        edges=_list(p,"relations",2000); rules=p.get("composition_rules",{}); composed=[]; issues=[]
        for left,right in zip(edges,edges[1:]):
            if left.get("object_id")!=right.get("subject_id"): issues.append({"left":left.get("id"),"right":right.get("id"),"reason":"endpoint_mismatch"}); continue
            rule=rules.get(left.get("predicate"),{}).get(right.get("predicate"));
            if rule is True or isinstance(rule,str): composed.append({"start":left.get("subject_id"),"end":right.get("object_id"),"predicate":rule if isinstance(rule,str) else None,"basis_relation_ids":[left.get("id"),right.get("id")],"asserted_as_persisted_relation":False})
            else: issues.append({"left":left.get("id"),"right":right.get("id"),"reason":"composition_rule_not_declared"})
        return {"composed_paths":composed,"uncomposable_steps":issues,"transitive_edges_persisted":False}
    if op=="relation.conflicts.retrieve.contextual":
        sid=p.get("subject_id"); pred=p.get("predicate"); context=p.get("context",{}); rows=ctx.store.db.execute("SELECT payload FROM edges WHERE source=? AND predicate=? ORDER BY id LIMIT ?",(sid,pred,max(1,min(int(p.get("limit",1000)),5000)))).fetchall(); edges=[json.loads(r[0]) for r in rows]; matched=[e for e in edges if e.get("context",{})==context]; return {"relations":[_record_relation(e) for e in matched],"distinct_targets":sorted({str(e.get("object_id")) for e in matched}),"context_exact_match":True,"resolution_performed":False}
    if op=="relation.scope.compare.records":
        a,b=p.get("left",{}),p.get("right",{}); fields=("domain","temporal","spatial","conditions","epistemic_status"); return {"same_predicate":a.get("predicate")==b.get("predicate"),"same_endpoints":(a.get("subject_id"),a.get("object_id"))==(b.get("subject_id"),b.get("object_id")),"scope_differences":{k:[a.get(k),b.get(k)] for k in fields if a.get(k)!=b.get(k)},"equivalence_claimed":False}

    # F07 world phenomenon and model structure.
    if op in {"phenomenon.fourform.reconstruct","state.observations.reconstruct.persisted","system.interactions.graph.reconstruct","model.structure.inspect.persisted","transformation.sequence.reconstruct.persisted"}:
        rid=p.get("record_id",p.get("phenomenon_id",p.get("model_id"))); rec=_get_node(ctx,rid); edges,trunc=_facts(ctx,rid,p.get("edge_limit",4000)) if rid else ([],False); ids=list(dict.fromkeys([_other(e,rid) for e in edges if _other(e,rid)])); related={x:_get_node(ctx,x) for x in ids}
        if op=="phenomenon.fourform.reconstruct":
            forms=_bridge(ctx,rid,p.get("edge_limit",4000)); predsets={"constituents":{"HAS_PART","CONTAINS","COMPONENT_OF","CONSTITUENT_OF"},"interactions":{"INTERACTS_WITH","AFFECTS","MECHANISM_COMPONENT"},"conditions":{"UNDER_CONDITION","VALID_WHEN","REQUIRES_CONDITION"},"transformations":{"TRANSFORMS","TRANSITION_TO","CHANGES_TO"}}; structural={k:[_record_relation(e) for e in edges if e.get("predicate") in vals] for k,vals in predsets.items()}; models=[related[x] for x in ids if related[x] and ctx.store.node_kind(x) in {"scientific_model","explanatory_model","mathematical_expression"}]; observations=[related[x] for x in ids if related[x] and ctx.store.node_kind(x) in {"observation","measurement"}]; missing=[k for k,v in structural.items() if not v]+[k for k,v in (("models",models),("observations",observations)) if not v]+forms["missing_forms"]; return {"world_record":rec,"world_construction":structural,"conceptual_form":forms["forms"]["conceptual_knowledge"],"method_form":forms["forms"]["methodological_knowledge"],"path_form":forms["forms"]["knowledge_paths"],"models":models,"observations":observations,"missing_forms":list(dict.fromkeys(missing)),"truncated":trunc,"business_status":"PARTIAL_RESULT" if missing or trunc else "BUSINESS_RESULT_COMPLETE"}
        if op=="state.observations.reconstruct.persisted":
            obs=[related[x] for x in ids if related[x] and ctx.store.node_kind(x) in {"observation","measurement"}]; vals={}; provenance=defaultdict(list)
            for o in obs:
                key=o.get("quantity",o.get("property")); value=o.get("value",o.get("measurement"));
                if key and value is not None: vals.setdefault(key,[]).append({"value":value,"unit":o.get("unit"),"record_id":o.get("id")}); provenance[key].append(o.get("source_id",o.get("source_ids",[])))
            return {"record_id":rid,"observations":obs,"state_variables":{k:v for k,v in vals.items()},"provenance":dict(provenance),"missing_observations":not bool(obs),"unobserved_values_fabricated":False,"truncated":trunc}
        if op=="system.interactions.graph.reconstruct":
            wanted={"INTERACTS_WITH","AFFECTS","FEEDBACK_TO","DEPENDS_ON","EXCHANGES_WITH","TRANSFORMS"}; return {"system":rec,"nodes":[{"id":x,"record":related[x]} for x in ids],"interactions":[_record_relation(e) for e in edges if e.get("predicate") in wanted],"cycles_preserved":True,"truncated":trunc}
        if op=="model.structure.inspect.persisted":
            return {"model":rec,"equation":(rec or {}).get("equation",(rec or {}).get("expression")),"variables":(rec or {}).get("variables",[]),"parameters":(rec or {}).get("parameters",[]),"assumptions":(rec or {}).get("assumptions",[]),"conditions":(rec or {}).get("conditions",(rec or {}).get("condition_ids",[])),"execution_class":"calculation_model" if (rec or {}).get("executable") is True else "descriptive_or_candidate","execution_status":"EXECUTED" if rec else "PREREQUISITES_MISSING","empirical_validity_established":False}
        series=[_record_relation(e) for e in edges if e.get("predicate") in {"TRANSFORMS","TRANSITION_TO","CHANGES_TO","FOLLOWED_BY"}]; series.sort(key=lambda e:json.dumps(e.get("temporal",{}),sort_keys=True)); return {"record":rec,"sequence":series,"truncated":trunc,"causality_inferred":False}

    # F08 representations.
    if op=="document.claims.extract.candidates": return _run(op,ctx,p,registry)
    if op=="representation.text.to.graph.candidates":
        claims=p.get("claims");
        if claims is None: claims=_run("document.claims.extract.candidates",ctx,{"text":p.get("text",""),"source_id":p.get("source_id")},registry)["claims"]
        return _run("document.claim.graph.candidates",ctx,{"claims":claims,"source_id":p.get("source_id")},registry)
    if op=="representation.graph.to.symbolic.structure":
        nodes=_list(p,"nodes",5000); relations=_list(p,"relations",10000); mapping=p.get("mapping",{}); symbols=[]; unresolved=[]
        for n in nodes:
            key=n.get(mapping.get("symbol_field","label"));
            if isinstance(key,str) and key: symbols.append({"symbol":key,"record_id":n.get("id"),"type":n.get(mapping.get("type_field","kind"),"unknown")})
            else: unresolved.append(n.get("id"))
        return {"symbols":symbols,"relations":[{k:e.get(k) for k in ("subject_id","predicate","object_id")} for e in relations],"unresolved_nodes":unresolved,"mapping_is_candidate":True,"equations_inferred":False}
    if op=="representation.cross.compare.persisted":
        ids=_list(p,"record_ids",100); rows=[]
        for rid in ids:
            rec=_get_node(ctx,rid); es,trunc=_facts(ctx,rid,p.get("edge_limit",2000)) if rec else ([],False); rows.append({"id":rid,"record":rec,"representations":[_record_relation(e) for e in es if e.get("predicate") in {"HAS_REPRESENTATION","REPRESENTED_AS","PROJECTION_OF","TRANSFORMED_FROM"}],"truncated":trunc})
        return {"items":rows,"unmatched_ids":[x["id"] for x in rows if not x["record"]],"identity_merged":False}
    if op=="representation.transform.receipt.persist":
        receipt=p.get("receipt",{}); required=[k for k in ("source_id","transform_id","output") if receipt.get(k) is None]
        if required: return _status({"persisted":False},required)
        row=_put(ctx,"representation_transform_receipt_v039",{**receipt,"kind":"representation_transform_receipt_v039","invariants":receipt.get("invariants",[]),"losses":receipt.get("losses",[]),"reversibility":receipt.get("reversibility","unknown")},"uwg-v039-transform-receipt"); return {"receipt_id":row["id"],"persisted":True,"source_mutated":False,"losses":row["losses"]}
    if op=="representation.invariants.verify.exact":
        before=p.get("before",{}); after=p.get("after",{}); fields=_list(p,"invariants",1000); checks=[{"field":f,"preserved":before.get(f)==after.get(f) and f in before and f in after,"before":before.get(f),"after":after.get(f)} for f in fields]; return {"checks":checks,"all_declared_invariants_preserved":all(x["preserved"] for x in checks),"unlisted_properties_examined":False}

    # F09 resumable multiscale searches reuse the same paged path primitive.
    if op in {"multiscale.exploration.stage.persisted","multiscale.exploration.resume.persisted"}:
        if op.endswith("stage.persisted"):
            rid=p.get("root_id"); job_id=str(p.get("job_id") or stable_identifier("uwg-v039-multiscale-job",rid,p.get("predicate"))); state={"root_id":rid,"current_node":None,"cursor":None,"frontier":[{"id":rid,"depth":0,"path":{"nodes":[rid],"relations":[]}}] if rid else [],"seen":[rid] if rid else [],"paths":[],"predicate":p.get("predicate","MEMBER_OF"),"direction":p.get("direction","both"),"page_size":p.get("page_size",100),"max_depth":p.get("max_depth",8),"found":False,"pages_total":0}
            if not rid: return _status({"job_id":job_id},["root_id"])
            ctx.store.save_job(job_id,"paused",state); return {"job_id":job_id,"status":"STAGED","frontier_count":1,"cursor":None}
        return _path_page(ctx,str(p.get("job_id")),p.get("batch_pages",4))
    if op=="multiscale.leaves.resolve.canonical":
        roots=_list(p,"root_ids",100); limit=max(1,min(int(p.get("budget",1000)),10000)); leaves=set(); frontier=deque((str(x),0) for x in roots); visited=set(); pages=0; truncated=False; pred=p.get("predicate","MEMBER_OF")
        while frontier and len(visited)<limit:
            node,depth=frontier.popleft()
            if node in visited: continue
            visited.add(node); es,more=_facts(ctx,node,p.get("page_size",500),{pred},"in"); pages+=1; kids=[_other(e,node) for e in es if _other(e,node)]
            if kids:
                for kid in kids:
                    if kid not in visited: frontier.append((kid,depth+1))
            else: leaves.add(node)
            truncated|=more
        return {"leaf_ids":sorted(leaves),"visited_count":len(visited),"frontier_remaining":len(frontier),"pages_read":pages,"truncated":truncated or bool(frontier),"fractal_math_claimed":False}
    if op=="multiscale.structures.overlap.persisted":
        left=_list(p,"left_ids",2000); right=_list(p,"right_ids",2000); return {"shared_ids":sorted(set(left)&set(right)),"left_only":sorted(set(left)-set(right)),"right_only":sorted(set(right)-set(left)),"overlap_ratio":(len(set(left)&set(right))/len(set(left)|set(right))) if set(left)|set(right) else None,"metric":"exact identity overlap"}

    # F10 cloud projections operate on explicit records and persisted points.
    if op=="cloud.persisted.project.typed":
        ids=_list(p,"record_ids",2000); dims=_list(p,"dimensions",100); items=[]
        for rid in ids:
            n=_get_node(ctx,rid)
            if not n: continue
            coords=n.get("coordinates",n.get("dimensions",{})); selected={d:coords.get(d) for d in dims if d in coords}; items.append({"id":rid,"coordinates":selected,"units":n.get("units",{}),"reference_system":n.get("reference_system"),"omitted_dimensions":sorted(set(coords)-set(selected))})
        return {"points":items,"dimensions":dims,"missing_ids":[x for x in ids if not _get_node(ctx,x)],"projection_is_lossy":any(x["omitted_dimensions"] for x in items)}
    if op=="cloud.profiles.compare.multidomain":
        a,b=p.get("left",{}),p.get("right",{}); ca=a.get("coordinates",{}); cb=b.get("coordinates",{}); ua=a.get("units",{}); ub=b.get("units",{}); shared=set(ca)&set(cb); compatible=[d for d in shared if ua.get(d)==ub.get(d) and isinstance(ca[d],(int,float)) and isinstance(cb[d],(int,float))]; return {"shared_dimensions":sorted(shared),"comparable_dimensions":sorted(compatible),"differences":{d:ca[d]-cb[d] for d in compatible},"excluded_dimensions":sorted(shared-set(compatible)),"domain_equivalence_inferred":False}
    if op=="cloud.dimension.distance.strict":
        a,b=p.get("left",{}),p.get("right",{}); dims=_list(p,"dimensions",100); ua=a.get("units",{}); ub=b.get("units",{}); frames=a.get("reference_system")==b.get("reference_system"); values=[]; unknown=[]
        for d in dims:
            x=a.get("coordinates",{}).get(d); y=b.get("coordinates",{}).get(d)
            if not isinstance(x,(int,float)) or not isinstance(y,(int,float)) or not ua.get(d) or not ub.get(d): unknown.append(d); continue
            try:
                import pint
                ureg=pint.UnitRegistry(); converted=(float(y)*ureg(str(ub[d]))).to(str(ua[d])).magnitude
                values.append(float(x)-float(converted))
            except Exception: unknown.append(d)
        dist=math.sqrt(sum(x*x for x in values)) if frames and not unknown and values else None
        return {"distance":dist,"dimensions_used":dims if dist is not None else [],"unknown_or_incompatible_dimensions":unknown,"reference_system_compatible":frames,"metric":"euclidean","distance_status":"COMPUTED" if dist is not None else "PREREQUISITES_MISSING"}
    if op=="cloud.outlier.explain.fields":
        target=p.get("target",{}); peers=_list(p,"peers",5000); dims=_list(p,"dimensions",100); explanations=[]
        for d in dims:
            vals=[x.get("coordinates",{}).get(d) for x in peers]; vals=[v for v in vals if isinstance(v,(int,float))]; value=target.get("coordinates",{}).get(d)
            if vals and isinstance(value,(int,float)): explanations.append({"dimension":d,"target_value":value,"peer_min":min(vals),"peer_max":max(vals),"outside_peer_range":value<min(vals) or value>max(vals),"unit":target.get("units",{}).get(d)})
        return {"dimensions":explanations,"outlier_is_candidate":any(x["outside_peer_range"] for x in explanations),"statistical_significance_established":False}

    # F11/F12 temporal and spatial relationships use explicit scales and links.
    if op in {"timeline.entity.state.reconstruct","timeline.concept.version.path"}:
        rid=p.get("entity_id",p.get("concept_id",p.get("record_id"))); rec=_get_node(ctx,rid); edges,trunc=_facts(ctx,rid,p.get("edge_limit",3000)) if rec else ([],False); predset={"HAS_STATE","OBSERVED_AS","HAS_PROPERTY","HAS_REVISION","SUPERSEDES","PREVIOUS_VERSION","EVOLVED_FROM"}; series=[_record_relation(e) for e in edges if e.get("predicate") in predset]; series.sort(key=lambda e:json.dumps(e.get("temporal",{}),sort_keys=True)); return {"record":rec,"history":series,"truncated":trunc,"causal_inference":False,"missing_record":rec is None}
    if op=="timeline.parallel.events.compare":
        a=_list(p,"left_events",10000); b=_list(p,"right_events",10000); out=[]
        for x in a:
            tx=x.get("temporal",{}); xa=tx.get("interval",[tx.get("start"),tx.get("end")]);
            for y in b:
                ty=y.get("temporal",{}); ya=ty.get("interval",[ty.get("start"),ty.get("end")]); comparable=tx.get("scale")==ty.get("scale") and len(xa)==len(ya)==2 and None not in xa+ya
                if comparable and max(xa[0],ya[0])<=min(xa[1],ya[1]): out.append({"left_id":x.get("id"),"right_id":y.get("id"),"relation":"overlapping_or_contemporary","scale":tx.get("scale")})
        return {"overlaps":out,"incomparable_pairs_not_reported":True,"causality_inferred":False}
    if op=="timeline.chronology.gaps.identify":
        start,end=p.get("start"),p.get("end"); scale=p.get("scale"); events=_list(p,"events",10000); spans=[]
        if start is None or end is None or scale is None: return _status({"gaps":[]},["start","end","scale"])
        for e in events:
            t=e.get("temporal",{}); interval=t.get("interval",[t.get("start"),t.get("end")]);
            if t.get("scale")==scale and len(interval)==2 and all(isinstance(z,(int,float)) for z in interval): spans.append((max(start,interval[0]),min(end,interval[1])))
        spans=sorted(x for x in spans if x[0]<=x[1]); gaps=[]; cursor=start
        for a,b in spans:
            if a>cursor: gaps.append([cursor,a])
            cursor=max(cursor,b)
        if cursor<end: gaps.append([cursor,end])
        return {"gaps":gaps,"scale":scale,"events_used":len(spans),"scope":[start,end],"absolute_history_absence_claimed":False}
    if op in {"space.relations.path.reconstruct","space.containment.resolve.hierarchy","space.trajectory.resume.persisted","space.reference.compatibility.assess"}:
        if op=="space.reference.compatibility.assess":
            a,b=p.get("left",{}),p.get("right",{}); same=a.get("reference_system")==b.get("reference_system") and a.get("units")==b.get("units"); return {"compatible":same,"left_reference":a.get("reference_system"),"right_reference":b.get("reference_system"),"transformation_required":not same,"coordinates_transformed":False}
        if op=="space.trajectory.resume.persisted": return _path_page(ctx,str(p.get("job_id")),p.get("batch_pages",4))
        start=p.get("region_id",p.get("start_id")); goal=p.get("target_id",p.get("goal_id")); predicate=p.get("predicate","CONTAINS"); frontier=deque([(start,[start])]) if start else deque(); seen={start} if start else set(); paths=[]; budget=max(1,min(int(p.get("budget",1000)),10000)); pages=0
        while frontier and len(seen)<=budget and len(paths)<20:
            node,path=frontier.popleft(); es,_=_facts(ctx,node,p.get("page_size",500),{predicate},"out"); pages+=1
            for e in es:
                other=_other(e,node)
                if not other or other in seen: continue
                seen.add(other); new=[*path,other]
                if other==goal: paths.append(new)
                elif len(new)<max(2,min(int(p.get("max_depth",8)),12)): frontier.append((other,new))
        return {"paths":paths,"visited":len(seen),"pages_read":pages,"complete_within_budget":not frontier,"absolute_absence_proven":False}

    # F13/F14 procedural and path knowledge, resumable in SQLite jobs.
    if op=="method.preconditions.resolve.graph":
        mid=p.get("method_id"); method=_get_node(ctx,mid); edges,trunc=_facts(ctx,mid,p.get("edge_limit",2000)) if method else ([],False); req=(method or {}).get("prerequisites",[]); rels=[_record_relation(e) for e in edges if e.get("predicate") in {"REQUIRES","USES_TOOL","REQUIRES_KNOWLEDGE","APPLIES_IN_DOMAIN","HAS_CONDITION"}]; refs=list(dict.fromkeys([_other(e,mid) for e in edges if _other(e,mid)])); return {"method":method,"declared_prerequisites":req,"resolved_links":rels,"linked_records":[_get_node(ctx,x) for x in refs if _get_node(ctx,x)],"truncated":trunc,"missing_method":method is None}
    if op=="method.transfer.compare.contexts":
        method=p.get("method",{}); source=p.get("source_context",{}); target=p.get("target_context",{}); keys=set(method.get("conditions",[]))|set(method.get("domains",[])); missing=[x for x in keys if x not in target.get("conditions",[]) and x not in target.get("domains",[])]; return {"shared_conditions":sorted(set(source.get("conditions",[]))&set(target.get("conditions",[]))),"source_domain":source.get("domain"),"target_domain":target.get("domain"),"unmatched_method_conditions":missing,"transfer_status":"CANDIDATE_ONLY" if not missing else "PREREQUISITES_MISSING","equivalence_inferred":False}
    if op=="method.contracts.compatibility.check":
        left,right=p.get("left",{}),p.get("right",{}); lo=set(left.get("outputs",[])); ri=set(right.get("inputs",[])); mapping=p.get("mapping",{}); resolved={x:mapping.get(x,x) for x in lo}; unmatched=sorted(x for x in resolved.values() if x not in ri); return {"compatible":not unmatched,"matched_fields":sorted(set(resolved.values())&ri),"unmatched_outputs":unmatched,"field_meaning_verified":False}
    if op=="method.experience.retrieve.applications":
        mid=p.get("method_id"); hits=ctx.store.search(str(mid or p.get("query","")),limit=max(1,min(int(p.get("limit",100)),500)),kinds=["method_experience","cognitive_method_experience","method_execution"]); return {"method_id":mid,"experiences":[x for x in hits if not mid or mid in x.get("method_ids",[]) or x.get("method_id")==mid],"ranking":"local search and explicit method links only","performance_inferred":False}
    if op in {"path.exploration.stage.persisted","path.exploration.resume.persisted","space.trajectory.resume.persisted"}:
        if op=="path.exploration.stage.persisted":
            start=p.get("start_id"); goal=p.get("goal_id"); job_id=str(p.get("job_id") or stable_identifier("uwg-v039-path-job",start,goal,p.get("predicate"))); 
            if not start or not goal: return _status({"job_id":job_id},["start_id","goal_id"])
            state={"start_id":start,"goal_id":goal,"frontier":[{"id":start,"depth":0,"path":{"nodes":[start],"relations":[]}}],"seen":[start],"current_node":None,"cursor":None,"paths":[],"found":False,"pages_total":0,"direction":p.get("direction","both"),"predicate":p.get("predicate"),"page_size":max(1,min(int(p.get("page_size",100)),500)),"max_depth":max(0,min(int(p.get("max_depth",8)),12)),"depth":{start:0}}
            ctx.store.save_job(job_id,"paused",state); return {"job_id":job_id,"status":"STAGED","frontier_count":1,"network_requested":False}
        return _path_page(ctx,str(p.get("job_id")),p.get("batch_pages",4))
    if op=="path.open.dependencies.resolve.graph":
        rid=p.get("record_id"); rec=_get_node(ctx,rid); edges,trunc=_facts(ctx,rid,p.get("edge_limit",3000)) if rec else ([],False); missing=[]
        for key in ("source_ids","evidence_ids","method_ids","dependency_ids"):
            for item in (rec or {}).get(key,[]):
                if not _get_node(ctx,item): missing.append({"field":key,"id":item})
        unresolved=[_record_relation(e) for e in edges if e.get("epistemic_status") in {"candidate","unknown","inferred"}]
        return {"record":rec,"unresolved_links":unresolved,"missing_references":missing,"truncated":trunc,"network_requested":False}
    if op=="path.knowledge.accessible.resolve":
        rid=p.get("path_id"); path=_get_node(ctx,rid); edges,trunc=_facts(ctx,rid,p.get("edge_limit",3000)) if path else ([],False); ids=list(dict.fromkeys([_other(e,rid) for e in edges if _other(e,rid)])); records=[_get_node(ctx,x) for x in ids]; know=[x for x in records if x and ctx.store.node_kind(x["id"]) in {"knowledge","knowledge_summary","concept","mathematical_expression","explanatory_model"}]; methods=[x for x in records if x and ctx.store.node_kind(x["id"]) in {"method","method_experience"}]; return {"path":path,"knowledge":know,"methods":methods,"truncated":trunc,"access_authorization_inferred":False}

    # F15 bounded scientific operations.
    if op.startswith("science."):
        if op=="science.symbolic.system.solve.bounded":
            try: import sympy as sp
            except ImportError: return {"status":"BLOCKED","dependency":"sympy"}
            equations=_list(p,"equations",100); symbols={str(x):sp.Symbol(str(x)) for x in _list(p,"symbols",100)}
            if not equations or not symbols: return {"status":"PREREQUISITES_MISSING","solutions":[]}
            parsed=[]
            for expr in equations:
                if not re.fullmatch(r"[A-Za-z0-9_+*/().,^ -]+",str(expr)): return {"status":"BLOCKED","reason":"expression characters not allowed"}
                parsed.append(sp.sympify(str(expr).replace("^","**"),locals=symbols,evaluate=False))
            sols=sp.solve(parsed,list(symbols.values()),dict=True,check=True); return {"solutions":[{str(k):str(v) for k,v in row.items()} for row in sols[:100]],"unresolved_symbols":sorted(set(symbols)-set.intersection(*(set(str(k) for k in row) for row in sols)) if sols else set(symbols)),"symbolic_solution_not_empirical_validation":True}
        if op=="science.expression.evaluate.typed":
            expression=p.get("expression"); vals=p.get("values",{}); result=registry.invoke("science.equation.substitute_v037",ctx,{"expression":expression,"values":{k:(v.get("value") if isinstance(v,dict) else v) for k,v in vals.items()}}); return {"result":result,"typed_inputs":vals,"output_unit":p.get("output_unit"),"unit_propagation_performed":False,"execution_kind":"calculation"}
        if op=="science.model.conditions.assess.persisted":
            model=_get_node(ctx,p.get("model_id")) or {}; context=p.get("context",{}); checks=[]
            for cond in model.get("conditions",model.get("condition_ids",[])):
                key=cond.get("id",cond.get("field")) if isinstance(cond,dict) else cond; expected=cond.get("value") if isinstance(cond,dict) else True; observed=context.get(key); checks.append({"condition":cond,"observed":observed,"satisfied":None if observed is None else observed==expected})
            return {"model":model or None,"checks":checks,"unmet":[x for x in checks if x["satisfied"] is False],"unknown":[x for x in checks if x["satisfied"] is None],"applicability_complete":bool(model) and all(x["satisfied"] is True for x in checks)}
        if op=="science.measurement.series.align.context":
            series=_list(p,"series",100); join=p.get("join_key","time"); units=p.get("units",{}); frame=p.get("reference_system"); maps=[]
            for s in series:
                vals={x.get(join):x for x in _list(s,"items",10000) if x.get(join) is not None}; maps.append((s,vals))
            keys=set.intersection(*(set(v) for _,v in maps)) if maps else set(); aligned=[]; excluded=[]
            for key in sorted(keys,key=str):
                rows=[v[key] for _,v in maps]; valid=all(x.get("reference_system",frame)==frame for x in rows) and len({x.get("unit") for x in rows})<=1 and all(x.get("conditions")==rows[0].get("conditions") for x in rows)
                if valid: aligned.append({"key":key,"items":rows})
                else: excluded.append({"key":key,"reason":"unit, frame, or condition mismatch"})
            return {"aligned":aligned,"excluded":excluded,"unmatched_keys":[sorted(set.union(*(set(v) for _,v in maps))-keys,key=str) if maps else []][0],"alignment_key":join,"unit_conversion_performed":False}
        if op=="science.calculations.compare.provenance":
            a,b=p.get("left",{}),p.get("right",{}); fields=("expression","expression_id","values","unit","output_unit","calculation_engine","source_ids"); diffs={k:[a.get(k),b.get(k)] for k in fields if a.get(k)!=b.get(k)}; return {"identical_calculation_inputs":not any(k in diffs for k in ("expression","expression_id","values","unit","output_unit")),"provenance_differences":{k:diffs[k] for k in ("source_ids","calculation_engine") if k in diffs},"all_differences":diffs,"empirical_validation_claimed":False}
        if op=="science.residuals.qualify.limits":
            residuals=_list(p,"residuals",100000); compatible=[x for x in residuals if x.get("compatible") is True and isinstance(x.get("residual"),(int,float))]; vals=[float(x["residual"]) for x in compatible]; return {"usable_count":len(vals),"excluded_count":len(residuals)-len(vals),"mean_absolute_residual":sum(abs(x) for x in vals)/len(vals) if vals else None,"max_absolute_residual":max(map(abs,vals)) if vals else None,"uncertainty_available":all(x.get("uncertainty") is not None for x in compatible) if compatible else False,"validation_status":"NOT_ESTABLISHED","limits":_list(p,"limits",100)}

    # F16 gaps and conditional revisions, grounded in existing records.
    if op=="knowledge.relation.gaps.identify.forms":
        rid=p.get("record_id"); forms=_bridge(ctx,rid,p.get("edge_limit",3000)); expected=p.get("required_forms",["conceptual_knowledge","methodological_knowledge","knowledge_paths"])
        if not isinstance(expected,list): raise ValueError("required_forms must be a list")
        missing=[x for x in expected if not forms["forms"].get(x)]; return {"record_id":rid,"present_forms":[k for k,v in forms["forms"].items() if v],"missing_forms":missing,"truncated":forms["truncated"],"absence_claimed":False}
    if op=="knowledge.relation.gap.plan.sources":
        rid=p.get("record_id"); missing=_list(p,"missing_relation_types",100); node=_get_node(ctx,rid); query=" ".join([str((node or {}).get("label",(node or {}).get("title",""))),*map(str,missing)]).strip(); sources=registry.invoke("source.cached.search_v038",ctx,{"query":query,"limit":100}); methods=registry.invoke("method.applicable.search_v037",ctx,{"objective":query,"limit":50}); return {"record_id":rid,"missing_relation_types":missing,"cached_sources":sources.get("cached_records",[]),"candidate_methods":methods.get("methods",[]),"acquisition_required":not bool(sources.get("cached_records")),"network_requested":False,"relation_asserted":False}
    if op=="relation.candidate.reintegrate.reviewed":
        candidate=p.get("candidate",{}); rid=candidate.get("id"); evidence=candidate.get("evidence_ids",[]); sources=candidate.get("provenance_ids",[]); missing=[x for x in evidence+sources if not _get_node(ctx,x)]
        if p.get("review_status")!="accepted" or not p.get("reviewer_id"): missing.append("explicit reviewer and accepted review_status")
        if candidate.get("epistemic_status") not in {"candidate","reviewed_candidate"}: missing.append("candidate epistemic status")
        if missing: return {"relation_id":rid,"persisted":False,"status":"PREREQUISITES_MISSING","missing_parts":missing,"original_candidate_preserved":True}
        edge={**candidate,"epistemic_status":"reviewed_candidate","reviewer_id":p["reviewer_id"],"reviewed_at":utc_now()}; ctx.store.put_edge(edge); return {"relation_id":edge.get("id"),"persisted":True,"status":"EXECUTED","epistemic_status":"reviewed_candidate","scientific_truth_authority_inferred":False}
    if op=="knowledge.source.corroboration.resolve.lineage":
        ids=_list(p,"source_ids",2000); records=[_get_node(ctx,x) for x in ids]; missing=[x for x,r in zip(ids,records) if not r]; origins=[]
        for rid,rec in zip(ids,records):
            if not rec: continue
            original=rec.get("origin_id",rec.get("derived_from_source_id",rid)); origins.append({"source_id":rid,"origin_id":original,"derived_from":rec.get("derived_from_source_id")})
        return {"lineage":origins,"missing_source_ids":missing,"distinct_origin_count":len(set(x["origin_id"] for x in origins)) if not missing else None,"independence_established":not missing and len(set(x["origin_id"] for x in origins))==len(origins)}
    if op=="revision.dependencies.reconstruct.impact":
        rid=p.get("record_id"); depth=max(1,min(int(p.get("depth",3)),8)); result=_walk_records(ctx,[rid] if rid else [],depth,p.get("budget",2000)); affected=[x for x in result.get("nodes",[]) if x.get("id")!=rid]; return {"record_id":rid,"direct_and_indirect_records":affected,"affected_relations":result.get("edges",[]),"truncated":result.get("truncated",False),"rewrite_performed":False}

    # F17 canonical reconstruction and chain reactivation.
    if op=="knowledge.canonical.subgraph.rebuild.paged":
        seeds=_list(p,"record_ids",200); depth=max(0,min(int(p.get("depth",3)),8)); budget=max(1,min(int(p.get("max_nodes",5000)),20000)); seen=set(seeds); frontier=deque((x,0) for x in seeds); edges={}; pages=0; truncated=False
        while frontier and len(seen)<budget:
            node,level=frontier.popleft()
            if level>=depth: continue
            cursor=None
            while True:
                page=ctx.store.edge_page(participant_id=str(node),direction="both",cursor=cursor,limit=max(1,min(int(p.get("page_size",300)),1000))); pages+=1
                for e in page["items"]:
                    edges[e.get("id")]=e; other=_other(e,node)
                    if other and other not in seen and len(seen)<budget: seen.add(other); frontier.append((other,level+1))
                    elif other and len(seen)>=budget: truncated=True
                if not page["has_more"]: break
                cursor=page.get("next_cursor")
                if cursor is None: truncated=True; break
                if pages>=int(p.get("edge_page_budget",10000)): truncated=True; break
            if pages>=int(p.get("edge_page_budget",10000)): break
        nodes=[_get_node(ctx,x) for x in sorted(seen)]; nodes=[x for x in nodes if x]
        return {"nodes":nodes,"relations":list(edges.values()),"depth":depth,"visited_count":len(seen),"edge_pages":pages,"frontier_remaining":len(frontier),"truncated":truncated or bool(frontier),"snapshot_fallback_used":False}
    if op=="knowledge.condensation.reconstruct.references":
        condensed=p.get("condensed",{}); refs=_list(p,"canonical_references",1000); records=[{"reference":x,"record":_get_node(ctx,x)} for x in refs]; missing=[x["reference"] for x in records if x["record"] is None]; reconstructed={}
        for item in records:
            rec=item["record"]
            if rec:
                reconstructed[rec.get("id")]=rec
                for field in rec:
                    if field not in reconstructed: reconstructed[field]=rec[field]
        return {"condensed":condensed,"canonical_records":records,"reconstructed_records":reconstructed,"missing_references":missing,"exact_reconstruction_claimed":False,"content_source":"canonical records only"}
    if op=="knowledge.provenance.trace.transitive":
        seeds=_list(p,"record_ids",100); depth=max(1,min(int(p.get("depth",6)),12)); raw_predicates=p.get("predicates",["DERIVED_FROM","EVIDENCE_FOR","SOURCE_FOR","SUPPORTED_BY","CITES"]); predset=set(raw_predicates) if isinstance(raw_predicates,list) and len(raw_predicates)<=100 else set(_list(p,"predicates",100)); out=_walk_records(ctx,seeds,depth,p.get("budget",5000)); edges=[e for e in out.get("relations",[]) if e.get("predicate") in predset]; return {"records":out.get("nodes",[]),"lineage_relations":edges,"cycles_or_revisit_count":max(0,len(edges)-len({e.get("id") for e in edges})),"truncated":out.get("truncated",False),"origin_independence_inferred":False}
    if op=="knowledge.losses.propagate.transforms":
        steps=_list(p,"transforms",1000); losses=set(_list(p,"initial_losses",2000)); history=[]
        for i,step in enumerate(steps):
            before=set(step.get("input_fields",[])); after=set(step.get("output_fields",[])); omitted=before-after; losses|=omitted; history.append({"step":i,"transform_id":step.get("id"),"new_losses":sorted(omitted),"cumulative_losses":sorted(losses),"reversible":step.get("reversible") is True})
        return {"steps":history,"cumulative_losses":sorted(losses),"reconstructable_fields":sorted(set(_list(p,"available_fields",2000))-losses),"full_reversibility":all(x.get("reversible") is True for x in steps)}
    if op=="knowledge.chain.reactivate.persisted":
        rid=p.get("chain_id"); chain=_get_node(ctx,rid); refs=_list(p,"intermediate_ids",1000) or (chain or {}).get("intermediate_ids",[]); resolved=[{"id":x,"record":_get_node(ctx,x)} for x in refs]; missing=[x["id"] for x in resolved if not x["record"]]; job_id=str(p.get("job_id") or stable_identifier("uwg-v039-chain-reactivation",rid,refs)); state={"chain_id":rid,"resolved_ids":[x["id"] for x in resolved if x["record"]],"missing_ids":missing,"next_requirements":_list(p,"next_requirements",500),"last_step":(chain or {}).get("last_step")}; ctx.store.save_job(job_id,"paused" if missing else "ready",state); return {"job_id":job_id,"chain":chain,"resolved_intermediates":resolved,"missing_ids":missing,"resume_state_persisted":True,"business_status":"PARTIAL_RESULT" if missing else "PREREQUISITES_MISSING"}

    # F18 true cross-form compositions consume runtime-native operations.
    if op=="knowledge.forms.explore.composed":
        return _bridge(ctx,p.get("record_id"),p.get("edge_limit",3000))
    if op=="composite.world.to.method":
        rid=p.get("record_id"); bridge=_bridge(ctx,rid,p.get("edge_limit",3000)); methods=[]
        for item in bridge["forms"]["methodological_knowledge"]: methods.append(item)
        missing=[x for x in ("conceptual_knowledge","methodological_knowledge","knowledge_paths") if not bridge["forms"].get(x)]; return {"world_record":bridge["record"],"concepts":bridge["forms"]["conceptual_knowledge"],"methods":methods,"paths":bridge["forms"]["knowledge_paths"],"missing_forms":missing,"truncated":bridge["truncated"],"business_status":"PARTIAL_RESULT" if missing or bridge["truncated"] else "BUSINESS_RESULT_COMPLETE"}
    if op=="composite.concept.to.paths":
        rid=p.get("concept_id"); concept=_get_node(ctx,rid); defs=registry.invoke("composite.concept.explain_v037",ctx,{"concept_id":rid}) if concept else {}; plan=registry.invoke("concept.deepening.path.plan_v039",ctx,{"concept_id":rid,"missing_aspects":defs.get("missing_parts",[])}) if concept else {}; return {"concept":concept,"explanation":defs,"deepening_plan":plan,"business_status":"PARTIAL_RESULT" if not concept or defs.get("missing_parts") or plan.get("cached_sources")==[] else "BUSINESS_RESULT_COMPLETE"}
    if op=="composite.method.to.world":
        mid=p.get("method_id"); method=_get_node(ctx,mid); facts,trunc=_facts(ctx,mid,p.get("edge_limit",2500)) if method else ([],False); ids={_other(e,mid) for e in facts if _other(e,mid)}; related=[_get_node(ctx,x) for x in ids]; related=[x for x in related if x]; phenomena=[x for x in related if ctx.store.node_kind(x["id"]) in {"phenomenon","world_event"}]; concepts=[x for x in related if ctx.store.node_kind(x["id"])=="concept"]; sources=[x for x in related if ctx.store.node_kind(x["id"]) in {"source","evidence"}]; return {"method":method,"world_applications":phenomena,"concepts":concepts,"sources":sources,"relations":[_record_relation(e) for e in facts],"missing_method":method is None,"truncated":trunc,"business_status":"PARTIAL_RESULT" if not method or not phenomena else "BUSINESS_RESULT_COMPLETE"}
    if op=="composite.path.to.knowledge":
        rid=p.get("path_id"); path=_get_node(ctx,rid); result=_run("path.knowledge.accessible.resolve",ctx,p,registry) if path else {}; return {"path":path,"knowledge":result.get("knowledge",[]),"methods":result.get("methods",[]),"truncated":result.get("truncated",False),"business_status":"PARTIAL_RESULT" if not path or not result.get("knowledge") else "BUSINESS_RESULT_COMPLETE"}
    if op=="composite.document.lifecycle":
        text=str(p.get("text","")); sections=_run("document.sections.build.markdown",ctx,{"text":text},registry); claims=_run("document.claims.extract.candidates",ctx,{"text":text,"source_id":p.get("source_id"),"limit":p.get("claim_limit",500)},registry); citations=_run("document.citations.resolve.local",ctx,{"references":_list(p,"references",1000)},registry); synthesis=_run("document.synthesis.compose.structured",ctx,{"title":p.get("title"),"claims":claims["claims"],"methods":_list(p,"methods",300),"conditions":_list(p,"conditions",500),"open_questions":_list(p,"open_questions",500)},registry); source=_get_node(ctx,p.get("source_id")); missing=[]
        if not text: missing.append("consulted_content")
        if not source: missing.append("persisted_source_provenance")
        if not sections["sections"]: missing.append("document_section_structure")
        if not claims["claims"]: missing.append("extracted_claims")
        if citations["unresolved"]: missing.append("citation_resolution")
        return {"source":source,"sections":sections,"claims":claims,"citations":citations,"synthesis":synthesis,"missing_parts":missing,"execution_status":"EXECUTED","business_status":"PARTIAL_RESULT" if missing else "BUSINESS_RESULT_COMPLETE","unconsulted_content_claimed":False}
    if op=="composite.domain.unknown.exercise.deep":
        schema=p.get("schema",{}); records=_list(p,"records",1000); classified=_run("domain.records.classify.dynamic",ctx,{"schema":schema,"records":records},registry); concepts=[]; methods=[]; relations=[]
        for r in records:
            if r.get("id"):
                bridge=_bridge(ctx,r["id"],500); concepts.extend(bridge["forms"]["conceptual_knowledge"]); methods.extend(bridge["forms"]["methodological_knowledge"]); relations.extend(bridge["forms"]["world_record"]["relations"])
        return {"domain":schema.get("domain"),"classification":classified,"concepts":concepts,"methods":methods,"relations":relations,"specialized_engine_created":False,"business_status":"PARTIAL_RESULT" if any(x["missing_required"] for x in classified["items"]) or not records else "BUSINESS_RESULT_COMPLETE"}
    if op=="interface.contract.compatibility.typed":
        source=p.get("source_contract",{}); target=p.get("target_contract",{}); provided=set(source.get("outputs",[])); required=set(target.get("inputs",[])); mapping=p.get("field_mapping",{}); mapped={mapping.get(x,x) for x in provided}; missing=sorted(required-mapped); extra=sorted(mapped-required); return {"compatible":not missing,"missing_inputs":missing,"unused_outputs":extra,"field_semantics_verified":False,"side_effects_performed":False}
    if op=="interface.result.export.typed":
        result=p.get("result",{}); fields=_list(p,"fields",1000); body={k:result[k] for k in fields if k in result}; provenance={k:result.get(k) for k in ("provenance_ids","evidence_ids","source_ids","epistemic_status","business_status","missing_parts") if k in result}; return {"export":{"schema_version":"uwg.result.v1","result":body,"provenance":provenance},"omitted_fields":sorted(set(result)-set(body)-set(provenance)),"loss_reported":True}

    raise ValueError(f"No V0.39 implementation for {op}")


def install_universal_closure_v039(engine,registry):
    existing={x["name"] for x in registry.descriptors()}
    for family,key,description in SPECS:
        name=f"{key}_v039"
        if name in existing: raise ValueError(f"duplicate V0.39 capability: {name}")
        def handler(ctx,payload,_op=key):
            if not isinstance(payload,dict): raise ValueError("V0.39 capability input must be an object")
            return _run(_op,ctx,payload,registry)
        fields=OPERATION_FIELD_CONTRACTS[key]
        inputs=[f"recognized field: {x}" for x in fields["inputs"]] or ["empty payload accepted; operation consumes persisted context"]
        outputs=[f"conditional result field: {x}" for x in fields["outputs"]] or [f"operation-specific result for {key}"]
        inputs.append("requiredness is branch-specific and enforced by the handler")
        registry.register(CapabilityDescriptor(name=name,version="0.39",description=description,
            inputs=inputs,outputs=outputs),handler)
