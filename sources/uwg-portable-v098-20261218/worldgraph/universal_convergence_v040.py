"""Persisted, graph-grounded convergence operators for the V0.40 phase.

Operators share UWG's canonical runtime/store. They describe relationships
supported by persisted graph links and keep search gaps distinct from facts.
"""
from __future__ import annotations

import hashlib
import json
from collections import defaultdict, deque

from .contracts import CapabilityDescriptor, stable_identifier, utc_now
from .advanced_expansion_v037 import _other


SPECS=[
 ("F18","world.convergence.bundle.build","Build a reusable four-form knowledge bundle from bounded persisted graph structure; optionally persist only a derived view and its references."),
 ("F05","concept.explanation.reconstruct.graph","Reconstruct a structured concept explanation from linked definitions, properties, functions, mechanisms, methods, conditions and sources."),
 ("F13","method.applicability.resolve.graph","Resolve a method's linked domains, phenomena, prerequisites, instruments and evidence without inferring applicability from name similarity."),
 ("F14","path.accessible.bundle.resolve","Resolve resources, accessible knowledge and declared exploitation methods reachable from a persisted knowledge path."),
 ("F07","phenomenon.g1g2g3.reconstruct","Build linked G1 proposition, G2 concept and G3 world-structure views for a persisted phenomenon."),
 ("F01","knowledge.gap.triage.local","Search the local candidate across knowledge forms and characterize unresolved portions of a declared need."),
 ("F14","knowledge.gap.workflow.start","Persist a resumable local knowledge-gap workflow with query, anchors, form requirements and first retrieval results."),
 ("F14","knowledge.gap.workflow.resume","Continue a persisted gap workflow, incorporate newly persisted record references and reassess form coverage."),
 ("F06","knowledge.relation.gap.candidates.discover","Find graph-grounded intermediate connections that may address missing knowledge forms without asserting new relations."),
 ("F16","knowledge.relation.reviewed.integrate","Integrate a relation only as a reviewed candidate after explicit reviewer acceptance and resolvable evidence/provenance."),
 ("F17","knowledge.synthesis.from.structure.native","Compose a structured synthesis from linked concepts, relations, methods, conditions, exceptions and provenance."),
 ("F08","representation.forms.project.native","Project one persisted record neighborhood into compatible graph, chronology, hierarchy and four-form views with losses reported."),
 ("F15","science.world.chain.resolve","Resolve a persisted phenomenon to linked laws, models, expressions, parameters, conditions, units, methods and observations; calculate only when inputs are complete."),
 ("F06","representation.crossform.compare.graph","Compare two persisted structures by exact linked forms, predicates and provenance while separating correspondence from equivalence."),
]

FIELDS={
"world.convergence.bundle.build":(["record_id","depth","edge_budget","persist"],["bundle","missing_forms","business_status","bundle_id","persisted","truncated"]),
"concept.explanation.reconstruct.graph":(["concept_id","depth","edge_budget"],["concept","definition_records","properties","constituents","functions","mechanisms","conditions","exceptions","methods","sources","missing_parts","business_status"]),
"method.applicability.resolve.graph":(["method_id","domain","phenomenon_id","context"],["method","domains","phenomena","prerequisites","instruments","applications","applicability","missing_parts"]),
"path.accessible.bundle.resolve":(["path_id","depth","edge_budget"],["path","resources","knowledge","methods","evidence","missing_parts","truncated"]),
"phenomenon.g1g2g3.reconstruct":(["phenomenon_id","depth","edge_budget"],["phenomenon","G1","G2","G3","relations","missing_parts","truncated","business_status"]),
"knowledge.gap.triage.local":(["need_id","query","anchor_ids","required_forms","limit"],["need","local_matches","form_coverage","missing_forms","acquisition_required","business_status"]),
"knowledge.gap.workflow.start":(["query","anchor_ids","required_forms","job_id","limit"],["job_id","status","initial_matches","missing_forms","resume_available"]),
"knowledge.gap.workflow.resume":(["job_id","new_record_ids","page_size"],["job_id","status","newly_seen_records","form_coverage","missing_forms","resume_available"]),
"knowledge.relation.gap.candidates.discover":(["record_id","required_forms","depth","edge_budget"],["candidate_connections","missing_forms","truncated","relation_asserted"]),
"knowledge.relation.reviewed.integrate":(["candidate","review_status","reviewer_id"],["relation_id","persisted","epistemic_status","missing_parts","authority_changed"]),
"knowledge.synthesis.from.structure.native":(["record_id","depth","edge_budget","persist"],["synthesis","missing_sections","provenance_ids","business_status","persisted"]),
"representation.forms.project.native":(["record_id","depth","edge_budget","requested_views"],["views","identity_map","losses","missing_views","truncated"]),
"science.world.chain.resolve":(["record_id","context","calculate","depth","edge_budget"],["phenomenon","laws","models","expressions","variables","parameters","conditions","units","methods","observations","calculation","missing_parts","business_status"]),
"representation.crossform.compare.graph":(["left_id","right_id","depth","edge_budget"],["shared_forms","different_forms","shared_predicates","different_predicates","provenance_comparison","equivalence_claimed","truncated"]),
}

_WORLD={"phenomenon","entity","world_event","observation","world_state","typed_world_representation","explanatory_model","scientific_model"}
_CONCEPT={"concept","knowledge","assertion","semantic_proposition","knowledge_summary","explanatory_model","mathematical_expression","scientific_variable","scientific_parameter","physical_quantity"}
_METHOD={"method","method_experience","cognitive_method_experience","procedural_knowledge","method_execution","dynamic_method_composition"}
_PATH={"source","evidence","path","PathMemoryRecord","dynamic_path_candidate","exploration_path","exploration_path","provenance","exploration"}
_KINDS={"world":_WORLD,"conceptual":_CONCEPT,"methodological":_METHOD,"paths":_PATH}

def _kind(ctx,rid): return ctx.store.node_kind(str(rid)) if rid else None
def _node(ctx,rid): return ctx.store.get_node(str(rid)) if rid else None
def _json(obj): return json.dumps(obj,ensure_ascii=False,sort_keys=True,default=str,separators=(",",":"))
def _edge_page(ctx,rid,cursor,limit): return ctx.store.edge_page(participant_id=str(rid),direction="both",cursor=cursor,limit=limit)

def _walk(ctx,seeds,depth=1,edge_budget=1000,page_size=250):
    depth=max(0,min(int(depth),4)); edge_budget=max(1,min(int(edge_budget),10000)); page_size=max(1,min(int(page_size),1000))
    visited={str(x) for x in seeds if x}; frontier=deque((str(x),0) for x in seeds if x); edges={}; pages=0; truncated=False
    while frontier:
        rid,level=frontier.popleft()
        if level>=depth: continue
        cursor=None
        while True:
            if pages>=edge_budget: truncated=True; break
            page=_edge_page(ctx,rid,cursor,page_size); pages+=1
            for edge in page["items"]:
                edges[edge["id"]]=edge; other=_other(edge,rid)
                if other and other not in visited:
                    visited.add(str(other)); frontier.append((str(other),level+1))
            if not page["has_more"]: break
            cursor=page.get("next_cursor")
            if not cursor: truncated=True; break
        if truncated: break
    return {"record_ids":sorted(visited),"records":[x for x in (_node(ctx,r) for r in sorted(visited)) if x],"relations":[edges[x] for x in sorted(edges)],"edge_pages":pages,"frontier_remaining":len(frontier),"truncated":truncated or bool(frontier)}

def _four_forms(ctx,walk):
    forms={name:[] for name in _KINDS}
    for row in walk["records"]:
        rid=row.get("id"); kind=_kind(ctx,rid)
        if not kind: continue
        for form,kinds in _KINDS.items():
            if kind in kinds: forms[form].append({"record":row,"kind":kind})
    return forms

def _status(missing,truncated=False):
    if truncated: return "PARTIAL_RESULT"
    return "BUSINESS_RESULT_COMPLETE" if not missing else "PREREQUISITES_MISSING"

def _source_ids(records):
    ids=[]
    for row in records:
        for field in ("provenance_ids","evidence_ids","source_ids"):
            values=row.get(field,[])
            if isinstance(values,list): ids.extend(str(x) for x in values if x)
    return list(dict.fromkeys(ids))

def _field_values(records,keys):
    out=[]
    for row in records:
        for key in keys:
            value=row.get(key)
            if value is not None and value!=[] and value!={}: out.append({"record_id":row.get("id"),"field":key,"value":value,"epistemic_status":row.get("epistemic_status"),"provenance_ids":row.get("provenance_ids",[]),"evidence_ids":row.get("evidence_ids",[])})
    return out

def _record_bundle(ctx,rid,depth,budget):
    root=_node(ctx,rid)
    if not root: return {"root":None,"forms":{k:[] for k in _KINDS},"walk":{"records":[],"relations":[],"truncated":False},"missing_forms":list(_KINDS)}
    walk=_walk(ctx,[rid],depth,budget); forms=_four_forms(ctx,walk)
    # The anchor counts in its actual typed form; do not infer missing forms from labels.
    missing=[name for name,rows in forms.items() if not rows]
    return {"root":root,"forms":forms,"walk":walk,"missing_forms":missing}

def _search_forms(ctx,query,limit=100,anchor_ids=None):
    limit=max(1,min(int(limit),1000)); rows=[]; seen=set()
    for rid in anchor_ids or []:
        node=_node(ctx,rid)
        if node and rid not in seen: rows.append(node); seen.add(rid)
    if query:
        # Search is explicitly local and bounded. GraphStore returns ranked records,
        # not proof that no other record exists beyond its internal scan ceiling.
        hits=ctx.store.search(str(query),limit=limit)
        for row in hits:
            if row.get("id") not in seen: rows.append(row); seen.add(row.get("id"))
    grouped={k:[] for k in _KINDS}
    for row in rows:
        kind=_kind(ctx,row.get("id"))
        for form,kinds in _KINDS.items():
            if kind in kinds: grouped[form].append(row)
    return grouped

def _coverage(forms,required):
    required=required or list(_KINDS)
    missing=[x for x in required if x not in _KINDS or not forms.get(x)]
    return {"required_forms":required,"present_forms":[x for x in required if x in _KINDS and forms.get(x)],"missing_forms":missing}

def _run(op,ctx,p,registry):
    if op=="world.convergence.bundle.build":
        rid=p.get("record_id"); depth=p.get("depth",2); budget=p.get("edge_budget",2000); bundle=_record_bundle(ctx,rid,depth,budget); walk=bundle["walk"]; complete=_status(bundle["missing_forms"],walk["truncated"])
        result={"root":bundle["root"],"forms":bundle["forms"],"relations":walk["relations"],"missing_forms":bundle["missing_forms"],"truncated":walk["truncated"],"edge_pages":walk["edge_pages"],"business_status":complete,"persisted":False,"derived_view_only":True,"asserted_facts_added":False}
        if p.get("persist") and bundle["root"]:
            source_ids=walk["record_ids"]; relation_ids=[e.get("id") for e in walk["relations"]]; digest=hashlib.sha256(_json({"record_id":rid,"depth":depth,"records":source_ids,"relations":relation_ids}).encode()).hexdigest(); bundle_id=stable_identifier("uwg-v040-fourform-bundle",rid,digest)
            record={"id":bundle_id,"record_type":"four_form_convergence_bundle_v040","root_id":rid,"forms":bundle["forms"],"relation_ids":relation_ids,"source_record_ids":source_ids,"provenance_ids":_source_ids(walk["records"]),"epistemic_status":"derived_structure","business_status":complete,"missing_forms":bundle["missing_forms"],"truncated":walk["truncated"],"created_at":utc_now(),"asserted_facts_added":False}
            ctx.store.put_node(record,"knowledge_convergence_bundle_v040")
            ctx.store.put_edge({"id":stable_identifier("uwg-v040-bundle-about",bundle_id,rid),"subject_id":bundle_id,"object_id":rid,"predicate":"REPRESENTS_DERIVED_VIEW_OF","epistemic_status":"derived_structure","provenance_ids":_source_ids(walk["records"]),"evidence_ids":relation_ids,"context":{"factual_assertion":False}})
            ctx.store.save_event("v040.derived_bundle.persisted",{"bundle_id":bundle_id,"root_id":rid,"source_record_ids":source_ids,"source_relation_ids":relation_ids,"business_status":complete,"asserted_facts_added":False})
            result.update({"bundle_id":bundle_id,"persisted":True})
        return result
    if op=="concept.explanation.reconstruct.graph":
        rid=p.get("concept_id"); bundle=_record_bundle(ctx,rid,p.get("depth",2),p.get("edge_budget",1500)); root=bundle["root"]; records=bundle["walk"]["records"]; edges=bundle["walk"]["relations"]
        if root: records=[x for x in records if x.get("id")!=rid]
        defs=[x for x in records if _kind(ctx,x.get("id")) in {"concept","knowledge","assertion","knowledge_summary"} and any(x.get(k) for k in ("definition","content","statement","description"))]
        props=_field_values(records,["properties","property","object_value","value","unit"]); constituents=[e for e in edges if e.get("predicate") in {"PART_OF","HAS_PART","CONSTITUTED_BY","CONSTITUENT_OF"}]; functions=[e for e in edges if e.get("predicate") in {"HAS_FUNCTION","FUNCTIONS_AS","USED_FOR"}]; mechanisms=[e for e in edges if e.get("predicate") in {"MECHANISM_OF","EXPLAINS","PRODUCED_BY"}]; conditions=[e for e in edges if e.get("predicate") in {"CONDITIONED_BY","UNDER_CONDITION","REQUIRES_CONDITION"}]; exceptions=[e for e in edges if e.get("predicate") in {"EXCEPTION_TO","EXCEPT_WHEN"}]
        methods=[x for x in records if _kind(ctx,x.get("id")) in _METHOD]; sources=[x for x in records if _kind(ctx,x.get("id")) in _PATH and _kind(ctx,x.get("id")) in {"source","evidence"}]
        missing=[name for name,items in (("definition",defs or ([root] if root and any(root.get(k) for k in ("definition","description")) else [])),("properties",props),("constituents",constituents),("functions",functions),("mechanisms",mechanisms),("conditions",conditions),("exceptions",exceptions),("methods",methods),("sources",sources)) if not items]
        return {"concept":root,"definition_records":defs,"properties":props,"constituents":constituents,"functions":functions,"mechanisms":mechanisms,"conditions":conditions,"exceptions":exceptions,"methods":methods,"sources":sources,"provenance_ids":_source_ids(records),"missing_parts":missing,"truncated":bundle["walk"]["truncated"],"business_status":_status(missing,bundle["walk"]["truncated"]),"lexical_merge_performed":False}
    if op=="method.applicability.resolve.graph":
        mid=p.get("method_id"); bundle=_record_bundle(ctx,mid,2,1500); method=bundle["root"]; recs=bundle["walk"]["records"]; edges=bundle["walk"]["relations"]
        domains=[x for x in recs if x.get("id")!=mid and (_kind(ctx,x.get("id")) in {"domain_schema_v032","domain_schema_v039"} or x.get("record_type")=="domain_schema")]; phenomena=[x for x in recs if _kind(ctx,x.get("id")) in {"phenomenon","world_event","explanatory_model"}]; prerequisites=[x for x in recs if any(x.get(k) for k in ("prerequisites","preconditions","conditions_required"))]; instruments=[x for x in recs if _kind(ctx,x.get("id")) in {"instrument","tool","source_capability"} or x.get("instrument")]; applications=[e for e in edges if e.get("predicate") in {"APPLIED_TO","STUDIES","USED_FOR","METHOD_FOR","APPLIES_TO"}]
        missing=[k for k,v in (("method",method),("linked_domain",domains),("linked_phenomenon_or_application",phenomena or applications),("prerequisites_or_conditions",prerequisites if method and any(method.get(k) for k in ("prerequisites","preconditions","conditions_required")) else [x for x in edges if x.get("predicate") in {"REQUIRES","CONDITIONED_BY","HAS_PRECONDITION"}])) if not v]
        requested_domain=p.get("domain"); requested_phen=p.get("phenomenon_id"); checks=[]
        if requested_domain is not None: checks.append({"dimension":"domain","requested":requested_domain,"matches_explicit_record":any(x.get("domain")==requested_domain or x.get("name")==requested_domain for x in domains)})
        if requested_phen is not None: checks.append({"dimension":"phenomenon","requested":requested_phen,"matches_explicit_relation":any(_other(e,mid)==requested_phen for e in edges)})
        if any(not x["matches_explicit_record"] if "matches_explicit_record" in x else not x["matches_explicit_relation"] for x in checks): missing.append("requested_context_matches_explicit_graph_links")
        applicability="APPLICABLE_WITH_EXPLICIT_LINK" if checks and all(x["matches_explicit_record"] for x in checks) and not missing else "NOT_ESTABLISHED"
        return {"method":method,"domains":domains,"phenomena":phenomena,"prerequisites":prerequisites,"instruments":instruments,"applications":applications,"context_checks":checks,"applicability":applicability,"missing_parts":missing,"truncated":bundle["walk"]["truncated"],"business_status":_status(missing,bundle["walk"]["truncated"]),"transfer_inferred":False}
    if op=="path.accessible.bundle.resolve":
        rid=p.get("path_id"); bundle=_record_bundle(ctx,rid,p.get("depth",2),p.get("edge_budget",2000)); recs=bundle["walk"]["records"]; root=bundle["root"]; resources=[x for x in recs if _kind(ctx,x.get("id")) in {"source","evidence"}]; knowledge=[x for x in recs if _kind(ctx,x.get("id")) in {"knowledge","concept","assertion","semantic_proposition","knowledge_summary","explanatory_model","mathematical_expression"}]; methods=[x for x in recs if _kind(ctx,x.get("id")) in _METHOD]; evidence=[e for e in bundle["walk"]["relations"] if e.get("provenance_ids") or e.get("evidence_ids")]; missing=[k for k,v in (("path",root),("resource_or_source",resources),("accessible_knowledge",knowledge),("exploitation_method",methods)) if not v]
        return {"path":root,"resources":resources,"knowledge":knowledge,"methods":methods,"evidence":evidence,"missing_parts":missing,"truncated":bundle["walk"]["truncated"],"business_status":_status(missing,bundle["walk"]["truncated"]),"access_authorization_inferred":False}
    if op=="phenomenon.g1g2g3.reconstruct":
        rid=p.get("phenomenon_id"); bundle=_record_bundle(ctx,rid,p.get("depth",2),p.get("edge_budget",2000)); root=bundle["root"]; recs=bundle["walk"]["records"]; edges=bundle["walk"]["relations"]
        g1=[x for x in recs if _kind(ctx,x.get("id")) in {"assertion","semantic_proposition","knowledge"}]; g2=[x for x in recs if _kind(ctx,x.get("id")) in _CONCEPT]; g3=[x for x in recs if _kind(ctx,x.get("id")) in {"world_state","observation","scientific_variable","scientific_parameter","explanatory_model","scientific_model","physical_quantity","typed_world_representation"}]
        missing=[k for k,v in (("world_phenomenon",root),("G1_propositions",g1),("G2_concepts",g2),("G3_world_structures",g3)) if not v]
        return {"phenomenon":root,"G1":{"records":g1,"claim_kind":"linked propositions only"},"G2":{"records":g2,"claim_kind":"linked concepts only"},"G3":{"records":g3,"relations":edges,"claim_kind":"linked world structures only"},"relations":edges,"missing_parts":missing,"truncated":bundle["walk"]["truncated"],"business_status":_status(missing,bundle["walk"]["truncated"]),"representation_equated":False}
    if op=="knowledge.gap.triage.local":
        need_id=str(p.get("need_id") or stable_identifier("uwg-v040-knowledge-need",p.get("query"),p.get("anchor_ids",[]))); forms=_search_forms(ctx,p.get("query",""),p.get("limit",100),p.get("anchor_ids",[])); cov=_coverage(forms,p.get("required_forms")); results={k:[{"id":r.get("id"),"kind":_kind(ctx,r.get("id")),"label":r.get("label",r.get("title")),"provenance_ids":r.get("provenance_ids",[])} for r in v] for k,v in forms.items()}
        return {"need":{"id":need_id,"query":p.get("query",""),"anchor_ids":p.get("anchor_ids",[]),"epistemic_status":"knowledge_need"},"local_matches":results,"form_coverage":cov,"missing_forms":cov["missing_forms"],"coverage_status":"FORMS_MISSING" if cov["missing_forms"] else "FORMS_PRESENT_REVIEW_REQUIRED","acquisition_required":bool(cov["missing_forms"]),"network_requested":False,"search_scope":"local candidate lexical retrieval only; bounded query results are candidates, not an exhaustive semantic resolution","semantic_question_resolved":False,"business_status":"PARTIAL_RESULT"}
    if op=="knowledge.gap.workflow.start":
        triage=_run("knowledge.gap.triage.local",ctx,p,registry); job_id=str(p.get("job_id") or stable_identifier("uwg-v040-gap-job",triage["need"]["id"])); state={"version":"V0.40","need":triage["need"],"required_forms":triage["form_coverage"]["required_forms"],"seen_ids":sorted({x["id"] for rows in triage["local_matches"].values() for x in rows}),"cursor":0,"search_limit":max(1,min(int(p.get("limit",100)),1000)),"missing_forms":triage["missing_forms"],"coverage_status":triage["coverage_status"],"business_status":"PARTIAL_RESULT","semantic_question_resolved":False,"acquisition_requested":False,"steps":[{"stage":"local_retrieval","record_count":sum(len(x) for x in triage["local_matches"].values())}]}; ctx.store.save_job(job_id,"waiting_for_knowledge" if triage["missing_forms"] else "ready_for_review",state); ctx.store.save_event("v040.knowledge_gap.started",{"job_id":job_id,"need_id":triage["need"]["id"],"initial_match_count":len(state["seen_ids"]),"missing_forms":state["missing_forms"]}); return {"job_id":job_id,"status":state["coverage_status"],"business_status":"PARTIAL_RESULT","semantic_question_resolved":False,"initial_matches":triage["local_matches"],"missing_forms":triage["missing_forms"],"resume_available":True,"network_requested":False}
    if op=="knowledge.gap.workflow.resume":
        job_id=str(p.get("job_id","")); row=ctx.store.db.execute("SELECT status,payload FROM jobs WHERE id=?",(job_id,)).fetchone()
        if not row: return {"job_id":job_id,"status":"BLOCKED","missing_parts":["persisted_job"],"resume_available":False}
        state=json.loads(row["payload"]); need=state["need"]; supplied=[str(x) for x in p.get("new_record_ids",[])]; limit=min(1000,max(state.get("search_limit",100),state.get("search_limit",100)+max(1,int(p.get("page_size",100))))); forms=_search_forms(ctx,need.get("query",""),limit,[*need.get("anchor_ids",[]),*state.get("seen_ids",[]),*supplied]); cov=_coverage(forms,state.get("required_forms")); current={x["id"] for values in forms.values() for x in values}; newly=sorted(current-set(state.get("seen_ids",[]))); coverage="FORMS_MISSING" if cov["missing_forms"] else "FORMS_PRESENT_REVIEW_REQUIRED"; state.update({"seen_ids":sorted(current),"cursor":len(current),"search_limit":limit,"missing_forms":cov["missing_forms"],"coverage_status":coverage,"business_status":"PARTIAL_RESULT","semantic_question_resolved":False,"steps":state.get("steps",[])+[{"stage":"resume_local_retrieval","new_ids":newly,"provided_acquired_ids":supplied}]}); ctx.store.save_job(job_id,"ready_for_review" if not cov["missing_forms"] else "waiting_for_knowledge",state); ctx.store.save_event("v040.knowledge_gap.resumed",{"job_id":job_id,"new_ids":newly,"provided_acquired_ids":supplied,"missing_forms":cov["missing_forms"]}); return {"job_id":job_id,"status":coverage,"business_status":"PARTIAL_RESULT","semantic_question_resolved":False,"newly_seen_records":newly,"form_coverage":cov,"missing_forms":cov["missing_forms"],"resume_available":True,"network_requested":False,"acquired_record_ids_consumed":supplied}
    if op=="knowledge.relation.gap.candidates.discover":
        rid=p.get("record_id"); bundle=_record_bundle(ctx,rid,1,p.get("edge_budget",2000)); forms=bundle["forms"]; missing=[x for x in (p.get("required_forms") or list(_KINDS)) if not forms.get(x)]; # report existing two-hop paths from root to available nodes as connection candidates
        wide=_walk(ctx,[rid] if rid else [],max(1,min(int(p.get("depth",2)),3)),p.get("edge_budget",2000)); direct={e.get("id") for e in bundle["walk"]["relations"]}; candidates=[]
        for edge in wide["relations"]:
            if edge.get("id") in direct: continue
            a=edge.get("subject_id"); b=edge.get("object_id"); ka=_kind(ctx,a); kb=_kind(ctx,b)
            fa=[f for f,kinds in _KINDS.items() if ka in kinds]; fb=[f for f,kinds in _KINDS.items() if kb in kinds]
            if any(x in missing for x in fa+fb): candidates.append({"existing_relation":edge,"endpoint_kinds":[ka,kb],"forms":[fa,fb],"status":"existing_indirect_connection_candidate","relation_asserted":False})
        return {"record_id":rid,"candidate_connections":candidates[:1000],"missing_forms":missing,"truncated":wide["truncated"],"relation_asserted":False,"absence_claimed":False}
    if op=="knowledge.relation.reviewed.integrate":
        candidate=p.get("candidate",{}); missing=[]; a=candidate.get("subject_id"); b=candidate.get("object_id"); pred=candidate.get("predicate"); ev=candidate.get("evidence_ids",[]); src=candidate.get("provenance_ids",[])
        if not a or not _node(ctx,a): missing.append("existing_subject_record")
        if not b or not _node(ctx,b): missing.append("existing_object_record")
        if not pred: missing.append("relation_predicate")
        if candidate.get("epistemic_status") not in {"candidate","reviewed_candidate"}: missing.append("candidate_epistemic_status")
        if p.get("review_status")!="accepted" or not p.get("reviewer_id"): missing.append("explicit_acceptance_and_reviewer")
        missing.extend(x for x in [*ev,*src] if not _node(ctx,x))
        if missing: return {"relation_id":candidate.get("id"),"persisted":False,"epistemic_status":"candidate","missing_parts":list(dict.fromkeys(missing)),"authority_changed":False}
        edge={**candidate,"id":candidate.get("id") or stable_identifier("uwg-v040-reviewed-relation",a,pred,b,ev,src),"subject_id":a,"object_id":b,"predicate":pred,"epistemic_status":"reviewed_candidate","reviewer_id":p["reviewer_id"],"reviewed_at":utc_now(),"scientific_truth_authority_inferred":False}; ctx.store.put_edge(edge); return {"relation_id":edge["id"],"persisted":True,"epistemic_status":"reviewed_candidate","missing_parts":[],"authority_changed":False,"kx108_authority_changed":False}
    if op=="knowledge.synthesis.from.structure.native":
        rid=p.get("record_id"); bundle=_record_bundle(ctx,rid,p.get("depth",2),p.get("edge_budget",2000)); forms=bundle["forms"]; edges=bundle["walk"]["relations"]; records=bundle["walk"]["records"]
        sections={"world":{"items":forms["world"]},"conceptual":{"items":forms["conceptual"],"properties":_field_values(records,["definition","properties","value","unit"])},"methodological":{"items":forms["methodological"]},"paths_and_provenance":{"items":forms["paths"],"source_ids":_source_ids(records)},"relations":{"items":edges}}
        missing=[k for k,v in forms.items() if not v]; synth={"record_id":rid,"sections":sections,"open_questions":[{"missing_form":x,"question":f"Which justified records or methods can supply the {x} form?"} for x in missing],"scope":{"depth":p.get("depth",2),"edge_pages":bundle["walk"]["edge_pages"],"truncated":bundle["walk"]["truncated"]},"provenance_ids":_source_ids(records),"epistemic_status":"derived_structural_synthesis","passage_concatenation":False,"unsupported_claims_added":False}; status=_status(missing,bundle["walk"]["truncated"]); persisted=False
        if p.get("persist") and bundle["root"]:
            sid=stable_identifier("uwg-v040-structural-synthesis",rid,hashlib.sha256(_json(sections).encode()).hexdigest()); synth["id"]=sid; synth["created_at"]=utc_now(); ctx.store.put_node(synth,"knowledge_synthesis_v040"); ctx.store.save_event("v040.structured_synthesis.persisted",{"synthesis_id":sid,"record_id":rid,"provenance_ids":synth["provenance_ids"],"status":_status(missing,bundle["walk"]["truncated"])}); persisted=True
        return {"synthesis":synth,"missing_sections":missing,"provenance_ids":synth["provenance_ids"],"business_status":status,"persisted":persisted}
    if op=="representation.forms.project.native":
        rid=p.get("record_id"); bundle=_record_bundle(ctx,rid,p.get("depth",2),p.get("edge_budget",2000)); walk=bundle["walk"]; forms=bundle["forms"]; requested=p.get("requested_views") or ["graph","four_forms","chronology","hierarchy"]
        views={}; missing=[]; losses={}
        for view in requested:
            if view=="graph": views[view]={"nodes":walk["records"],"relations":walk["relations"]}; losses[view]=[]
            elif view=="four_forms": views[view]=forms; losses[view]=[]
            elif view=="chronology":
                items=[x for x in walk["records"] if _kind(ctx,x.get("id")) in {"world_event","world_period","temporal_frame"} or x.get("temporal") or x.get("valid_time")]; views[view]={"records":items,"time_fields_preserved":True}; losses[view]=[]
                if not items: missing.append(view)
            elif view=="hierarchy":
                items=[e for e in walk["relations"] if e.get("predicate") in {"PART_OF","HAS_PART","PARENT_OF","CHILD_OF","MEMBER_OF","HAS_MEMBER"}]; views[view]={"relations":items,"hierarchy_type_claimed":False}; losses[view]=[]
                if not items: missing.append(view)
            else: missing.append(view)
        return {"views":views,"identity_map":{x.get("id"):x.get("id") for x in walk["records"]},"losses":losses,"missing_views":missing,"truncated":walk["truncated"],"business_status":_status(missing,walk["truncated"]),"projection_inferred":False}
    if op=="science.world.chain.resolve":
        rid=p.get("record_id"); bundle=_record_bundle(ctx,rid,p.get("depth",2),p.get("edge_budget",2500)); records=bundle["walk"]["records"]; edges=bundle["walk"]["relations"]
        models=[x for x in records if _kind(ctx,x.get("id")) in {"explanatory_model","scientific_model"}]; laws=[x for x in records if _kind(ctx,x.get("id")) in {"law","scientific_law"} or x.get("record_type")=="scientific_law"]; exprs=[x for x in records if _kind(ctx,x.get("id"))=="mathematical_expression" or x.get("equation") or x.get("expression")]; params=[x for x in records if _kind(ctx,x.get("id")) in {"scientific_variable","scientific_parameter","physical_quantity"}]; methods=[x for x in records if _kind(ctx,x.get("id")) in _METHOD]; observations=[x for x in records if _kind(ctx,x.get("id"))=="observation"]
        conditions=[x for x in records if any(x.get(k) for k in ("conditions","conditions_of_validity","assumptions"))]; units=[{"record_id":x.get("id"),"unit":x.get("unit"),"value":x.get("value"),"provenance_ids":x.get("provenance_ids",[])} for x in params if x.get("unit") is not None]
        missing=[k for k,v in (("linked_law_or_model",laws or models),("expression",exprs or [x for x in models if x.get("equation") or x.get("expression")]),("variables_and_parameters",params),("conditions",conditions),("units",units),("applicable_method",methods),("compatible_observation",observations)) if not v]
        calculation=None
        if p.get("calculate"):
            model=next((x for x in models if x.get("equation") or x.get("expression")),None); values=p.get("context",{}).get("values",{})
            if model and values and all(isinstance(v,(int,float)) and not isinstance(v,bool) for v in values.values()):
                expression=model.get("equation",model.get("expression")); calculation=registry.invoke("science.expression.evaluate.typed_v039",ctx,{"expression":expression,"values":values,"output_unit":model.get("output_unit")})
            else: missing.append("explicit_numeric_values_and_expression_for_calculation")
        return {"phenomenon":bundle["root"],"laws":laws,"models":models,"expressions":exprs,"variables":params,"parameters":params,"conditions":conditions,"units":units,"methods":methods,"observations":observations,"relations":edges,"calculation":calculation,"missing_parts":list(dict.fromkeys(missing)),"truncated":bundle["walk"]["truncated"],"business_status":_status(list(dict.fromkeys(missing)),bundle["walk"]["truncated"]),"calculation_is_not_observation":True,"scientific_validation_established":False}
    if op=="representation.crossform.compare.graph":
        ids=[p.get("left_id"),p.get("right_id")]; bundles=[_record_bundle(ctx,rid,p.get("depth",1),p.get("edge_budget",1500)) for rid in ids]; forms=[b["forms"] for b in bundles]; shared=[x for x in _KINDS if forms[0].get(x) and forms[1].get(x)]; diff=[x for x in _KINDS if bool(forms[0].get(x))!=bool(forms[1].get(x))]; preds=[{e.get("predicate") for e in b["walk"]["relations"]} for b in bundles]; return {"shared_forms":shared,"different_forms":diff,"shared_predicates":sorted(preds[0]&preds[1]),"different_predicates":{"left_only":sorted(preds[0]-preds[1]),"right_only":sorted(preds[1]-preds[0])},"provenance_comparison":{"left":_source_ids(bundles[0]["walk"]["records"]),"right":_source_ids(bundles[1]["walk"]["records"])},"equivalence_claimed":False,"truncated":any(b["walk"]["truncated"] for b in bundles),"records_compared":ids}
    raise ValueError(f"No V0.40 implementation for {op}")

def install_universal_convergence_v040(engine,registry):
    existing={x["name"] for x in registry.descriptors()}
    for family,key,description in SPECS:
        name=f"{key}_v040"
        if name in existing: raise ValueError(f"duplicate V0.40 operation {name}")
        def handler(ctx,payload,_op=key):
            if not isinstance(payload,dict): raise ValueError("V0.40 inputs must be an object")
            return _run(_op,ctx,payload,registry)
        inputs,outputs=FIELDS[key]
        registry.register(CapabilityDescriptor(name=name,version="0.40",description=description,inputs=[f"field: {x}; handler validates conditional requirements" for x in inputs],outputs=[f"result: {x}" for x in outputs]),handler)
