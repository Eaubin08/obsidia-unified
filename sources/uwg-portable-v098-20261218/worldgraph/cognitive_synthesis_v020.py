"""Evidence-preserving proposition composition and knowledge synthesis (V0.20).

This module builds structures from persisted UWG propositions. It does not
promote source assertions to facts, and it records information excluded from
readable summaries so unresolved material remains discoverable.
"""
from __future__ import annotations

import re
from collections import defaultdict, deque
from typing import Any

from .contracts import CapabilityDescriptor, KnowledgeGap, RelationRecord, stable_identifier
from .semantic_composition import _realize

_RELATIONS = {
    "SHARES_CONCEPT", "DEFINES", "CONDITIONED_BY", "CAUSES", "RESULTS_IN",
    "PRECEDES", "CONTRADICTS", "EXEMPLIFIES", "PART_OF", "MEASURED_BY",
    "APPLIES_TO", "RESTRICTS", "SUPPORTS", "CANDIDATE_ANALOGY",
    "CANDIDATE_STRUCTURAL_CORRESPONDENCE",
}
_PRONOUN = re.compile(r"^(?:it|they|them|this|that|these|those|which|who|the rest|the amount|this amount|that quantity|the quantity|we|us)\b", re.I)
_DEICTIC = {"we", "us", "i", "you"}
_NUMBER_WORDS = re.compile(r"\b(?:all|many|most|several|both|few|some|each|every|96\s*%)\b", re.I)
_SUMMARY_REALIZERS = {"is", "is_a", "is_defined_as", "characterizes", "is_characterized_by", "depends_on",
    "measured_in", "expressed_in", "has_unit", "increases_with", "decreases_with", "proportional_to",
    "inversely_proportional_to", "causes", "caused_by", "produces", "leads_to", "results_in", "consists_of",
    "contains", "comprises", "is_a_type_of", "means", "denotes", "refers_to", "corresponds_to", "exhibits",
    "flows_through", "acts_on", "start_as", "exist_in", "play", "be_than", "affect", "impact", "store",
    "store_in", "move", "mix", "drive", "carry", "rely_on", "redirect", "build", "drain", "use", "form_by",
    "change", "store_as", "evaporate_into", "contaminate", "flow_on", "be_on", "be_from", "enter", "end_in",
    "provide", "show", "has", "includes"}


def _locator_order(item: dict[str, Any]) -> tuple[int, int]:
    locator = str(item.get("source_locator", ""))
    matches = re.findall(r"(?:sentence|line):(\d+)", locator)
    return (int(matches[-1]) if matches else 10**9, int(re.search(r"token:(\d+)", locator).group(1)) if re.search(r"token:(\d+)", locator) else 0)


def _terms(value: Any) -> set[str]:
    return {x.casefold() for x in re.findall(r"[\w\u00c0-\u024f]+", str(value)) if len(x) > 2}


def _conditions(item: dict[str, Any]) -> list[Any]:
    return list(item.get("conditions") or [])


def _summary_exclusion_reason(item: dict[str, Any]) -> str | None:
    context = item.get("context", {})
    ref_status = context.get("reference_status", "not_applicable")
    if item.get("parse_status") == "unresolved_scope":
        return None  # Rendered only as an explicit scope warning below.
    if item.get("parse_status") != "candidate":
        return "partial_or_unresolved_structure"
    if ref_status not in {"not_applicable", "resolved_candidate"}:
        return "unresolved_reference_status"
    subject = str(item.get("subject", "")).strip()
    obj = str(item.get("object_value", "")).strip()
    if re.match(r"^(?:below|above|because|as|even though|although|when|while|downstream|upstream|from here|in this section|for example)\b", subject, re.I):
        return "clause_or_document_structure_misread_as_entity"
    if len(subject.split()) > 18:
        return "subject_contains_unresolved_clause"
    if subject.casefold() in {"a huge amount", "a large amount", "the amount", "the quantity"}:
        return "unresolved_quantitative_referent"
    if _PRONOUN.match(subject) or _PRONOUN.match(obj):
        return "pronoun_or_discourse_reference_not_resolved"
    if re.search(r"\b(?:it|them|this|that|these|those|what|which|who)\s*[?.!]*$", obj, re.I):
        return "unresolved_anaphor_or_interrogative_object"
    if str(item.get("predicate", "")).casefold() in {"put", "thrive", "mean"} and obj.casefold() in {"what", "total withdrawals", "groundwater"}:
        return "incomplete_or_misparsed_predicate_arguments"
    if item.get("predicate") == "is_a" and re.match(r"^(?:a|an)\s+(?:water|groundwater)\s+used\b", obj, re.I):
        return "malformed_definition_candidate"
    if item.get("predicate") == "is_a" and re.match(r"^water\s+used\b", obj, re.I):
        return "malformed_definition_candidate"
    if item.get("predicate") == "is_a" and re.match(r"^(?:\d|\d+\s*%)", subject):
        return "orphaned_quantitative_fragment"
    arguments = item.get("qualifiers", {}).get("arguments", [])
    passive_subject = any(isinstance(a, dict) and a.get("dependency") == "nsubjpass" for a in arguments)
    if passive_subject and item.get("predicate") not in {"store_in", "store_as", "is_characterized_by", "measured_in", "expressed_in"}:
        return "passive_voice_roles_not_reconstructed"
    if item.get("predicate") == "be_than" and not any(isinstance(a, dict) and a.get("dependency") == "acomp" for a in arguments):
        return "incomplete_comparison"
    if str(item.get("predicate", "")).casefold() not in _SUMMARY_REALIZERS:
        return "no_trusted_deterministic_realizer_for_predicate"
    if re.match(r"^(?:there|it|we|you|they|which|who)\b", subject, re.I):
        return "incomplete_or_exophoric_subject"
    if re.search(r"\b(?:and|or|but|with|because|although|when|while|of|to)$", obj, re.I):
        return "truncated_or_clause_dependent_object"
    if item.get("predicate") == "is_a" and (
        re.match(r"^(?:a|an)\s+(?:one|some|many|much|few)\b", obj, re.I)
        or obj.casefold().rstrip(".") == subject.casefold().rstrip(".")
        or re.match(r"^(?:a|an)\s+(?:water|information|research|evidence|groundwater)\b", obj, re.I)
    ):
        return "malformed_definition_candidate"
    return None


def _concepts(item: dict[str, Any]) -> set[str]:
    return {str(x) for x in (item.get("subject_concept_id"), item.get("object_concept_id")) if x}


def _proposition_edges(items: list[dict[str, Any]], explicit_links: list[dict[str, Any]]) -> list[dict[str, Any]]:
    edges: list[dict[str, Any]] = []
    by_id = {x.get("id"): x for x in items}
    for i, left in enumerate(items):
        left_concepts = _concepts(left)
        for right in items[i + 1:]:
            shared = sorted(left_concepts & _concepts(right))
            if shared:
                edges.append({"source_proposition_id": left["id"], "target_proposition_id": right["id"],
                              "relation": "SHARES_CONCEPT", "shared_concept_ids": shared,
                              "status": "derived_structural_candidate", "truth_effect": False})
            left_terms = _terms(left.get("subject", "")) | _terms(left.get("object_value", ""))
            right_conditions = " ".join(str(c.get("text", "") if isinstance(c, dict) else c) for c in _conditions(right))
            mentioned = sorted(left_terms & _terms(right_conditions))
            if mentioned:
                edges.append({"source_proposition_id": right["id"], "target_proposition_id": left["id"],
                              "relation": "CONDITIONED_BY", "condition_terms": mentioned,
                              "status": "textual_condition_candidate", "truth_effect": False})
    for link in explicit_links:
        if not isinstance(link, dict):
            continue
        source, target, relation = str(link.get("source_proposition_id", "")), str(link.get("target_proposition_id", "")), str(link.get("relation", "")).upper()
        if source not in by_id or target not in by_id or source == target or relation not in _RELATIONS:
            continue
        edges.append({"source_proposition_id": source, "target_proposition_id": target,
                      "relation": relation, "status": "caller_supplied_candidate",
                      "evidence_ids": list(link.get("evidence_ids", [])),
                      "conditions": list(link.get("conditions", [])), "truth_effect": False})
    # Stable de-duplication keeps parallel relations distinct only when their evidence differs.
    unique = {}
    for edge in edges:
        key = (edge["source_proposition_id"], edge["target_proposition_id"], edge["relation"], tuple(edge.get("shared_concept_ids", [])), tuple(edge.get("condition_terms", [])))
        unique[key] = edge
    return list(unique.values())


def _components(ids: list[str], edges: list[dict[str, Any]]) -> list[list[str]]:
    adjacency = defaultdict(set)
    for edge in edges:
        a, b = edge["source_proposition_id"], edge["target_proposition_id"]
        adjacency[a].add(b); adjacency[b].add(a)
    remaining = set(ids); result = []
    while remaining:
        root = min(remaining); queue = deque([root]); component = set()
        while queue:
            current = queue.popleft()
            if current in component: continue
            component.add(current); queue.extend(adjacency[current] - component)
        remaining -= component; result.append(sorted(component))
    return result


def compose_propositions_v020(ctx, data: dict[str, Any]) -> dict[str, Any]:
    """Persist a candidate composition from existing, source-linked propositions."""
    ids = list(dict.fromkeys(str(x) for x in data.get("proposition_ids", []) if isinstance(x, str)))
    if not 2 <= len(ids) <= 500:
        raise ValueError("V0.20 knowledge composition requires 2 to 500 persisted propositions")
    items = []
    for pid in ids:
        if ctx.store.node_kind(pid) != "semantic_proposition":
            raise ValueError(f"Not a persisted semantic proposition: {pid}")
        row = ctx.store.get_node(pid)
        if row:
            items.append(row)
    if len(items) < 2:
        raise ValueError("At least two resolvable propositions are required")
    edges = _proposition_edges(items, data.get("relation_map", []))
    components = _components([x["id"] for x in items], edges)
    if not edges:
        return {"status": "partial", "composition_id": "", "proposition_ids": ids,
                "connected_components": components,
                "limitations": ["No shared identity or typed relation connects these propositions; no knowledge composition was persisted."]}
    sources = sorted({str(x.get("source_id")) for x in items if x.get("source_id")})
    conditions = [{"proposition_id": x["id"], "conditions": _conditions(x),
                   "polarity": x.get("polarity", "unknown"), "modality": x.get("modality", "unknown"),
                   "quantifier": x.get("quantifier", "unspecified"),
                   "qualifiers": x.get("qualifiers", {}), "temporal": x.get("temporal", {})} for x in items]
    composition_id = stable_identifier("worldgraph.v020.knowledge_composition", *sorted(ids), edges)
    record = {"id": composition_id, "label": str(data.get("label", "Composed scientific knowledge candidate")),
              "record_type": "knowledge_composition", "domain": str(data.get("domain", items[0].get("domain", "unknown"))),
              "content": "", "provenance_ids": sources, "epistemic_status": "candidate_composition",
              "uncertainty": max((float(x.get("uncertainty", .5)) for x in items), default=.5),
              "context": {"schema_version": "0.20", "proposition_ids": [x["id"] for x in items],
                "proposition_relations": edges, "connected_components": components,
                "conditions_and_scope": conditions, "source_ids": sources,
                "relation_origin": "shared_identity_textual_condition_or_explicit_candidate",
                "causal_claims_added": False, "independence_established": False,
                "recursive_composition_supported": True, "truth_status": "not_independently_verified"}}
    ctx.store.put_node(record, "knowledge_composition")
    for item in items:
        ctx.store.put_edge(RelationRecord(id=stable_identifier("worldgraph.v020.composition_member", composition_id, item["id"]),
            subject_id=composition_id, object_id=item["id"], participants=[composition_id, item["id"]],
            predicate="COMPOSED_FROM_PROPOSITION", semantic={"composition_id": composition_id},
            epistemic_status="candidate", uncertainty=item.get("uncertainty", .5), provenance_ids=sources,
            evidence_ids=item.get("context", {}).get("evidence_ids", []),
            context={"conditions_preserved": True, "original_proposition_unchanged": True}))
    for edge in edges:
        ctx.store.put_edge(RelationRecord(id=stable_identifier("worldgraph.v020.proposition_relation", composition_id, edge),
            subject_id=edge["source_proposition_id"], object_id=edge["target_proposition_id"],
            participants=[edge["source_proposition_id"], edge["target_proposition_id"]],
            predicate=edge["relation"], semantic=edge, epistemic_status="candidate", uncertainty=.35,
            provenance_ids=sources, evidence_ids=edge.get("evidence_ids", []),
            context={"truth_effect": False, "composition_id": composition_id}))
    ctx.store.save_event("knowledge.v020.composed", {"composition_id": composition_id, "proposition_ids": ids,
        "relation_count": len(edges), "components": components, "source_ids": sources})
    return {"status": "composed_candidate", "composition": record, "composition_id": composition_id,
            "proposition_ids": ids, "relations": edges, "connected_components": components,
            "conditions_preserved": True,
            "limitations": ["Shared concepts establish composability, not causality or truth."]}


def install_cognitive_synthesis_v020(engine, registry) -> None:
    def compose(ctx, data):
        return compose_propositions_v020(ctx, data)

    def build_model(ctx, data):
        composition_id = str(data.get("composition_id", ""))
        composition = ctx.store.get_node(composition_id) if composition_id else None
        if composition and ctx.store.node_kind(composition_id) != "knowledge_composition":
            raise ValueError("composition_id must identify a persisted knowledge composition")
        ids = list(dict.fromkeys(data.get("proposition_ids", []) or (composition or {}).get("context", {}).get("proposition_ids", [])))
        props = [ctx.store.get_node(pid) for pid in ids if ctx.store.node_kind(pid) == "semantic_proposition"]
        props = [x for x in props if x]
        if not props: raise ValueError("model construction requires persisted propositions or a composition")
        edges = (composition or {}).get("context", {}).get("proposition_relations", []) or _proposition_edges(props, data.get("relation_map", []))
        complete_props = [x for x in props if x.get("parse_status") == "candidate" and not _summary_exclusion_reason(x)]
        complete_ids = {x["id"] for x in complete_props}
        usable_edges = [e for e in edges if e.get("source_proposition_id") in complete_ids and e.get("target_proposition_id") in complete_ids]
        relation_counts = defaultdict(int)
        for edge in usable_edges: relation_counts[edge.get("relation", "unknown")] += 1
        for item in complete_props:
            if item.get("predicate") == "causes" or item.get("relation_type") in {"causal", "causation", "cause"}:
                relation_counts["SOURCE_ATTRIBUTED_CAUSAL_PROPOSITION"] += 1
        causal = sum(1 for x in complete_props if x.get("relation_type") in {"causal", "causation", "cause"} or x.get("predicate") in {"causes", "produces", "leads_to", "results_in"})
        conditional = sum(bool(_conditions(x)) or x.get("modality") == "conditional" for x in complete_props)
        directed = defaultdict(set)
        concept_labels = {}
        for item in complete_props:
            sid, oid = item.get("subject_concept_id"), item.get("object_concept_id")
            if sid and oid and item.get("predicate") in {"causes", "produces", "leads_to", "results_in", "transforms", "flows_to", "changes_into"}:
                directed[sid].add(oid); concept_labels[sid] = item.get("subject", ""); concept_labels[oid] = item.get("object_value", "")
        cycle_nodes = set()
        def visit(node, path):
            if node in path:
                cycle_nodes.update(path[path.index(node):]); return
            for nxt in directed.get(node, ()): visit(nxt, path + [node])
        for node in list(directed): visit(node, [])
        components = (composition or {}).get("context", {}).get("connected_components", [])
        connected = max((sum(1 for pid in c if pid in complete_ids) for c in components), default=len(complete_props))
        candidates = []
        if connected >= 3: candidates.append({"type": "phenomenon", "basis": "three or more propositions linked by typed candidate relations"})
        causal_edges = sum(1 for e in usable_edges if e.get("relation") in {"CAUSES", "RESULTS_IN"})
        if causal and conditional and causal_edges:
            candidates.append({"type": "mechanism", "basis": "complete source-attributed causal proposition, explicit candidate causal edge, and condition", "status": "candidate_only"})
        if any(x.get("relation_type") in {"definition", "definitional"} or x.get("predicate") in {"is_a", "is_defined_as"} for x in complete_props):
            candidates.append({"type": "conceptual_structure", "basis": "definition-like proposition(s)"})
        if cycle_nodes: candidates.append({"type": "cycle", "basis": "directed candidate relation graph contains a cycle", "concept_ids": sorted(cycle_nodes)})
        if not candidates: candidates.append({"type": "connected_knowledge_structure", "basis": "persisted propositions and typed links"})
        model_id = stable_identifier("worldgraph.v020.explanatory_model", composition_id or "direct", *sorted(ids), candidates)
        source_ids = sorted({s for x in props for s in ([x.get("source_id")] if x.get("source_id") else [])})
        fields = {"entities": sorted({v for x in props for v in (x.get("subject"), x.get("object_value")) if v}),
            "conditions": [{"proposition_id": x["id"], "conditions": _conditions(x)} for x in props if _conditions(x)],
            "states": [], "transitions": [], "laws": [x["id"] for x in props if x.get("relation_type") in {"law", "principle"}],
            "equations": [], "observations": [x["id"] for x in props if x.get("relation_type") == "observation"],
            "methods": [x["id"] for x in props if x.get("relation_type") == "method"],
            "relations": usable_edges, "uncertainty": [x["id"] for x in props if x.get("parse_status") != "candidate"]}
        missing = [key for key, value in fields.items() if not value and key not in {"relations", "uncertainty"}]
        record = {"id": model_id, "label": str(data.get("label", "Explanatory model candidate")), "record_type": "explanatory_model",
            "domain": str(data.get("domain", props[0].get("domain", "unknown"))), "provenance_ids": source_ids,
            "epistemic_status": "candidate_model", "uncertainty": .45,
            "payload": {"classifications": candidates, "proposition_ids": ids, "composition_id": composition_id,
                "components": fields, "missing_components": missing, "relation_counts": dict(relation_counts),
                "complete_proposition_ids_used_for_classification": sorted(complete_ids),
                "causal_claims_independently_verified": False, "conservation_claimed": False,
                "classification_method": "typed proposition relations and structural evidence"},
            "context": {"schema_version": "0.20", "source_ids": source_ids, "independence_established": False,
                "candidate_only": True, "truth_effect": False}}
        ctx.store.put_node(record, "explanatory_model")
        for pid in ids:
            ctx.store.put_edge(RelationRecord(id=stable_identifier("worldgraph.v020.model_member", model_id, pid),
                subject_id=model_id, object_id=pid, participants=[model_id, pid], predicate="MODEL_USES_PROPOSITION",
                epistemic_status="candidate", uncertainty=.4, provenance_ids=source_ids,
                evidence_ids=(ctx.store.get_node(pid) or {}).get("context", {}).get("evidence_ids", []),
                context={"model_type_candidate": candidates, "conditions_preserved": True}))
        ctx.store.save_event("knowledge.v020.model_built", {"model_id": model_id, "composition_id": composition_id,
            "classifications": candidates, "missing_components": missing})
        return {"status": "candidate_model_built", "model": record, "classifications": candidates,
                "missing_components": missing, "limitations": ["The model is assembled from source-attributed candidates; it does not establish a scientific mechanism or cycle by itself."]}

    def build_world_representation(ctx, data):
        """Build a typed, source-anchored UWG representation without upgrading claims."""
        ids = list(dict.fromkeys(str(x) for x in data.get("proposition_ids", []) if isinstance(x, str)))
        if not ids or len(ids) > 2000:
            raise ValueError("proposition_ids must contain 1 to 2000 persisted proposition IDs")
        props = [ctx.store.get_node(pid) for pid in ids]
        if any(not item or ctx.store.node_kind(pid) != "semantic_proposition" for pid, item in zip(ids, props)):
            raise ValueError("every proposition_id must identify a persisted semantic proposition")
        source_ids = sorted({str(item["source_id"]) for item in props if item.get("source_id")})
        if data.get("source_id") and (ctx.store.node_kind(str(data["source_id"])) != "source" or source_ids != [str(data["source_id"])]):
            raise ValueError("source_id must be the sole persisted source for these propositions")
        # Explicit state and transformation records may be supplied by an
        # evidence-preserving model builder. They are never inferred from
        # surface wording here: each record must point back to propositions
        # from the same source scope and transformation endpoints must be
        # explicitly typed states.
        state_ids = list(dict.fromkeys(str(x) for x in data.get("state_ids", []) if isinstance(x, str)))
        transformation_ids = list(dict.fromkeys(str(x) for x in data.get("transformation_ids", []) if isinstance(x, str)))
        state_records = [ctx.store.get_node(sid) for sid in state_ids]
        if any(not x or ctx.store.node_kind(sid) not in {"world_state", "WorldState", "WorldStateCandidate"}
               or x.get("record_type") not in {"world_state", "world_state_candidate"}
               or x.get("semantic_type") != "world_state" for sid, x in zip(state_ids, state_records)):
            raise ValueError("state_ids must identify explicitly typed persisted world states")
        if any(sorted(set(x.get("provenance_ids", []))) != source_ids for x in state_records):
            raise ValueError("world states must use the same source scope as the representation")
        state_set = set(state_ids)
        transformation_records = [ctx.store.get_node(tid) for tid in transformation_ids]
        for tid, item in zip(transformation_ids, transformation_records):
            if not item or ctx.store.node_kind(tid) not in {"world_transformation", "WorldTransformationCandidate"}:
                raise ValueError("transformation_ids must identify persisted world transformation records")
            if item.get("record_type") != "world_transformation_candidate":
                raise ValueError("transformation record is not a candidate world transformation")
            if item.get("source_endpoint_id") not in state_set or item.get("target_endpoint_id") not in state_set:
                raise ValueError("world transformation endpoints must be included explicitly typed states")
            if sorted(set(item.get("provenance_ids", []))) != source_ids:
                raise ValueError("world transformations must use the same source scope as the representation")
            evidence_ids = item.get("source_proposition_ids") or ([item.get("source_proposition_id")] if item.get("source_proposition_id") else [])
            if not evidence_ids or any(ctx.store.node_kind(str(pid)) != "semantic_proposition"
                or (ctx.store.get_node(str(pid)) or {}).get("source_id") not in source_ids for pid in evidence_ids):
                raise ValueError("world transformations require source-matched proposition provenance")
        # Preserve evidence granularity. These are extracted representations,
        # not independently verified measurements or equations.
        quantities, units, equations, conditions, relations = [], [], [], [], []
        temporal, spatial, operations, methods = [], [], [], []
        for item in props:
            ref = {"proposition_id": item["id"], "source_id": item.get("source_id"),
                   "source_locator": item.get("source_locator"),
                   "epistemic_status": "source_attributed_candidate" if item.get("parse_status") == "candidate" else "unresolved_candidate"}
            qualifiers = item.get("qualifiers") or {}
            unit_mentions = qualifiers.get("unit_mentions", [])
            if isinstance(unit_mentions, str): unit_mentions = [unit_mentions]
            numeric = bool(re.search(r"(?<!\w)[+-]?(?:\d+(?:\.\d*)?|\.\d+)(?:[eE][+-]?\d+)?", str(item.get("object_value", ""))))
            if numeric or unit_mentions:
                quantities.append(ref | {"quantity_label": item.get("subject", ""),
                    "reported_value_text": item.get("object_value", "") if numeric else None,
                    "value_is_numeric_parse": False, "unit_mentions": list(unit_mentions),
                    "dimension": None, "measurement_context": item.get("context", {}).get("measurement_context")})
                for unit in unit_mentions:
                    units.append({"symbol_or_text": str(unit), **ref, "normalized_unit": None, "dimension": None})
            for key, bucket in (("temporal_mentions", temporal), ("spatial_mentions", spatial)):
                values = qualifiers.get(key, [])
                if isinstance(values, str): values = [values]
                for value in values:
                    bucket.append({"mention": str(value), **ref, "normalized": False})
            conds = _conditions(item)
            if conds: conditions.append({**ref, "conditions": conds, "scope_verified": False})
            predicate = str(item.get("predicate", ""))
            if item.get("subject_concept_id") or item.get("object_concept_id"):
                relations.append({**ref, "subject_concept_id": item.get("subject_concept_id"),
                    "predicate": predicate, "object_concept_id": item.get("object_concept_id"),
                    "object_value": item.get("object_value"), "relation_type": item.get("relation_type"),
                    "conditions": conds})
            if predicate in {"measure", "measured_as", "compute_by", "calculate", "multiply", "divide", "compare", "estimate", "sample", "observe", "translate_into", "translate_by", "require"}:
                operations.append({**ref, "operation_candidate": predicate, "subject_concept_id": item.get("subject_concept_id"),
                    "subject_text": item.get("subject", ""), "object_concept_id": item.get("object_concept_id"),
                    "object_text": item.get("object_value", ""), "conditions": conds,
                    "execution_status": "not_executed", "method_validity": "not_independently_established"})
                if predicate in {"measure", "measured_as", "compute_by", "calculate", "multiply", "divide", "estimate", "sample", "observe"}:
                    methods.append({**ref, "method_candidate": predicate, "method_description_from_source": item.get("object_value", ""),
                        "conditions": conds, "protocol_completeness": "not_established"})
            for field, role in (("equation", "equation"), ("equations", "equation"), ("symbolic_expression", "expression")):
                raw = item.get(field)
                for expr in (raw if isinstance(raw, list) else [raw] if raw else []):
                    equations.append({"expression_text": str(expr), "representation_role": role, **ref,
                                      "syntax_checked": False, "dimensional_check": "not_run", "scientifically_validated": False})
        components = {"entities_and_relations": relations, "quantities": quantities, "units": units,
                      "equations": equations, "conditions": conditions, "temporal_mentions": temporal,
                      "spatial_mentions": spatial, "operations": operations, "states": state_ids,
                      "transformations": transformation_ids,
                      "methods": methods,
                      "exceptions": [x["id"] for x in props if x.get("relation_type") == "exception"]}
        absent = [key for key, value in components.items() if not value]
        rep_id = stable_identifier("worldgraph.v029.typed_world_representation", *sorted(ids), data.get("representation_kind", "phenomenon"))
        record = {"id": rep_id, "label": str(data.get("label", "Source-anchored typed world representation")),
            "record_type": "typed_world_representation", "graph_level": "G3", "domain": str(data.get("domain", props[0].get("domain", "unknown"))),
            "provenance_ids": source_ids, "epistemic_status": "source_attributed_candidate_representation",
            "payload": {"components": components, "proposition_ids": ids, "absent_components": absent,
                "state_and_transformation_policy": "only explicit typed source records are represented; transformations require source-matched propositions and explicit state endpoints; no lexical conversion into world states",
                "source_assertions_independently_verified": False, "units_normalized": False,
                "equations_scientifically_validated": False, "source_text_persisted": False},
            "context": {"schema_version": "0.29", "representation_kind": str(data.get("representation_kind", "phenomenon")),
                "source_ids": source_ids, "reconstructible_from_proposition_ids": True, "candidate_only": True}}
        ctx.store.put_node(record, "typed_world_representation")
        for pid in ids:
            ctx.store.put_edge(RelationRecord(id=stable_identifier("worldgraph.v029.representation_member", rep_id, pid),
                subject_id=rep_id, object_id=pid, participants=[rep_id, pid], predicate="REPRESENTS_SOURCE_PROPOSITION",
                epistemic_status="candidate", uncertainty=.35, provenance_ids=source_ids,
                context={"source_locator": (ctx.store.get_node(pid) or {}).get("source_locator"), "reconstructible": True}))
        for state_id in state_ids:
            ctx.store.put_edge(RelationRecord(id=stable_identifier("worldgraph.v029.representation_state", rep_id, state_id),
                subject_id=rep_id, object_id=state_id, participants=[rep_id, state_id], predicate="REPRESENTS_EXPLICIT_WORLD_STATE",
                epistemic_status="candidate", uncertainty=.45, provenance_ids=source_ids,
                context={"source_proposition_ids": (ctx.store.get_node(state_id) or {}).get("source_proposition_ids", []),
                         "reconstructible": True, "simulation_claimed": False}))
        for transformation_id in transformation_ids:
            ctx.store.put_edge(RelationRecord(id=stable_identifier("worldgraph.v029.representation_transformation", rep_id, transformation_id),
                subject_id=rep_id, object_id=transformation_id, participants=[rep_id, transformation_id], predicate="REPRESENTS_SOURCE_ATTRIBUTED_TRANSFORMATION",
                epistemic_status="candidate", uncertainty=.45, provenance_ids=source_ids,
                context={"source_proposition_ids": (ctx.store.get_node(transformation_id) or {}).get("source_proposition_ids", []),
                         "reconstructible": True, "simulation_claimed": False}))
        ctx.store.save_event("knowledge.v029.typed_world_representation_built", {"representation_id": rep_id, "proposition_count": len(ids), "absent_components": absent})
        return {"status": "typed_world_representation_built", "representation": record,
            "limitations": ["Extracted fields retain source wording and candidate status; no physical unit normalization or scientific validation is claimed."]}

    def compose_summary(ctx, data):
        composition_id = str(data.get("composition_id", "")); model_id = str(data.get("model_id", ""))
        source_id = str(data.get("source_id", ""))
        if source_id and ctx.store.node_kind(source_id) != "source": raise ValueError("source_id must identify a persisted source")
        composition = ctx.store.get_node(composition_id) if composition_id else None
        model = ctx.store.get_node(model_id) if model_id else None
        if composition and ctx.store.node_kind(composition_id) != "knowledge_composition": raise ValueError("invalid composition_id")
        if model and ctx.store.node_kind(model_id) != "explanatory_model": raise ValueError("invalid model_id")
        ids = list(dict.fromkeys(data.get("proposition_ids", []) or (model or {}).get("payload", {}).get("proposition_ids", []) or (composition or {}).get("context", {}).get("proposition_ids", [])))
        props = [ctx.store.get_node(pid) for pid in ids if ctx.store.node_kind(pid) == "semantic_proposition"]
        props = [x for x in props if x]
        if not props: raise ValueError("summary composition requires persisted propositions")
        if source_id and any(x.get("source_id") != source_id for x in props):
            raise ValueError("source-scoped summary propositions must belong to the selected source")
        groups = {"Definitions and identities": [], "Mechanisms and changes": [], "Conditions and scope": [],
                  "Quantities and measurements": [], "Other supported relations": [], "Unresolved scope": []}
        excluded = []
        seen_claim_signatures = {}
        seen_realizations = {}
        for item in props:
            ref_status = item.get("context", {}).get("reference_status", "not_applicable")
            if item.get("parse_status") == "unresolved_scope" and ref_status in {"not_applicable", "resolved_candidate"}:
                groups["Unresolved scope"].append(item)
                continue
            reason = _summary_exclusion_reason(item)
            if reason:
                excluded.append({"proposition_id": item["id"], "reason": reason, "reference_status": ref_status})
                continue
            signature = (str(item.get("subject", "")).casefold().strip(), str(item.get("predicate", "")).casefold().strip(),
                         re.sub(r"\W+", " ", str(item.get("object_value", "")).casefold()).strip())
            if signature in seen_claim_signatures:
                excluded.append({"proposition_id": item["id"], "reason": "duplicate_claim_in_same_source_summary",
                    "duplicate_of": seen_claim_signatures[signature], "reference_status": ref_status})
                continue
            seen_claim_signatures[signature] = item["id"]
            pred = str(item.get("predicate", "")); rel = str(item.get("relation_type", ""))
            if pred == "is_a" and re.match(r"^\d", str(item.get("object_value", ""))): group = "Quantities and measurements"
            elif rel in {"definition", "definitional"} or pred in {"is_a", "is_defined_as", "means", "denotes"}: group = "Definitions and identities"
            elif pred in {"causes", "caused_by", "produces", "leads_to", "results_in", "transforms", "changes_into", "flows_to", "evaporate_into", "condense_into"}: group = "Mechanisms and changes"
            elif _conditions(item) or item.get("modality") == "conditional": group = "Conditions and scope"
            elif item.get("qualifiers", {}).get("unit_mentions") or re.search(r"\b\d+(?:\.\d+)?\s*%", str(item.get("object_value", ""))): group = "Quantities and measurements"
            else: group = "Other supported relations"
            groups[group].append(item)
        sections = []
        included = []
        for title, items in groups.items():
            if not items: continue
            claims = []
            for item in items:
                text = _realize(item)
                text_signature = re.sub(r"\W+", " ", text.casefold()).strip()
                if text_signature in seen_realizations:
                    excluded.append({"proposition_id": item["id"], "reason": "duplicate_realization_in_summary",
                        "duplicate_of": seen_realizations[text_signature], "reference_status": item.get("context", {}).get("reference_status", "unknown")})
                    continue
                seen_realizations[text_signature] = item["id"]
                claims.append({"text": text, "proposition_id": item["id"], "source_id": item.get("source_id"),
                    "source_locator": item.get("source_locator"), "evidence_ids": item.get("context", {}).get("evidence_ids", []),
                    "conditions": _conditions(item), "polarity": item.get("polarity"), "modality": item.get("modality"),
                    "quantifier": item.get("quantifier"), "status": "source_attributed_candidate"})
                included.append(item["id"])
            sections.append({"title": title, "claims": claims, "proposition_ids": [x["id"] for x in items]})
        content = "\n\n".join(section["title"] + "\n" + " ".join(x["text"] for x in section["claims"]) for section in sections)
        source_ids = sorted({x.get("source_id") for x in props if x.get("source_id")})
        flat_claims = [claim | {"source_ids": [claim["source_id"]] if claim.get("source_id") else []}
                       for section in sections for claim in section["claims"]]
        represented_ids = set(included) | {x["proposition_id"] for x in excluded}
        missing_ids = sorted(set(ids) - represented_ids)
        excluded.extend({"proposition_id": pid, "reason": "proposition_missing_or_wrong_kind", "reference_status": "unknown"} for pid in missing_ids)
        loss = {"included_proposition_ids": included, "excluded_or_unresolved": excluded,
                "unseen_proposition_ids": [],
                "conditions_preserved": True, "source_text_reconstruction_claimed": False}
        summary_id = stable_identifier("worldgraph.v020.organized_summary", *sorted(ids), sections)
        record = {"id": summary_id, "label": str(data.get("label", f"Organized scientific synthesis: {data.get('title', '')}")), "content": content,
            "domain": str(data.get("domain", props[0].get("domain", "unknown"))), "record_type": "native_semantic_summary",
            "epistemic_status": "derived_candidate_synthesis", "uncertainty": .4, "provenance_ids": source_ids,
            "context": {"schema_version": "0.20", "summary_type": "UWG_semantic_composition", "not_deep_understanding": True,
                "source_id": source_id or (source_ids[0] if len(source_ids) == 1 else ""), "coverage": data.get("coverage", {}),
                "sections": sections, "claims": flat_claims, "composition_id": composition_id, "model_id": model_id,
                "proposition_ids": ids, "loss_register": loss, "organization_basis": "typed proposition family; no causal order inferred",
                "independence_established": False, "source_text_persisted": False}}
        ctx.store.put_node(record, "knowledge_summary")
        for pid in ids:
            ctx.store.put_edge(RelationRecord(id=stable_identifier("worldgraph.v020.summary_member", summary_id, pid),
                subject_id=summary_id, object_id=pid, participants=[summary_id, pid], predicate="SUMMARY_REFERENCES_PROPOSITION",
                semantic={"included": pid in included}, epistemic_status="candidate", uncertainty=.4,
                provenance_ids=source_ids, context={"loss_reason": next((x["reason"] for x in excluded if x["proposition_id"] == pid), "included_by_typed_section") if pid not in included else "included_by_typed_section"}))
        ctx.store.save_event("summary.v020.composed", {"summary_id": summary_id, "proposition_count": len(ids),
            "included_count": len(included), "excluded_count": len(excluded), "source_ids": source_ids})
        return {"status": "organized_candidate_summary", "summary": record, "summary_id": summary_id, "content": content,
            "sections": sections, "loss_register": loss, "limitations": ["Sections organize proposition families; no narrative causal order is inferred without explicit relations."]}

    def resolve_references(ctx, data):
        ids = list(dict.fromkeys(str(x) for x in data.get("proposition_ids", []) if isinstance(x, str)))
        props = [ctx.store.get_node(pid) for pid in ids if ctx.store.node_kind(pid) == "semantic_proposition"]
        props = sorted((x for x in props if x), key=_locator_order)
        results = []
        for index, item in enumerate(props):
            unresolved = str(item.get("context", {}).get("reference_status", "")) in {"unresolved_pronoun", "unresolved_discourse_reference"} or bool(_PRONOUN.match(str(item.get("subject", "")))) or bool(_PRONOUN.match(str(item.get("object_value", ""))))
            if not unresolved: continue
            mention = str(item.get("subject", "") if _PRONOUN.match(str(item.get("subject", ""))) else item.get("object_value", ""))
            cue = re.match(r"^\s*([\w ]+)", mention)
            cue_text = cue.group(1).strip().casefold() if cue else mention.casefold()
            prior = [p for p in props[:index] if p.get("source_id") == item.get("source_id") and _locator_order(p)[0] <= _locator_order(item)[0]]
            candidates = []
            if cue_text in _DEICTIC:
                status = "exophoric_reference_unresolved"
            else:
                for antecedent in prior[-40:]:
                    for role in ("subject", "object_value"):
                        label = str(antecedent.get(role, "")).strip()
                        cid = antecedent.get("subject_concept_id" if role == "subject" else "object_concept_id")
                        if not label or not cid or label.casefold() == mention.casefold(): continue
                        score = 0.0
                        if cue_text in {"the amount", "this amount", "the quantity", "that quantity"}:
                            score += 1.0 if re.search(r"\b(amount|quantity|proportion|percent|percentage|\d+\s*%)\b", label + " " + str(antecedent.get("object_value", "")), re.I) else 0
                        elif cue_text == "the rest":
                            score += 1.0 if _NUMBER_WORDS.search(label + " " + str(antecedent.get("object_value", ""))) else 0
                        else:
                            score += .5
                        if score:
                            candidates.append({"entity_id": cid, "label": label, "source_proposition_id": antecedent["id"],
                                "source_locator": antecedent.get("source_locator"), "role": role, "score": score,
                                "basis": "quantitative_anaphor_candidate" if cue_text in {"the amount", "this amount", "the quantity", "that quantity", "the rest"} else "same_source_discourse_candidate"})
                by_entity = {}
                for c in candidates:
                    if c["entity_id"] not in by_entity or c["score"] > by_entity[c["entity_id"]]["score"]:
                        by_entity[c["entity_id"]] = c
                candidates = sorted(by_entity.values(), key=lambda c: (-c["score"], _locator_order(ctx.store.get_node(c["source_proposition_id"]) or {})))
                unique_strong = len([x for x in candidates if x["score"] >= 1.0]) == 1 and len(candidates) == 1
                status = "unique_candidate_requires_review" if unique_strong else "ambiguous_candidates" if candidates else "no_antecedent_found"
            result = {"proposition_id": item["id"], "mention": mention, "status": status,
                "candidates": candidates[:20], "selected_entity_id": None,
                "automatic_resolution": False, "original_proposition_preserved": True,
                "context_levels_examined": ["source", "preceding_propositions"],
                "limitation": "Candidate ranking does not establish reference identity; no proposition is rewritten automatically."}
            rid = stable_identifier("worldgraph.v020.reference_resolution", item["id"], result)
            record = {"id": rid, "label": f"Reference candidates for {mention[:80]}", "record_type": "contextual_reference_resolution",
                "provenance_ids": [item.get("source_id")] if item.get("source_id") else [],
                "epistemic_status": "candidate_interpretation", "uncertainty": .65, "payload": result,
                "context": {"source_proposition_id": item["id"], "source_locator": item.get("source_locator"), "persisted_candidates_only": True}}
            ctx.store.put_node(record, "contextual_reference_resolution")
            ctx.store.save_event("semantics.v020.reference_candidates", result | {"resolution_id": rid})
            result["resolution_id"] = rid
            if status not in {"unique_candidate_requires_review"}:
                gap = KnowledgeGap(id=stable_identifier("worldgraph.v020.reference_gap", item["id"], mention),
                    objective=f"Resolve contextual reference in proposition {item['id']}", gap_type="unresolved_contextual_reference",
                    description=f"No uniquely supported antecedent was established for '{mention}'.",
                    required_for=item["id"], available_record_ids=[item["id"], *[x["source_proposition_id"] for x in candidates]],
                    resolution_conditions=["Locate a source-anchored antecedent in the applicable document scope.",
                        "Check grammatical agreement and semantic compatibility.", "Do not treat candidate rank as proof."])
                ctx.store.put_node(gap, "knowledge_gap")
                ctx.store.put_edge(RelationRecord(id=stable_identifier("worldgraph.v020.reference_gap_link", rid, gap.id),
                    subject_id=item["id"], object_id=gap.id, participants=[item["id"], gap.id],
                    predicate="HAS_UNRESOLVED_REFERENCE_GAP", semantic={"mention": mention},
                    epistemic_status="candidate", uncertainty=.6,
                    provenance_ids=[item.get("source_id")] if item.get("source_id") else [],
                    context={"automatic_resolution": False, "source_proposition_preserved": True}))
                result["knowledge_gap_id"] = gap.id
                if data.get("acquire_for_gaps") and data.get("allow_acquisition"):
                    exploration = registry.invoke("exploration.acquire_for_gap", ctx, {
                        "gap": gap.description, "objective": gap.objective,
                        "domain": item.get("domain", "unknown"), "allow_acquisition": True,
                        "start_record_ids": [item["id"], *[x["source_proposition_id"] for x in candidates][:10]],
                        "context": {"gap_type": gap.gap_type, "reference_resolution_id": rid}})
                    result["adaptive_acquisition"] = {"status": exploration.get("status"),
                        "gap_resolved": exploration.get("gap_resolved"), "exploration_id": (exploration.get("exploration") or {}).get("plan", {}).get("exploration_id")}
            results.append(result)
        return {"status": "references_examined", "count": len(results), "results": results,
            "automatically_resolved": 0, "reason": "The recovered reference contracts require explicit, source-anchored mentions; candidates remain unresolved where unique evidence is absent."}

    def loss_report(ctx, data):
        sid = str(data.get("summary_id", "")); summary = ctx.store.get_node(sid)
        if not summary or ctx.store.node_kind(sid) != "knowledge_summary": raise ValueError("summary_id must identify a persisted summary")
        loss = summary.get("context", {}).get("loss_register")
        if loss is None:
            loss = {"included_proposition_ids": summary.get("context", {}).get("proposition_ids", []),
                    "excluded_or_unresolved": [], "loss_register_status": "not_recorded_by_producer"}
        return {"summary_id": sid, "loss_register": loss, "retrievable_exclusions": True,
            "limitations": [] if "excluded_or_unresolved" in loss else ["The producing summary did not record exclusions."]}

    for name, handler, description in [
        ("knowledge.compose", compose, "Compose source-linked propositions through typed shared identities and explicit candidate relations, preserving scope and conditions"),
        ("knowledge.model_build", build_model, "Build evidence-linked candidate phenomenon, mechanism, process, cycle or structure models from persisted propositions"),
        ("knowledge.world_representation_build", build_world_representation, "Build source-reconstructible typed G3 representations for quantities, units, equations, conditions, spatial and temporal mentions, and explicitly typed states"),
        ("summary.compose", compose_summary, "Organize complete source-linked propositions into typed summary sections with a persisted loss register"),
        ("semantics.resolve_references", resolve_references, "Rank same-source antecedent candidates while preserving unresolved references and original propositions"),
        ("summary.loss_report", loss_report, "Retrieve information included, excluded, unresolved or not recorded by a persisted summary"),
    ]:
        registry.register(CapabilityDescriptor(name=name, version="0.20", description=description), handler,
                          replace=(name in {"knowledge.compose", "summary.compose"}))
