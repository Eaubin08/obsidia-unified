"""Structure-grounded, provenance-preserving operations on UWG's shared graph.

Structural matches are candidates. Graph topology alone never asserts scientific
equivalence or license to transfer a domain method.
"""
from __future__ import annotations

import json
from collections import Counter
from typing import Any
import networkx as nx

from .contracts import CapabilityDescriptor, stable_identifier, utc_now


def _record_type(record: dict[str, Any]) -> str:
    return str(record.get("record_type") or record.get("entity_type") or "")


def _component_class(kind: str) -> str:
    return {
        "concept": "conceptual", "knowledge": "epistemic", "assertion": "claim",
        "semantic_proposition": "claim", "entity": "world_object", "phenomenon": "world_process",
        "process": "world_process", "system": "world_system", "structure": "structure",
        "method": "method", "mathematical_expression": "formal_expression",
    }.get(kind, "other")


def _bounded_ids(value: Any, *, limit: int = 100) -> list[str]:
    if not isinstance(value, list) or not value or len(value) > limit or any(not isinstance(x, str) or not x for x in value):
        raise ValueError(f"record_ids must be a non-empty array of at most {limit} stored IDs")
    return list(dict.fromkeys(value))


def _edge_rows(ctx, node_ids: set[str]) -> list[dict[str, Any]]:
    if not node_ids:
        return []
    marks = ",".join("?" for _ in node_ids)
    rows = ctx.store.db.execute(
        f"SELECT payload FROM edges WHERE source IN ({marks}) AND target IN ({marks}) ORDER BY id",
        (*node_ids, *node_ids),
    ).fetchall()
    return [json.loads(row[0]) for row in rows]


def _structure_signature(structure: dict[str, Any]) -> dict[str, Any]:
    nodes = structure.get("nodes", [])
    edges = structure.get("edges", [])
    ids = [str(x.get("id", "")) for x in nodes]
    if len(set(ids)) != len(ids) or any(not x for x in ids):
        raise ValueError("Structure node identities must be unique and non-empty")
    kinds = {str(x["id"]): str(x.get("kind", "other")) for x in nodes}
    adjacency = {node_id: [] for node_id in ids}
    labeled = set()
    for edge in edges:
        source, target = str(edge.get("source_id", edge.get("subject_id", ""))), str(edge.get("target_id", edge.get("object_id", "")))
        if source not in adjacency or target not in adjacency:
            raise ValueError("Every structural edge endpoint must be included in the structure")
        predicate = str(edge.get("predicate", "related_to"))
        adjacency[source].append(target)
        labeled.add((source, predicate, target))
    indegree = Counter(target for _, target in ((a, b) for a, values in adjacency.items() for b in values))
    degree = {node_id: (len(adjacency[node_id]), indegree[node_id]) for node_id in ids}
    return {"ids": ids, "kinds": kinds, "adjacency": adjacency, "labeled_edges": labeled, "degree": degree}


def _candidate_isomorphism(left: dict[str, Any], right: dict[str, Any], *, preserve_edge_labels: bool = True) -> dict[str, Any]:
    a, b = _structure_signature(left), _structure_signature(right)
    if len(a["ids"]) != len(b["ids"]) or len(a["ids"]) > 500 or len(b["labeled_edges"]) > 2000:
        return {"status": "not_compared_within_technical_scope", "reason": "Exact graph matching is bounded to 500 vertices and 2,000 edges per structure for this operation.", "mapping": None}
    def graph(signature):
        value=nx.MultiDiGraph()
        for node_id in signature["ids"]:
            value.add_node(node_id, component_class=_component_class(signature["kinds"][node_id]))
        for index,(source,predicate,target) in enumerate(sorted(signature["labeled_edges"])):
            value.add_edge(source,target,key=f"{index}",predicate=predicate)
        return value
    if sorted(( _component_class(kind), degree) for node_id,kind in a["kinds"].items() for degree in [a["degree"][node_id]]) != sorted((_component_class(kind), degree) for node_id,kind in b["kinds"].items() for degree in [b["degree"][node_id]]):
        return {"status":"no_isomorphism_found","reason":"Necessary node-class and directed-degree multisets differ; VF2 search was skipped.","mapping":None}
    if preserve_edge_labels and Counter(p for _,p,_ in a["labeled_edges"]) != Counter(p for _,p,_ in b["labeled_edges"]):
        topology=_candidate_isomorphism(left,right,preserve_edge_labels=False)
        if topology.get("mapping"):
            left_labels=Counter(p for _,p,_ in a["labeled_edges"]); right_labels=Counter(p for _,p,_ in b["labeled_edges"])
            return {"status":"topology_correspondence_relation_labels_differ","reason":"Directed topology maps, but edge predicates differ; this is not a labeled graph isomorphism.","mapping":topology["mapping"],"relation_label_differences":{"left_only":dict(left_labels-right_labels),"right_only":dict(right_labels-left_labels)}}
        return {"status":"no_isomorphism_found","reason":"Necessary edge-predicate multisets differ and no topology mapping was found.","mapping":None}
    left_graph,right_graph=graph(a),graph(b)
    node_match=nx.algorithms.isomorphism.categorical_node_match("component_class",None)
    if preserve_edge_labels:
        edge_match=nx.algorithms.isomorphism.categorical_multiedge_match("predicate",None)
    else:
        edge_match=None
    matcher=nx.algorithms.isomorphism.MultiDiGraphMatcher(left_graph,right_graph,node_match=node_match,edge_match=edge_match)
    mapping=next(matcher.isomorphisms_iter(),None)
    if not mapping:
        if preserve_edge_labels:
            topology=_candidate_isomorphism(left,right,preserve_edge_labels=False)
            if topology.get("mapping"):
                left_labels=Counter(p for _,p,_ in a["labeled_edges"]); right_labels=Counter(p for _,p,_ in b["labeled_edges"])
                return {"status":"topology_correspondence_relation_labels_differ","reason":"Directed topology maps, but edge predicates differ; this is not a labeled graph isomorphism.","mapping":topology["mapping"],"relation_label_differences":{"left_only":dict(left_labels-right_labels),"right_only":dict(right_labels-left_labels)}}
        return {"status":"no_isomorphism_found","reason":"No bijection preserves the checked graph structure.","mapping":None}
    status="verified_labeled_graph_isomorphism" if preserve_edge_labels else "verified_topology_isomorphism"
    properties=["bijection", "directed_adjacency", "broad_component_classes", "in_degree", "out_degree"]
    if preserve_edge_labels: properties.append("edge_predicates")
    return {"status": status, "reason": "A bijection preserves directed topology and the stated comparison constraints.", "mapping": mapping, "verified_properties": properties}


def install_structural_intelligence(engine, registry) -> None:
    def characterize(ctx, payload):
        node_id = str(payload.get("concept_id", ""))
        record = ctx.store.get_node(node_id)
        if not record or ctx.store.node_kind(node_id) != "concept":
            raise ValueError("concept_id must identify a stored concept record")
        definition = str(record.get("definition", "")).strip()
        lexical_only = not definition or definition.casefold().startswith("frequency-based concept candidate") or record.get("context", {}).get("disambiguation") == "unresolved"
        provenance = list(record.get("provenance_ids", []))
        source_backed = bool(provenance and record.get("context", {}).get("source_locator"))
        linked = ctx.store.traverse(node_id, depth=1)
        props = [r for r in linked if r.get("predicate") not in {"SOURCE_FOR", "RETRIEVED_VIA"}]
        distinct = {str(r.get("predicate")) for r in props}
        missing = []
        for key, present in (("non-lexical definition", not lexical_only), ("source provenance with locator", source_backed), ("distinct documented properties or relations", len(distinct) >= 2), ("conditions/domain of validity", bool(record.get("conditions") or record.get("context", {}).get("conditions")))):
            if not present:
                missing.append(key)
        if lexical_only:
            status = "lexical_candidate_uncharacterized"
        elif source_backed and len(distinct) >= 2:
            status = "structured_definition_candidate"
        else:
            status = "partial_characterization"
        result = {"concept_id": node_id, "label": record.get("label"), "definition": definition if not lexical_only else None, "domain": record.get("domain"), "epistemic_status": record.get("epistemic_status", "candidate"), "characterization_status": status, "documented_relations": [{"id": r.get("id"), "predicate": r.get("predicate"), "semantic": r.get("semantic"), "provenance_ids": r.get("provenance_ids", [])} for r in props[:50]], "provenance_ids": provenance, "missing_dimensions": missing, "scientific_validation": "not_established"}
        ctx.store.save_event("structure.concept_characterization", result)
        return result
    registry.register(CapabilityDescriptor(name="concept.characterize", description="Assess concept definition and source-backed structure without inferring meaning from frequency or label", inputs=["concept_id"], outputs=["grounded characterization and missing dimensions"]), characterize)

    def extract(ctx, payload):
        seed_ids = _bounded_ids(payload.get("record_ids"), limit=100)
        depth = max(0, min(int(payload.get("depth", 1)), 4))
        max_nodes = max(len(seed_ids), min(int(payload.get("max_nodes", 80)), 200))
        records = {node_id: ctx.store.get_node(node_id) for node_id in seed_ids}
        missing = [key for key, val in records.items() if val is None]
        if missing:
            raise ValueError(f"Unknown record IDs: {missing[:5]}")
        edge_map: dict[str, dict[str, Any]] = {}
        frontier = set(seed_ids)
        for _ in range(depth):
            next_frontier = set()
            for node_id in frontier:
                for edge in ctx.store.traverse(node_id, depth=1):
                    edge_map[edge["id"]] = edge
                    for member in [edge.get("subject_id"), edge.get("object_id"), *edge.get("participants", [])]:
                        if member and member not in records and len(records) < max_nodes:
                            value = ctx.store.get_node(member)
                            if value:
                                records[member] = value
                                next_frontier.add(member)
            frontier = next_frontier
            if not frontier or len(records) >= max_nodes:
                break
        selected = set(records)
        edges = [edge for edge in edge_map.values() if edge.get("subject_id") in selected and edge.get("object_id") in selected]
        node_refs = [{"id": node_id, "kind": ctx.store.node_kind(node_id), "class": _component_class(ctx.store.node_kind(node_id) or "other")} for node_id in sorted(selected)]
        domains = sorted({str(r.get("domain")) for r in records.values() if r.get("domain") and r.get("domain") != "unknown"})
        source_ids = sorted({source for r in records.values() for source in r.get("provenance_ids", [])})
        structure_id = stable_identifier("worldgraph.canonical_structure.v025", sorted(selected), sorted(e["id"] for e in edges))
        structure = {"id": structure_id, "label": str(payload.get("label") or "Extracted graph structure")[:200], "record_type": "canonical_structure", "structure_family": str(payload.get("family", "directed_labeled_graph")), "node_ids": sorted(selected), "nodes": node_refs, "edges": [{"id": e["id"], "source_id": e["subject_id"], "target_id": e["object_id"], "predicate": e["predicate"], "epistemic_status": e.get("epistemic_status"), "provenance_ids": e.get("provenance_ids", [])} for e in sorted(edges, key=lambda x:x["id"])], "domains": domains, "provenance_ids": source_ids, "epistemic_status": "extracted_structure_candidate", "context": {"seed_ids": seed_ids, "depth_explored": depth, "node_cap": max_nodes, "graph_objects_referenced_not_duplicated": True, "source_nodes": len(seed_ids)}}
        ctx.store.put_node(structure, "canonical_structure")
        ctx.store.save_event("structure.extracted", {"structure_id": structure_id, "node_count": len(node_refs), "edge_count": len(edges), "seed_ids": seed_ids, "source_ids": source_ids})
        return structure
    registry.register(CapabilityDescriptor(name="structure.extract", description="Extract a bounded, provenance-linked structural view from the canonical graph by reference", inputs=["record_ids", "depth"], outputs=["canonical structure with graph object references"]), extract)

    def from_propositions(ctx, payload):
        proposition_ids=_bounded_ids(payload.get("proposition_ids"),limit=300)
        nodes={}; edges=[]; omitted=[]; evidence=[]; domains=set(); sources=set()
        for proposition_id in proposition_ids:
            proposition=ctx.store.get_node(proposition_id)
            if not proposition or ctx.store.node_kind(proposition_id)!="semantic_proposition":
                omitted.append({"proposition_id":proposition_id,"reason":"not_a_stored_semantic_proposition"}); continue
            subject=str(proposition.get("subject_concept_id") or ""); target=str(proposition.get("object_concept_id") or "")
            if not subject or not target or subject==target or not ctx.store.get_node(subject) or not ctx.store.get_node(target):
                omitted.append({"proposition_id":proposition_id,"reason":"missing_or_invalid_concept_arguments"}); continue
            for node_id in (subject,target):
                nodes[node_id]={"id":node_id,"kind":ctx.store.node_kind(node_id) or "other","class":_component_class(ctx.store.node_kind(node_id) or "other")}
            predicate=str(proposition.get("predicate") or proposition.get("relation_type") or "related_to")
            provenance=list(proposition.get("provenance_ids",[]))
            if proposition.get("source_id"): provenance.append(str(proposition["source_id"]))
            edges.append({"id":stable_identifier("worldgraph.proposition_edge.v025",proposition_id),"source_id":subject,"target_id":target,"predicate":predicate,"epistemic_status":proposition.get("epistemic_status","candidate"),"conditions":proposition.get("conditions",[]),"provenance_ids":provenance,"evidence_proposition_id":proposition_id})
            evidence.append(proposition_id); sources.update(provenance)
            if proposition.get("domain"): domains.add(str(proposition["domain"]))
        structure_id=stable_identifier("worldgraph.proposition_structure.v025",sorted(evidence),sorted((e["id"] for e in edges)))
        result={"id":structure_id,"label":str(payload.get("label") or "Proposition-derived structure")[:200],"record_type":"canonical_structure","structure_family":"directed_semantic_proposition_graph","node_ids":sorted(nodes),"nodes":[nodes[k] for k in sorted(nodes)],"edges":edges,"source_proposition_ids":evidence,"domains":sorted(domains),"provenance_ids":sorted(sources),"epistemic_status":"extracted_structure_candidate","context":{"construction":"references subject/object concept identities and predicate fields from persisted source propositions","omitted_propositions":omitted,"source_body_retained":False,"scientific_validation":"not_independently_established"}}
        if not edges: raise ValueError("No supplied source proposition had two valid stored concept arguments")
        ctx.store.put_node(result,"canonical_structure")
        ctx.store.save_event("structure.built_from_propositions",{"structure_id":structure_id,"proposition_count":len(evidence),"edge_count":len(edges),"omitted_count":len(omitted)})
        return result
    registry.register(CapabilityDescriptor(name="structure.from_propositions", description="Build a candidate graph from stored source-linked propositions and existing concept identities without upgrading their epistemic status", inputs=["proposition_ids", "label"], outputs=["proposition-derived structure with evidence and omissions"]), from_propositions)

    def invariants(ctx, payload):
        structure = payload.get("structure") or ctx.store.get_node(str(payload.get("structure_id", "")))
        if not isinstance(structure, dict) or structure.get("record_type") != "canonical_structure":
            raise ValueError("A canonical_structure record or structure_id is required")
        sig = _structure_signature(structure)
        undirected = {node_id: set() for node_id in sig["ids"]}
        for source, targets in sig["adjacency"].items():
            for target in targets:
                undirected[source].add(target); undirected[target].add(source)
        components = 0; unseen = set(sig["ids"])
        while unseen:
            components += 1; stack = [unseen.pop()]
            while stack:
                current = stack.pop()
                for nxt in undirected[current] & unseen:
                    unseen.remove(nxt); stack.append(nxt)
        degrees = sorted(sig["degree"].values())
        result = {"structure_id": structure.get("id"), "node_count": len(sig["ids"]), "edge_count": len(sig["labeled_edges"]), "invariant_candidates": {"directed_degree_multiset": [list(x) for x in degrees], "weak_component_count": components, "edge_predicate_multiset": sorted(p for _, p, _ in sig["labeled_edges"]), "node_class_multiset": sorted(_component_class(v) for v in sig["kinds"].values())}, "status": "deterministically_computed_structure_properties", "scientific_relevance": "requires domain interpretation"}
        ctx.store.save_event("structure.invariants_computed", result)
        return result
    registry.register(CapabilityDescriptor(name="structure.identify_invariants", description="Compute directed graph invariants while preserving the distinction between topology and scientific meaning", inputs=["structure_id"], outputs=["deterministic invariant candidates"]), invariants)

    def compare(ctx, payload):
        left = ctx.store.get_node(str(payload.get("left_id", "")))
        right = ctx.store.get_node(str(payload.get("right_id", "")))
        if not left or not right or left.get("record_type") != "canonical_structure" or right.get("record_type") != "canonical_structure":
            raise ValueError("left_id and right_id must identify canonical_structure records")
        preserve = bool(payload.get("preserve_edge_labels", True))
        result = _candidate_isomorphism(left, right, preserve_edge_labels=preserve)
        result.update({"left_id": left["id"], "right_id": right["id"], "left_domains": left.get("domains", []), "right_domains": right.get("domains", []), "cross_domain": bool(set(left.get("domains", [])) - set(right.get("domains", [])) or set(right.get("domains", [])) - set(left.get("domains", []))), "identity_asserted": False, "method_transfer_authorized": False})
        result["left_invariants"] = invariants(ctx, {"structure_id": left["id"]})["invariant_candidates"]
        result["right_invariants"] = invariants(ctx, {"structure_id": right["id"]})["invariant_candidates"]
        result["scientific_correspondence"] = "candidate_only"
        if result.get("mapping"):
            result["mapping_edge_differences"] = sorted(set((e["predicate"] for e in left.get("edges", []))) ^ set((e["predicate"] for e in right.get("edges", []))))
        ctx.store.save_event("structure.compared", result)
        return result
    registry.register(CapabilityDescriptor(name="structure.compare", description="Find a bounded vertex mapping and separately report topology and relation-label agreement", inputs=["left_id", "right_id"], outputs=["mapping candidate, verified graph properties, differences"]), compare)

    def compare_subgraphs(ctx, payload):
        left = ctx.store.get_node(str(payload.get("left_id", "")))
        right = ctx.store.get_node(str(payload.get("right_id", "")))
        if not left or not right or left.get("record_type") != "canonical_structure" or right.get("record_type") != "canonical_structure":
            raise ValueError("left_id and right_id must identify canonical_structure records")
        small, large = _structure_signature(left), _structure_signature(right)
        if len(small["ids"]) > len(large["ids"]) or len(large["ids"]) > 500 or len(large["labeled_edges"]) > 2000:
            return {"status": "not_compared_within_technical_scope", "mapping": None, "reason": "Subgraph matching is limited to 500 host vertices and 2,000 host edges."}
        def graph(signature):
            result = nx.MultiDiGraph()
            for node_id in signature["ids"]:
                degree=signature["degree"][node_id]
                result.add_node(node_id, component_class=_component_class(signature["kinds"][node_id]),in_degree=degree[1],out_degree=degree[0])
            for index, (source, predicate, target) in enumerate(sorted(signature["labeled_edges"])):
                result.add_edge(source, target, key=str(index), predicate=predicate)
            return result
        if len(small["ids"])>50 or len(small["labeled_edges"])>200 or len(large["ids"])>200:
            return {"status":"not_compared_within_technical_scope","mapping":None,"reason":"Subgraph candidate search is limited to 50 pattern vertices, 200 pattern edges, and 200 host vertices."}
        pattern, host = graph(small), graph(large)
        def node_match(host_node, pattern_node):
            return (host_node["component_class"]==pattern_node["component_class"]
                    and host_node["in_degree"]>=pattern_node["in_degree"]
                    and host_node["out_degree"]>=pattern_node["out_degree"])
        edge_match = nx.algorithms.isomorphism.categorical_multiedge_match("predicate", None) if payload.get("preserve_edge_labels", True) else None
        matcher = nx.algorithms.isomorphism.MultiDiGraphMatcher(host, pattern, node_match=node_match, edge_match=edge_match)
        raw = next(matcher.subgraph_monomorphisms_iter(), None)
        mapping = {target: source for source, target in raw.items()} if raw else None
        result = {"status": "verified_labeled_subgraph_mapping" if mapping and edge_match else "verified_topological_subgraph_mapping" if mapping else "no_subgraph_mapping_found",
                  "mapping": mapping, "pattern_id": left["id"], "host_id": right["id"], "pattern_domains": left.get("domains", []),
                  "host_domains": right.get("domains", []), "scientific_equivalence": False, "method_transfer_authorized": False,
                  "unmatched_host_node_ids": sorted(set(large["ids"]) - set(mapping.values() if mapping else [])),
                  "unmatched_host_edges": len(large["labeled_edges"]) - len(small["labeled_edges"]) if mapping else None,
                  "limitations": ["A graph mapping establishes only the tested structural relation; it does not establish domain equivalence or method transfer."]}
        ctx.store.save_event("structure.subgraphs_compared", result)
        return result
    registry.register(CapabilityDescriptor(name="structure.compare_subgraphs", description="Search for a provenance-linked directed substructure mapping and report its limited scope", inputs=["left_id", "right_id", "preserve_edge_labels"], outputs=["subgraph mapping, unmatched host material, and epistemic limits"]), compare_subgraphs)

    def compose_structure_summary(ctx, payload):
        structure = ctx.store.get_node(str(payload.get("structure_id", "")))
        if not structure or structure.get("record_type") != "canonical_structure":
            raise ValueError("structure_id must identify a canonical structure")
        inv = invariants(ctx, {"structure_id": structure["id"]})["invariant_candidates"]
        predicates = Counter(edge.get("predicate", "related_to") for edge in structure.get("edges", []))
        text = (f"Structure candidate '{structure.get('label')}' has {len(structure.get('nodes', []))} referenced records and "
                f"{len(structure.get('edges', []))} directed relations. Recorded relation types: {dict(predicates)}. "
                f"Computed graph properties include {inv['weak_component_count']} weak component(s) and directed degree multiset {inv['directed_degree_multiset']}. "
                "These graph properties do not by themselves establish a scientific mechanism or causal explanation.")
        result={"id":stable_identifier("worldgraph.structural_summary.v025",structure["id"],inv),"record_type":"structural_summary_candidate","structure_id":structure["id"],"summary":text,"organization":["scope","components_and_relations","computed_properties","limits"],"invariant_candidates":inv,"relation_counts":dict(predicates),"provenance_ids":structure.get("provenance_ids",[]),"epistemic_status":"structural_description_candidate","scientific_validation":"not_independently_evaluated"}
        ctx.store.put_node(result,"structural_summary_candidate")
        ctx.store.save_event("summary.structural_composed",{"summary_id":result["id"],"structure_id":structure["id"]})
        return result
    registry.register(CapabilityDescriptor(name="summary.compose_structure", description="Compose a structured graph description from stored relations and deterministically computed properties", inputs=["structure_id"], outputs=["provenance-linked structural summary candidate with explicit limits"]), compose_structure_summary)

    def compose_transversal_summary(ctx, payload):
        comparison=payload.get("comparison")
        if not isinstance(comparison,dict) or not comparison.get("mapping"):
            raise ValueError("A comparison result with an explicit mapping is required")
        left=ctx.store.get_node(str(comparison.get("left_id",comparison.get("pattern_id",""))))
        right=ctx.store.get_node(str(comparison.get("right_id",comparison.get("host_id",""))))
        if not left or not right: raise ValueError("Comparison structures must remain available in the shared graph")
        left_rel=Counter(e.get("predicate","related_to") for e in left.get("edges",[])); right_rel=Counter(e.get("predicate","related_to") for e in right.get("edges",[]))
        shared=dict(left_rel & right_rel); left_only=dict(left_rel-right_rel); right_only=dict(right_rel-left_rel)
        text=(f"A structural mapping candidate relates '{left.get('label')}' ({left.get('domains',[])}) to '{right.get('label')}' ({right.get('domains',[])}). "
              f"Recorded relation labels shared by both structures: {shared}; left-only: {left_only}; right-only: {right_only}. "
              "The mapping demonstrates only the reported graph-level correspondence; it does not establish scientific equivalence or justify transfer of a law or method.")
        result={"id":stable_identifier("worldgraph.transversal_summary.v025",left["id"],right["id"],comparison.get("mapping")),"record_type":"transversal_summary_candidate","left_structure_id":left["id"],"right_structure_id":right["id"],"mapping":comparison["mapping"],"summary":text,"shared_relation_labels":shared,"left_only_relation_labels":left_only,"right_only_relation_labels":right_only,"conditions_and_domain_semantics":"not established by graph matching","method_transfer_authorized":False,"provenance_ids":sorted(set(left.get("provenance_ids",[])+right.get("provenance_ids",[]))),"epistemic_status":"structural_correspondence_candidate","scientific_validation":"not_independently_evaluated"}
        ctx.store.put_node(result,"transversal_summary_candidate")
        ctx.store.save_event("summary.transversal_composed",{"summary_id":result["id"],"left_id":left["id"],"right_id":right["id"]})
        return result
    registry.register(CapabilityDescriptor(name="summary.compose_transversal", description="Summarize a stored structure mapping with explicit shared differences and non-transfer limits", inputs=["comparison"], outputs=["provenance-linked transversal synthesis candidate with differences"]), compose_transversal_summary)

    def discover(ctx, payload):
        limit=max(1,min(int(payload.get("limit",50)),200)); domain=payload.get("domain")
        structures=ctx.store.list_nodes("canonical_structure", min(1000,limit*4))
        pairs=[]
        for i,left in enumerate(structures):
            for right in structures[i+1:]:
                if left.get("id")==right.get("id"): continue
                if domain and domain not in left.get("domains",[]) and domain not in right.get("domains",[]): continue
                result=_candidate_isomorphism(left,right,preserve_edge_labels=False)
                if result.get("mapping"):
                    pairs.append({"left_id":left["id"],"right_id":right["id"],"mapping":result["mapping"],"status":result["status"],"left_domains":left.get("domains",[]),"right_domains":right.get("domains",[]),"lexical_names_used":False,"scientific_equivalence":False})
                    if len(pairs)>=limit: break
            if len(pairs)>=limit: break
        ctx.store.save_event("structure.correspondence_discovery", {"candidate_count":len(pairs),"limit":limit,"structures_examined":len(structures)})
        return {"status":"candidate_discovery","candidates":pairs,"structures_examined":len(structures),"limitations":["Topology-only mappings are analogies/correspondence candidates; relation labels, conditions, units and domain semantics require separate verification."]}
    registry.register(CapabilityDescriptor(name="structure.find_correspondence", description="Search persisted structure candidates for topology mappings without lexical matching", inputs=["limit", "domain"], outputs=["cross-structure correspondence candidates"]), discover)

    def transform(ctx, payload):
        structure = ctx.store.get_node(str(payload.get("structure_id", "")))
        if not structure or structure.get("record_type") != "canonical_structure": raise ValueError("structure_id must identify a canonical structure")
        mapping = payload.get("mapping")
        if not isinstance(mapping, dict) or not mapping: raise ValueError("An explicit one-to-one node mapping is required")
        node_ids = set(structure.get("node_ids", []))
        if set(mapping) != node_ids or set(mapping.values()) != node_ids or len(set(mapping.values())) != len(mapping):
            raise ValueError("Mapping must be a bijection over exactly the structure's node IDs")
        before = {(e["source_id"], e["predicate"], e["target_id"]) for e in structure.get("edges", [])}
        after = {(mapping[s], p, mapping[t]) for s,p,t in before}
        transformed_view={**structure,"nodes":[{**n,"id":mapping[str(n["id"])]} for n in structure.get("nodes",[])],"node_ids":sorted(mapping.values()),"edges":[{**e,"source_id":mapping[e["source_id"]],"target_id":mapping[e["target_id"]]} for e in structure.get("edges",[])]}
        original_sig=_structure_signature(structure); transformed_sig=_structure_signature(transformed_view)
        def weak_components(signature):
            adjacent={node_id:set() for node_id in signature["ids"]}
            for source,targets in signature["adjacency"].items():
                for target in targets: adjacent[source].add(target); adjacent[target].add(source)
            remaining=set(signature["ids"]); count=0
            while remaining:
                count+=1; stack=[remaining.pop()]
                while stack:
                    for nxt in adjacent[stack.pop()] & remaining: remaining.remove(nxt); stack.append(nxt)
            return count
        checked=(len(original_sig["ids"])==len(transformed_sig["ids"]) and len(before)==len(after)
                 and sorted(original_sig["degree"].values())==sorted(transformed_sig["degree"].values())
                 and Counter(p for _,p,_ in before)==Counter(p for _,p,_ in after)
                 and sorted(_component_class(v) for v in original_sig["kinds"].values())==sorted(_component_class(v) for v in transformed_sig["kinds"].values())
                 and weak_components(original_sig)==weak_components(transformed_sig))
        transformed_id=stable_identifier("worldgraph.transformed_structure.v025",structure["id"],mapping)
        result={"id":transformed_id,"record_type":"structure_transformation","source_structure_id":structure["id"],"mapping":mapping,"source_edges":sorted([list(e) for e in before]),"transformed_edges":sorted([list(e) for e in after]),"invariants_checked":["vertex_count","edge_count","bijection","directed_degree_multiset","edge_predicate_multiset","node_component_class_multiset","weak_component_count"],"invariants_preserved":checked,"transformation":"explicit vertex relabeling","reversible":True,"conditions":payload.get("conditions",[]),"provenance_ids":structure.get("provenance_ids",[]),"epistemic_status":"computed_structure_transform","information_loss":[],"scientific_applicability":"not_established"}
        ctx.store.put_node(result,"structure_transformation")
        ctx.store.save_event("structure.transformed", {"transformation_id":transformed_id,"source_structure_id":structure["id"],"invariants_preserved":checked})
        return result
    registry.register(CapabilityDescriptor(name="structure.transform", description="Apply explicit bijective vertex relabeling and verify graph invariants; no domain science is inferred", inputs=["structure_id", "mapping", "conditions"], outputs=["persisted transformation and invariant checks"]), transform)

    def explicit_math(ctx, payload):
        # Parsing is driven only by the supplied expression, never by a concept or label.
        expression=str(payload.get("expression", ""))
        from .method_engine import _expr
        parsed=_expr(expression)
        import sympy as sp
        result={"provided_expression":expression,"parsed_expression":str(parsed),"symbols":sorted(str(x) for x in parsed.free_symbols),"functions":sorted(str(x.func) for x in parsed.atoms(sp.Function)),"conditions":payload.get("conditions",[]),"units":payload.get("units"),"domain":payload.get("domain"),"status":"explicit_expression_parsed_not_scientifically_validated","interpretation_inferred_from_name":False,"provenance_ids":payload.get("provenance_ids",[])}
        ctx.store.save_event("mathematics.explicit_expression_parsed", result)
        return result
    registry.register(CapabilityDescriptor(name="mathematics.interpret_explicit", description="Parse only an explicitly supplied mathematical expression through the allowlisted AST; never interpret from a name", inputs=["expression", "conditions", "units", "domain"], outputs=["structured expression with explicit non-validation status"]), explicit_math)

    def answer(ctx, payload):
        question=str(payload.get("question", "")).strip()
        if not question: raise ValueError("question is required")
        records=ctx.store.search(question,limit=max(1,min(int(payload.get("limit",12)),50)),kinds=["concept","knowledge","assertion","semantic_proposition","method","knowledge_summary","canonical_structure","mathematical_expression"])
        evidence=[]
        for item in records:
            text=item.get("definition") or item.get("content") or item.get("statement") or item.get("label") or ""
            evidence.append({"id":item.get("id"),"kind":ctx.store.node_kind(item.get("id","")),"label":item.get("label"),"content":text,"epistemic_status":item.get("epistemic_status","candidate"),"provenance_ids":item.get("provenance_ids",[]),"conditions":item.get("conditions",[])})
        if not evidence:
            status="abstention_insufficient_internal_evidence"; answer_text="UWG ne trouve pas de connaissance interne pertinente pour répondre."
        else:
            status="grounded_retrieval_only"; answer_text="Réponse limitée aux enregistrements internes ci-dessous; ils ne constituent pas une synthèse scientifique validée."
        result={"question":question,"status":status,"answer":answer_text,"evidence":evidence,"missing_information":[] if evidence else ["source-linked concept, proposition, knowledge, method, or structure"],"inference_performed":False,"external_acquisition_performed":False}
        ctx.store.save_event("knowledge.answer_structural", result)
        return result
    registry.register(CapabilityDescriptor(name="knowledge.answer_structural", description="Answer by retrieving explicitly grounded internal records and abstain when none are found", inputs=["question"], outputs=["grounded records or justified abstention"]), answer)

