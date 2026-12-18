"""Advanced, graph-backed UWG operators for the V0.37 functional traversal.

Each public operation has a distinct contract and performs bounded work against
the canonical runtime. Search receipts state when a budget or persisted edge
page prevents an exhaustive conclusion. No operator promotes candidate links.
"""
from __future__ import annotations

import ast
import hashlib
import json
import math
from collections import defaultdict, deque
from typing import Any

from .contracts import CapabilityDescriptor
from .universal_traversal_v036 import _bfs, _neighbors, _record_relation


def _json(v):
    return json.dumps(v, ensure_ascii=False, sort_keys=True, separators=(",", ":"), default=str)


def _list(p, key, cap=1000):
    value = p.get(key, [])
    if not isinstance(value, list) or len(value) > cap:
        raise ValueError(f"{key} must be a list of at most {cap} items")
    return value


def _edges(ctx, node, direction="both", limit=500, predicate=None, domain=None, cursor=None):
    if not node:
        return [], False
    page=ctx.store.edge_page(participant_id=str(node),direction=direction,cursor=cursor,
        limit=max(1,min(int(limit),2000)),predicate=predicate,semantic_domain=domain)
    return page["items"],page["has_more"]


def _ids(p, key="record_ids", cap=100):
    return [str(x) for x in _list(p, key, cap) if x]


def _other(edge, node):
    return edge.get("object_id") if edge.get("subject_id") == node else edge.get("subject_id")


def _unit_dimension(unit):
    if not unit: return None
    try:
        import pint
        return str((1*pint.UnitRegistry()(str(unit))).dimensionality)
    except Exception:
        return None


def _node_signature(ctx, node, limit=500):
    es, more = _edges(ctx, node, "both", limit)
    return ({(e.get("predicate"), ctx.store.node_kind(_other(e, node))) for e in es}, es, more)


def _num(v):
    if isinstance(v, bool) or not isinstance(v, (int, float)) or not math.isfinite(float(v)):
        raise ValueError("finite numeric value required")
    return float(v)


def _walk(ctx, seeds, depth=3, budget=1000, predicates=None, domains=None, page_size=500, edge_page_budget=2000):
    depth = max(0, min(int(depth), 10)); budget = max(1, min(int(budget), 10000))
    pred = set(predicates or []); dom = set(domains or [])
    page_size=max(1,min(int(page_size),1000)); edge_page_budget=max(1,min(int(edge_page_budget),5000))
    seen = set(seeds); frontier = deque((s, 0) for s in seeds); edges = {}; expanded = 0; edge_pages=0; truncated = False
    while frontier and expanded < budget:
        node, level = frontier.popleft()
        if level >= depth: continue
        cursor=None; expanded += 1
        while edge_pages<edge_page_budget:
            page, more = _edges(ctx, node, "both", page_size,
                predicate=next(iter(pred)) if len(pred)==1 else None,
                domain=next(iter(dom)) if len(dom)==1 else None,cursor=cursor)
            edge_pages+=1
            for e in page:
                sem = e.get("semantic") or {}; d = sem.get("domain") or e.get("domain")
                if pred and e.get("predicate") not in pred: continue
                if dom and d not in dom: continue
                edges[e["id"]] = e
                other = _other(e, node)
                if other and other not in seen:
                    seen.add(other); frontier.append((other, level + 1))
            if not more: break
            if edge_pages>=edge_page_budget:
                truncated=True; break
            # Edge IDs are the keyset cursor used by GraphStore.edge_page.
            cursor=page[-1]["id"] if page else None
            if cursor is None:
                truncated=True; break
        if edge_pages>=edge_page_budget and more and frontier:
            truncated=True
    complete = not frontier and not truncated
    return {"node_ids": sorted(seen), "nodes": [ctx.store.get_node(x) for x in sorted(seen) if ctx.store.get_node(x)],
            "relations": [_record_relation(x) for x in edges.values()], "expanded_nodes": expanded,"edge_pages":edge_pages,
            "frontier": [{"node_id": n, "depth": d} for n, d in frontier], "complete": complete,
            "status": "COMPLETE" if complete else "PARTIAL_BUDGET_OR_PAGE", "absence_proven": complete}


def _connected_components(rows, links):
    parent = {str(x): str(x) for x in rows}
    def find(x):
        while parent[x] != x:
            parent[x] = parent[parent[x]]; x = parent[x]
        return x
    for a, b in links:
        a = str(a); b = str(b)
        if a in parent and b in parent:
            ra, rb = find(a), find(b)
            if ra != rb: parent[rb] = ra
    groups = defaultdict(list)
    for x in parent: groups[find(x)].append(x)
    return [sorted(v) for v in groups.values()]


def _safe_eval(expression, values):
    source=str(expression)
    if len(source)>1000: raise ValueError("expression exceeds 1000 characters")
    try: tree=ast.parse(source,mode="eval")
    except SyntaxError as exc: raise ValueError(f"invalid expression syntax: {exc.msg}") from exc
    if sum(1 for _ in ast.walk(tree))>256: raise ValueError("expression exceeds 256 syntax nodes")
    env={k:_num(v) for k,v in values.items()}
    def evaluate(n):
        if isinstance(n,ast.Expression): return evaluate(n.body)
        if isinstance(n,ast.Constant) and isinstance(n.value,(int,float)) and not isinstance(n.value,bool): value=float(n.value)
        elif isinstance(n,ast.Name) and n.id in env: value=env[n.id]
        elif isinstance(n,ast.UnaryOp) and isinstance(n.op,(ast.USub,ast.UAdd)):
            x=evaluate(n.operand); value=-x if isinstance(n.op,ast.USub) else x
        elif isinstance(n,ast.BinOp) and isinstance(n.op,(ast.Add,ast.Sub,ast.Mult,ast.Div,ast.Pow,ast.Mod)):
            a,b=evaluate(n.left),evaluate(n.right)
            if isinstance(n.op,ast.Add): value=a+b
            elif isinstance(n.op,ast.Sub): value=a-b
            elif isinstance(n.op,ast.Mult): value=a*b
            elif isinstance(n.op,ast.Div): value=a/b
            elif isinstance(n.op,ast.Mod): value=a%b
            else:
                if abs(b)>100: raise ValueError("exponent magnitude exceeds 100")
                value=a**b
        else: raise ValueError("expression contains an unsupported operation or undeclared variable")
        if not math.isfinite(float(value)) or abs(value)>1e100: raise ValueError("calculation result exceeds finite safety bounds")
        return value
    try: return evaluate(tree)
    except (SyntaxError,ZeroDivisionError,OverflowError) as exc: raise ValueError(f"expression cannot be evaluated: {exc}") from exc


# 10 functional blocks, 12 distinct operations per block. IDs are versioned and
# counted once; shared helper calls are not separate capabilities.
_BLOCKS = {
"F01_GRAPH": [
 ("graph.relevance.subgraph", "Build a bounded relevant subgraph from multiple persisted anchors and declared relation filters."),
 ("graph.anchors.search", "Intersect graph neighborhoods around multiple persisted anchor records."),
 ("graph.dependencies.indirect", "Trace indirect prerequisite and dependency edges with an explicit depth and budget."),
 ("graph.paths.intersection", "Find common persisted nodes and relations across separately explored routes."),
 ("graph.domains.navigate", "Navigate a persisted graph route while retaining domain transitions per edge."),
 ("graph.structures.similar", "Compare persisted neighborhood signatures without asserting semantic identity."),
 ("graph.invariants.search", "Find fields equal across persisted records and label them as candidate invariants."),
 ("graph.correspondence.partial", "Align partially overlapping records by explicit fields and report unmatched evidence."),
 ("graph.representations.relate", "Retrieve representation links and connected representation records from the graph."),
 ("graph.dependencies.open", "Identify declared dependency edges whose endpoint is absent from the candidate graph."),
 ("graph.exploration.resume", "Resume a serialized bounded frontier without implying earlier omitted work was exhaustive."),
 ("graph.frontier.reconcile", "Deduplicate and reconcile persisted exploration frontiers by node and remaining depth."),
],
"F03_F05_CONCEPT": [
 ("concept.structure.decompose", "Decompose a persisted concept into available parts, properties, functions and conditions."),
 ("concept.definition.from_graph", "Reconstruct a structured definition from linked persisted facts and evidence references."),
 ("concept.properties.necessary", "Compare required-property declarations with properties supported by the graph."),
 ("concept.properties.characteristic", "Compare characteristic property sets while retaining unknown and candidate values."),
 ("concept.compare.contextual", "Compare concepts under matching domain, period, language and reference-frame context."),
 ("concept.near.distinguish", "Expose differences between lexically or structurally near concepts without merging them."),
 ("concept.mechanism.extract", "Extract persisted component, interaction, condition and transformation links for a concept."),
 ("concept.knowledge.gaps", "Report absent definition aspects and unresolved linked prerequisites for a concept."),
 ("summary.explanatory.build", "Build an explanatory structure from persisted definitions, mechanism links and limits."),
 ("summary.transversal.build", "Compare graph-linked facts across domains and produce a provenance-bearing synthesis candidate."),
 ("summary.granularity.project", "Project a persisted synthesis to selected available fields and report omitted information."),
 ("concept.definition.levels", "Reconstruct nested concept definitions through persisted broader and narrower links."),
],
"F07_WORLD": [
 ("system.compose.persisted", "Compose a system representation from persisted subsystem and interface relations."),
 ("system.subsystems.resolve", "Resolve directly linked subsystems and identify missing referenced subsystem records."),
 ("system.constituents.retrieve", "Retrieve constituents by declared part-whole predicates from indexed graph pages."),
 ("system.states.compare.persisted", "Compare two persisted state records and report changed, shared and unknown fields."),
 ("system.variables.resolve", "Resolve state variables from persisted measurements, properties and model references."),
 ("system.interactions.map", "Map persisted interactions among the recorded constituents of a system."),
 ("system.dependencies.resolve", "Resolve system dependency edges and label absent endpoints as open dependencies."),
 ("system.transitions.compose", "Compose compatible persisted state-transition records in declared temporal order."),
 ("system.invariants.compare", "Compare declared properties across system states as candidate invariants or changes."),
 ("system.flows.reconstruct", "Reconstruct recorded input, output and transfer flows without inferring unrecorded quantities."),
 ("system.feedback.detect", "Identify explicit feedback cycles in a bounded interaction subgraph."),
 ("system.mechanisms.compare", "Compare persisted mechanism structures by components, predicates and conditions."),
],
"F02_F06_CROSSDOMAIN": [
 ("domain.correspondence.concepts", "Propose concept correspondences only from shared identifiers or explicit graph alignment."),
 ("domain.correspondence.structures", "Compare typed relation structures across declared source and target domains."),
 ("domain.mechanisms.compare", "Compare recorded mechanism components and conditions across domain boundaries."),
 ("domain.dimensions.compatible", "Check dimensional compatibility of declared variables and units using available metadata."),
 ("domain.methods.compatible", "Assess method transfers against explicit target-domain prerequisites and limitations."),
 ("domain.analogy.conditional", "Construct a conditional analogy with explicit shared and divergent structural facts."),
 ("domain.differences.identify", "Report domain-specific properties and relations not shared by the compared schemas."),
 ("domain.invariants.identify", "Find common explicitly recorded properties across domain-specific representations."),
 ("domain.representation.transfer", "Transfer selected representation fields under an explicit mapping and loss report."),
 ("domain.method.transfer.candidate", "Create a method-transfer candidate while preserving unresolved assumptions."),
 ("domain.transfer.limits.qualify", "Qualify transfer limits from declared scope, conditions, units and required tools."),
 ("domain.schema.dependencies", "Build a dependency graph among schema properties, relations and declared constraints."),
],
"F08_REPRESENTATIONS": [
 ("representation.text.to.claims", "Extract bounded claim candidates from structured lines while retaining source offsets."),
 ("representation.claims.to.graph", "Persist explicitly supplied typed claims as candidate graph nodes and relations."),
 ("representation.graph.to.concepts", "Project a bounded graph substructure into concept and relation records."),
 ("representation.equation.parse", "Parse a safe arithmetic expression into an operator tree without executing source code."),
 ("representation.table.to.series", "Convert declared table columns into typed series and report missing or incompatible values."),
 ("representation.series.to.states", "Transform ordered data points into candidate states with preserved timestamps and units."),
 ("representation.states.to.differences", "Compute field-level differences between sequential states with provenance references."),
 ("representation.timeline.project", "Project persisted temporal relations into a bounded chronological view."),
 ("representation.graph.to.cloud", "Project persisted records onto explicitly declared compatible dimensions."),
 ("representation.aggregate.reconstruct", "Reconstruct aggregate members only when persisted membership edges are available."),
 ("representation.losses.compare", "Compare before-and-after structures and enumerate unavailable or altered information."),
 ("representation.transform.chain", "Execute registered pure V0.36 transforms in sequence and retain per-step receipts."),
],
"F15_SCIENCE": [
 ("science.system.variables.inspect", "Inspect variables and parameters in a bounded safe symbolic system."),
 ("science.system.rank.assess", "Assess equation-system rank when SymPy is installed and inputs are explicit."),
 ("science.expression.differentiate", "Differentiate a safe symbolic expression with the local symbolic dependency."),
 ("science.expression.integrate", "Integrate a safe symbolic expression over a declared variable when supported."),
 ("science.equation.substitute", "Substitute explicit values into a safe expression and return units separately."),
 ("science.numeric.solve.bracket", "Solve a scalar continuous root on an explicit sign-changing bracket with iteration limits."),
 ("science.dimension.compatibility", "Compare declared physical dimensions and return unresolved unit metadata."),
 ("science.sensitivity.parameters", "Compute bounded finite-difference sensitivities for explicitly supplied parameters."),
 ("science.series.trend", "Summarize ordered numeric series with count, range and local changes, not causal claims."),
 ("science.series.align", "Align series by exact timestamps and report unmatched observations."),
 ("science.model.observation.compare", "Compare model predictions to compatible persisted observations with residuals."),
 ("science.measurement.parameters.resolve", "Resolve model parameters from linked measured-value records with original units."),
],
"F13_F14_METHOD_PATH": [
 ("method.applicable.search", "Find persisted methods matching a problem objective and available prerequisites."),
 ("method.inputs.resolve", "Resolve method input records and separately report missing or incompatible inputs."),
 ("method.outputs.plan", "Determine which declared method outputs can be consumed by downstream registered capabilities."),
 ("method.steps.partial.order", "Construct a partial order from persisted step dependencies and preserve cycles."),
 ("method.operations.compose", "Compose compatible registered operation IDs with explicit typed handoffs."),
 ("method.intermediate.reconstruct", "Reconstruct a prior method intermediate from persisted result and provenance links."),
 ("path.multiway.search", "Search bounded routes from several anchors to a shared persisted target."),
 ("path.conditioned.search", "Search paths filtered by explicit predicates, domain and epistemic conditions."),
 ("path.alternative.qualify", "Compare alternative routes by length, provenance coverage and known access constraints."),
 ("path.obstacles.preserve", "Retrieve recorded obstacles and unresolved dependencies along a persisted path."),
 ("path.trajectory.resume", "Resume an interrupted traversal from its persisted frontier and cursor."),
 ("path.residuals.qualify", "Report unfulfilled route requirements and distinguish them from exhausted search."),
],
"F16_F17_CAPITAL": [
 ("knowledge.record.reconstruct", "Reconstruct a versioned knowledge record and linked evidence from canonical storage."),
 ("knowledge.relations.reconstruct", "Reconstruct selected persisted relations and endpoint records for knowledge IDs."),
 ("knowledge.dependencies.reconstruct", "Reconstruct dependency closure within an explicit depth and edge budget."),
 ("knowledge.representations.retrieve", "Retrieve persisted representations connected by explicit representation relations."),
 ("knowledge.condense.structured", "Condense typed knowledge fields while retaining conditions, negatives and modality markers."),
 ("knowledge.canonical.reuse", "Resolve canonical record references without merging contextual variants."),
 ("knowledge.reconstruction.compare", "Compare a reconstructed value against a supplied expected structure field by field."),
 ("knowledge.constraints.preserve", "Carry conditions, negations, modalities and exceptions into a structured reuse payload."),
 ("knowledge.results.reactivate", "Retrieve prior calculation, observation or method result records without replay."),
 ("knowledge.restart.verify", "Verify persisted record and relation references after a new runtime context is supplied."),
 ("knowledge.summary.expand", "Expand a condensed summary only from its listed persisted source references."),
 ("knowledge.losses.qualify", "Qualify information unavailable from a condensed record and its cited canonical references."),
],
"F18_COMPOSITES": [
 ("composite.phenomenon.reconstruct", "Compose indexed phenomenon retrieval, constituent lookup and condition reporting."),
 ("composite.concept.explain", "Compose definition, properties, relations, methods and available representations."),
 ("composite.law.calculate", "Resolve a persisted law model, check parameters and units, then calculate when complete."),
 ("composite.event.context", "Compose persisted event, interval, territory and concept records without causal inference."),
 ("composite.structures.compare", "Compare two persisted cross-domain structures and expose correspondences and differences."),
 ("composite.knowledge.export", "Retrieve a persisted knowledge subgraph and export a provenance-bearing summary view."),
 ("composite.observation.revise", "Compare an observation with a model and create a revision candidate, never an automatic replacement."),
 ("composite.method.execute", "Execute an authorized registered operation sequence using caller-approved bindings."),
 ("composite.representation.rebuild", "Rebuild a requested view from graph members and report missing persisted components."),
 ("composite.domain.extend.exercise", "Exercise a dynamic domain contract against records, relations and shared graph operators."),
 ("composite.open.dependencies", "Collect open dependencies across a bounded composed result and rank by explicit type only."),
 ("composite.receipt.persist", "Persist a composition receipt with input, output references and partial-completion status."),
],
"F02_EXTENSIBILITY": [
 ("domain.record.validate", "Validate a record against a versioned domain schema and preserve unknown fields."),
 ("domain.relation.validate.context", "Validate relation endpoints and declared temporal, spatial and semantic context."),
 ("domain.unknown.fields.classify", "Partition observed fields into declared, unknown and structurally invalid groups."),
 ("domain.schema.infer.types", "Infer observed field types from supplied records without inferring field semantics."),
 ("domain.schema.mapping.apply", "Apply a validated field mapping to records and retain all unmapped source paths."),
 ("domain.schema.compatibility.diff", "Diff schema versions across properties, relations, units and constraints."),
 ("domain.reinterpret.preview", "Preview a new domain interpretation of a persisted record without mutating its source."),
 ("domain.requirements.resolve", "Resolve domain requirements to available graph records and report missing items."),
 ("domain.properties.revise", "Produce a versioned candidate property extension with explicit provenance references."),
 ("domain.relations.extend", "Extend an existing relation vocabulary while retaining its prior version and constraints."),
 ("domain.operations.discover", "Discover runtime operations compatible with a domain's declared input and output types."),
 ("domain.unanticipated.exercise", "Exercise general graph, representation and method operators on a declared unfamiliar domain."),
],
}

FAMILY_NAMES={"F01_GRAPH":"F01/F06","F03_F05_CONCEPT":"F03/F05","F07_WORLD":"F07","F02_F06_CROSSDOMAIN":"F02/F06","F08_REPRESENTATIONS":"F04/F08/F09/F10/F11/F12","F15_SCIENCE":"F15","F13_F14_METHOD_PATH":"F13/F14","F16_F17_CAPITAL":"F16/F17","F18_COMPOSITES":"F18","F02_EXTENSIBILITY":"F02"}
SPECS=[(FAMILY_NAMES[group], key, description) for group, items in _BLOCKS.items() for key, description in items]
if len(SPECS) != 120 or len({x[1] for x in SPECS}) != 120:
    raise RuntimeError("V0.37 must define 120 unique operation contracts")


def _get_facts(ctx, rid, limit=1500):
    cap=max(1,min(int(limit),10000)); page_size=min(500,cap); cursor=None; rows=[]; more=False; page_count=0; max_pages=20
    while page_count<max_pages and len(rows)<cap:
        page,more=_edges(ctx,rid,"both",min(page_size,cap-len(rows)),cursor=cursor)
        page_count+=1; rows.extend(page)
        if not more: return rows,False
        cursor=page[-1]["id"] if page else None
        if cursor is None: return rows,True
    return rows,bool(more)


def _run(op, ctx, p, registry):
    # Graph traversal block: every conclusion is bounded by indexed pages and
    # carries enough state to distinguish absence from incomplete exploration.
    if op == "graph.relevance.subgraph":
        seeds = _ids(p, "anchor_ids", 50)
        return _walk(ctx, seeds, p.get("depth", 2), p.get("budget", 800), p.get("predicates"), p.get("domains"))
    if op == "graph.anchors.search":
        anchors = _ids(p, "anchor_ids", 50); radius = max(1, min(int(p.get("radius", 1)), 4)); sets=[]; receipts=[]
        for a in anchors:
            w = _walk(ctx, [a], radius, p.get("budget_per_anchor", 400)); sets.append(set(w["node_ids"])); receipts.append({"anchor":a,"complete":w["complete"],"expanded":w["expanded_nodes"]})
        shared = sorted(set.intersection(*sets)) if sets else []
        return {"shared_nodes":shared,"anchor_receipts":receipts,"intersection_is_exhaustive":all(x["complete"] for x in receipts)}
    if op == "graph.dependencies.indirect":
        seeds=_ids(p,"anchor_ids",50); return _walk(ctx,seeds,p.get("depth",5),p.get("budget",1000),p.get("dependency_predicates",["DEPENDS_ON","REQUIRES","PREREQUISITE","USES"]))
    if op == "graph.paths.intersection":
        routes=_list(p,"routes",100); node_sets=[set(r.get("nodes",[])) for r in routes]; edge_sets=[set(r.get("relation_ids",[])) for r in routes]
        common_nodes=sorted(set.intersection(*node_sets)) if node_sets else []; common_edges=sorted(set.intersection(*edge_sets)) if edge_sets else []
        return {"common_nodes":common_nodes,"common_relation_ids":common_edges,"route_count":len(routes),"empty_input":not routes}
    if op == "graph.domains.navigate":
        start=p.get("start_id"); goal=p.get("goal_id"); out=_bfs(ctx,start,goal,direction="both",max_depth=p.get("max_depth",6),max_expansions=p.get("budget",1000),page_size=250,collect=1)
        domains=[]
        for edge in (out.get("paths") or [{}])[0].get("relations",[]): domains.append((edge.get("semantic") or {}).get("domain") or edge.get("domain") or "unspecified")
        out["domain_sequence"]=domains; out["domain_transitions"]=[(a,b) for a,b in zip(domains,domains[1:]) if a!=b]; return out
    if op == "graph.structures.similar":
        ids=_ids(p,"record_ids",100); signatures={i:_node_signature(ctx,i,p.get("edge_limit",300))[0] for i in ids}; pairs=[]
        for i,a in enumerate(ids):
            for b in ids[i+1:]:
                A,B=signatures[a],signatures[b]; union=A|B
                pairs.append({"left_id":a,"right_id":b,"shared_signature":sorted([list(x) for x in A&B]),"left_only":sorted([list(x) for x in A-B]),"right_only":sorted([list(x) for x in B-A]),"jaccard":len(A&B)/len(union) if union else None,"semantic_identity_inferred":False})
        return {"pairs":pairs}
    if op == "graph.invariants.search":
        rows=_list(p,"records",500); keys=set.intersection(*(set(r) for r in rows)) if rows else set(); return {"candidate_invariants":{k:rows[0][k] for k in sorted(keys) if all(r.get(k)==rows[0].get(k) for r in rows)},"record_count":len(rows),"invariance_scope":"supplied records only"}
    if op == "graph.correspondence.partial":
        left=p.get("left",{}); right=p.get("right",{}); fields=_list(p,"fields",100) or sorted(set(left)&set(right)); matched=[]; missing=[]; conflicts=[]
        for field in fields:
            a=left.get(field); b=right.get(field)
            (matched if a is not None and a==b else missing if a is None or b is None else conflicts).append({"field":field,"left":a,"right":b})
        return {"matched":matched,"missing":missing,"conflicts":conflicts,"identity_proven":False}
    if op == "graph.representations.relate":
        ids=_ids(p,"record_ids",100); matches=[]
        for rid in ids:
            es,more=_get_facts(ctx,rid); matches.extend({"record_id":rid,"relation":_record_relation(e),"endpoint":_other(e,rid)} for e in es if e.get("predicate") in {"REPRESENTS","HAS_REPRESENTATION","REPRESENTATION_OF","ENCODED_AS"})
        return {"links":matches,"page_truncated":more if ids else False}
    if op == "graph.dependencies.open":
        ids=_ids(p,"record_ids",1000); edge_ids=set(); missing=[]
        for rid in ids:
            es,_=_get_facts(ctx,rid,1000)
            for e in es:
                if e.get("predicate") in {"DEPENDS_ON","REQUIRES","PREREQUISITE","USES"}:
                    edge_ids.add(e["id"]); other=_other(e,rid)
                    if other and not ctx.store.get_node(other): missing.append({"relation_id":e["id"],"missing_endpoint":other})
        return {"dependency_relation_ids":sorted(edge_ids),"open_dependencies":missing}
    if op == "graph.exploration.resume":
        frontier=_list(p,"frontier",1000); goal=p.get("goal_id"); results=[]; budget=max(1,min(int(p.get("budget",200)),2000))
        for item in frontier[:budget]:
            r=_bfs(ctx,item.get("node_id"),goal,max_depth=item.get("remaining_depth",3),max_expansions=100,page_size=100,collect=1)
            results.append({"from":item.get("node_id"),"result":r})
        return {"results":results,"unprocessed_frontier":frontier[budget:],"complete":len(frontier)<=budget and all(x["result"]["complete"] for x in results)}
    if op == "graph.frontier.reconcile":
        rows=_list(p,"frontier",5000); best={}
        for row in rows:
            node=str(row.get("node_id")); depth=int(row.get("remaining_depth",0)); best[node]=max(depth,best.get(node,-1))
        return {"frontier":[{"node_id":n,"remaining_depth":d} for n,d in sorted(best.items())],"duplicates_removed":len(rows)-len(best)}

    # Conceptual operations retrieve and compare persisted knowledge; they do
    # not synthesize missing empirical facts.
    if op.startswith("concept.") or op.startswith("summary."):
        rid=p.get("concept_id",p.get("record_id")); rec=ctx.store.get_node(rid) if rid else None; es,more=_get_facts(ctx,rid,p.get("edge_limit",1200)); rel=[_record_relation(e) for e in es]
        groups={"definitions":[],"properties":[],"parts":[],"functions":[],"conditions":[],"mechanisms":[],"exceptions":[],"broader":[],"narrower":[]}
        patterns={"definitions":{"DEFINES","HAS_DEFINITION","DEFINITION_OF"},"properties":{"HAS_PROPERTY","CHARACTERIZED_BY","REQUIRES_PROPERTY"},"parts":{"HAS_PART","CONTAINS","COMPONENT_OF","CONSTITUENT_OF"},"functions":{"HAS_FUNCTION","FUNCTION_OF","ENABLES"},"conditions":{"UNDER_CONDITION","VALID_WHEN","REQUIRES_CONDITION"},"mechanisms":{"INTERACTS_WITH","TRANSFORMS","MECHANISM_COMPONENT","CAUSES_CANDIDATE"},"exceptions":{"EXCEPTION_TO","LIMITED_BY","NOT_APPLICABLE_WHEN"},"broader":{"BROADER_THAN","GENERALIZES","SUBCLASS_OF"},"narrower":{"NARROWER_THAN","SPECIALIZES","HAS_SUBCLASS"}}
        for name,preds in patterns.items(): groups[name]=[e for e in rel if e["predicate"] in preds]
        if op=="concept.structure.decompose": return {"record":rec,"components":groups["parts"],"properties":groups["properties"],"functions":groups["functions"],"conditions":groups["conditions"],"truncated":more}
        if op=="concept.definition.from_graph": return {"concept_id":rid,"label":(rec or {}).get("label"),**groups,"evidence_ids":(rec or {}).get("evidence_ids",[]),"completeness":"partial" if more or not groups["definitions"] else "available_facts_only"}
        if op=="concept.properties.necessary":
            required=set(p.get("required",[])); known={str(e["object_id"]) for e in groups["properties"]}; return {"satisfied":sorted(required&known),"missing_or_unrecorded":sorted(required-known),"complete":required<=known,"proof_of_necessity":False}
        if op=="concept.properties.characteristic": return {"characteristic_relations":groups["properties"],"epistemic_statuses":sorted({e["epistemic_status"] for e in groups["properties"]}),"truncated":more}
        if op=="concept.compare.contextual":
            left=ctx.store.get_node(p.get("left_id")) or {}; right=ctx.store.get_node(p.get("right_id")) or {}; keys=("domain","language","period","reference_frame"); common={k:left.get(k) for k in keys if left.get(k)==right.get(k)}; differing={k:[left.get(k),right.get(k)] for k in keys if left.get(k)!=right.get(k)}; return {"shared_context":common,"context_differences":differing,"comparison_scope":"metadata and linked facts","identity_inferred":False}
        if op=="concept.near.distinguish":
            a=ctx.store.get_node(p.get("left_id")) or {}; b=ctx.store.get_node(p.get("right_id")) or {}; sa=set((a.get("label") or "").casefold().split()); sb=set((b.get("label") or "").casefold().split()); return {"shared_label_terms":sorted(sa&sb),"left_label_terms":sorted(sa-sb),"right_label_terms":sorted(sb-sa),"distinct_record_ids":[p.get("left_id"),p.get("right_id")],"lexical_only":True}
        if op=="concept.mechanism.extract": return {"components":groups["parts"],"interactions":groups["mechanisms"],"conditions":groups["conditions"],"mechanism_status":"candidate" if groups["parts"] or groups["mechanisms"] else "not_recorded","truncated":more}
        if op=="concept.knowledge.gaps":
            missing=[name for name,rows in groups.items() if not rows]; return {"unrepresented_aspects":missing,"edge_page_truncated":more,"absence_proven":not more}
        if op=="summary.explanatory.build": return {"summary":{"record":rec,"definitions":groups["definitions"],"properties":groups["properties"],"mechanisms":groups["mechanisms"],"conditions":groups["conditions"],"exceptions":groups["exceptions"]},"provenance_relation_ids":[e["id"] for e in rel],"truncated":more,"scientific_validation":"not_performed"}
        if op=="summary.transversal.build":
            domains=defaultdict(list)
            for e in rel: domains[(e.get("semantic") or {}).get("domain") or "unspecified"].append(e)
            return {"domain_sections":[{"domain":k,"relations":v} for k,v in sorted(domains.items())],"shared_predicates":sorted(set.intersection(*[{e["predicate"] for e in v} for v in domains.values()])) if domains else [],"causality_inferred":False,"truncated":more}
        if op=="summary.granularity.project":
            summary=p.get("summary",rec or {}); fields=_list(p,"fields",100); return {"projection":{k:summary[k] for k in fields if k in summary},"omitted_fields":sorted(set(summary)-set(fields)),"reconstruction_from_projection_guaranteed":False}
        if op=="concept.definition.levels":
            seen=set(); queue=deque([(rid,0)]); levels=[]; depth=max(1,min(int(p.get("depth",3)),6))
            while queue:
                current,level=queue.popleft()
                if current in seen or level>=depth: continue
                seen.add(current); current_edges,_=_get_facts(ctx,current,500); levels.extend({"level":level,"record_id":current,"relation":_record_relation(e)} for e in current_edges if e.get("predicate") in patterns["broader"]|patterns["narrower"])
                for e in current_edges:
                    if e.get("predicate") in patterns["broader"]|patterns["narrower"]:
                        other=_other(e,current)
                        if other and other not in seen: queue.append((other,level+1))
            return {"levels":levels,"visited_ids":sorted(seen),"depth_limit":depth}

    # System models are reconstructed from explicit graph predicates.
    if op.startswith("system."):
        rid=p.get("system_id",p.get("record_id")); es,more=_get_facts(ctx,rid,p.get("edge_limit",1500)); rel=[_record_relation(e) for e in es]
        if op=="system.compose.persisted":
            parts=[e for e in rel if e["predicate"] in {"HAS_SUBSYSTEM","HAS_PART","CONTAINS","COMPONENT_OF"}]; interfaces=[e for e in rel if e["predicate"] in {"INTERFACES_WITH","CONNECTED_TO","EXCHANGES_WITH"}]; return {"system":ctx.store.get_node(rid),"subsystems":parts,"interfaces":interfaces,"composition_status":"partial" if more else "from_persisted_links"}
        if op=="system.subsystems.resolve":
            refs=[_other(e,rid) for e in rel if e["predicate"] in {"HAS_SUBSYSTEM","HAS_PART","CONTAINS"}]; return {"resolved":[{"id":x,"record":ctx.store.get_node(x)} for x in refs if ctx.store.get_node(x)],"missing_ids":[x for x in refs if not ctx.store.get_node(x)]}
        if op=="system.constituents.retrieve": return {"constituents":[e for e in rel if e["predicate"] in {"HAS_PART","CONTAINS","COMPONENT_OF","CONSTITUENT_OF"}],"truncated":more}
        if op=="system.states.compare.persisted":
            a=ctx.store.get_node(p.get("left_state_id")) or {}; b=ctx.store.get_node(p.get("right_state_id")) or {}; keys=set(a)|set(b); return {"shared":{k:a[k] for k in keys if k in a and k in b and a[k]==b[k]},"changed":{k:[a.get(k),b.get(k)] for k in keys if a.get(k)!=b.get(k)},"unknown_on_left":sorted(set(b)-set(a)),"unknown_on_right":sorted(set(a)-set(b))}
        if op=="system.variables.resolve":
            vars=[]
            for e in rel:
                sem=e.get("semantic") or {}
                if e["predicate"] in {"HAS_PROPERTY","HAS_VARIABLE","MEASURED_AS","OBSERVED_AS"}: vars.append({"relation":e,"name":sem.get("variable",sem.get("property",e["predicate"])),"value":sem.get("value",e.get("object_value")),"unit":sem.get("unit",e.get("unit"))})
            return {"variables":vars,"unrecorded_values_fabricated":False,"truncated":more}
        if op=="system.interactions.map": return {"interactions":[e for e in rel if e["predicate"] in {"INTERACTS_WITH","EXCHANGES_WITH","AFFECTS","COUPLES_TO"}],"truncated":more}
        if op=="system.dependencies.resolve": return {"dependencies":[e for e in rel if e["predicate"] in {"DEPENDS_ON","REQUIRES","USES"}],"missing_endpoints":[_other(e,rid) for e in rel if e["predicate"] in {"DEPENDS_ON","REQUIRES","USES"} and not ctx.store.get_node(_other(e,rid))]}
        if op=="system.transitions.compose":
            rows=_list(p,"transitions",1000); ordered=sorted(rows,key=lambda x:str(x.get("time",x.get("start","")))); compatible=[(a,b) for a,b in zip(ordered,ordered[1:]) if a.get("to_state")==b.get("from_state")]; return {"ordered_transitions":ordered,"connected_pairs":[[a.get("id"),b.get("id")] for a,b in compatible],"disconnected_pairs":[[a.get("id"),b.get("id")] for a,b in zip(ordered,ordered[1:]) if a.get("to_state")!=b.get("from_state")],"simultaneous_order_inferred":False}
        if op=="system.invariants.compare":
            a=p.get("before",{}); b=p.get("after",{}); same={k:a[k] for k in set(a)&set(b) if a[k]==b[k]}; changed={k:[a[k],b[k]] for k in set(a)&set(b) if a[k]!=b[k]}; return {"candidate_invariants":same,"changed":changed,"invariant_law_proven":False}
        if op=="system.flows.reconstruct": return {"flows":[e for e in rel if e["predicate"] in {"INPUT_TO","OUTPUT_FROM","FLOWS_TO","TRANSFERS_TO","EXCHANGES_WITH"}],"quantities_inferred":False,"truncated":more}
        if op=="system.feedback.detect":
            explored=_walk(ctx,[rid] if rid else [],p.get("depth",4),p.get("budget",500),["FEEDBACK_TO","AFFECTS","REGULATES","INTERACTS_WITH"])
            graph=defaultdict(list)
            for e in explored["relations"]:
                if e["predicate"] in {"FEEDBACK_TO","AFFECTS","REGULATES","INTERACTS_WITH"}: graph[e["subject_id"]].append(e["object_id"])
            cycles=[]; work=0; cycle_budget=max(1,min(int(p.get("cycle_budget",2000)),10000))
            for origin in list(graph)[:500]:
                stack=[(origin,[origin])]
                while stack and work<cycle_budget and len(cycles)<100:
                    n,path=stack.pop()
                    work+=1
                    for nxt in graph.get(n,[]):
                        if nxt==origin and len(path)>1: cycles.append(path+[origin])
                        elif nxt not in path and len(path)<8: stack.append((nxt,path+[nxt]))
            unique={tuple(x) for x in cycles}; return {"explicit_cycles":[list(x) for x in sorted(unique)],"cycle_semantics_inferred":False,"truncated":not explored["complete"] or work>=cycle_budget or len(cycles)>=100,"cycle_search_work":work}
        if op=="system.mechanisms.compare":
            a=set(tuple(x) for x in _list(p,"left_signature",500)); b=set(tuple(x) for x in _list(p,"right_signature",500)); return {"shared_components":sorted(a&b),"left_only":sorted(a-b),"right_only":sorted(b-a),"mechanism_equivalence_proven":False}

    # Cross-domain comparisons keep analogies and transfers explicitly conditional.
    if op.startswith("domain.correspondence") or op.startswith("domain.mechanisms") or op.startswith("domain.dimensions") or op.startswith("domain.methods") or op.startswith("domain.analogy") or op.startswith("domain.differences") or op.startswith("domain.invariants") or op.startswith("domain.representation.transfer") or op.startswith("domain.method.transfer") or op.startswith("domain.transfer") or op.startswith("domain.schema.dependencies"):
        left=p.get("left",p.get("source",{})); right=p.get("right",p.get("target",{})); a=left.get("properties",left); b=right.get("properties",right)
        if op=="domain.analogy.conditional": a=left.get("structure",a); b=right.get("structure",b)
        shared=set(a)&set(b); result={"shared_fields":sorted(shared),"left_only":sorted(set(a)-shared),"right_only":sorted(set(b)-shared),"source_domain":left.get("domain"),"target_domain":right.get("domain"),"equivalence_inferred":False}
        if op=="domain.correspondence.concepts": result["explicit_alignment_ids"]=_list(p,"alignment_ids",500)
        elif op=="domain.correspondence.structures": result.update({"left_relations":left.get("relations",[]),"right_relations":right.get("relations",[]),"shared_relations":sorted(set(left.get("relations",[]))&set(right.get("relations",[])))})
        elif op=="domain.mechanisms.compare": result.update({"left_mechanism":left.get("mechanism"),"right_mechanism":right.get("mechanism"),"shared_conditions":sorted(set(left.get("conditions",[]))&set(right.get("conditions",[])))})
        elif op=="domain.dimensions.compatible": result["compatibility"]={k:(left.get("units",{}).get(k)==right.get("units",{}).get(k)) for k in shared}; result["units_missing"]=[k for k in shared if not left.get("units",{}).get(k) or not right.get("units",{}).get(k)]
        elif op=="domain.methods.compatible": result.update({"prerequisites_missing":sorted(set(left.get("prerequisites",[]))-set(p.get("available",[]))),"limits":left.get("limitations",[]),"transfer_proven":False})
        elif op=="domain.analogy.conditional": result.update({"shared_structure":sorted(shared),"differences":sorted(set(a)^set(b)),"conditions":_list(p,"conditions",100),"analogy_is_equivalence":False})
        elif op=="domain.differences.identify": result["differences"]={k:[a.get(k),b.get(k)] for k in sorted(set(a)|set(b)) if a.get(k)!=b.get(k)}
        elif op=="domain.invariants.identify": result["candidate_invariants"]={k:a[k] for k in shared if a[k]==b[k]}
        elif op=="domain.representation.transfer":
            mapping=p.get("mapping",{}); source=p.get("record",{}); result["transferred"]={dst:source[src] for src,dst in mapping.items() if src in source}; result["losses"]=[k for k in source if k not in mapping]; result["reversible"]=(len(result["losses"])==0 and len(set(mapping.values()))==len(mapping))
        elif op=="domain.method.transfer.candidate": result.update({"unresolved_assumptions":_list(p,"assumptions",100),"epistemic_status":"candidate","transfer_approved":False})
        elif op=="domain.transfer.limits.qualify": result.update({"scope_limits":left.get("scope",{}),"condition_gaps":sorted(set(left.get("conditions",[]))-set(right.get("conditions",[]))),"instrument_gaps":sorted(set(left.get("instruments",[]))-set(p.get("available_instruments",[])))})
        elif op=="domain.schema.dependencies":
            schema=p.get("schema",{}); result={"dependencies":[{"property":k,"requires":v.get("requires",[])} for k,v in schema.get("properties",{}).items() if isinstance(v,dict) and v.get("requires")],"constraints":schema.get("constraints",[])}
        return result

    # Representation conversion is concrete, bounded, and reports information loss.
    if op.startswith("representation."):
        if op=="representation.text.to.claims":
            text=str(p.get("text","")); claims=[]; offset=0
            for line in text.splitlines(True):
                body=line.strip()
                if body and not body.startswith("#"): claims.append({"text":body,"start":offset,"end":offset+len(line),"status":"candidate_extraction"})
                offset+=len(line)
            return {"claims":claims[:1000],"source_text_retained":False,"semantic_validation":"not_performed"}
        if op=="representation.claims.to.graph":
            rows=_list(p,"claims",500); created=[]
            for i,claim in enumerate(rows):
                rid=str(claim.get("id") or hashlib.sha256(_json([p.get("source_id"),i,claim]).encode()).hexdigest()); record={"id":rid,"label":claim.get("text",claim.get("label","")),"source_id":p.get("source_id"),"epistemic_status":"candidate_extraction","offsets":claim.get("offsets")}; ctx.store.put_node(record,"assertion_candidate"); created.append(rid)
            return {"record_ids":created,"persisted_as":"assertion_candidate","promoted":False}
        if op=="representation.graph.to.concepts":
            return _walk(ctx,_ids(p,"anchor_ids",50),p.get("depth",1),p.get("budget",500),p.get("predicates"),p.get("domains"))
        if op=="representation.equation.parse":
            tree=ast.parse(str(p.get("expression","")),mode="eval")
            def encode(n):
                if isinstance(n,ast.Expression): return encode(n.body)
                if isinstance(n,ast.Constant) and isinstance(n.value,(int,float)): return {"kind":"constant","value":n.value}
                if isinstance(n,ast.Name): return {"kind":"variable","name":n.id}
                if isinstance(n,ast.BinOp) and type(n.op) in {ast.Add,ast.Sub,ast.Mult,ast.Div,ast.Pow}: return {"kind":"operator","operator":type(n.op).__name__.lower(),"left":encode(n.left),"right":encode(n.right)}
                raise ValueError("unsupported symbolic syntax")
            return {"expression_tree":encode(tree),"code_executed":False}
        if op=="representation.table.to.series":
            rows=_list(p,"rows",10000); x=p.get("time_field"); fields=_list(p,"value_fields",100); out={f:[] for f in fields}; missing=[]
            for i,row in enumerate(rows):
                for field in fields:
                    if field not in row or not isinstance(row[field],(int,float)) or isinstance(row[field],bool): missing.append({"row":i,"field":field}); continue
                    out[field].append({"time":row.get(x) if x else i,"value":row[field],"unit":p.get("units",{}).get(field)})
            return {"series":out,"missing_values":missing,"source_rows":len(rows)}
        if op=="representation.series.to.states":
            series=_list(p,"series",10000); return {"states":[{"time":x.get("time"),"variables":{p.get("variable","value"):x.get("value")},"units":{p.get("variable","value"):x.get("unit")},"source_id":x.get("source_id"),"status":"observed_value"} for x in series]}
        if op=="representation.states.to.differences":
            rows=_list(p,"states",5000); diffs=[]
            for a,b in zip(rows,rows[1:]):
                av=a.get("variables",{}); bv=b.get("variables",{}); keys=set(av)|set(bv); diffs.append({"from_time":a.get("time"),"to_time":b.get("time"),"changed":{k:[av.get(k),bv.get(k)] for k in keys if av.get(k)!=bv.get(k)},"unknown":sorted(k for k in keys if k not in av or k not in bv)})
            return {"differences":diffs,"causality_inferred":False}
        if op=="representation.timeline.project":
            events=_list(p,"events",5000); return {"timeline":sorted(events,key=lambda e:(str(e.get("start",e.get("date",""))),str(e.get("id","")))),"time_scale":p.get("time_scale"),"uncertainty_preserved":True}
        if op=="representation.graph.to.cloud":
            return {"points":[{"id":r.get("id"),"coordinates":{d:r[d] for d in p.get("dimensions",[]) if d in r},"units":{d:p.get("units",{}).get(d) for d in p.get("dimensions",[])},"frame":r.get("reference_frame")} for r in _list(p,"records",5000)],"metric_computed":False}
        if op=="representation.aggregate.reconstruct":
            ids=_ids(p,"aggregate_ids",100); out=[]
            for rid in ids:
                es,more=_get_facts(ctx,rid); members=[_other(e,rid) for e in es if e.get("predicate") in {"HAS_MEMBER","CONTAINS","HAS_PART","AGGREGATES"}]; out.append({"aggregate_id":rid,"member_ids":members,"resolved_members":[ctx.store.get_node(x) for x in members if ctx.store.get_node(x)],"page_truncated":more})
            return {"aggregates":out,"snapshot_fallback_used":False}
        if op=="representation.losses.compare":
            a=p.get("before",{}); b=p.get("after",{}); keys=set(a)|set(b); return {"omitted":sorted(set(a)-set(b)),"added":sorted(set(b)-set(a)),"changed":{k:[a[k],b[k]] for k in set(a)&set(b) if a[k]!=b[k]},"same":sorted(k for k in set(a)&set(b) if a[k]==b[k])}
        if op=="representation.transform.chain":
            current=dict(p.get("record",{})); receipts=[]
            allowed={"transform.fields.project_v036","transform.records.aggregate_v036","transform.scale.change_v036","transform.reference.change_v036"}
            for step in _list(p,"steps",30):
                name=step.get("capability")
                if name not in allowed: raise ValueError(f"transform not allowed in pure chain: {name}")
                result=registry.invoke(name,ctx,{**step.get("payload",{}),"record":current,"records":step.get("payload",{}).get("records",[current])}); receipts.append({"capability":name,"result":result})
                current=(result.get("records") or [result.get("transformed") or result.get("record") or current])[0]
            return {"record":current,"steps":receipts,"snapshot_fallback_used":False}

    # Scientific operators use local safe symbolic tooling or explicit numeric data.
    if op.startswith("science."):
        if op=="science.system.variables.inspect":
            expressions=_list(p,"equations",100); names=set()
            try:
                for expr in expressions: names|={n.id for n in ast.walk(ast.parse(str(expr),mode="eval")) if isinstance(n,ast.Name)}
            except SyntaxError as exc: raise ValueError("invalid equation syntax") from exc
            return {"variables":sorted(names-set(p.get("known_functions",[]))),"equation_count":len(expressions),"equations_solved":False}
        if op=="science.system.rank.assess":
            try:
                import sympy as sp
            except ImportError: return {"status":"BLOCKED_DEPENDENCY_REQUIRED","dependency":"sympy"}
            from .universal_representation_v034 import _safe_sympy
            variables={n:sp.Symbol(n) for n in _list(p,"variables",100)}; eqs=[sp.Eq(_safe_sympy(x,variables),0) for x in _list(p,"equations",100)]; matrix=sp.linear_eq_to_matrix(eqs,list(variables.values()))[0]; return {"coefficient_rank":int(matrix.rank()),"variable_count":len(variables),"system":"linearized by SymPy","solution_claimed":False}
        if op in {"science.expression.differentiate","science.expression.integrate"}:
            try:
                import sympy as sp
            except ImportError: return {"status":"BLOCKED_DEPENDENCY_REQUIRED","dependency":"sympy"}
            from .universal_representation_v034 import _safe_sympy
            declared=set(p.get("declared_variables",[]))|{str(p.get("variable","x"))}; expr=_safe_sympy(p.get("expression",""),declared); var=sp.Symbol(str(p.get("variable","x"))); out=sp.diff(expr,var) if op.endswith("differentiate") else sp.integrate(expr,var); return {"expression":str(out),"operation":op,"scientific_model_validation":"not_performed"}
        if op=="science.equation.substitute": return {"value":_safe_eval(p.get("expression",""),p.get("values",{})),"units":p.get("units",{}),"type":"calculation"}
        if op=="science.numeric.solve.bracket":
            lo=_num(p.get("lower")); hi=_num(p.get("upper")); expr=p.get("expression"); vals=p.get("fixed_values",{}); variable=p.get("variable","x"); iterations=max(1,min(int(p.get("max_iterations",100)),500))
            def f(x): return _safe_eval(expr,{**vals,variable:x})
            fl,fh=f(lo),f(hi)
            if fl*fh>0: return {"status":"INVALID_BRACKET","endpoint_values":[fl,fh],"iterations":0}
            for i in range(iterations):
                mid=(lo+hi)/2; fm=f(mid)
                if abs(fm)<=p.get("tolerance",1e-10): break
                if fl*fm<=0: hi=mid; fh=fm
                else: lo=mid; fl=fm
            return {"status":"NUMERIC_ROOT_CANDIDATE","root":mid,"residual":fm,"iterations":i+1,"bracket":[lo,hi]}
        if op=="science.dimension.compatibility":
            dims=p.get("dimensions",{}); units=p.get("units",{}); pairs=[]
            for equation in _list(p,"equations",100):
                sides=equation.get("terms",[]); distinct={_json(dims.get(t.get("variable"))) for t in sides if t.get("variable") in dims}; pairs.append({"equation":equation.get("id"),"compatible":len(distinct)<=1 and len(distinct)>0,"unknown_variables":[t.get("variable") for t in sides if t.get("variable") not in dims],"units":units})
            return {"checks":pairs,"dimensionally_valid":all(x["compatible"] and not x["unknown_variables"] for x in pairs)}
        if op=="science.sensitivity.parameters":
            expr=p.get("expression"); base=p.get("values",{}); output=[]; step=_num(p.get("relative_step",1e-5))
            if step<=0 or step>0.1: raise ValueError("relative_step must be in (0, 0.1]")
            for name in _list(p,"parameters",100):
                x=_num(base[name]); h=max(abs(x)*step,step); lo=dict(base); hi=dict(base); lo[name]=x-h; hi[name]=x+h; output.append({"parameter":name,"sensitivity":(_safe_eval(expr,hi)-_safe_eval(expr,lo))/(2*h),"method":"central finite difference"})
            return {"sensitivities":output,"local_only":True}
        if op=="science.series.trend":
            rows=_list(p,"values",100000); vals=[_num(x.get("value")) for x in rows]; return {"count":len(vals),"minimum":min(vals) if vals else None,"maximum":max(vals) if vals else None,"first_last_delta":vals[-1]-vals[0] if len(vals)>1 else None,"causal_interpretation":False}
        if op=="science.series.align":
            a={x.get("time"):x for x in _list(p,"left",100000)}; b={x.get("time"):x for x in _list(p,"right",100000)}; common=sorted(set(a)&set(b),key=str); return {"aligned":[{"time":t,"left":a[t],"right":b[t]} for t in common],"left_only":sorted(set(a)-set(b),key=str),"right_only":sorted(set(b)-set(a),key=str),"exact_time_match_only":True}
        if op=="science.model.observation.compare":
            predictions=_list(p,"predictions",10000); obs={x.get("time"):x for x in _list(p,"observations",10000)}; rows=[]
            for pr in predictions:
                ob=obs.get(pr.get("time")); compatible=ob is not None and pr.get("unit")==ob.get("unit") and pr.get("condition") == ob.get("condition")
                rows.append({"time":pr.get("time"),"compatible":compatible,"residual":_num(ob["value"])-_num(pr["value"]) if compatible else None,"observation_id":ob.get("id") if ob else None})
            return {"comparisons":rows,"excluded_count":sum(not r["compatible"] for r in rows),"agreement_is_validation":False}
        if op=="science.measurement.parameters.resolve":
            ids=_ids(p,"model_ids",100); requested=set(p.get("parameter_names",[])); resolved=[]; missing=[]
            for rid in ids:
                es,_=_get_facts(ctx,rid,1000)
                for e in es:
                    sem=e.get("semantic") or {}; name=sem.get("parameter",sem.get("variable"))
                    if name in requested and (sem.get("value") is not None or e.get("object_value") is not None): resolved.append({"model_id":rid,"relation_id":e["id"],"parameter":name,"value":sem.get("value",e.get("object_value")),"unit":sem.get("unit",e.get("unit")),"source_ids":e.get("provenance_ids",[])})
            known={x["parameter"] for x in resolved}; missing=sorted(requested-known); return {"resolved":resolved,"missing_parameters":missing,"source_units_preserved":True}

    # Methods and paths use explicit prerequisites and reusable indexed routes.
    if op.startswith("method.") or op.startswith("path."):
        if op=="method.applicable.search":
            candidates=ctx.store.search(str(p.get("objective","")),limit=max(1,min(int(p.get("limit",100)),500)),kinds=["method","method_record"]); available=set(p.get("available_ids",[])); return {"methods":[{"record":r,"missing_prerequisites":sorted(set(r.get("prerequisites",[]))-available)} for r in candidates],"search_kind":"persisted lexical retrieval","eligibility_automatically_asserted":False}
        if op=="method.inputs.resolve":
            method=ctx.store.get_node(p.get("method_id")) or {}; available=set(p.get("available_ids",[])); required=method.get("inputs",[]); return {"resolved_inputs":[x for x in required if x in available or ctx.store.get_node(x)],"missing_inputs":[x for x in required if x not in available and not ctx.store.get_node(x)],"method_id":p.get("method_id")}
        if op=="method.outputs.plan":
            outputs=_list(p,"outputs",100); consumers={d["name"]:d for d in registry.descriptors()}; compatible=[]
            for output in outputs:
                for d in consumers.values():
                    if output.get("type") in d.get("inputs",[]): compatible.append({"output":output,"consumer":d["name"]})
            return {"compatible_consumers":compatible,"catalog_scope":"runtime descriptors","execution_performed":False}
        if op=="method.steps.partial.order":
            steps=_list(p,"steps",2000); ids={str(x.get("id")):x for x in steps}; indegree={x:0 for x in ids}; children=defaultdict(list)
            for sid,row in ids.items():
                for dep in row.get("depends_on",[]):
                    if str(dep) in ids: indegree[sid]+=1; children[str(dep)].append(sid)
            q=deque(sorted(x for x,n in indegree.items() if not n)); order=[]
            while q:
                x=q.popleft(); order.append(x)
                for y in children[x]: indegree[y]-=1; q.append(y) if indegree[y]==0 else None
            return {"ordered_steps":order,"cyclic_or_unresolved":sorted(set(ids)-set(order)),"total_order_claimed":len(order)==len(ids)}
        if op=="method.operations.compose":
            steps=_list(p,"steps",50); receipts=[]; bindings=dict(p.get("bindings",{})); failed=None
            for i,step in enumerate(steps):
                name=step.get("capability"); payload={**step.get("payload",{})}
                for target,source in step.get("bindings",{}).items():
                    if source not in bindings: raise ValueError(f"missing composition binding: {source}")
                    payload[target]=bindings[source]
                try: result=registry.invoke(name,ctx,payload)
                except Exception as exc: failed={"step":i,"capability":name,"error":str(exc)}; break
                receipts.append({"step":i,"capability":name,"result":result}); bindings[step.get("result_key",f"step_{i}")]=result
            return {"steps":receipts,"failure":failed,"complete":failed is None and len(receipts)==len(steps),"bindings":bindings}
        if op=="method.intermediate.reconstruct":
            rid=p.get("result_id"); result=ctx.store.get_node(rid) if rid else None; edges,_=_get_facts(ctx,rid,500) if rid else ([],False); return {"result":result,"provenance_relations":[_record_relation(e) for e in edges if e.get("predicate") in {"DERIVED_FROM","PRODUCED_BY","HAS_PROVENANCE"}],"replayed":False}
        if op=="path.multiway.search":
            starts=_ids(p,"start_ids",50); goal=p.get("goal_id"); return {"routes":[{"start_id":s,"result":_bfs(ctx,s,goal,direction="both",max_depth=p.get("max_depth",5),max_expansions=p.get("budget_per_start",250),page_size=100)} for s in starts],"complete_only_if_each_search_complete":True}
        if op=="path.conditioned.search": return _bfs(ctx,p.get("start_id"),p.get("goal_id"),direction=p.get("direction","both"),max_depth=p.get("max_depth",5),max_expansions=p.get("budget",1000),page_size=200,predicates=p.get("predicates"),domains=p.get("domains"))
        if op=="path.alternative.qualify":
            paths=_list(p,"paths",500); return {"routes":[{"path":r,"edge_count":len(r.get("relations",[])),"provenance_coverage":sum(bool(e.get("provenance_ids")) for e in r.get("relations",[])),"constraints_unchecked":r.get("constraints_unchecked",[])} for r in paths],"ranking_rule":"edge count then explicit provenance coverage"}
        if op=="path.obstacles.preserve":
            return {"obstacles":_list(p,"obstacles",2000),"path_id":p.get("path_id"),"obstacle_records_deleted":False}
        if op=="path.trajectory.resume": return _bfs(ctx,p.get("current_node"),p.get("goal_id"),direction=p.get("direction","both"),max_depth=p.get("remaining_depth",4),max_expansions=p.get("budget",500),page_size=100)
        if op=="path.residuals.qualify":
            required=set(p.get("required_ids",[])); found=set(p.get("found_ids",[])); return {"satisfied":sorted(required&found),"residual_requirements":sorted(required-found),"search_status":p.get("search_status","UNKNOWN"),"absence_proven":p.get("search_status")=="EXHAUSTED_NO_PATH"}

    # Capitalization resolves references and reconstructs only graph-backed data.
    if op.startswith("knowledge."):
        ids=_ids(p,"record_ids",200)
        if op=="knowledge.record.reconstruct":
            rid=p.get("record_id"); return {"record":ctx.store.get_node(rid) if rid else None,"kind":ctx.store.node_kind(rid) if rid else None,"version":(ctx.store.get_node(rid) or {}).get("version") if rid else None}
        if op=="knowledge.relations.reconstruct":
            rows=[]
            for rid in ids:
                es,more=_get_facts(ctx,rid,p.get("edge_limit",1000)); rows.append({"record_id":rid,"relations":[_record_relation(e) for e in es],"truncated":more})
            return {"items":rows}
        if op=="knowledge.dependencies.reconstruct": return _walk(ctx,ids,p.get("depth",4),p.get("budget",1200),p.get("predicates",["DEPENDS_ON","REQUIRES","DERIVED_FROM","USES"]))
        if op=="knowledge.representations.retrieve": return _run("graph.representations.relate",ctx,{"record_ids":ids},registry)
        if op=="knowledge.condense.structured":
            record=p.get("record",{}); keep=set(p.get("fields",[]))|{"conditions","negations","modality","exceptions","provenance_ids","evidence_ids"}; return {"condensed":{k:v for k,v in record.items() if k in keep},"omitted_fields":sorted(set(record)-keep),"constraints_preserved":[k for k in ("conditions","negations","modality","exceptions") if k in record]}
        if op=="knowledge.canonical.reuse":
            refs=_list(p,"references",1000); return {"resolved":[{"reference":r,"record":ctx.store.get_node(r.get("id") if isinstance(r,dict) else str(r))} for r in refs],"variants_merged":False}
        if op=="knowledge.reconstruction.compare":
            actual=p.get("reconstructed",{}); expected=p.get("expected",{}); keys=set(actual)|set(expected); return {"equal_fields":sorted(k for k in keys if actual.get(k)==expected.get(k)),"different_fields":{k:[actual.get(k),expected.get(k)] for k in keys if actual.get(k)!=expected.get(k)},"exact":actual==expected}
        if op=="knowledge.constraints.preserve":
            record=p.get("record",{}); fields=("conditions","negations","modality","exceptions","limitations","validity_domain"); return {"knowledge":{k:record[k] for k in fields if k in record},"missing_constraint_fields":[k for k in fields if k not in record]}
        if op=="knowledge.results.reactivate":
            rid=p.get("record_id"); record=ctx.store.get_node(rid) if rid else None; return {"record":record,"reactivation_status":"AVAILABLE_FOR_REUSE" if record else "NOT_FOUND","execution_replayed":False}
        if op=="knowledge.restart.verify":
            checks=[]
            for rid in ids:
                row=ctx.store.get_node(rid); checks.append({"id":rid,"exists":row is not None,"kind":ctx.store.node_kind(rid)})
            return {"checks":checks,"context_id":ctx.request_id,"new_runtime_claimed":p.get("new_runtime",False)}
        if op=="knowledge.summary.expand":
            summary=p.get("summary",{}); refs=_list(p,"source_ids",500); found=[{"id":rid,"record":ctx.store.get_node(rid)} for rid in refs]; return {"summary":summary,"sources":found,"missing_source_ids":[x["id"] for x in found if x["record"] is None],"unsupported_content_added":False}
        if op=="knowledge.losses.qualify":
            record=p.get("condensed",{}); refs=_list(p,"source_ids",500); missing=[rid for rid in refs if not ctx.store.get_node(rid)]; return {"available_fields":sorted(record),"source_references_missing":missing,"reconstruction_status":"PARTIAL" if missing else "REQUIRES_FIELD_COMPARISON"}

    # Composite capabilities invoke registered operations and return auditable
    # receipts; they do not hardcode the requested semantic answer.
    if op.startswith("composite."):
        # Deepened V0.37 composites are patched in place for V0.38. These
        # remain the same business responsibilities and are not new contracts.
        if op=="composite.concept.explain":
            rid=p.get("concept_id"); rec=ctx.store.get_node(rid) if rid else None
            names={"definition":"concept.definition.reconstruct_v036","structure":"concept.decompose.persisted_v036","functions":"concept.functions.reconstruct_v036","mechanism":"concept.mechanism.reconstruct_v036","exceptions":"concept.exceptions.reconstruct_v036","inverse_knowledge":"knowledge.inverse.search_v036"}
            sections={k:registry.invoke(n,ctx,{"concept_id":rid,"record_id":rid,"edge_limit":p.get("edge_limit",2000),"limit":p.get("limit",200)}) for k,n in names.items()} if rid else {}
            linked=_edges(ctx,rid,limit=p.get("edge_limit",2000)) if rid else []
            methods=registry.invoke("method.applicable.search_v037",ctx,{"objective":(rec or {}).get("label",rid or ""),"limit":100}) if rec else {"methods":[]}
            representations=registry.invoke("graph.representations.relate_v037",ctx,{"record_ids":[rid]}) if rec else {"representations":[]}
            definitions=sections.get("definition",{}).get("definitions",[]); props=sections.get("definition",{}).get("properties",[])
            parts={"identity":rec is not None,"definitions":bool(definitions) or bool((rec or {}).get("definition")),"properties":bool(props) or bool((rec or {}).get("properties")),"constituents":bool(sections.get("structure",{}).get("constituents")),"functions":bool(sections.get("functions",{}).get("functions")),"relations":bool(linked),"conditions":bool(sections.get("definition",{}).get("conditions")),"mechanisms":bool(sections.get("mechanism",{}).get("mechanism_candidate")),"exceptions":bool(sections.get("exceptions",{}).get("exceptions") or sections.get("exceptions",{}).get("limitations")),"methods":bool(methods.get("methods")),"representations":bool(representations.get("items") or representations.get("representations")),"provenance":bool((rec or {}).get("provenance_ids") or (rec or {}).get("evidence_ids"))}
            missing=[k for k,v in parts.items() if not v]
            return {"concept_id":rid,"identity":rec,"definitions":definitions,"properties":props,"constituents":sections.get("structure",{}).get("constituents",[]),"functions":sections.get("functions",{}).get("functions",[]),"relations":linked,"conditions":sections.get("definition",{}).get("conditions",[]),"mechanisms":sections.get("mechanism",{}),"exceptions":sections.get("exceptions",{}),"methods":methods.get("methods",[]),"representations":representations,"inverse_knowledge":sections.get("inverse_knowledge",{}),"provenance":{"provenance_ids":(rec or {}).get("provenance_ids",[]),"evidence_ids":(rec or {}).get("evidence_ids",[])},"parts_present":parts,"missing_parts":missing,"execution_status":"EXECUTED","business_status":"BUSINESS_RESULT_COMPLETE" if not missing else ("PREREQUISITES_MISSING" if rec is None else "PARTIAL_RESULT"),"semantic_validation":"not_performed"}
        if op=="composite.law.calculate":
            model_id=p.get("model_id"); model=ctx.store.get_node(model_id) if model_id else None
            if model is None and p.get("query"):
                hits=ctx.store.search(str(p["query"]),limit=50,kinds=["scientific_model","explanatory_model","law","mathematical_expression"]); model=next(iter(hits),None); model_id=(model or {}).get("id")
            expression_id=p.get("expression_id") or (model or {}).get("expression_id")
            expression=ctx.store.get_node(expression_id) if expression_id else None
            values=dict(p.get("values",{})); variables=(model or {}).get("variables",[]); parameters=(model or {}).get("parameters",[])
            if model_id:
                missing=registry.invoke("science.parameters.missing_v036",ctx,{"model":model or {},"values":values})
                required=list(dict.fromkeys([*missing.get("missing_variables",[]),*missing.get("missing_parameters",[])]))
            else: missing={"missing_variables":[],"missing_parameters":[],"values_fabricated":False}; required=["model"]
            conditions=(model or {}).get("conditions",[]); supplied_conditions=p.get("conditions",{})
            def condition_met(c):
                key=c.get("id",c.get("name")) if isinstance(c,dict) else c
                if isinstance(supplied_conditions,dict): return key in supplied_conditions
                if isinstance(supplied_conditions,list): return c in supplied_conditions or key in supplied_conditions
                return False
            unmet=[c for c in conditions if not condition_met(c)]
            dimension_check=None; calculation=None; persisted=None
            if expression and values:
                source_id=expression.get("source_id"); source=ctx.store.get_node(source_id) if source_id else None
                if source and source.get("allowed") is True and source.get("status")=="retrieved":
                    # Check all declared input units before calling the canonical calculator.
                    units={k:(v.get("unit") if isinstance(v,dict) else None) for k,v in values.items()}
                    dimension_check=registry.invoke("science.dimension.analyze_v036",ctx,{"variables":{k:{"dimension":_unit_dimension(v)} for k,v in units.items() if v},"equation":(expression.get("context") or {}).get("dimension_contract",{})})
                    if not required and not unmet and all(units.get(k) is not None for k in set(variables)|set(parameters)):
                        try:
                            calculation=registry.invoke("scientific.calculation.evaluate_v031",ctx,{"expression_id":expression_id,"values":values,"output_unit":p.get("output_unit"),"target_unit":p.get("target_unit")})
                        except Exception as exc: calculation={"execution_status":"BLOCKED","error":str(exc)}
                else: required.append("retrieved allowed source linked to expression")
            elif not expression_id: required.append("persisted mathematical expression")
            if not model: required.append("persisted law or scientific model")
            if unmet: required.extend([f"condition:{x.get('id',x) if isinstance(x,dict) else x}" for x in unmet])
            if calculation and calculation.get("status")=="calculation_completed_not_empirically_validated":
                result={**calculation,"result_qualification":"computed_from_explicit_inputs; empirical validation not established","empirical_validation":False}
                if p.get("capitalize_result") is True:
                    result["capitalized_record_id"]=calculation.get("id")
                status="BUSINESS_RESULT_COMPLETE"
            else: result=None; status="BLOCKED" if calculation and calculation.get("execution_status")=="BLOCKED" else ("PREREQUISITES_MISSING" if required else "PARTIAL_RESULT")
            return {"law_or_model":model,"model_id":model_id,"expression":expression,"variables":variables,"parameters":parameters,"available_values":values,"conditions":{"required":conditions,"supplied":supplied_conditions,"unmet":unmet},"dimension_check":dimension_check,"calculation":result,"capitalization_requested":p.get("capitalize_result") is True,"missing_parts":list(dict.fromkeys(required)),"execution_status":"EXECUTED","business_status":status,"empirical_validation":False}
        if op=="composite.phenomenon.reconstruct":
            rid=p.get("phenomenon_id"); rec=ctx.store.get_node(rid) if rid else None
            def invoke(name,payload): return registry.invoke(name,ctx,payload) if rid else {}
            components=invoke("phenomenon.decompose.persisted_v036",{"phenomenon_id":rid,"edge_limit":p.get("edge_limit",3000)})
            interactions=invoke("phenomenon.interactions.reconstruct_v036",{"phenomenon_id":rid,"edge_limit":p.get("edge_limit",3000)})
            conditions=invoke("phenomenon.conditions.reconstruct_v036",{"phenomenon_id":rid,"edge_limit":p.get("edge_limit",3000)})
            states=invoke("state.properties.evolve_v036",{"entity_id":rid,"limit":p.get("edge_limit",3000)})
            facts,truncated=_get_facts(ctx,rid,p.get("edge_limit",3000)) if rid else ([],False)
            related_ids=list(dict.fromkeys([e.get("object_id") for e in facts if e.get("object_id")]))
            laws=[ctx.store.get_node(x) for x in related_ids if ctx.store.node_kind(x) in {"scientific_model","explanatory_model","law","mathematical_expression"}]
            observations=invoke("science.observation.classify_v036",{"record_ids":[rid,*related_ids]})
            variables=[e for e in facts if e.get("predicate") in {"HAS_VARIABLE","HAS_PARAMETER","MEASURED_AS","HAS_PROPERTY"}]
            parts={"phenomenon":rec is not None,"constituents":bool(components.get("components")),"states":bool(states.get("property_history")),"interactions":bool(interactions.get("interactions")),"variables":bool(variables),"conditions":bool(conditions.get("conditions")),"transformations":any(e.get("predicate") in {"TRANSFORMS","TRANSITION_TO","CHANGES_TO"} for e in facts),"laws_or_models":bool(laws),"observations":bool(observations.get("items"))}
            missing=[k for k,v in parts.items() if not v]
            return {"phenomenon":rec,"constituents_and_components":components,"states":states,"interactions":interactions,"variables":[_record_relation(e) for e in variables],"conditions":conditions,"transformations":[_record_relation(e) for e in facts if e.get("predicate") in {"TRANSFORMS","TRANSITION_TO","CHANGES_TO"}],"laws_and_models":[x for x in laws if x],"observations":observations,"parts_present":parts,"missing_parts":missing,"truncated":truncated,"execution_status":"EXECUTED","business_status":"BUSINESS_RESULT_COMPLETE" if not missing and not truncated else ("PREREQUISITES_MISSING" if not rec else "PARTIAL_RESULT"),"absence_claimed":False}
        if op=="composite.event.context":
            event_id=p.get("event_id"); event=ctx.store.get_node(event_id) if event_id else None; facts,truncated=_get_facts(ctx,event_id,p.get("edge_limit",3000)) if event else ([],False)
            linked={e.get("predicate"):[] for e in facts}
            for e in facts: linked.setdefault(e.get("predicate"),[]).append(e)
            ids=list(dict.fromkeys([x for e in facts for x in (e.get("subject_id"),e.get("object_id")) if x and x!=event_id]))
            members={rid:ctx.store.get_node(rid) for rid in ids}; periods=[v for v in members.values() if v and ctx.store.node_kind(v.get("id")) in {"world_period","period","historical_period"}]
            territories=[v for v in members.values() if v and ctx.store.node_kind(v.get("id")) in {"geographic_region","territory","place"}]
            concepts=[v for v in members.values() if v and ("concept" in str(ctx.store.node_kind(v.get("id"))) or v.get("definition"))]
            tree=registry.invoke("tree34.membership.query_v036",ctx,{"record_ids":[event_id,*ids]})
            multidim=registry.invoke("cloud.memberships.resolve_v036",ctx,{"record_ids":[event_id,*ids]})
            tree_memberships=[m for row in tree.get("items",[]) for m in row.get("memberships",[])]
            multidim_memberships=[m for row in multidim.get("items",[]) for m in row.get("memberships",[])]
            parts={"event":event is not None,"period":bool(periods) or bool(event and event.get("period")),"territory":bool(territories) or bool(event and event.get("territory")),"entities":bool([x for x in members.values() if x and ctx.store.node_kind(x.get("id")) in {"entity","world_entity"}]),"concepts":bool(concepts),"historical_relations":bool(facts),"tree34":bool(tree_memberships),"multidimensional_representations":bool(multidim_memberships)}
            missing=[k for k,v in parts.items() if not v]
            return {"event":event,"periods":periods,"territories":territories,"entities":[x for x in members.values() if x and ctx.store.node_kind(x.get("id")) in {"entity","world_entity"}],"concepts":concepts,"historical_relations":[_record_relation(e) for e in facts],"tree34":tree,"multidimensional_representations":multidim,"parts_present":parts,"missing_parts":missing,"uncertainty_preserved":True,"causality_inferred":False,"truncated":truncated,"execution_status":"EXECUTED","business_status":"BUSINESS_RESULT_COMPLETE" if not missing and not truncated else ("PREREQUISITES_MISSING" if not event else "PARTIAL_RESULT"),"absence_claimed":False}
        plans={
          "composite.phenomenon.reconstruct":[("phenomenon.decompose.persisted_v036",{"phenomenon_id":"phenomenon_id"})],
          "composite.concept.explain":[("concept.definition.reconstruct_v036",{"concept_id":"concept_id"}),("concept.functions.reconstruct_v036",{"concept_id":"concept_id"}),("concept.exceptions.reconstruct_v036",{"concept_id":"concept_id"})],
          "composite.law.calculate":[("science.parameters.missing_v036",{"model_id":"model_id","available_values":"available_values"})],
          "composite.event.context":[("timeline.entity.evolution_v036",{"entity_id":"event_id"}),("tree34.membership.query_v036",{"record_ids":"event_ids"})],
          "composite.structures.compare":[("structure.compare_v034",{"left":"left","right":"right"})],
          "composite.knowledge.export":[("knowledge.subgraph.build_v036",{"record_ids":"record_ids"})],
          "composite.observation.revise":[("science.residuals.persisted_v036",{"observation_ids":"observation_ids","model_id":"model_id"})],
          "composite.representation.rebuild":[("memory.subgraph.reconstruct.paged_v036",{"record_ids":"record_ids","depth":"depth"})],
          "composite.method.execute":[], "composite.domain.extend.exercise":[("domain.properties.validate_v036",{"record":"record","schema":"schema"}),("domain.relations.validate_v036",{"relations":"relations","schema":"schema"})],
          "composite.open.dependencies":[("graph.dependencies.open_v037",{"record_ids":"record_ids"})],
          "composite.receipt.persist":[]}
        if op=="composite.method.execute":
            steps=_list(p,"steps",50); receipts=[]; bindings=dict(p.get("bindings",{}))
            for i,step in enumerate(steps):
                payload={**step.get("payload",{})}
                for target,source in step.get("bindings",{}).items():
                    if source not in bindings: raise ValueError(f"missing composition binding: {source}")
                    payload[target]=bindings[source]
                result=registry.invoke(step["capability"],ctx,payload); receipts.append({"step":i,"capability":step["capability"],"result":result}); bindings[step.get("result_key",f"step_{i}")]=result
            return {"steps":receipts,"complete":len(receipts)==len(steps),"composition_kind":"runtime_invocation","bindings":bindings}
        if op=="composite.receipt.persist":
            receipt=p.get("receipt",{}); rid=str(receipt.get("id") or hashlib.sha256(_json(receipt).encode()).hexdigest()); row={**receipt,"id":rid,"kind":"runtime_composition_receipt"}; ctx.store.put_node(row,"runtime_composition_receipt"); return {"receipt_id":rid,"persisted":True,"status":receipt.get("status","recorded")}
        outputs=[]
        for cap,mapping in plans[op]:
            payload={k:p.get(v) for k,v in mapping.items() if v in p}
            try: result=registry.invoke(cap,ctx,payload); outputs.append({"capability":cap,"result":result,"status":"EXECUTED"})
            except Exception as exc: outputs.append({"capability":cap,"error":str(exc),"status":"BLOCKED_OR_FAILED"})
        missing=[x["capability"] for x in outputs if x["status"]!="EXECUTED"]
        return {"operation":op,"steps":outputs,"complete":False,"execution_status":"EXECUTED" if outputs else "BLOCKED","business_status":"PREREQUISITES_MISSING" if missing or not outputs else "PARTIAL_RESULT","missing_parts":missing,"semantic_validation":"not_performed"}

    # Dynamic domains reuse the same generic graph and schema contracts.
    if op.startswith("domain."):
        schema=p.get("schema",{}); record=p.get("record",{})
        if op=="domain.record.validate":
            props=schema.get("properties",{}); checks=[]
            for key,spec in props.items():
                val=record.get(key); kind=spec.get("type") if isinstance(spec,dict) else None; typemap={"string":str,"number":(int,float),"integer":int,"boolean":bool,"array":list,"object":dict}; ok=val is None or kind not in typemap or (isinstance(val,typemap[kind]) and not (kind=="integer" and isinstance(val,bool)))
                checks.append({"field":key,"present":key in record,"type_valid":ok,"required":key in schema.get("required",[])})
            unknown=sorted(set(record)-set(props)); return {"checks":checks,"valid":all(x["type_valid"] and (x["present"] or not x["required"]) for x in checks),"unknown_fields_preserved":unknown}
        if op=="domain.relation.validate.context":
            relations=_list(p,"relations",2000); allowed=set(schema.get("relations",[])); return {"checks":[{"id":e.get("id"),"predicate_allowed":not allowed or e.get("predicate") in allowed,"source_exists":bool(ctx.store.get_node(e.get("subject_id"))),"target_exists":bool(ctx.store.get_node(e.get("object_id"))),"context":{k:e.get(k) for k in ("temporal","spatial","semantic")}} for e in relations]}
        if op=="domain.unknown.fields.classify":
            known=set(schema.get("properties",{})); return {"declared":sorted(set(record)&known),"unknown":sorted(set(record)-known),"record_is_mutated":False}
        if op=="domain.schema.infer.types":
            values=_list(p,"records",5000); types=defaultdict(set)
            def visit(prefix,obj):
                if isinstance(obj,dict):
                    for k,v in obj.items(): visit(f"{prefix}.{k}".strip("."),v)
                else: types[prefix].add(type(obj).__name__)
            for row in values: visit("",row)
            return {"observed_types":{k:sorted(v) for k,v in sorted(types.items())},"semantics_inferred":False}
        if op=="domain.schema.mapping.apply":
            mapping=p.get("mapping",{}); rows=_list(p,"records",5000); out=[]; unmapped=set()
            for row in rows:
                dest={}
                for src,dst in mapping.items():
                    value=row
                    for part in src.split("."): value=value.get(part) if isinstance(value,dict) else None
                    if value is not None: dest[dst]=value
                out.append(dest); unmapped.update(set(row)-set(mapping))
            return {"records":out,"unmapped_source_paths":sorted(unmapped),"source_mutated":False}
        if op=="domain.schema.compatibility.diff":
            a=p.get("left",{}); b=p.get("right",{}); fields=set(a.get("properties",{}))|set(b.get("properties",{})); return {"added":sorted(set(b.get("properties",{}))-set(a.get("properties",{}))),"removed":sorted(set(a.get("properties",{}))-set(b.get("properties",{}))),"changed":{k:[a.get("properties",{}).get(k),b.get("properties",{}).get(k)] for k in fields if a.get("properties",{}).get(k)!=b.get("properties",{}).get(k)},"relation_diff":{"added":sorted(set(b.get("relations",[]))-set(a.get("relations",[]))),"removed":sorted(set(a.get("relations",[]))-set(b.get("relations",[])))} }
        if op=="domain.reinterpret.preview":
            source=ctx.store.get_node(p.get("record_id")) or {}; mapping=p.get("mapping",{}); interpreted={src:source[src] for src in mapping if src in source}; return {"source_id":p.get("record_id"),"source":source,"interpreted_fields":interpreted,"unmapped_source_fields":sorted(set(source)-set(mapping)),"target_domain":p.get("domain"),"write_performed":False,"epistemic_status":"candidate_interpretation"}
        if op=="domain.requirements.resolve":
            req=_list(p,"requirements",1000); out=[{"requirement":r,"available":bool(ctx.store.get_node(r.get("id") if isinstance(r,dict) else r))} for r in req]; return {"items":out,"missing":[x["requirement"] for x in out if not x["available"]]}
        if op=="domain.properties.revise":
            base=p.get("schema",{}); ext=p.get("extension",{}); revised={**base,"properties":{**base.get("properties",{}),**ext.get("properties",{})},"version":p.get("version"),"previous_version":base.get("version"),"provenance_ids":p.get("provenance_ids",[])}; return {"candidate_schema":revised,"persisted":False}
        if op=="domain.relations.extend":
            schema=p.get("schema",{}); additions=[x.get("predicate") if isinstance(x,dict) else x for x in _list(p,"relations",1000)]; new=list(dict.fromkeys([*schema.get("relations",[]),*[x for x in additions if isinstance(x,str) and x]])); return {"previous_relations":schema.get("relations",[]),"candidate_relations":new,"previous_version":schema.get("version"),"candidate_version":p.get("version"),"persisted":False}
        if op=="domain.operations.discover":
            inputs=set(p.get("inputs",[])); outputs=set(p.get("outputs",[])); matches=[]
            for desc in registry.descriptors():
                if inputs.intersection(desc.get("inputs",[])) or outputs.intersection(desc.get("outputs",[])): matches.append({"name":desc["name"],"inputs":desc.get("inputs",[]),"outputs":desc.get("outputs",[])})
            return {"matches":matches,"registry_is_runtime_canonical":True}
        if op=="domain.unanticipated.exercise":
            records=_list(p,"records",500); anchors=[x.get("id") for x in records if x.get("id")]; graph=_walk(ctx,anchors,p.get("depth",1),p.get("budget",300)); return {"declared_domain":p.get("domain"),"schema_validation":_run("domain.record.validate",ctx,p,registry),"graph_exercise":graph,"specialized_engine_created":False}

    raise ValueError(f"No V0.37 implementation for {op}")


def install_advanced_expansion_v037(engine, registry):
    existing={x["name"] for x in registry.descriptors()}
    for family,key,description in SPECS:
        name=f"{key}_v037"
        if name in existing: raise ValueError(f"duplicate V0.37 capability: {name}")
        def handler(ctx,payload,_op=key):
            if not isinstance(payload,dict): raise ValueError("capability input must be an object")
            return _run(_op,ctx,payload,registry)
        registry.register(CapabilityDescriptor(name=name,version="0.37",description=description,
            inputs=["typed operation payload","shared graph context"],outputs=["operation-specific structured result","provenance and completeness status"]),handler)
