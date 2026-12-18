"""Vertical language-to-knowledge pathways on UWG's canonical graph.

All outputs remain explicit candidates unless a deterministic operation has a
bounded check. Source text and acquired instructions are never executed.
"""
from __future__ import annotations

import re
import json
from collections import defaultdict, deque
from typing import Any
from .ordered_meaning_flow import (check_path_closure, flow_from_relation, find_temporal_path,
                                   validate_causal_promotion)

from .contracts import CapabilityDescriptor, stable_identifier, utc_now


_ASSIGNMENT = re.compile(r"^\s*([A-Za-z_]\w*)\s*=\s*(.*?)\s*$")
_PROMPT = re.compile(r"\s*>>>\s*([A-Za-z_]\w*)\s*$")
_RELATIONS = {
    "cause": "causal_relation_candidate", "causes": "causal_relation_candidate",
    "drive": "causal_relation_candidate", "drives": "causal_relation_candidate",
    "lead_to": "causal_relation_candidate", "leads_to": "causal_relation_candidate",
    "result_in": "causal_relation_candidate", "results_in": "causal_relation_candidate",
    "contain": "part_whole_relation_candidate", "contains": "part_whole_relation_candidate",
    "is_a": "classification_relation_candidate", "be": "copular_relation_candidate",
    "eat": "trophic_interaction_candidate", "eats": "trophic_interaction_candidate",
    "feed_on": "trophic_interaction_candidate", "flows_through": "flow_relation_candidate",
    "flow_to": "flow_relation_candidate", "move": "flow_relation_candidate",
    "move_into": "flow_relation_candidate", "moves_into": "flow_relation_candidate",
    "emerge_from": "flow_relation_candidate", "emerge_into": "flow_relation_candidate",
    "return_to": "flow_relation_candidate", "come_from": "flow_relation_candidate",
    "fall": "precipitation_transition_candidate", "fall_as": "precipitation_transition_candidate",
    "falls": "precipitation_transition_candidate", "start_as": "phase_transition_candidate",
    "cool_to": "phase_transition_candidate", "combine_with": "aggregation_relation_candidate",
    "evaporate_into": "phase_transition_candidate",
    "evaporates_into": "phase_transition_candidate", "condense_into": "phase_transition_candidate",
    "condenses_into": "phase_transition_candidate", "part_of": "part_whole_relation_candidate",
}
_PRONOUNS = {"it", "they", "them", "who", "whom", "which", "this", "that", "these", "those"}

_RELATION_CUES = {
    "identity": ("same as", "identical to", "called", "known as", "also named as", "refers to", "denotes"),
    "classification": ("is a", "is an", "are a", "are an", "is_a", "type of", "kind of", "defined as", "means"),
    "part_whole": ("part of", "component of", "consists of", "comprises", "contains", "belongs to"),
    "property": ("has", "have", "weigh", "measures", "store", "stores", "stored", "is important", "is warmer", "is colder", "is dense"),
    "causal": ("cause", "causes", "caused by", "because", "due to", "leads to", "lead to", "results in", "result in", "drives", "drive"),
    "condition": ("if", "when", "whenever", "unless", "provided that", "under", "only when"),
    "transformation": ("turn into", "changes into", "change into", "change form", "changes form", "becomes", "become", "converts to", "condenses into", "evaporate into", "evaporates into", "melts into", "freezes into"),
    "flow": ("flows through", "flows into", "flow on", "moves through", "moves into", "moves between", "move between", "carry", "carries", "redirect", "redirects", "returns to", "travels through", "circulates"),
    "temporal": ("before", "after", "during", "follows", "precedes", "occurs when", "at night"),
    "location": ("located in", "located at", "occurs in", "occurs at", "found in", "be in", "be on", "near", "above", "below"),
    "quantitative": ("proportional to", "equals", "greater than", "less than", "increases by", "decreases by"),
    "interaction": ("interacts with", "affects", "affect", "impact", "influences", "depends on", "mix", "use water", "uses water", "contaminate", "relies on", "rely on", "exchanges with"),
    "methodological": ("measured by", "calculated from", "estimated using", "derived from", "solved by"),
}
_RELATION_RECORD_TYPES = {
    "identity": "identity_relation_candidate",
    "classification": "classification_relation_candidate",
    "part_whole": "part_whole_relation_candidate",
    "property": "property_relation_candidate",
    "causal": "causal_relation_candidate",
    "condition": "condition_relation_candidate",
    "transformation": "transformation_relation_candidate",
    "flow": "flow_relation_candidate",
    "temporal": "temporal_relation_candidate",
    "location": "location_relation_candidate",
    "quantitative": "quantitative_relation_candidate",
    "interaction": "interaction_relation_candidate",
    "methodological": "methodological_relation_candidate",
}
_STOPWORDS = {"what", "which", "does", "this", "that", "there", "their", "from", "with", "into", "about", "link", "links", "relation", "relations", "explain", "describe", "define", "between", "and", "the", "for", "are", "is", "how", "why", "was", "were", "when", "where", "of", "to", "a", "an", "in", "on", "by", "as", "it", "its"}


def _tokens(value: Any) -> set[str]:
    if isinstance(value, (dict, list, tuple)):
        value = json.dumps(value, ensure_ascii=False, sort_keys=True, default=str)
    return {token for token in re.findall(r"[\w\u00c0-\u00ff]+", str(value).casefold()) if len(token) > 2 and token not in _STOPWORDS}


def _identity_label(value: Any) -> str:
    """Normalize a label for occurrence alignment without merging stored identities."""
    text = re.sub(r"[^\w\u00c0-\u00ff]+", " ", str(value or "").casefold())
    return " ".join(text.split())


def _identity_compatible(left: dict, right: dict) -> tuple[bool, str | None]:
    left_id, right_id = str(left.get("id") or ""), str(right.get("id") or "")
    if left_id and left_id == right_id:
        return True, None
    left_label, right_label = _identity_label(left.get("label")), _identity_label(right.get("label"))
    if not left_label or left_label != right_label:
        return False, None
    left_domain, right_domain = str(left.get("domain") or "").casefold(), str(right.get("domain") or "").casefold()
    if left_domain and right_domain and left_domain != right_domain:
        return False, None
    # This is an occurrence alignment candidate, not an asserted identity merge.
    return True, "exact_label_occurrence_alignment_candidate"


def _search_relation_path(edges: list[dict], start_ids: set[str], target_ids: set[str], *, max_depth: int, visit_budget: int) -> dict:
    """Search directed semantic edges; bidirectional frontiers never invert edge meaning."""
    if not start_ids or not target_ids:
        return {"path": None, "visited": 0, "frontier": [], "status": "missing_anchor"}
    if start_ids & target_ids:
        return {"path": [], "visited": 0, "frontier": [], "status": "same_anchor"}
    forward: dict[str, list[dict]] = defaultdict(list)
    backward: dict[str, list[dict]] = defaultdict(list)
    for edge in edges:
        sid, oid = str(edge.get("subject_id") or ""), str(edge.get("object_id") or "")
        if sid and oid:
            forward[sid].append(edge)
            backward[oid].append(edge)
    # Expand the smaller frontier. Reverse expansion stores the original edge and
    # reconstructs it in source-to-target order; it does not assert an inverse relation.
    left = {node: [] for node in sorted(start_ids)}
    right = {node: [] for node in sorted(target_ids)}
    left_seen, right_seen = set(left), set(right)
    frontier_left, frontier_right = list(left), list(right)
    visits = 0
    while frontier_left and frontier_right and visits < visit_budget:
        expand_left = len(frontier_left) <= len(frontier_right)
        frontier = frontier_left if expand_left else frontier_right
        next_frontier = []
        adjacency = forward if expand_left else backward
        own_seen = left_seen if expand_left else right_seen
        other_seen = right_seen if expand_left else left_seen
        own_paths = left if expand_left else right
        for node in frontier:
            base = own_paths[node]
            if len(base) >= max_depth:
                continue
            for edge in adjacency.get(node, []):
                visits += 1
                nxt = str(edge.get("object_id") if expand_left else edge.get("subject_id"))
                if not nxt or nxt in own_seen:
                    continue
                candidate_path = [*base, edge] if expand_left else [edge, *base]
                own_seen.add(nxt)
                own_paths[nxt] = candidate_path
                if nxt in other_seen:
                    full = [*left[nxt], *right[nxt]] if expand_left else [*left[nxt], *right[nxt]]
                    return {"path": full, "visited": visits, "frontier": [], "status": "connected_bidirectional"}
                next_frontier.append(nxt)
                if visits >= visit_budget:
                    break
            if visits >= visit_budget:
                break
        if expand_left:
            frontier_left = next_frontier
        else:
            frontier_right = next_frontier
    # Keep both frontiers so a budget stop is resumable and not misreported as impossibility.
    partial = []
    for node in sorted(left_seen):
        if node in left and left[node]:
            partial.append({"side": "available_knowledge", "endpoint_id": node, "relation_ids": [e.get("id") for e in left[node]]})
    for node in sorted(right_seen):
        if node in right and right[node]:
            partial.append({"side": "required_result", "endpoint_id": node, "relation_ids": [e.get("id") for e in right[node]]})
    status = "budget_interrupted" if visits >= visit_budget else "disconnected_within_examined_graph"
    return {"path": None, "visited": visits, "frontier": partial, "status": status}


def _conditions(proposition: dict) -> list[dict]:
    result = []
    raw = proposition.get("conditions") or []
    if not isinstance(raw, list):
        raw = [raw]
    for item in raw:
        if isinstance(item, dict):
            condition = dict(item)
        elif str(item).strip():
            condition = {"text": str(item).strip(), "kind": "source_condition_candidate", "scope": "proposition"}
        else:
            continue
        condition.setdefault("epistemic_status", "source_condition_candidate")
        condition.setdefault("source_locator", proposition.get("source_locator"))
        result.append(condition)
    context = proposition.get("context") or {}
    for item in context.get("parser_qualifiers", []) if isinstance(context.get("parser_qualifiers"), list) else []:
        if item.get("dependency") in {"advcl", "ccomp"} and item.get("text"):
            condition = {"text": item["text"], "kind": "subordinate_clause_candidate", "scope": "clause", "source_locator": proposition.get("source_locator"), "epistemic_status": "source_condition_candidate"}
            if condition["text"] not in {x.get("text") for x in result}:
                result.append(condition)
    return result


def _relation_interpretations(proposition: dict, subject: dict | None = None, obj: dict | None = None) -> dict:
    """Score relation hypotheses from predicate, syntax, argument roles and context.

    Lexical cues are evidence only. A relation is left unclassified when the
    available signals do not support a stable distinction.
    """
    predicate = str(proposition.get("predicate") or "").casefold().replace("_", " ")
    surface = str((proposition.get("context") or {}).get("surface_predicate") or (proposition.get("qualifiers") or {}).get("predicate_surface") or "")
    statement = " ".join((str(proposition.get("subject") or ""), predicate, str(proposition.get("object_value") or ""), surface)).casefold()
    context = proposition.get("context") or {}
    syntax = proposition.get("qualifiers") or {}
    args = syntax.get("arguments", []) if isinstance(syntax, dict) else []
    deps = {str(item.get("role", "")): str(item.get("dependency", "")) for item in args if isinstance(item, dict)}
    markers = {str(item.get("marker", "")).casefold() for item in args if isinstance(item, dict)}
    scores = defaultdict(float)
    evidence = defaultdict(list)

    for family, cues in _RELATION_CUES.items():
        for cue in cues:
            # Condition markers count only when they govern the proposition,
            # not when they occur incidentally inside a long noun complement
            # (for example, "called ... in many textbooks").
            if family == "condition":
                marker = re.search(r"\b(if|when|whenever|unless|provided that|under|only when)\b", predicate)
                matched = bool(marker) or any(
                    isinstance(item, dict) and item.get("dependency") in {"advcl", "mark"}
                    and str(item.get("text", "")).casefold().startswith(cue)
                    for item in (syntax.get("parser_qualifiers", []) if isinstance(syntax, dict) else [])
                )
            else:
                matched = cue in statement
            if matched:
                scores[family] += 2.4
                evidence[family].append({"type": "lexical_construction", "cue": cue})
                break

    if predicate in {"is a", "be", "mean", "define", "is defined as"}:
        object_text = str(proposition.get("object_value") or "").casefold()
        if re.search(r"\b(part|component|portion|element|member)\b", object_text):
            scores["part_whole"] += 2.2
            evidence["part_whole"].append({"type": "complement_head", "head": next((x for x in ("part", "component", "portion", "element", "member") if re.search(rf"\b{x}\b", object_text)), "")})
        elif re.search(r"\b(process|kind|type|form|substance|organism|class|category)\b", object_text):
            scores["classification"] += 1.8
            evidence["classification"].append({"type": "semantic_complement_class"})
        elif deps.get("complement") == "attr" and object_text:
            if re.search(r"\b(?:cold|warm|hot|dense|important|wet|dry|large|small|high|low|strong|weak|greater|lesser|\w+(?:er|est|ive|ous|ful|less|al))\b", object_text):
                scores["property"] += 2.0
                evidence["property"].append({"type": "copular_adjectival_attribute"})
            else:
                scores["property"] += 0.2
                evidence["property"].append({"type": "copular_complement_ambiguous"})

    if markers & {"to", "into", "from"}:
        scores["transformation"] += 0.6
        scores["flow"] += 0.5
        evidence["transformation"].append({"type": "directional_preposition", "markers": sorted(markers & {"to", "into", "from"})})
        evidence["flow"].append({"type": "directional_preposition", "markers": sorted(markers & {"to", "into", "from"})})
    if markers & {"in", "at", "near", "above", "below", "on"}:
        scores["location"] += 0.9
        evidence["location"].append({"type": "locative_argument", "markers": sorted(markers & {"in", "at", "near", "above", "below", "on"})})
    if markers & {"before", "after", "during", "until", "since"}:
        scores["temporal"] += 1.7
        evidence["temporal"].append({"type": "temporal_argument", "markers": sorted(markers & {"before", "after", "during", "until", "since"})})
    if proposition.get("conditions"):
        evidence["condition"].append({"type": "attached_condition", "count": len(proposition.get("conditions", []))})

    # Argument kinds and labels help distinguish events, states, measurements,
    # and entities without deciding relation type from the verb alone.
    subject_label = str((subject or {}).get("label") or proposition.get("subject") or "").casefold()
    object_label = str((obj or {}).get("label") or proposition.get("object_value") or "").casefold()
    numeric = bool(re.search(r"\b\d+(?:\.\d+)?\s*(?:%|°?[cfk]|mm|cm|m|km|kg|g|s|sec|hours?|days?)\b", object_label))
    if numeric:
        scores["quantitative"] += 1.5
        evidence["quantitative"].append({"type": "value_with_unit_candidate"})
    if (subject or {}).get("record_type") in {"method", "method_record"} or re.search(r"\b(method|measurement|calculation|estimate|equation)\b", statement):
        scores["methodological"] += 0.8
        evidence["methodological"].append({"type": "method_or_measurement_context"})
    if (subject or {}).get("id") and (obj or {}).get("id"):
        evidence["_arguments"].append({"subject_id": subject.get("id"), "object_id": obj.get("id"), "subject_kind": (subject or {}).get("record_type"), "object_kind": (obj or {}).get("record_type")})

    conditions = _conditions(proposition)
    ranked = sorted(scores.items(), key=lambda item: (-item[1], item[0]))
    top_score = ranked[0][1] if ranked else 0.0
    second_score = ranked[1][1] if len(ranked) > 1 else 0.0
    margin = top_score - second_score
    if top_score >= 1.7 and margin >= 0.65:
        status = "relation_type_candidate"
        selected = ranked[0][0]
    elif top_score >= 1.5:
        status = "ambiguous_relation_type_candidates"
        selected = "unclassified"
    else:
        status = "unclassified_relation_candidate"
        selected = "unclassified"
    return {
        "selected_family": selected,
        "relation_type": _RELATION_RECORD_TYPES.get(selected, "unclassified_relation_candidate"),
        "status": status,
        "candidates": [{"family": family, "relation_type": _RELATION_RECORD_TYPES[family], "score": round(score, 3), "evidence": evidence[family]} for family, score in ranked[:5]],
        "confidence_margin": round(margin, 3),
        "argument_roles": deps,
        "conditions": conditions,
        "polarity": proposition.get("polarity", "unknown"),
        "modality": proposition.get("modality", "unknown"),
        "quantifier": proposition.get("quantifier", "unspecified"),
        "domain": proposition.get("domain", "unknown"),
        "source_locator": proposition.get("source_locator"),
        "rationale": "multi-signal candidate from predicate construction, syntactic roles, argument form, conditions, and domain context; lexical cue alone is insufficient",
    }


def _relation_record(ctx, proposition: dict, relation_id: str | None = None) -> dict:
    subject = ctx.store.get_node(str(proposition.get("subject_concept_id") or ""))
    obj = ctx.store.get_node(str(proposition.get("object_concept_id") or ""))
    relation = _relation_interpretations(proposition, subject, obj)
    return {
        "id": relation_id or stable_identifier("uwg.v027.g2", proposition.get("id")),
        "label": f"{proposition.get('subject','?')} {proposition.get('predicate','?')} {proposition.get('object_value','?')}",
        "record_type": "semantic_knowledge_candidate",
        "graph_level": "G2",
        "source_proposition_id": proposition.get("id"),
        "subject_id": proposition.get("subject_concept_id"),
        "object_id": proposition.get("object_concept_id"),
        "surface_subject": proposition.get("subject"),
        "surface_predicate": (proposition.get("context") or {}).get("surface_predicate") or (proposition.get("qualifiers") or {}).get("predicate_surface") or proposition.get("predicate"),
        "surface_object": proposition.get("object_value"),
        "predicate": proposition.get("predicate"),
        "relation_type": relation["relation_type"],
        "relation_interpretation": relation,
        "conditions": relation["conditions"],
        "polarity": relation["polarity"],
        "modality": relation["modality"],
        "quantifier": relation["quantifier"],
        "domain": relation["domain"],
        "source_id": proposition.get("source_id"),
        "source_locator": proposition.get("source_locator"),
        "provenance_ids": [proposition["source_id"]] if proposition.get("source_id") else [],
        "source_parse_status": proposition.get("parse_status", "unknown"),
        "epistemic_status": "semantic_relation_candidate",
        "context": {"source_status_preserved": proposition.get("epistemic_status"), "uncertainty": proposition.get("uncertainty"), "not_independently_verified": True, "reference_status": (proposition.get("context") or {}).get("reference_status"), "selection_origin": "multi_signal_relation_characterization"},
    }


def _all_records(ctx, kind: str, limit: int = 10000) -> list[dict]:
    rows = ctx.store.db.execute("SELECT payload FROM nodes WHERE kind=? ORDER BY id LIMIT ?", (kind, max(0, min(int(limit), 50000)))).fetchall()
    records = []
    for row in rows:
        try:
            item = json.loads(row[0])
        except (TypeError, json.JSONDecodeError):
            continue
        if isinstance(item, dict):
            records.append(item)
    return records


def _objective_kind(question: str) -> str:
    text = question.casefold()
    if re.search(r"\b(define|definition|what is|what are|définir|définition|qu'est-ce)\b", text):
        return "define"
    if re.search(r"\b(compare|difference|similar|versus|compare|différence|comparer)\b", text):
        return "compare"
    if re.search(r"\b(calculate|compute|derive|solve|calculate|calculer|résoudre|dériver)\b", text):
        return "calculate"
    if re.search(r"\b(why|cause|causes|mechanism|how does|how do|pourquoi|mécanisme|comment)\b", text):
        return "mechanism"
    if re.search(r"\b(when|under what|condition|lorsque|quand|condition)\b", text):
        return "condition"
    if re.search(r"\b(what relation|which relation|link|connect|relation|relationship|relate|relation|lien|relie)\b", text):
        return "relation"
    return "explain"


def _relation_composition(left: dict, right: dict) -> dict:
    """Return only explicitly licensed candidate composition, never generic reachability."""
    left_type = str(left.get("relation_type", ""))
    right_type = str(right.get("relation_type", ""))
    left_conditions = left.get("conditions") or []
    right_conditions = right.get("conditions") or []
    if left.get("object_id") != right.get("subject_id"):
        return {"compatible": False, "rule": None, "reason": "argument_identity_discontinuity"}
    if left_type == right_type == "classification_relation_candidate":
        return {"compatible": True, "rule": "classification_transitivity_candidate", "conditions": [*left_conditions, *right_conditions], "conclusion_status": "candidate_inference"}
    if left_type == right_type == "part_whole_relation_candidate":
        return {"compatible": True, "rule": "part_whole_chain_candidate", "conditions": [*left_conditions, *right_conditions], "conclusion_status": "candidate_inference"}
    if left_type == "part_whole_relation_candidate" and right_type == "identity_relation_candidate":
        return {"compatible": True, "rule": "component_of_terminological_alias_candidate",
                "conditions": [*left_conditions, *right_conditions],
                "conclusion_status": "candidate_inference",
                "epistemic_limit": "terminological alias is source-attributed and not an identity merge"}
    if left_type in {"transformation_relation_candidate", "flow_relation_candidate"} and right_type in {"transformation_relation_candidate", "flow_relation_candidate"}:
        return {"compatible": True, "rule": "ordered_process_steps_not_transitive_fact", "conditions": [*left_conditions, *right_conditions], "conclusion_status": "explanatory_sequence_candidate"}
    return {"compatible": False, "rule": None, "reason": "no_registered_semantic_composition_for_relation_pair"}


def install_vertical_cognition(engine, registry) -> None:
    def segment_mixed(ctx, payload):
        text = str(payload.get("text", ""))
        if not text.strip() or len(text) > 100_000:
            raise ValueError("text must contain 1 to 100000 characters")
        source_id = str(payload.get("source_id", ""))
        if source_id and not ctx.store.get_node(source_id):
            raise ValueError("source_id must identify a stored source")
        from .method_engine import _expr
        fragments = []
        for line_no, line in enumerate(text.splitlines(), 1):
            raw = line.strip()
            if not raw:
                continue
            code_prefix = None
            code_suffix = None
            candidate = raw
            prompt = _PROMPT.search(candidate)
            if prompt:
                code_suffix = prompt.group(0).strip()
                candidate = candidate[:prompt.start()].rstrip()
            assign = _ASSIGNMENT.match(candidate)
            if assign:
                code_prefix = candidate[:assign.start(2)].strip()
                candidate = assign.group(2).strip()
            fragment = {"line": line_no, "original": raw, "source_id": source_id or None,
                        "source_locator": f"line:{line_no}", "status": "classified"}
            if code_prefix:
                fragments.append({**fragment, "id": stable_identifier("uwg.v026.fragment", source_id, line_no, "assignment", raw),
                                  "type": "code_assignment", "content": code_prefix,
                                  "variable": assign.group(1), "executable": False,
                                  "reason": "assignment is document syntax; source code is never executed"})
            if code_suffix:
                fragments.append({**fragment, "id": stable_identifier("uwg.v026.fragment", source_id, line_no, "prompt", raw),
                                  "type": "console_prompt_or_output", "content": code_suffix,
                                  "executable": False, "consumer": "document_structure"})
            expr_id = stable_identifier("uwg.v026.math-fragment", source_id, line_no, candidate)
            if assign or candidate != raw:
                try:
                    parsed = _expr(candidate)
                    import sympy as sp
                    item = {**fragment, "id": expr_id, "type": "mathematical_expression_candidate",
                            "original_expression": candidate, "parsed_expression": str(parsed),
                            "symbols": sorted(str(s) for s in parsed.free_symbols),
                            "functions": sorted(str(f.func) for f in parsed.atoms(sp.Function)),
                            "assignment_target": assign.group(1) if assign else None,
                            "status": "parsed_not_scientifically_validated", "executable": False,
                            "consumer": "method.execute"}
                    ctx.store.put_node({"id": expr_id, "label": candidate, "record_type": "math_expression_segment",
                                        "expression": candidate, "parsed_expression": str(parsed),
                                        "symbols": item["symbols"], "functions": item["functions"],
                                        "source_id": source_id, "source_locator": fragment["source_locator"],
                                        "epistemic_status": "parsed_candidate", "context": {"code_assignment": code_prefix, "console_prompt": code_suffix, "scientific_validation": "not_established"}}, "math_expression_segment")
                except Exception as exc:
                    item = {**fragment, "id": expr_id, "type": "unparsed_math_or_code_candidate",
                            "content": candidate, "status": "not_parsed", "reason": str(exc)[:240],
                            "executable": False, "consumer": "document_review"}
                fragments.append(item)
            elif raw.startswith((">>> ", "... ")):
                fragments.append({**fragment, "id": stable_identifier("uwg.v026.fragment", source_id, line_no, raw),
                                  "type": "console_prompt_or_output", "content": raw,
                                  "executable": False, "consumer": "document_structure"})
            else:
                fragments.append({**fragment, "id": stable_identifier("uwg.v026.fragment", source_id, line_no, raw),
                                  "type": "text_candidate", "content": raw,
                                  "consumer": "language.analyze"})
        ctx.store.save_event("content.segment_mixed", {"source_id": source_id, "fragment_count": len(fragments), "math_count": sum(x["type"] == "mathematical_expression_candidate" for x in fragments), "code_not_executed": True})
        return {"status": "segmented", "fragments": fragments, "execution_of_acquired_content": False}

    registry.register(CapabilityDescriptor(name="content.segment_mixed", description="Separate source prose, assignments, prompts, and safe symbolic-expression candidates without executing acquired code", inputs=["text", "source_id"], outputs=["typed source fragments"]), segment_mixed)

    def g1_to_g2(ctx, payload):
        ids = payload.get("proposition_ids") or []
        if not isinstance(ids, list) or len(ids) > 1000:
            raise ValueError("proposition_ids must be a list of at most 1000 IDs")
        if not ids:
            objective = str(payload.get("objective") or payload.get("query") or "").strip()
            if not objective and not payload.get("source_id"):
                raise ValueError("provide proposition_ids, objective/query, or source_id")
            if payload.get("source_id"):
                rows = ctx.store.db.execute("SELECT payload FROM nodes WHERE kind='semantic_proposition'").fetchall()
                ids = [json.loads(row[0])["id"] for row in rows if json.loads(row[0]).get("source_id") == payload["source_id"]]
            else:
                ids = [item["id"] for item in ctx.store.search(objective, limit=max(1, min(int(payload.get("limit", 250)), 1000)), kinds=["semantic_proposition"])]
        if not ids:
            return {"status": "no_source_propositions_found", "graph_level_from": "G1", "graph_level_to": "G2", "items": [], "omitted": [], "selection_origin": "native_graph_search"}
        made, omitted = [], []
        derived = []

        def exact_concepts(label, domain, source_id, *, allow_domain_mismatch=False):
            normalized = _identity_label(label)
            normalized_core = re.sub(r"^(?:the|a|an)\s+", "", normalized)
            found = []
            for record in _all_records(ctx, "concept", 50000):
                record_label = _identity_label(record.get("label"))
                record_core = re.sub(r"^(?:the|a|an)\s+", "", record_label)
                if record_core == normalized_core and (allow_domain_mismatch or not domain or not record.get("domain") or record.get("domain") == domain):
                    found.append(record)
            if found:
                return found
            concept_id = stable_identifier("uwg.v028.extracted_concept_candidate", normalized, domain)
            record = {"id": concept_id, "label": label.strip(), "record_type": "concept",
                      "domain": domain or "unknown", "epistemic_status": "source_derived_candidate",
                      "provenance_ids": [source_id] if source_id else [],
                      "context": {"constructed_from_nested_source_phrase": True}}
            ctx.store.put_node(record, "concept")
            return [record]

        def nested_inclusion_candidates(proposition):
            """Split explicit 'aspects/components of X including Y' complements.

            The surface clause remains the evidence. Extracted links are typed
            candidate relations; this routine never asserts an undocumented
            phenomenon structure or elevates the source claim to verification.
            """
            object_text = str(proposition.get("object_value") or "")
            match = re.search(
                r"\b(?:all\s+)?(?:aspects|components|constituents|stages|processes)\s+of\s+(?:the\s+)?(?P<parent>[\w -]+?)\s+including\s+(?P<members>.+)$",
                object_text, re.IGNORECASE,
            )
            if not match:
                return []
            parent_label = re.sub(r"\s+", " ", match.group("parent")).strip(" -.,")
            member_text = match.group("members").strip(" .")
            domain = str(proposition.get("domain") or "unknown")
            source_id = proposition.get("source_id")
            concepts = _all_records(ctx, "concept", 50000)
            tokens = set(_tokens(member_text))
            members = []
            for concept in concepts:
                label = str(concept.get("label") or "")
                label_tokens = _tokens(label)
                # The acquired parser flattened list punctuation, so only
                # exact single-token concept labels can be safely recovered
                # from this complement. Multiword labels need richer source
                # structure and are left unresolved rather than guessed.
                if len(label_tokens) != 1 or not label_tokens.issubset(tokens):
                    continue
                if concept.get("domain") and domain not in {"unknown", concept.get("domain")}:
                    continue
                if len(label) > 80:
                    continue
                if not any(_identity_label(label) == _identity_label(x.get("label")) for x in members):
                    members.append(concept)
            if not members:
                return []
            parents = exact_concepts(parent_label, domain, source_id)
            results = []
            for parent in parents:
                for member in members:
                    relation_id = stable_identifier("uwg.v028.nested_inclusion", proposition.get("id"), member.get("id"), parent.get("id"))
                    relation = {
                        "id": relation_id, "label": f"{member.get('label')} is listed among aspects of {parent_label}",
                        "record_type": "semantic_knowledge_candidate", "graph_level": "G2",
                        "subject_id": member.get("id"), "object_id": parent.get("id"),
                        "surface_subject": member.get("label"), "surface_predicate": "listed_as_aspect_of",
                        "surface_object": parent_label, "predicate": "aspect_of",
                        "relation_type": "part_whole_relation_candidate",
                        "relation_interpretation": {"selected_family": "part_whole", "status": "nested_enumeration_candidate",
                            "evidence": "explicit source complement pattern: aspects/components/stages/processes of X including Y",
                            "confidence_margin": 0.0},
                        "conditions": list(proposition.get("conditions") or []), "polarity": proposition.get("polarity", "positive"),
                        "modality": proposition.get("modality", "asserted"), "domain": domain,
                        "source_id": source_id, "source_proposition_id": proposition.get("id"),
                        "source_locator": proposition.get("source_locator"),
                        "provenance_ids": [source_id] if source_id else [],
                        "source_parse_status": proposition.get("parse_status", "unknown"),
                        "epistemic_status": "source_attributed_nested_relation_candidate",
                        "context": {"derivation": "explicit_nested_inclusion", "source_object_value": object_text,
                                    "source_body_persisted": False, "independent_validation": False},
                    }
                    ctx.store.put_node(relation, "semantic_knowledge_candidate")
                    results.append(relation)
            return results

        def naming_relation_candidate(proposition):
            predicate = str(proposition.get("predicate") or "").casefold().replace("_", " ")
            surface = str((proposition.get("context") or {}).get("surface_predicate") or (proposition.get("qualifiers") or {}).get("predicate_surface") or "").casefold()
            if predicate not in {"call", "called", "name", "known as"} and surface not in {"called", "known as"}:
                return []
            args = (proposition.get("qualifiers") or {}).get("arguments", [])
            deps = {str(item.get("role")): str(item.get("dependency")) for item in args if isinstance(item, dict)}
            if not (deps.get("subject") in {"nsubjpass", "nsubj"} and deps.get("complement") in {"oprd", "attr", "dobj"}):
                return []
            source_id = proposition.get("source_id")
            domain = str(proposition.get("domain") or "unknown")
            source_label = re.sub(r"^(?:the|a|an)\s+", "", str(proposition.get("subject") or ""), flags=re.IGNORECASE).strip()
            target = str(proposition.get("object_value") or "")
            target = re.sub(r"\s+in many\b.*$", "", target, flags=re.IGNORECASE).strip(" .,-")
            target = re.sub(r"^(?:the|a|an)\s+", "", target, flags=re.IGNORECASE).strip()
            if not source_label or not target:
                return []
            # A naming statement supports an alias candidate, not an automatic
            # identity merge. Orient the alias edge from the less common name
            # to the subject label to support directed explanation paths.
            source_concepts = exact_concepts(source_label, domain, source_id, allow_domain_mismatch=True)
            target_concepts = exact_concepts(target, domain, source_id, allow_domain_mismatch=True)
            out = []
            for source_concept in target_concepts:
                for target_concept in source_concepts:
                    relation_id = stable_identifier("uwg.v028.naming_relation", proposition.get("id"), source_concept.get("id"), target_concept.get("id"))
                    relation = {"id": relation_id, "label": f"{source_label} is also named {target}",
                        "record_type": "semantic_knowledge_candidate", "graph_level": "G2",
                        "subject_id": source_concept.get("id"), "object_id": target_concept.get("id"),
                        "surface_subject": target, "surface_predicate": "also_named_as", "surface_object": source_label,
                        "predicate": "also_named_as", "relation_type": "identity_relation_candidate",
                        "relation_interpretation": {"selected_family": "identity", "status": "terminological_alias_candidate",
                            "evidence": "passive naming construction with compatible subject and predicate-complement roles",
                            "confidence_margin": 0.0}, "conditions": [], "polarity": proposition.get("polarity", "positive"),
                        "modality": proposition.get("modality", "asserted"), "domain": domain,
                        "source_id": source_id, "source_proposition_id": proposition.get("id"),
                        "source_locator": proposition.get("source_locator"), "provenance_ids": [source_id] if source_id else [],
                        "source_parse_status": proposition.get("parse_status", "unknown"),
                        "epistemic_status": "source_attributed_terminology_candidate",
                        "context": {"derivation": "passive_naming_construction", "original_proposition_id": proposition.get("id"),
                                    "identity_merge_performed": False, "source_body_persisted": False,
                                    "cross_domain_alignment_is_candidate": True,
                                    "endpoint_domains": [source_concept.get("domain"), target_concept.get("domain")]}}
                    ctx.store.put_node(relation, "semantic_knowledge_candidate")
                    out.append(relation)
            return out
        for pid in dict.fromkeys(map(str, ids)):
            p = ctx.store.get_node(pid)
            if not p or ctx.store.node_kind(pid) != "semantic_proposition":
                omitted.append({"id": pid, "reason": "not_a_semantic_proposition"}); continue
            sid, oid = str(p.get("subject_concept_id") or ""), str(p.get("object_concept_id") or "")
            if not sid or not oid or not ctx.store.get_node(sid) or not ctx.store.get_node(oid):
                omitted.append({"id": pid, "reason": "arguments_not_grounded_to_stored_objects"}); continue
            item = _relation_record(ctx, p)
            ctx.store.put_node(item, "semantic_knowledge_candidate")
            made.append(item)
            for candidate in [*nested_inclusion_candidates(p), *naming_relation_candidate(p)]:
                derived.append(candidate)
        ctx.store.save_event("semantic.g1_to_g2", {"input_count": len(ids), "constructed": len(made), "omitted": len(omitted), "characterized_by": "multi_signal_candidate_interpretation"})
        return {"status": "candidate_construction", "graph_level_from": "G1", "graph_level_to": "G2", "items": made, "derived_nested_candidates": derived, "omitted": omitted,
                "selection_origin": "caller" if payload.get("proposition_ids") else "native_graph_search",
                "relation_families": dict(__import__("collections").Counter(item["relation_type"] for item in made)),
                "epistemic_limit": "candidate interpretation; parser agreement or lexical evidence is not scientific validation"}

    registry.register(CapabilityDescriptor(name="semantic.g1_to_g2", description="Construct provenance-linked G2 relation candidates from stored G1 propositions without promoting parser claims to verified knowledge", inputs=["proposition_ids"], outputs=["typed G2 knowledge candidates"]), g1_to_g2)

    def classify_relation(ctx, payload):
        proposition = payload.get("proposition")
        proposition_id = str(payload.get("proposition_id", ""))
        if proposition_id:
            proposition = ctx.store.get_node(proposition_id)
            if not proposition or ctx.store.node_kind(proposition_id) != "semantic_proposition":
                raise ValueError("proposition_id must identify a stored semantic_proposition")
        if not isinstance(proposition, dict):
            raise ValueError("provide a stored proposition_id or a structured proposition")
        subject = ctx.store.get_node(str(proposition.get("subject_concept_id") or ""))
        obj = ctx.store.get_node(str(proposition.get("object_concept_id") or ""))
        result = _relation_interpretations(proposition, subject, obj)
        result.update({"proposition_id": proposition.get("id"), "source_id": proposition.get("source_id"),
                       "arguments": {"subject": proposition.get("subject"), "subject_id": proposition.get("subject_concept_id"),
                                     "object": proposition.get("object_value"), "object_id": proposition.get("object_concept_id")},
                       "epistemic_status": "candidate_interpretation"})
        ctx.store.save_event("semantic.relation_classified_v027", {"proposition_id": proposition.get("id"), "selected_family": result["selected_family"], "status": result["status"], "candidate_count": len(result["candidates"])})
        return result

    registry.register(CapabilityDescriptor(name="semantic.relation.classify_v027", version="0.27", description="Compare relation-family hypotheses using grammatical roles, arguments, predicate construction, conditions, domain and provenance", inputs=["proposition_id"], outputs=["ranked relation hypotheses with evidence and ambiguity"]), classify_relation)

    def meaning_flow_from_proposition(ctx, payload):
        """Persist a Brody-style ordered flow from an existing G1 proposition.

        The donor's immutable flow contract is adapted to the canonical UWG
        graph. Relation selection remains the existing semantic classifier.
        """
        proposition_id = str(payload.get("proposition_id") or "")
        proposition = ctx.store.get_node(proposition_id)
        if not proposition or ctx.store.node_kind(proposition_id) != "semantic_proposition":
            raise ValueError("proposition_id must identify a stored semantic_proposition")
        subject_id = str(proposition.get("subject_concept_id") or "")
        target_id = str(proposition.get("object_concept_id") or "")
        if not subject_id or not ctx.store.get_node(subject_id):
            return {"status": "unresolved_source_identity", "proposition_id": proposition_id,
                    "flow": None, "candidate_interpretation": True}
        interpretation = _relation_interpretations(
            proposition, ctx.store.get_node(subject_id), ctx.store.get_node(target_id) if target_id else None)
        relation_record = {
            "id": stable_identifier("uwg.v029.meaning-flow-source", proposition_id),
            "subject_id": subject_id, "object_id": target_id or None,
            "predicate": proposition.get("predicate"),
            "relation_type": interpretation.get("relation_type"),
            "relation_interpretation": interpretation,
            "conditions": interpretation.get("conditions") or proposition.get("conditions") or [],
            "provenance_ids": [proposition.get("source_id")] if proposition.get("source_id") else [],
            "epistemic_status": "source_attributed_candidate",
        }
        flow_id = stable_identifier("uwg.v029.ordered-meaning-flow", proposition_id, interpretation.get("selected_family"))
        flow = flow_from_relation(relation_record, flow_id=flow_id).to_record()
        flow.update({"source_proposition_id": proposition_id, "domain": proposition.get("domain"),
                    "source_locator": proposition.get("source_locator"),
                    "context": {"adapter": "historical_ordered_meaning_flow", "identity_merge": False,
                                "causal_proof_inferred": False}})
        ctx.store.put_node(flow, "OrderedMeaningFlow")
        ctx.store.save_event("semantic.meaning_flow.persisted", {
            "flow_id": flow_id, "proposition_id": proposition_id, "family": flow["family"],
            "epistemic_status": flow["epistemic_status"], "causal_promotion": False})
        return {"status": "flow_persisted_candidate", "flow": flow,
                "relation_interpretation": interpretation,
                "causal_claim_level": flow["relation_type"] if flow["family"] == "CAUSAL_CLAIM" else None,
                "scientific_truth_established": False}

    registry.register(CapabilityDescriptor(name="semantic.meaning_flow.from_proposition", version="0.29",
        description="Adapt an existing source-linked proposition into a persisted ordered meaning flow while preserving ambiguity and causal epistemic limits",
        inputs=["proposition_id"], outputs=["typed persisted flow candidate"]), meaning_flow_from_proposition)

    def meaning_flow_temporal_path(ctx, payload):
        source, target = str(payload.get("source_id") or ""), str(payload.get("target_id") or "")
        if not source or not target:
            raise ValueError("source_id and target_id are required")
        rows = ctx.store.list_nodes("OrderedMeaningFlow", max(1, min(int(payload.get("limit", 5000)), 10000)))
        path = find_temporal_path(rows, source, target, max_depth=max(1, min(int(payload.get("max_depth", 12)), 64)))
        return {"status": path.status, "family": path.family.value, "source_id": path.source,
                "target_id": path.target, "flow_ids": list(path.flow_ids),
                "epistemic_status": path.epistemic_status,
                "causal_edges_used": False,
                "searched_flow_count": len(rows)}

    registry.register(CapabilityDescriptor(name="semantic.meaning_flow.temporal_path", version="0.29",
        description="Compose only explicitly typed directed temporal flows; does not traverse causal claims",
        inputs=["source_id", "target_id"], outputs=["bounded temporal path or explicit no-path result"]), meaning_flow_temporal_path)

    def validate_causal_level(ctx, payload):
        result = validate_causal_promotion(str(payload.get("level") or ""),
                                           evidence_refs=payload.get("evidence_refs") or [])
        result["policy"] = "validation prerequisites only; no causal truth is asserted"
        return result

    registry.register(CapabilityDescriptor(name="semantic.causal_level.validate", version="0.29",
        description="Check evidence-reference prerequisites for a historical causal epistemic level without asserting truth",
        inputs=["level", "evidence_refs"], outputs=["prerequisite validation and explicit epistemic limit"]), validate_causal_level)

    def reconstruct_proposition(ctx, payload):
        proposition_id = str(payload.get("proposition_id", ""))
        original = ctx.store.get_node(proposition_id)
        if not original or ctx.store.node_kind(proposition_id) != "semantic_proposition":
            raise ValueError("proposition_id must identify a stored semantic_proposition")
        conditions = _conditions(original)
        recovered = []
        for structure in _all_records(ctx, "LearnedLinguisticStructure"):
            data = structure.get("payload", {})
            for example in data.get("examples", []) if isinstance(data.get("examples"), list) else []:
                if example.get("proposition_id") == proposition_id and example.get("conditions"):
                    for condition in example["conditions"]:
                        if isinstance(condition, dict):
                            row = {**condition, "source_proposition_id": proposition_id, "source_id": example.get("source_id"),
                                   "source_locator": example.get("locator"), "reconstruction_basis": structure.get("id"),
                                   "epistemic_status": "learned_structure_condition_candidate"}
                        else:
                            row = {"text": str(condition), "source_proposition_id": proposition_id, "source_id": example.get("source_id"),
                                   "source_locator": example.get("locator"), "reconstruction_basis": structure.get("id"),
                                   "epistemic_status": "learned_structure_condition_candidate"}
                        if row.get("text") not in {x.get("text") for x in conditions}:
                            recovered.append(row)
        reference_status = (original.get("context") or {}).get("reference_status")
        reference_resolution = None
        if reference_status in {"unresolved_pronoun", "unresolved_discourse_reference"}:
            reference_resolution = registry.invoke("semantics.resolve_references", ctx, {"proposition_ids": [proposition_id], "reconstruct": True})
        candidate = None
        if recovered:
            candidate = {**original, "id": stable_identifier("uwg.v027.reconstructed-proposition", proposition_id, [x.get("reconstruction_basis") for x in recovered]),
                         "conditions": [*conditions, *recovered], "epistemic_status": "reconstructed_candidate",
                         "context": dict(original.get("context") or {}) | {"reconstructed_from": proposition_id, "condition_reconstruction": "exact_proposition_examples_in_persisted_learned_structure", "source_original_preserved": True}}
            ctx.store.put_node(candidate, "semantic_proposition")
        result = {"proposition_id": proposition_id, "original_conditions": conditions, "recovered_conditions": recovered,
                  "reconstructed_proposition": candidate, "reference_resolution": reference_resolution,
                  "status": "condition_candidate_reconstructed" if recovered else "reference_candidates_recorded" if reference_resolution else "no_supported_reconstruction",
                  "conditions_inferred": False, "source_original_preserved": True,
                  "limitations": ["Only conditions explicitly associated with the same proposition ID in a persisted learned structure are reused.", "Reference candidates remain unresolved unless the native resolver returns a candidate."]}
        ctx.store.save_event("semantic.proposition.reconstructed_v027", {"proposition_id": proposition_id, "condition_count": len(recovered), "reference_reconstruction_requested": reference_resolution is not None})
        return result

    registry.register(CapabilityDescriptor(name="semantic.proposition.reconstruct_v027", version="0.27", description="Recover explicitly recorded conditions and source-local reference candidates while preserving the original proposition", inputs=["proposition_id"], outputs=["candidate reconstruction and exact provenance"]), reconstruct_proposition)

    def decompose_proposition(ctx, payload):
        proposition_id = str(payload.get("proposition_id", ""))
        original = ctx.store.get_node(proposition_id)
        if not original or ctx.store.node_kind(proposition_id) != "semantic_proposition":
            raise ValueError("proposition_id must identify a semantic_proposition")
        qualifiers = original.get("qualifiers") or {}
        clauses = qualifiers.get("parser_qualifiers", []) if isinstance(qualifiers, dict) else []
        # Only parser-produced clause spans with their own explicit predicate
        # and argument roles can become relation candidates. Mere conjunction
        # words or a whole sentence are never split into invented assertions.
        candidates = []
        for clause in clauses if isinstance(clauses, list) else []:
            if not isinstance(clause, dict):
                continue
            predicate = clause.get("predicate")
            subject = clause.get("subject")
            object_value = clause.get("object")
            locator = clause.get("source_locator") or original.get("source_locator")
            if not all(isinstance(value, str) and value.strip() for value in (predicate, subject, object_value)):
                continue
            candidate = {"id": stable_identifier("uwg.v027.decomposed-clause", proposition_id, locator, subject, predicate, object_value),
                         "record_type": "semantic_proposition", "subject": subject, "predicate": predicate,
                         "object_value": object_value, "subject_concept_id": clause.get("subject_concept_id"),
                         "object_concept_id": clause.get("object_concept_id"), "source_id": original.get("source_id"),
                         "source_locator": locator, "conditions": clause.get("conditions", []),
                         "qualifiers": {"parser": qualifiers.get("parser"), "decomposed_from": proposition_id,
                                        "clause_dependency": clause.get("dependency"), "arguments": clause.get("arguments", [])},
                         "epistemic_status": "decomposed_clause_candidate", "source_original_preserved": True}
            ctx.store.put_node(candidate, "semantic_proposition")
            candidates.append(candidate)
        result = {"proposition_id": proposition_id, "decomposition_candidates": candidates,
                  "status": "clause_candidates_created" if candidates else "no_sufficiently_structured_subclauses",
                  "parser": qualifiers.get("parser") if isinstance(qualifiers, dict) else None,
                  "parser_produced_clause_count": len(clauses) if isinstance(clauses, list) else 0,
                  "source_original_preserved": True,
                  "notices": ["No relation is inferred from conjunction alone.", "Clause candidates require explicit parser subject, predicate, object and source locator."]}
        ctx.store.save_event("semantic.proposition.decomposed_v027", {"proposition_id": proposition_id, "candidate_count": len(candidates)})
        return result

    registry.register(CapabilityDescriptor(name="semantic.proposition.decompose_v027", version="0.27", description="Create source-located relation candidates only from explicitly structured parser subclauses, preserving the original proposition", inputs=["proposition_id"], outputs=["bounded clause candidates or explicit abstention"]), decompose_proposition)

    def learn_relation_structures(ctx, payload):
        ids = payload.get("proposition_ids") or []
        if not isinstance(ids, list) or not ids or len(ids) > 500:
            raise ValueError("proposition_ids must contain 1 to 500 IDs")
        rows = []
        for pid in dict.fromkeys(map(str, ids)):
            p = ctx.store.get_node(pid)
            if not p or ctx.store.node_kind(pid) != "semantic_proposition":
                continue
            interpretation = _relation_interpretations(p, ctx.store.get_node(str(p.get("subject_concept_id") or "")), ctx.store.get_node(str(p.get("object_concept_id") or "")))
            syntax = p.get("qualifiers") or {}
            args = syntax.get("arguments", []) if isinstance(syntax, dict) else []
            signature = str(syntax.get("structure_signature") or "")
            roles = sorted((item.get("role"), item.get("dependency")) for item in args if isinstance(item, dict))
            rows.append({"proposition_id": pid, "selected_family": interpretation["selected_family"], "status": interpretation["status"],
                         "signature": signature, "roles": roles, "domain": p.get("domain", "unknown"), "conditions": interpretation["conditions"],
                         "subject_id": p.get("subject_concept_id"), "object_id": p.get("object_concept_id"), "source_id": p.get("source_id"),
                         "predicate": p.get("predicate"), "interpretation": interpretation})
        groups = defaultdict(list)
        for row in rows:
            if row["status"] == "relation_type_candidate":
                groups[(row["selected_family"], row["signature"], row["domain"])].append(row)
        candidates = []
        for (family, signature, domain), examples in groups.items():
            if len(examples) < 2:
                continue
            candidate = {"id": stable_identifier("uwg.v027.relation-structure", family, signature, domain, [x["proposition_id"] for x in examples]),
                         "record_type": "semantic_relation_structure_candidate", "family": family, "relation_type": _RELATION_RECORD_TYPES[family],
                         "grammatical_signature": signature, "argument_roles": examples[0]["roles"], "domain": domain,
                         "examples": examples, "variable_arguments": [{"subject_id": x["subject_id"], "object_id": x["object_id"]} for x in examples],
                         "conditions": [x["conditions"] for x in examples], "exceptions": [],
                         "generalization_status": "candidate_from_repeated_structural_and_semantic_signals",
                         "provenance_ids": sorted({x["source_id"] for x in examples if x.get("source_id")}),
                         "epistemic_status": "candidate", "scientific_truth_inferred": False,
                         "independent_source_count": len({x["source_id"] for x in examples if x.get("source_id")})}
            ctx.store.put_node(candidate, "semantic_relation_structure_candidate")
            candidates.append(candidate)
        result = {"status": "relation_structure_candidates_constructed", "examined": rows, "candidate_count": len(candidates), "candidates": candidates,
                  "lexical_dictionary_only": False, "limitations": ["Repeated structures do not establish that the represented scientific relation is true.", "Same-source repetitions are not independent corroboration."]}
        ctx.store.save_event("semantic.relation_structures_learned_v027", {"input_count": len(ids), "examined": len(rows), "candidate_count": len(candidates)})
        return result

    registry.register(CapabilityDescriptor(name="semantic.relation.learn_structures_v027", version="0.27", description="Compare multiple source-linked relation examples by grammar, argument roles, domain, conditions and candidate interpretation", inputs=["proposition_ids"], outputs=["repeated relation-structure generalization candidates"]), learn_relation_structures)

    def g2_to_g3(ctx, payload):
        supplied_ids = payload.get("knowledge_ids") or []
        if not isinstance(supplied_ids, list) or len(supplied_ids) > 1000:
            raise ValueError("knowledge_ids must be a list of at most 1000 IDs")
        objective = str(payload.get("objective") or payload.get("question") or payload.get("label") or "").strip()
        label = str(payload.get("label") or objective or "Phenomenon structure candidate")[:200]
        selection_origin = "caller" if supplied_ids else "native_objective_search"
        candidates = []
        selection_exclusions = []
        if supplied_ids:
            candidates = [ctx.store.get_node(str(kid)) for kid in dict.fromkeys(map(str, supplied_ids))]
        else:
            if payload.get("source_id"):
                props = [json.loads(row[0]) for row in ctx.store.db.execute("SELECT payload FROM nodes WHERE kind='semantic_proposition'").fetchall()]
                pids = [item["id"] for item in props if item.get("source_id") == payload["source_id"]]
                if pids:
                    registry.invoke("semantic.g1_to_g2", ctx, {"proposition_ids": pids[:1000]})
            terms = _tokens(objective)
            if terms:
                candidates = _all_records(ctx, "semantic_knowledge_candidate", max(1, min(int(payload.get("candidate_limit", 10000)), 10000)))
                if payload.get("source_id"):
                    candidates = [item for item in candidates if item.get("source_id") == payload["source_id"]]
                candidates = [item for item in candidates if len(terms & _tokens(" ".join(str(item.get(key, "")) for key in ("label", "surface_subject", "surface_object", "predicate", "domain"))))]
                candidates.sort(key=lambda item: (-len(terms & _tokens(" ".join(str(item.get(key, "")) for key in ("label", "surface_subject", "surface_object", "predicate", "domain")))), item.get("id", "")))
                candidates = candidates[:max(1, min(int(payload.get("candidate_limit", 10000)), 10000))]
            if not candidates and payload.get("source_id"):
                rows = ctx.store.db.execute("SELECT payload FROM nodes WHERE kind='semantic_knowledge_candidate'").fetchall()
                candidates = [json.loads(row[0]) for row in rows if json.loads(row[0]).get("source_id") == payload["source_id"]]
        if not supplied_ids and candidates and objective:
            all_relations = _all_records(ctx, "semantic_knowledge_candidate", 10000)
            if payload.get("source_id"):
                all_relations = [item for item in all_relations if item.get("source_id") == payload["source_id"]]
            seeds = [item for item in candidates if item.get("relation_type") and not item.get("relation_type", "").startswith("unclassified")]
            frontier = {str(value) for item in seeds[:min(30, len(seeds))] for value in (item.get("subject_id"), item.get("object_id")) if value}
            known = {str(item.get("id", "")) for item in candidates}
            expanded = []
            for depth in range(1, 3):
                next_frontier = set()
                for item in all_relations:
                    rid = str(item.get("id", ""))
                    endpoints = {str(item.get("subject_id", "")), str(item.get("object_id", ""))}
                    if rid in known or not endpoints & frontier or not item.get("relation_type") or item.get("relation_type", "").startswith("unclassified"):
                        continue
                    if item.get("context", {}).get("reference_status") in {"unresolved_pronoun", "unresolved_discourse_reference"}:
                        continue
                    expanded.append({**item, "_native_expansion_depth": depth, "_selection_reason": "shared_argument_identity_expansion"})
                    known.add(rid); next_frontier.update(endpoints - frontier)
                frontier = next_frontier
                if not frontier:
                    break
            candidates.extend(expanded[:max(0, min(int(payload.get("expansion_limit", 100)), 200))])

        focus_terms = _tokens(objective)
        scored = []
        for item in candidates:
            if not isinstance(item, dict) or item.get("record_type") != "semantic_knowledge_candidate":
                selection_exclusions.append({"id": item.get("id") if isinstance(item, dict) else None,
                                             "reason": "not_a_G2_candidate_record"})
                continue
            if item.get("relation_type") == "unclassified_relation_candidate" or item.get("relation_type", "").startswith("unclassified"):
                selection_exclusions.append({"id": item.get("id"), "reason": "relation_not_semantically_classified"})
                continue
            if item.get("context", {}).get("reference_status", "") in {"unresolved_pronoun", "unresolved_discourse_reference"}:
                selection_exclusions.append({"id": item.get("id"), "reason": "reference_unresolved"})
                continue
            text = " ".join(str(item.get(key, "")) for key in ("label", "surface_subject", "surface_object", "predicate", "domain"))
            overlap = len(focus_terms & _tokens(text))
            condition_bonus = 0.25 if item.get("conditions") else 0.0
            class_conf = float((item.get("relation_interpretation") or {}).get("confidence_margin", 0.0))
            expansion_depth = item.get("_native_expansion_depth")
            score = overlap + condition_bonus + min(0.5, class_conf / 10) + (0.25 / int(expansion_depth) if expansion_depth else 0.0)
            # An explicit knowledge_ids list is a caller selection, not a
            # search result. Preserve every typed supplied relation in the
            # candidate model; lexical overlap remains the selector only for
            # automatic objective searches.
            if selection_origin == "caller" or not focus_terms or score > 0:
                scored.append((score, item))
        scored.sort(key=lambda pair: (-pair[0], str(pair[1].get("id", ""))))
        selected = [item for _, item in scored[:max(1, min(int(payload.get("max_relations", 60)), 200))]]
        if not selected:
            return {"status": "no_usable_relations", "omitted": selection_exclusions, "graph_level_from": "G2", "graph_level_to": "G3", "selection_origin": selection_origin,
                    "selection_trace": {"objective": objective, "candidate_count": len(candidates), "selected_count": 0}}
        nodes, edges, omitted, state_transformations = {}, [], selection_exclusions, []

        def explicitly_typed_state(record_id):
            candidate = ctx.store.get_node(str(record_id or ""))
            if not candidate:
                return None
            kind = str(ctx.store.node_kind(str(record_id)) or "").casefold()
            tags = {kind, str(candidate.get("record_type", "")).casefold()}
            for key in ("semantic_type", "object_type", "entity_type", "state_type"):
                value = candidate.get(key)
                if isinstance(value, str): tags.add(value.casefold())
            payload = candidate.get("payload", {})
            if isinstance(payload, dict):
                for key in ("semantic_type", "object_type", "entity_type", "state_type"):
                    value = payload.get(key)
                    if isinstance(value, str): tags.add(value.casefold())
            if tags & {"state", "world_state", "worldstatev0", "world_state_candidate", "state_candidate"}:
                return candidate
            return None

        for item in selected:
            kid = str(item.get("id", ""))
            item = ctx.store.get_node(kid)
            if not item or ctx.store.node_kind(kid) != "semantic_knowledge_candidate":
                omitted.append({"id": kid, "reason": "not_a_G2_candidate"}); continue
            if item.get("relation_type") == "unclassified_relation_candidate":
                omitted.append({"id": kid, "reason": "relation_not_semantically_classified"}); continue
            for oid in (item["subject_id"], item["object_id"]):
                base = ctx.store.get_node(oid)
                if not base:
                    continue
                nodes[oid] = {"id": oid, "kind": ctx.store.node_kind(oid), "label": base.get("label"), "provenance_ids": base.get("provenance_ids", [])}
            edge = {"subject_id": item["subject_id"], "object_id": item["object_id"],
                          "predicate": item["relation_type"], "knowledge_id": kid,
                          "source_proposition_id": item["source_proposition_id"], "provenance_source_id": item.get("source_id"),
                          "epistemic_status": "candidate", "conditions": item.get("conditions", []),
                          "relation_interpretation": item.get("relation_interpretation", {}), "domain": item.get("domain", "unknown"),
                          "polarity": item.get("polarity", "unknown"), "modality": item.get("modality", "unknown")}
            edges.append(edge)
            family = str((item.get("relation_interpretation") or {}).get("selected_family") or "")
            if family in {"transformation", "flow"}:
                source_state = explicitly_typed_state(item.get("subject_id"))
                target_state = explicitly_typed_state(item.get("object_id"))
                if source_state and target_state:
                    # State -> transformation -> state is represented only
                    # when both endpoint identities are explicitly state-typed.
                    transition = {"id": stable_identifier("uwg.v029.world-transformation", kid),
                        "record_type": "world_transformation_candidate", "source_knowledge_id": kid,
                        "source_proposition_id": item.get("source_proposition_id"),
                        "source_endpoint_id": source_state["id"], "target_endpoint_id": target_state["id"],
                        "transformation_relation": item.get("predicate"), "relation_family": family,
                        "conditions": item.get("conditions", []), "provenance_ids": item.get("provenance_ids", []),
                        "source_locator": item.get("source_locator"), "epistemic_status": "source_attributed_transformation_candidate",
                        "execution_status": "DESCRIPTIVE_NOT_SIMULATED",
                        "context": {"adapter": "world_state_transition_contract",
                                    "endpoints_are_explicit_states": True,
                                    "physical_validity": "not_independently_evaluated"}}
                    ctx.store.put_node(transition, "WorldTransformationCandidate")
                    state_transformations.append(transition)
                else:
                    omitted.append({"id": kid, "reason": "state_endpoints_not_explicitly_established",
                                    "source_state_id": item.get("subject_id"),
                                    "target_state_id": item.get("object_id")})
        if not edges:
            return {"status": "no_usable_relations", "omitted": omitted, "graph_level_from": "G2", "graph_level_to": "G3"}
        structure_id = stable_identifier("uwg.v029.g3", label, objective, [e["knowledge_id"] for e in edges])
        structure = {"id": structure_id, "label": label, "record_type": "phenomenon_structure_candidate",
                     "graph_level": "G3", "nodes": list(nodes.values()), "edges": edges,
                     "knowledge_ids": [e["knowledge_id"] for e in edges],
                     "state_transformations": state_transformations,
                     "state_transformation_ids": [item["id"] for item in state_transformations],
                     "source_proposition_ids": [e["source_proposition_id"] for e in edges],
                     "provenance_ids": sorted({e["provenance_source_id"] for e in edges if e.get("provenance_source_id")}),
                     "epistemic_status": "documented_structure_candidate",
                     "completeness": "not_established", "model_is_not_the_real_phenomenon": True,
                     "objective": objective, "conditions": list(dict.fromkeys(json.dumps(condition, ensure_ascii=False, sort_keys=True) for edge in edges for condition in edge.get("conditions", []))),
                     "context": {"selection_supplied_by_caller": selection_origin == "caller", "selection_origin": selection_origin,
                                 "selection_trace": [{"knowledge_id": item["id"], "objective_overlap": score,
                                                      "selection_reason": item.get("_selection_reason", "objective_argument_match"),
                                                      "expansion_depth": item.get("_native_expansion_depth", 0)} for score, item in scored[:len(edges)]],
                                 "unexamined_relations_not_included": True}}
        structure["conditions"] = [json.loads(item) for item in structure["conditions"]]
        ctx.store.put_node(structure, "phenomenon_structure_candidate")
        ctx.store.save_event("semantic.g2_to_g3", {"structure_id": structure_id, "edge_count": len(edges), "state_transformation_count": len(state_transformations), "omitted": len(omitted), "selection_origin": selection_origin})
        return {"status": "candidate_structure_constructed", "graph_level_from": "G2", "graph_level_to": "G3", "structure": structure, "omitted": omitted,
                "selection_origin": selection_origin, "selection_trace": structure["context"]["selection_trace"]}

    registry.register(CapabilityDescriptor(name="semantic.g2_to_g3", description="Build a source-linked phenomenon-model candidate from selected typed G2 relations; never imply completeness or real-world identity", inputs=["knowledge_ids", "label"], outputs=["G3 phenomenon structure candidate"]), g2_to_g3)

    def characterize_from_evidence(ctx, payload):
        concept_id = str(payload.get("concept_id", ""))
        concept = ctx.store.get_node(concept_id)
        if not concept or ctx.store.node_kind(concept_id) != "concept":
            raise ValueError("concept_id must identify a stored concept")
        propositions = [json.loads(row[0]) for row in ctx.store.db.execute("SELECT payload FROM nodes WHERE kind='semantic_proposition'").fetchall()]
        definitions, properties, mechanisms, conditions, relations, excluded = [], [], [], [], [], []
        for p in propositions:
            if concept_id not in {p.get("subject_concept_id"), p.get("object_concept_id")}:
                continue
            interpretation = _relation_interpretations(p, ctx.store.get_node(str(p.get("subject_concept_id") or "")), ctx.store.get_node(str(p.get("object_concept_id") or "")))
            row = {"proposition_id": p["id"], "subject_id": p.get("subject_concept_id"), "object_id": p.get("object_concept_id"),
                   "subject": p.get("subject"), "predicate": p.get("predicate"), "object": p.get("object_value"),
                   "relation_type": interpretation["relation_type"], "relation_interpretation": interpretation,
                   "parse_status": p.get("parse_status"), "source_id": p.get("source_id"), "source_locator": p.get("source_locator"),
                   "conditions": interpretation["conditions"], "polarity": interpretation["polarity"], "modality": interpretation["modality"],
                   "domain": interpretation["domain"], "uncertainty": p.get("uncertainty"), "epistemic_status": "source_attributed_candidate"}
            if p.get("subject_concept_id") == concept_id and interpretation["selected_family"] == "part_whole":
                excluded.append({**row, "exclusion_reason": "function_or_membership_is_not_a_definition"})
            elif p.get("subject_concept_id") == concept_id and interpretation["selected_family"] in {"classification", "identity"}:
                definitions.append(row)
            elif p.get("subject_concept_id") == concept_id and interpretation["selected_family"] == "property":
                properties.append(row)
            elif p.get("subject_concept_id") == concept_id and interpretation["selected_family"] in {"transformation", "flow", "causal"}:
                mechanisms.append(row)
            else:
                relations.append(row)
            conditions.extend({**condition, "proposition_id": p["id"], "source_id": p.get("source_id")} for condition in interpretation["conditions"])
        definitions_by_identity = {}
        for definition in definitions:
            key = re.sub(r"\W+", " ", str(definition.get("object", "")).casefold()).strip()
            definitions_by_identity.setdefault(key, []).append(definition)
        definition_groups = [{"normalized_definition": key, "candidate_count": len(rows), "proposition_ids": [x["proposition_id"] for x in rows],
                             "source_ids": sorted({x["source_id"] for x in rows if x.get("source_id")}), "records": rows} for key, rows in definitions_by_identity.items()]
        status = "definition_candidates_composed" if definitions else "abstention_no_source_linked_definition"
        result = {"id": stable_identifier("uwg.v027.concept-characterization", concept_id, [x["proposition_id"] for x in definitions + properties + mechanisms]),
                  "record_type": "concept_characterization_candidate", "concept_id": concept_id,
                  "concept_label": concept.get("label"), "definition_candidates": definitions, "definition_groups": definition_groups,
                  "characterization": {"general_category": definitions, "distinctive_properties": properties, "mechanisms_or_transitions": mechanisms,
                                       "conditions": conditions, "contextual_relations": relations[:100]},
                  "excluded_as_non_definition": excluded,
                  "supporting_relations": relations[:100], "missing_dimensions": ["independent scientific evaluation", *( ["domain-validity conditions"] if not conditions else [])],
                  "status": status, "epistemic_status": "candidate", "scientific_validation": "not_independently_evaluated",
                  "provenance_ids": sorted({x["source_id"] for x in definitions + properties + mechanisms + relations if x.get("source_id")}),
                  "distinct_source_count": len({x["source_id"] for x in definitions + properties + mechanisms if x.get("source_id")}),
                  "same_source_repetitions_are_not_independent": True}
        ctx.store.put_node(result, "concept_characterization_candidate")
        ctx.store.save_event("concept.characterized_from_evidence", {"characterization_id": result["id"], "concept_id": concept_id, "definition_candidate_count": len(definitions)})
        return result

    registry.register(CapabilityDescriptor(name="concept.characterize_from_evidence", description="Construct a source-linked definition characterization from a concept's stored semantic propositions, preserving candidate status and missing conditions", inputs=["concept_id"], outputs=["definition candidates, supporting relations, and gaps"]), characterize_from_evidence)

    def build_explanatory_path(ctx, payload):
        question = str(payload.get("question") or payload.get("objective") or "").strip()
        if not question:
            raise ValueError("question or objective is required")
        objective_type = _objective_kind(question)
        terms = _tokens(question)
        generic_focus_terms = {"water", "cycle", "system", "process", "thing", "phenomenon"}
        specific_terms = terms - generic_focus_terms
        question_tokens = re.findall(r"[\w\u00c0-\u00ff]+", question.casefold())
        objective_compounds = {" ".join(pair) for pair in zip(question_tokens, question_tokens[1:])}
        limit = max(1, min(int(payload.get("candidate_limit", 5000)), 10000))
        records = _all_records(ctx, "semantic_knowledge_candidate", limit)
        if payload.get("source_id"):
            records = [item for item in records if item.get("source_id") == payload["source_id"]]
        usable = []
        for item in records:
            if item.get("relation_type", "").startswith("unclassified"):
                continue
            if item.get("context", {}).get("reference_status") in {"unresolved_pronoun", "unresolved_discourse_reference"}:
                continue
            if item.get("source_parse_status") not in {"candidate", "parsed_candidate", "partially_resolved", None}:
                continue
            subject = ctx.store.get_node(str(item.get("subject_id") or "")) or {}
            obj = ctx.store.get_node(str(item.get("object_id") or "")) or {}
            subject_label = str(subject.get("label") or item.get("surface_subject") or "")
            object_label = str(obj.get("label") or item.get("surface_object") or "")
            subject_tokens, object_tokens = _tokens(subject_label), _tokens(object_label)
            searchable = subject_label + " " + object_label + " " + str(item.get("predicate", ""))
            searchable_tokens = subject_tokens | object_tokens | _tokens(item.get("predicate"))
            matched = sorted(terms & searchable_tokens)
            phrase_matches = sorted(phrase for phrase in objective_compounds if phrase and phrase in searchable.casefold())
            condition_bonus = 0.35 if item.get("conditions") else 0.0
            interpretation = item.get("relation_interpretation") or {}
            margin_bonus = min(0.5, float(interpretation.get("confidence_margin", 0.0)) / 8.0)
            score = (4.0 * len(specific_terms & searchable_tokens) + 2.5 * len(phrase_matches) +
                     0.35 * len((terms & searchable_tokens) & generic_focus_terms) + condition_bonus + margin_bonus)
            usable.append({"record": item, "subject": subject, "object": obj, "subject_label": subject_label,
                           "object_label": object_label, "matched_terms": matched, "matched_phrases": phrase_matches,
                           "score": round(score, 4), "base_score": round(score, 4)})
        objective_type = _objective_kind(question)
        experience_rows = [] if payload.get("use_experiences") is False else _all_records(ctx, "explanatory_path_experience", 3000)
        compatible_experiences = []
        for experience in experience_rows:
            data = experience.get("payload", {})
            if data.get("objective_type") != objective_type:
                continue
            old_terms = set(data.get("objective_terms", []))
            overlap = len(terms & old_terms)
            successful = data.get("outcome") in {"candidate_path", "resolved_in_scope", "verified_in_scope"}
            if not successful and overlap < 2 and _identity_label(data.get("question")) != _identity_label(question):
                continue
            old_families = set(data.get("relation_families", []))
            current_families = {item["record"].get("relation_interpretation", {}).get("selected_family") for item in usable}
            family_overlap = old_families & current_families
            if overlap < 1 and not family_overlap:
                continue
            compatible_experiences.append({"experience_id": experience["id"], "score": overlap + len(family_overlap) * 0.5,
                                           "shared_relation_families": sorted(family_overlap), "outcome": data.get("outcome"),
                                           "prior_relation_ids": data.get("relation_ids", []),
                                           "effect_class": "positive_preference" if successful else "negative_path_feedback",
                                           "epistemic_status": "experience_guidance_not_evidence"})
        # Consume the historical intent-oriented experience retriever as a
        # bounded contributor to this path search. Its matches are guidance,
        # never premises or truth evidence; only compatible path families may
        # influence the existing ranking logic below.
        intent_retrieval = {"status": "not_requested", "candidates": [], "decision_modified": False}
        if payload.get("use_experiences") is not False:
            try:
                intent_retrieval = registry.invoke("method.experience.intent_retrieve", ctx, {
                    "intent": "WHAT_DOES_THIS_RESEMBLE", "objective": question,
                    "domain": str(payload.get("domain", "unknown")), "limit": 30,
                })
                known_experiences = {row["experience_id"] for row in compatible_experiences}
                for candidate in intent_retrieval.get("candidates", []):
                    if candidate.get("record_kind") != "explanatory_path_experience" or not candidate.get("compatible"):
                        continue
                    data = candidate.get("contribution", {})
                    experience_id = candidate.get("record_id")
                    if not experience_id or experience_id in known_experiences:
                        continue
                    old_terms = set(data.get("objective_terms", []))
                    overlap = len(terms & old_terms)
                    old_families = set(data.get("relation_families", []))
                    current_families = {item["record"].get("relation_interpretation", {}).get("selected_family") for item in usable}
                    family_overlap = old_families & current_families
                    if not overlap and not family_overlap:
                        continue
                    outcome = data.get("outcome")
                    successful = outcome in {"candidate_path", "resolved_in_scope", "verified_in_scope"}
                    compatible_experiences.append({"experience_id": experience_id,
                        "score": overlap + len(family_overlap) * 0.5,
                        "shared_relation_families": sorted(family_overlap), "outcome": outcome,
                        "prior_relation_ids": data.get("relation_ids", []),
                        "effect_class": "positive_preference" if successful else "negative_path_feedback",
                        "retrieval_intent": "WHAT_DOES_THIS_RESEMBLE",
                        "epistemic_status": "experience_guidance_not_evidence"})
                    known_experiences.add(experience_id)
            except Exception as exc:
                intent_retrieval = {"status": "intent_retrieval_unavailable",
                    "error": f"{type(exc).__name__}:{str(exc)[:180]}", "candidates": [],
                    "decision_modified": False}
        compatible_experiences.sort(key=lambda item: (-item["score"], item["experience_id"]))
        successful_experiences = [item for item in compatible_experiences if item["effect_class"] == "positive_preference"]
        failed_experiences = [item for item in compatible_experiences if item["effect_class"] == "negative_path_feedback"]
        experience_family_preferences = {family for item in successful_experiences[:10] for family in item["shared_relation_families"]}
        experience_avoided_relation_ids = {str(rid) for item in failed_experiences for rid in item.get("prior_relation_ids", []) if rid}
        before_experience_order = [item["record"]["id"] for item in sorted(usable, key=lambda x: (-x["score"], x["record"].get("id", "")))[:20]]
        for item in usable:
            family = item["record"].get("relation_interpretation", {}).get("selected_family")
            if family in experience_family_preferences:
                item["score"] += 0.75
                item["experience_preference"] = family
            if str(item["record"].get("id")) in experience_avoided_relation_ids:
                item["score"] -= 0.75
                item["negative_experience_feedback"] = True
        usable.sort(key=lambda x: (-x["score"], x["record"].get("source_id", ""), x["record"].get("id", "")))
        # Collapse duplicated parser/G2 records for path ranking while keeping
        # every source-linked relation candidate as traceable support.
        deduplicated = {}
        for item in usable:
            record = item["record"]
            proposition_identity = record.get("source_proposition_id") or record.get("id")
            key = (proposition_identity, record.get("subject_id"), record.get("object_id"),
                   json.dumps(record.get("conditions", []), ensure_ascii=False, sort_keys=True))
            interpretation = record.get("relation_interpretation") or {}
            family = interpretation.get("selected_family")
            object_text = str(record.get("surface_object") or item.get("object_label") or "").casefold()
            relation_quality = (int(family not in {None, "unclassified"}),
                                int(family == "part_whole" and bool(re.search(r"\b(part|component|portion|element|member)\b", object_text))),
                                float(interpretation.get("confidence_margin", 0.0)), item["score"])
            if key not in deduplicated:
                deduplicated[key] = {**item, "relation_quality": relation_quality,
                    "record": {**record, "duplicate_evidence_ids": [record.get("id")],
                               "duplicate_source_ids": [record.get("source_id")],
                               "alternative_relation_types": [record.get("relation_type")]}}
            else:
                prior = deduplicated[key]
                merged = prior["record"]
                merged["duplicate_evidence_ids"].append(record.get("id"))
                if record.get("relation_type") not in merged["alternative_relation_types"]:
                    merged["alternative_relation_types"].append(record.get("relation_type"))
                if record.get("source_id") not in merged["duplicate_source_ids"]:
                    merged["duplicate_source_ids"].append(record.get("source_id"))
                if relation_quality > prior["relation_quality"]:
                    deduplicated[key] = {**item, "relation_quality": relation_quality,
                        "record": {**record, "duplicate_evidence_ids": merged["duplicate_evidence_ids"],
                                   "duplicate_source_ids": merged["duplicate_source_ids"],
                                   "alternative_relation_types": merged["alternative_relation_types"]}}
        usable = list(deduplicated.values())
        usable.sort(key=lambda x: (-x["score"], x["record"].get("source_id", ""), x["record"].get("id", "")))
        baseline_experience_order = [item["record"]["id"] for item in sorted(usable, key=lambda x: (-x.get("base_score", x["score"]), x["record"].get("source_id", ""), x["record"].get("id", "")))[:20]]
        after_experience_order = [item["record"]["id"] for item in usable[:20]]
        experience_contribution = {"compatible_experiences": compatible_experiences[:20], "preferences_used": sorted(experience_family_preferences),
                                   "avoided_relation_ids": sorted(experience_avoided_relation_ids),
                                   "intent_retrieval": {"status": intent_retrieval.get("status"),
                                       "candidate_count": len(intent_retrieval.get("candidates", [])),
                                       "contributions_consumed": sum(1 for item in compatible_experiences if item.get("retrieval_intent")),
                                       "truth_effect": False},
                                   "baseline_order": baseline_experience_order, "selected_order": after_experience_order,
                                   "ranking_changed": baseline_experience_order != after_experience_order,
                                   "decision_modified": False, "path_changed": False,
                                   "truth_effect": False, "outcome_replayed": False}

        # Retrieve memory before anchor selection so a relevant representation
        # can resolve an ambiguity in the problem's identity/context selection.
        memory_result = {"status": "not_requested", "records": [], "contributions": [], "decision_modified": False}
        if payload.get("use_memories", True):
            try:
                memory_result = registry.invoke("memory.cross_retrieve", ctx, {
                    "question": question, "objective": question, "domain": str(payload.get("domain", "unknown")),
                    "precision": "deep", "retrieval_limit": max(1, min(int(payload.get("memory_limit", 30)), 100)),
                    "graph_depth": max(1, min(int(payload.get("memory_depth", 3)), 8)), "persist": True,
                    "preferred_representations": ["fractal", "ars", "ard", "continuum", "symbolic", "point_cloud", "method", "path", "trajectory"],
                })
            except Exception as exc:
                memory_result = {"status": "memory_retrieval_failed", "error": f"{type(exc).__name__}:{str(exc)[:240]}", "records": [], "contributions": [], "decision_modified": False}
        memory_anchor_refs = set()
        memory_anchor_ids = set()
        for memory in memory_result.get("records", []):
            memory_record = memory.get("record", {})
            memory_anchor_refs.update(str(value) for value in memory_record.get("referenced_ids", []) if value)
            memory_payload = memory_record.get("payload", {}) if isinstance(memory_record.get("payload"), dict) else {}
            for level in memory_payload.get("levels", []) if isinstance(memory_payload.get("levels"), list) else []:
                if isinstance(level, dict) and level.get("record_id"):
                    memory_anchor_refs.add(str(level["record_id"]))

        # Build objective anchors from phrases as well as tokens. Exact label
        # occurrences can meet in the search overlay, but stored concepts are
        # never merged and such joins remain explicitly candidate alignments.
        raw_question_tokens = re.findall(r"[\w\u00c0-\u00ff]+", question.casefold())
        question_tokens = [token for token in raw_question_tokens if token not in _STOPWORDS and len(token) > 2]
        phrases = set()
        for left_index, left_token in enumerate(raw_question_tokens):
            if left_token in _STOPWORDS or len(left_token) <= 2:
                continue
            for right_index in range(left_index + 1, min(len(raw_question_tokens), left_index + 4)):
                right_token = raw_question_tokens[right_index]
                if right_token in _STOPWORDS or len(right_token) <= 2:
                    continue
                if all(token in {"the", "a", "an"} for token in raw_question_tokens[left_index + 1:right_index]):
                    phrases.add(" ".join((left_token, right_token)))
        phrases = sorted(phrases, key=lambda value: (-len(value.split()), value))
        phrase_tokens = {token for phrase in phrases for token in phrase.split()}
        endpoint_rows = []
        for item in usable:
            for role in ("subject", "object"):
                record = item[role]
                label = item[f"{role}_label"]
                tokens_for_label = _tokens(label)
                label_norm = _identity_label(label)
                phrase_hits = [phrase for phrase in phrases if label_norm in {phrase, "the " + phrase, "a " + phrase, "an " + phrase}]
                head = label_norm.split()[0] if label_norm else ""
                token_hits = sorted((set(question_tokens) - phrase_tokens) & tokens_for_label & {head})
                if not phrase_hits and not token_hits:
                    continue
                endpoint_rows.append({"id": str(record.get("id") or ""), "label": label,
                                      "domain": item["record"].get("domain"), "role": role,
                                      "phrase_hits": phrase_hits, "token_hits": token_hits,
                                      "score": 5 * len(phrase_hits) + len(token_hits),
                                      "memory_referenced": str(record.get("id") or "") in memory_anchor_refs})
        # Ground exact query phrases against the concept registry even when the
        # concept has no classified incident relation. This exposes the real
        # missing edge instead of substituting a descriptive fragment.
        for concept in _all_records(ctx, "concept", min(limit, 10000)):
            label = str(concept.get("label") or "")
            label_norm = _identity_label(label)
            phrase_hits = [phrase for phrase in phrases if label_norm in {phrase, "the " + phrase, "a " + phrase, "an " + phrase}]
            head = label_norm.split()[0] if label_norm else ""
            token_hits = sorted((set(question_tokens) - phrase_tokens) & _tokens(label) & {head})
            if phrase_hits or token_hits:
                endpoint_rows.append({"id": str(concept.get("id") or ""), "label": label,
                    "domain": concept.get("domain"), "role": "concept_registry", "phrase_hits": phrase_hits,
                    "token_hits": token_hits, "score": 5 * len(phrase_hits) + len(token_hits),
                    "registered_concept": True, "memory_referenced": str(concept.get("id") or "") in memory_anchor_refs})
        # Group only exact normalized labels within compatible/unspecified domains.
        endpoint_groups = {}
        token_position = {token: index for index, token in enumerate(question_tokens)}
        for endpoint in endpoint_rows:
            if not endpoint["id"]:
                continue
            domain = str(endpoint.get("domain") or "").casefold()
            group_key = _identity_label(endpoint["label"]) + "|" + domain
            group = endpoint_groups.setdefault(group_key, {"key": group_key, "label": endpoint["label"],
                "domain": endpoint.get("domain"), "ids": set(), "score": 0, "phrase_hits": set(), "token_hits": set()})
            group["ids"].add(endpoint["id"])
            group["score"] = max(group["score"], endpoint["score"])
            group["phrase_hits"].update(endpoint["phrase_hits"])
            group["token_hits"].update(endpoint["token_hits"])
            group["memory_referenced_ids"] = group.get("memory_referenced_ids", set())
            if endpoint.get("memory_referenced"):
                group["memory_referenced_ids"].add(endpoint["id"])
                group["memory_score"] = 1.0
            else:
                group.setdefault("memory_score", 0.0)
        for group in endpoint_groups.values():
            positions = [token_position[token] for token in group["token_hits"] if token in token_position]
            group["question_position"] = min(positions, default=len(question_tokens))
        baseline_groups = sorted(endpoint_groups.values(), key=lambda row: (row["question_position"], -row["score"], row["label"].casefold(), row["key"]))
        ordered_groups = sorted(endpoint_groups.values(), key=lambda row: (row["question_position"], -(row["score"] + row["memory_score"]), row["label"].casefold(), row["key"]))
        anchors = {"candidates": [{**row, "ids": sorted(row["ids"]), "phrase_hits": sorted(row["phrase_hits"]),
                                   "token_hits": sorted(row["token_hits"]), "identity_status": "exact_label_occurrence_group_candidate"}
                                  for row in ordered_groups[:20]], "identity_merge_performed": False}
        # Prefer phrase anchors (e.g. "water cycle") and then distinct token
        # anchors. At most two are needed for a relation question; other query
        # types keep one focal anchor and expose their requested relation.
        def choose_anchor_groups(group_rows):
            chosen = []
            for group in group_rows:
                if group["score"] <= 0:
                    continue
                if any(group["key"] == prior["key"] for prior in chosen):
                    continue
                if chosen:
                    used_tokens = set().union(*(set(x["token_hits"]) for x in chosen))
                    used_phrases = set().union(*(set(x["phrase_hits"]) for x in chosen))
                    if not (set(group["token_hits"]) - used_tokens or set(group["phrase_hits"]) - used_phrases):
                        continue
                chosen.append(group)
                if len(chosen) >= (2 if objective_type in {"relation", "compare"} else 1):
                    break
            return chosen
        baseline_chosen_groups = choose_anchor_groups(baseline_groups)
        chosen_groups = choose_anchor_groups(ordered_groups)
        for group in chosen_groups:
            if group.get("memory_referenced_ids"):
                memory_anchor_ids.update(group["memory_referenced_ids"])
        memory_anchor_bias = {"status": "examined", "baseline_anchor_keys": [item["key"] for item in baseline_chosen_groups],
            "selected_anchor_keys": [item["key"] for item in chosen_groups],
            "memory_referenced_anchor_ids": sorted(memory_anchor_ids),
            "decision_modified": [item["key"] for item in baseline_chosen_groups] != [item["key"] for item in chosen_groups]}
        def _memory_references(memory):
            record = memory.get("record", {}) or {}
            refs = {str(value) for value in record.get("referenced_ids", []) if value}
            data = record.get("payload", {}) if isinstance(record.get("payload"), dict) else {}
            for level in data.get("levels", []) if isinstance(data.get("levels"), list) else []:
                if isinstance(level, dict) and level.get("record_id"):
                    refs.add(str(level["record_id"]))
            return refs
        memory_anchor_bias["contributing_memory_ids"] = sorted(memory.get("id") for memory in memory_result.get("records", [])
            if memory_anchor_ids & _memory_references(memory))
        memory_result["anchor_selection"] = memory_anchor_bias
        start_group = chosen_groups[0] if chosen_groups else None
        target_groups = chosen_groups[1:] if len(chosen_groups) > 1 else []
        start_ids = set(start_group["ids"]) if start_group else set()
        target_ids = set().union(*(set(group["ids"]) for group in target_groups)) if target_groups else set()

        # A cross-source path is allowed when each source-linked edge is itself
        # compatible; provenance independence remains separate from composition.
        # Search is bidirectional over directed edges, with no inverse relation
        # inferred and with configurable technical depth/visit budgets.
        by_subject = defaultdict(list)
        by_object = defaultdict(list)
        identity_meta = {}
        label_domains = defaultdict(set)
        for candidate in usable:
            domain = str(candidate["record"].get("domain") or "").casefold()
            for role, key in (("subject", "subject_id"), ("object", "object_id")):
                node_id = str(candidate["record"].get(key) or "")
                label = candidate[f"{role}_label"]
                norm = _identity_label(label)
                if not node_id or not norm:
                    continue
                identity_meta[node_id] = {"label": label, "normalized": norm, "domain": domain}
                if domain:
                    label_domains[norm].add(domain)
        alias_key_by_id = {}
        for node_id, meta in identity_meta.items():
            domains = label_domains.get(meta["normalized"], set())
            alias_key_by_id[node_id] = (meta["normalized"] + "|" + meta["domain"] if len(domains) > 1 and meta["domain"]
                                        else meta["normalized"] + ("|unknown" if len(domains) > 1 else ""))
        start_search_keys = {alias_key_by_id.get(node_id, node_id) for node_id in start_ids}
        target_search_keys = {alias_key_by_id.get(node_id, node_id) for node_id in target_ids}
        identity_alias_candidates = []
        for candidate in usable:
            record = candidate["record"]
            sid, oid = str(record.get("subject_id") or ""), str(record.get("object_id") or "")
            if sid and oid:
                search_sid = alias_key_by_id.get(sid, sid)
                search_oid = alias_key_by_id.get(oid, oid)
                candidate["search_subject_key"] = search_sid
                candidate["search_object_key"] = search_oid
                by_subject[search_sid].append(candidate)
                by_object[search_oid].append(candidate)
        alias_members = defaultdict(set)
        for node_id, alias_key in alias_key_by_id.items():
            alias_members[alias_key].add(node_id)
        identity_alias_candidates = [{"alias_key": key, "stored_occurrence_ids": sorted(ids),
            "labels": sorted({identity_meta[node_id]["label"] for node_id in ids}),
            "status": "exact_label_occurrence_alignment_candidate", "identity_merge_performed": False}
            for key, ids in sorted(alias_members.items()) if len(ids) > 1]
        max_depth = max(1, min(int(payload.get("max_depth", 12)), 100))
        visit_budget = max(1, min(int(payload.get("visit_budget", 5000)), 100000))
        found_path = None
        search_status = "missing_anchor"
        search_frontier = []
        visited_count = 0
        if start_search_keys and target_search_keys:
            left_paths = {node: [] for node in sorted(start_search_keys)}
            right_paths = {node: [] for node in sorted(target_search_keys)}
            left_seen, right_seen = set(left_paths), set(right_paths)
            left_frontier, right_frontier = list(left_paths), list(right_paths)
            visits = 0
            while left_frontier and right_frontier and visits < visit_budget:
                expand_left = len(left_frontier) <= len(right_frontier)
                frontier = left_frontier if expand_left else right_frontier
                adjacency = by_subject if expand_left else by_object
                own_seen = left_seen if expand_left else right_seen
                other_seen = right_seen if expand_left else left_seen
                own_paths = left_paths if expand_left else right_paths
                next_frontier = []
                for node_id in frontier:
                    base_path = own_paths[node_id]
                    if len(base_path) >= max_depth:
                        continue
                    for candidate in adjacency.get(node_id, []):
                        edge = candidate["record"]
                        next_id = str(candidate.get("search_object_key") if expand_left else candidate.get("search_subject_key") or "")
                        if not next_id or next_id in own_seen:
                            continue
                        path_here = [*base_path, candidate] if expand_left else [candidate, *base_path]
                        own_seen.add(next_id)
                        own_paths[next_id] = path_here
                        visits += 1
                        if next_id in other_seen:
                            found_path = [*left_paths[next_id], *right_paths[next_id]]
                            search_status = "connected_bidirectional"
                            break
                        next_frontier.append(next_id)
                        if visits >= visit_budget:
                            break
                    if found_path or visits >= visit_budget:
                        break
                if found_path:
                    break
                if expand_left:
                    left_frontier = next_frontier
                else:
                    right_frontier = next_frontier
            visited_count = visits
            if not found_path:
                search_status = "budget_interrupted" if visits >= visit_budget else "disconnected_within_examined_graph"
                search_frontier = [{"side": "available_knowledge", "endpoint_id": node, "relation_ids": [e["record"].get("id") for e in left_paths[node]]}
                                   for node in sorted(left_seen) if left_paths.get(node)]
                search_frontier += [{"side": "required_result", "endpoint_id": node, "relation_ids": [e["record"].get("id") for e in right_paths[node]]}
                                    for node in sorted(right_seen) if right_paths.get(node)]

        # Only path edges, or useful evidence adjacent to an anchor when no path
        # exists. Never pad a failed search with unrelated top-ranked records.
        if found_path is not None:
            selected = found_path
        elif start_ids:
            adjacent_ids = start_ids if target_groups else start_ids | target_ids
            selected = [item for item in usable if str(item["record"].get("subject_id") or "") in adjacent_ids or str(item["record"].get("object_id") or "") in adjacent_ids]
            selected.sort(key=lambda item: (-item["score"], item["record"].get("source_id", ""), item["record"].get("id", "")))
            selected = selected[:max(1, min(int(payload.get("max_relations", 12)), 50))]
        else:
            selected = []
        alternate_definition_candidate_ids = []
        if found_path is None and objective_type == "define" and start_group:
            definition_candidates = [item for item in selected
                if str(item["record"].get("subject_id") or "") in start_ids and
                item["record"].get("relation_type") in {"classification_relation_candidate", "identity_relation_candidate"}]
            if definition_candidates:
                definition_candidates.sort(key=lambda item: (-item["score"], item["record"].get("source_id", ""), item["record"].get("id", "")))
                selected = [definition_candidates[0]]
                alternate_definition_candidate_ids = [item["record"].get("id") for item in definition_candidates[1:]]
                found_path = selected
                search_status = "direct_definition_candidate"
        compositions = []
        for left, right in zip(selected, selected[1:]):
            compositions.append(_relation_composition(left["record"], right["record"]))
        inferred = []
        for index, composition in enumerate(compositions):
            if composition.get("compatible") and composition.get("conclusion_status") == "candidate_inference":
                left, right = selected[index]["record"], selected[index + 1]["record"]
                inferred.append({"rule": composition["rule"], "premise_ids": [left["id"], right["id"]],
                                 "subject_id": left.get("subject_id"), "object_id": right.get("object_id"),
                                 "conditions": composition.get("conditions", []), "status": "candidate_inference",
                                 "verification": "structural argument continuity only; domain truth not independently verified"})

        # Compare the selected path with the same candidate graph ordered by its
        # pre-experience scores. This reports decision influence only when the
        # final relation IDs actually differ; truth status is unchanged.
        baseline_path_ids = []
        if start_search_keys and target_search_keys:
            baseline_edges = []
            for item in sorted(usable, key=lambda row: (-row.get("base_score", row["score"]), row["record"].get("id", ""))):
                record = item["record"]
                baseline_edges.append({**record,
                    "subject_id": alias_key_by_id.get(str(record.get("subject_id") or ""), str(record.get("subject_id") or "")),
                    "object_id": alias_key_by_id.get(str(record.get("object_id") or ""), str(record.get("object_id") or ""))})
            baseline_search = _search_relation_path(baseline_edges, start_search_keys, target_search_keys,
                max_depth=max_depth, visit_budget=visit_budget)
            baseline_path_ids = [edge.get("id") for edge in (baseline_search.get("path") or [])]
        elif objective_type == "define" and start_ids:
            baseline_definition = sorted([item for item in usable
                if str(item["record"].get("subject_id") or "") in start_ids and
                item["record"].get("relation_type") in {"classification_relation_candidate", "identity_relation_candidate"}],
                key=lambda item: (-item.get("base_score", item["score"]), item["record"].get("id", "")))
            baseline_path_ids = [baseline_definition[0]["record"].get("id")] if baseline_definition else []
        elif start_ids:
            baseline_partial = [item for item in usable
                if str(item["record"].get("subject_id") or "") in start_ids]
            baseline_partial.sort(key=lambda item: (-item.get("base_score", item["score"]), item["record"].get("id", "")))
            baseline_path_ids = [item["record"].get("id") for item in baseline_partial[:max(1, min(int(payload.get("max_relations", 12)), 50))]]
        current_path_ids = [item["record"].get("id") for item in selected]
        path_changed_by_experience = bool(compatible_experiences) and current_path_ids != baseline_path_ids
        experience_contribution.update({"baseline_path_relation_ids": baseline_path_ids,
            "selected_path_relation_ids": current_path_ids, "path_changed": path_changed_by_experience,
            "decision_modified": path_changed_by_experience,
            "status": "DECISION_MODIFIED" if path_changed_by_experience else "EXPERIENCE_RETRIEVED" if compatible_experiences else "NO_COMPATIBLE_EXPERIENCE",
            "truth_effect": False, "outcome_replayed": False})

        memory_expanded_ids = set()
        anchor_bias_memory_ids = set(memory_anchor_bias.get("contributing_memory_ids", [])) if memory_anchor_bias.get("decision_modified") else set()
        if payload.get("use_memories", True) and memory_result.get("status") != "memory_retrieval_failed":
            try:
                before_ids = {item["record"]["id"] for item in selected}
                related_ids = {str(value) for item in memory_result.get("records", [])
                               for value in [item.get("id"), *item.get("record", {}).get("referenced_ids", []), *item.get("record", {}).get("provenance_ids", [])] if value}
                # Memory references can reopen graph edges that lexical screening
                # left out. This is a query expansion, not new evidence: the
                # selected source-linked edge remains explicitly identified.
                if not found_path and start_ids and target_ids:
                    memory_edge_ids = set()
                    for memory in memory_result.get("records", []):
                        mem_record = memory.get("record", {})
                        mem_payload = mem_record.get("payload", {}) if isinstance(mem_record.get("payload"), dict) else {}
                        memory_edge_ids.update(str(value) for value in mem_record.get("referenced_ids", []) if value)
                        for level in mem_payload.get("levels", []) if isinstance(mem_payload.get("levels"), list) else []:
                            if isinstance(level, dict) and level.get("record_id"):
                                memory_edge_ids.add(str(level["record_id"]))
                    known = {item["record"].get("id") for item in usable}
                    expanded = list(usable)
                    for item in records:
                        if item.get("id") in known or item.get("relation_type", "").startswith("unclassified"):
                            continue
                        if not ({str(item.get("id")), str(item.get("source_proposition_id")),
                                 str(item.get("subject_id")), str(item.get("object_id"))} & memory_edge_ids):
                            continue
                        subject = ctx.store.get_node(str(item.get("subject_id") or "")) or {}
                        obj = ctx.store.get_node(str(item.get("object_id") or "")) or {}
                        expanded.append({"record": item, "subject": subject, "object": obj,
                                         "subject_label": str(subject.get("label") or item.get("surface_subject") or ""),
                                         "object_label": str(obj.get("label") or item.get("surface_object") or ""),
                                         "matched_terms": [], "matched_phrases": [], "score": 0.1,
                                         "selected_by_memory_reference": True})
                    if len(expanded) > len(usable):
                        expanded_edges = []
                        for item in expanded:
                            record = item["record"]
                            sid, oid = str(record.get("subject_id") or ""), str(record.get("object_id") or "")
                            sid_key = alias_key_by_id.get(sid) or _identity_label(item.get("subject_label")) or sid
                            oid_key = alias_key_by_id.get(oid) or _identity_label(item.get("object_label")) or oid
                            expanded_edges.append({**record, "subject_id": sid_key, "object_id": oid_key})
                        memory_search = _search_relation_path(expanded_edges, start_search_keys, target_search_keys,
                            max_depth=max_depth, visit_budget=visit_budget)
                        visited_count += int(memory_search.get("visited", 0))
                        if memory_search.get("path") is not None:
                            by_id = {item["record"].get("id"): item for item in expanded}
                            found_path = [by_id[edge.get("id")] for edge in memory_search["path"] if edge.get("id") in by_id]
                            selected = found_path
                            memory_expanded_ids = {item["record"].get("id") for item in found_path if item.get("selected_by_memory_reference")}
                            search_status = "connected_after_memory_reference_expansion"
                            search_frontier = []
                contribution_rows = []
                for memory in memory_result.get("records", []):
                    record = memory.get("record", {})
                    kind = memory.get("graph_kind", "")
                    payload_data = record.get("payload", {}) if isinstance(record.get("payload"), dict) else {}
                    refs = _memory_references(memory)
                    used_fields = []
                    selected_relation_ids = {str(candidate["record"].get("id")) for candidate in selected}
                    relevant_refs = refs & (set(start_ids) | set(target_ids) | selected_relation_ids | memory_expanded_ids)
                    if relevant_refs:
                        used_fields.append({"field": "referenced_ids", "value": sorted(relevant_refs),
                                            "use": "identity or relation references used to target the graph search"})
                    if kind == "FractalStructure":
                        levels = payload_data.get("levels", [])
                        levels = [level for level in levels if isinstance(level, dict) and
                                  (str(level.get("record_id") or "") in start_ids | target_ids or
                                   bool(terms & _tokens(level)))] if isinstance(levels, list) else []
                        if levels:
                            used_fields.append({"field": "payload.levels", "value": levels[:8], "use": "objective-matched multiscale records"})
                    elif kind == "ARSRepresentation":
                        for field in ("symbol_ids", "meanings", "notations", "structures", "transformations"):
                            value = payload_data.get(field)
                            if value and (bool(terms & _tokens(value)) or bool(refs & (start_ids | target_ids))):
                                used_fields.append({"field": f"payload.{field}", "value": value if isinstance(value, (str, int, float)) else list(value)[:8] if isinstance(value, list) else value, "use": "objective-matched symbolic representation candidate"})
                    elif kind == "ARDState":
                        for field in ("state", "conditions", "context", "interpretation", "transformations"):
                            value = payload_data.get(field)
                            if value and (bool(terms & _tokens(value)) or bool(refs & (start_ids | target_ids))):
                                used_fields.append({"field": f"payload.{field}", "value": value if isinstance(value, (str, int, float)) else list(value)[:8] if isinstance(value, list) else value, "use": "objective-matched dynamic state candidate"})
                    elif kind == "ContinuumTransition":
                        for field in ("from_id", "to_id", "reason", "branch_id"):
                            if payload_data.get(field) and (str(payload_data[field]) in start_ids | target_ids or bool(terms & _tokens(payload_data[field]))):
                                used_fields.append({"field": f"payload.{field}", "value": payload_data[field], "use": "objective-matched prior reasoning transition"})
                    elif kind == "PointCloudRecord":
                        if payload_data.get("coordinates") and payload_data.get("dimensions") and (record.get("context", {}).get("domain") in {None, payload.get("domain")} or bool(refs & (start_ids | target_ids))):
                            used_fields.append({"field": "payload.coordinates+dimensions", "value": {"coordinates": payload_data["coordinates"], "dimensions": payload_data["dimensions"], "space_id": payload_data.get("space_id")}, "use": "quantitative data only when objective and reference frame match"})
                    elif kind == "PointCloudComparisonV029":
                        deltas = payload_data.get("deltas", record.get("deltas", {}))
                        matched_axes = {axis: delta for axis, delta in deltas.items() if axis.casefold() in terms}
                        comparison_refs = {str(record.get("left_point_id") or ""), str(record.get("right_point_id") or "")}
                        objective_matches = bool(matched_axes) or bool(refs & (start_ids | target_ids | comparison_refs))
                        if objective_matches and deltas:
                            used_fields.append({"field": "payload.deltas", "value": matched_axes or deltas,
                                                "use": "computed persisted measurement deltas; no temporal or causal interpretation"})
                    elif kind in {"SymbolInterpretation", "SymbolRecord"}:
                        matching_payload = {key: value for key, value in payload_data.items() if terms & _tokens(value)}
                        if matching_payload:
                            used_fields.append({"field": "payload", "value": matching_payload, "use": "objective-matched notation/meaning candidate"})
                    token_match = bool(terms & _tokens(record.get("label", "")))
                    id_match = bool(refs & (set(start_ids) | set(target_ids) | {str(candidate["record"].get("source_proposition_id")) for candidate in selected}))
                    typed_measure_match = kind == "PointCloudComparisonV029" and any(
                        field.get("field") == "payload.deltas" and bool(field.get("value")) for field in used_fields)
                    compatible = token_match or id_match or bool(relevant_refs) or typed_measure_match
                    if compatible and used_fields:
                        consumed_ids = {candidate["record"].get("id") for candidate in selected}
                        referenced_path_ids = refs & consumed_ids
                        consumed_node_ids = refs & {str(value) for candidate in selected
                            for value in (candidate["record"].get("subject_id"), candidate["record"].get("object_id")) if value}
                        consumed = bool(referenced_path_ids or consumed_node_ids or refs & memory_expanded_ids)
                        decision_modified = bool(refs & memory_expanded_ids) or str(memory.get("id")) in anchor_bias_memory_ids
                        contribution_rows.append({"memory_id": memory.get("id"), "memory_type": kind, "information_extracted": used_fields,
                                                  "left_point_id": record.get("left_point_id") if kind == "PointCloudComparisonV029" else None,
                                                  "right_point_id": record.get("right_point_id") if kind == "PointCloudComparisonV029" else None,
                                                  "comparison_id": record.get("id") if kind == "PointCloudComparisonV029" else None,
                                                  "consumer": "explanatory_path_builder", "compatibility": "candidate_compatible_by_identity_or_context",
                                                  "compatible": True, "new_information": bool(id_match),
                                                  "status": "CONTRIBUTION_CONSUMED" if consumed else "CONTRIBUTION_EXTRACTED",
                                                  "consumed_relation_ids": sorted(referenced_path_ids), "consumed_endpoint_ids": sorted(consumed_node_ids),
                                                  "decision_modified": decision_modified,
                                                  "decision_effect": "reopened and selected a relation from a memory reference" if decision_modified else "referenced context was consumed; no independent selection change established",
                                                  "epistemic_status": record.get("epistemic_status", "candidate"),
                                                  "provenance_ids": record.get("provenance_ids", [])})
                memory_result["contributions"] = contribution_rows
                memory_result["decision_modified"] = memory_anchor_bias["decision_modified"] or any(item["decision_modified"] for item in contribution_rows)
                memory_result["usable_information_count"] = sum(len(item["information_extracted"]) for item in contribution_rows)
                memory_result["new_relations_referenced"] = sorted(rid for rid in related_ids if rid in {item["record"]["id"] for item in usable} - before_ids)
                memory_result["consumer_effect"] = "memory reference expansion can reopen typed G2 edges; memory payloads are not promoted to scientific premises"
                memory_result["retrieved_record_refs"] = [{"id": item.get("id"), "kind": item.get("graph_kind"), "status": "MEMORY_RETRIEVED"} for item in memory_result.get("records", [])]
                memory_result.pop("records", None)
            except Exception as exc:
                memory_result = {"status": "memory_retrieval_failed", "error": f"{type(exc).__name__}:{str(exc)[:240]}", "records": [], "contributions": [], "decision_modified": False}

        # Memory expansion can change the selected edge chain; recompute every
        # composition from the final ordered path so traces and answers agree.
        compositions = [_relation_composition(left["record"], right["record"])
                        for left, right in zip(selected, selected[1:])]
        inferred = []
        for index, composition in enumerate(compositions):
            if composition.get("compatible") and composition.get("conclusion_status") == "candidate_inference":
                left, right = selected[index]["record"], selected[index + 1]["record"]
                inferred.append({"rule": composition["rule"], "premise_ids": [left["id"], right["id"]],
                                 "subject_id": left.get("subject_id"), "object_id": right.get("object_id"),
                                 "conditions": composition.get("conditions", []), "status": "candidate_inference",
                                 "verification": "structural argument continuity only; domain truth not independently verified"})

        structure_result = registry.invoke("semantic.g2_to_g3", ctx, {
            "objective": question, "label": f"Model for: {question[:140]}", "candidate_limit": min(limit, 1000),
            "max_relations": max(1, min(int(payload.get("model_relation_limit", 60)), 200)), "source_id": payload.get("source_id", ""),
        })
        if found_path is not None:
            missing_dependencies = []
            dependency_details = []
        elif not start_group:
            missing_dependencies = ["No stored G2 endpoint matched the objective terms; concept identity/mention grounding is the unresolved dependency."]
            dependency_details = [{"type": "objective_anchor", "status": "missing", "objective_terms": question_tokens}]
        elif not target_groups:
            missing_dependencies = [f"No second objective anchor was identified beyond '{start_group['label']}'; the requested relation target or output type is under-specified in stored G2 knowledge."]
            dependency_details = [{"type": "objective_target", "status": "missing", "available_anchor": start_group["label"], "available_ids": sorted(start_ids)}]
        else:
            source_label = start_group["label"]
            target_labels = [group["label"] for group in target_groups]
            target_incident = sum(1 for item in usable if str(item["record"].get("subject_id") or "") in target_ids or
                                  str(item["record"].get("object_id") or "") in target_ids)
            state_text = "search budget reached" if search_status == "budget_interrupted" else "no compatible directed relation chain found in classified G2 records"
            if not target_incident:
                state_text += "; the grounded target concept has no classified incident relation in this candidate graph"
            missing_dependencies = [f"Missing relation dependency from '{source_label}' to {' / '.join(target_labels)}: {state_text}; {visited_count} edge expansions examined."]
            dependency_details = [{"type": "relation_chain", "status": search_status, "from_anchor_ids": sorted(start_ids),
                                  "from_anchor": source_label, "to_anchor_ids": sorted(target_ids), "to_anchors": target_labels,
                                  "target_classified_incident_relation_count": target_incident,
                                  "examined_edge_expansions": visited_count, "partial_frontier": search_frontier,
                                  "candidate_relations_near_anchors": [item["record"].get("id") for item in selected]}]
        identity_junctions = []
        for left, right in zip(selected, selected[1:]):
            left_id, right_id = str(left["record"].get("object_id") or ""), str(right["record"].get("subject_id") or "")
            if left_id and right_id and left_id != right_id:
                left_meta, right_meta = identity_meta.get(left_id, {}), identity_meta.get(right_id, {})
                if left_meta.get("normalized") and left_meta.get("normalized") == right_meta.get("normalized"):
                    identity_junctions.append({"left_occurrence_id": left_id, "right_occurrence_id": right_id,
                        "label": left_meta.get("label"), "status": "exact_label_occurrence_alignment_candidate",
                        "identity_merge_performed": False, "domain_compatibility": "checked_by_search_alias_scope"})
        if found_path is not None and found_path:
            if identity_junctions:
                missing_dependencies.append("The path crosses exact-label occurrence alignments whose conceptual identity has not been independently resolved.")
                dependency_details.append({"type": "identity_resolution", "status": "candidate_alignment_only", "junctions": identity_junctions})
            unlicensed = [{"left_relation_id": selected[index]["record"].get("id"),
                           "right_relation_id": selected[index + 1]["record"].get("id"),
                           "reason": composition.get("reason", "composition_not_licensed")}
                          for index, composition in enumerate(compositions) if not composition.get("compatible")]
            if unlicensed:
                missing_dependencies.append("The connected relation sequence lacks a registered composition rule for one or more adjacent relation pairs.")
                dependency_details.append({"type": "relation_composition", "status": "unlicensed", "pairs": unlicensed})
        semantic_closure = check_path_closure(
            [item["record"] for item in selected], goal_satisfied=bool(found_path),
            missing_dependencies=missing_dependencies, has_identity=lambda ident: ctx.store.get_node(ident) is not None)
        path_closed = semantic_closure["status"] == "RESOLVED_IN_SCOPE"
        meaning_flows = []
        for selected_item in selected:
            relation = selected_item["record"]
            flow_id = stable_identifier("uwg.v029.ordered-meaning-flow", relation.get("id"),
                                        (relation.get("relation_interpretation") or {}).get("selected_family"))
            flow_record = flow_from_relation(relation, flow_id=flow_id).to_record()
            flow_record.update({"source_proposition_id": relation.get("source_proposition_id"),
                                "source_locator": relation.get("source_locator"),
                                "domain": relation.get("domain"),
                                "context": {"adapter": "historical_ordered_meaning_flow",
                                            "path_id": stable_identifier("uwg.v029.path-ref", question,
                                                                          [x["record"].get("id") for x in selected]),
                                            "causal_proof_inferred": False}})
            ctx.store.put_node(flow_record, "OrderedMeaningFlow")
            meaning_flows.append(flow_record)
        path = {
            "id": stable_identifier("uwg.v027.explanatory-path", question, [item["record"].get("id") for item in selected]),
            "record_type": "explanatory_path_candidate", "question": question, "objective": question,
            "objective_type": objective_type, "selection_origin": "native_graph_search_and_relation_expansion",
            "anchors": anchors, "identity_alias_candidates": identity_alias_candidates,
            "identity_junctions": identity_junctions,
            "alternate_definition_candidate_ids": alternate_definition_candidate_ids,
            "target_frontier_relation_ids": sorted({item["record"].get("id") for item in usable if target_groups and
                (str(item["record"].get("subject_id") or "") in target_ids or str(item["record"].get("object_id") or "") in target_ids)}),
            "status": "CANDIDATE_PATH" if path_closed else "PARTIAL_PATH" if selected or found_path is not None else "BLOCKED",
            "path_found_between_anchors": bool(found_path), "path_closed_in_scope": path_closed,
            "semantic_closure": semantic_closure,
            "steps": [{"index": index + 1, "relation_id": item["record"]["id"], "proposition_id": item["record"].get("source_proposition_id"),
                       "subject_id": item["record"].get("subject_id"), "subject": item["subject_label"],
                       "relation_type": item["record"].get("relation_type"), "predicate": item["record"].get("predicate"),
                       "object_id": item["record"].get("object_id"), "object": item["object_label"],
                       "conditions": item["record"].get("conditions", []), "polarity": item["record"].get("polarity"),
                       "modality": item["record"].get("modality"), "domain": item["record"].get("domain"),
                       "source_id": item["record"].get("source_id"), "source_locator": item["record"].get("source_locator"),
                       "epistemic_status": item["record"].get("epistemic_status"), "selection_score": item["score"],
                       "selection_basis": {"tokens": item["matched_terms"], "phrases": item.get("matched_phrases", [])},
                       "duplicate_support_ids": item["record"].get("duplicate_evidence_ids", []),
                       "duplicate_source_ids": item["record"].get("duplicate_source_ids", []),
                       "memory_reference_expansion": bool(item.get("selected_by_memory_reference")),
                       "meaning_flow_id": meaning_flows[index]["id"],
                       "meaning_flow_family": meaning_flows[index]["family"],
                       "meaning_flow_epistemic_status": meaning_flows[index]["epistemic_status"]} for index, item in enumerate(selected)],
            "meaning_flow_ids": [item["id"] for item in meaning_flows],
            "compositions": compositions, "inferences": inferred,
            "inference_performed": bool(inferred),
            "g3_construction": structure_result,
            "memory_activation": memory_result,
            "memory_context_contributions": memory_result.get("contributions", []),
            "experience_reuse": experience_contribution,
            "missing_dependencies": missing_dependencies, "dependency_details": dependency_details,
            "search_status": search_status, "search_budget": {"max_depth": max_depth, "visit_budget": visit_budget,
                "visited_edge_expansions": visited_count, "resumable_frontier": search_frontier},
            "contradictions": [], "provenance_ids": sorted({item["record"].get("source_id") for item in selected if item["record"].get("source_id")}),
            "epistemic_status": "candidate_explanatory_path", "scientific_validation": "not_independently_evaluated",
        }
        ctx.store.put_node(path, "explanatory_path_candidate")
        ctx.store.save_event("reasoning.explanatory_path_built", {"path_id": path["id"], "question": question, "status": path["status"], "step_count": len(path["steps"]), "inference_performed": path["inference_performed"], "memory_contribution_count": len(memory_result.get("contributions", []))})
        return path

    registry.register(CapabilityDescriptor(name="reasoning.explanatory_path.build", version="0.27", description="Select source-linked relations from an objective, construct candidate paths, test licensed compositions and persist their conditions and gaps", inputs=["question", "domain", "source_id", "use_memories"], outputs=["explanatory path candidate with selections, conditions, compositions, memory contributions and gaps"]), build_explanatory_path)

    def type_registry(ctx, payload):
        from .native_memory import KINDS
        aliases = {"fractal_structure": "FractalStructure", "FractalStructure": "FractalStructure",
                   "ars_representation": "ARSRepresentation", "ARSRepresentation": "ARSRepresentation",
                   "ard_state": "ARDState", "ARDState": "ARDState",
                   "continuum_transition": "ContinuumTransition", "ContinuumTransition": "ContinuumTransition",
                   "point_cloud": "PointCloudRecord", "PointCloudRecord": "PointCloudRecord",
                   "symbolic_representation": "ARSRepresentation"}
        observed = {kind: ctx.store.db.execute("SELECT count(*) FROM nodes WHERE kind=?", (kind,)).fetchone()[0] for kind in KINDS.values()}
        result = {"status": "canonical_type_adapters_ready", "registry_source": "worldgraph.native_memory.KINDS",
                  "categories": dict(KINDS), "historical_aliases": aliases, "observed_counts": observed,
                  "historical_ids_preserved": True, "destructive_renaming": False,
                  "unmapped_observed_types": sorted({row[0] for row in ctx.store.db.execute("SELECT DISTINCT kind FROM nodes") if row[0] not in KINDS.values()}),
                  "epistemic_limit": "type presence and count do not establish semantic contribution"}
        ctx.store.save_event("memory.type_registry.inspected", {"observed_counts": observed, "adapter_count": len(aliases)})
        return result

    registry.register(CapabilityDescriptor(name="memory.type_registry.v027", version="0.27", description="Report the existing canonical native-memory type registry and adapt historical type labels without rewriting stored IDs", inputs=[], outputs=["canonical memory type map, aliases, and actual persisted counts"]), type_registry)

    def solve_question(ctx, payload):
        question = str(payload.get("question") or payload.get("objective") or "").strip()
        if not question:
            raise ValueError("question or objective is required")
        problem_id = str(payload.get("problem_id") or stable_identifier("uwg.v027.problem", question, payload.get("source_id", "")))
        prior = ctx.store.get_node(problem_id)
        attempts = list((prior or {}).get("attempts", []))
        attempt = {"index": len(attempts) + 1, "question": question, "started_at": utc_now(), "source_id": payload.get("source_id"),
                  "state": "RESOLVING", "path_id": None, "acquisition_campaign_id": None}
        path = build_explanatory_path(ctx, {**payload, "question": question})
        gaps = []
        if path.get("missing_dependencies"):
            gap_ids = []
            for description in path["missing_dependencies"]:
                gap_id = stable_identifier("uwg.v027.knowledge-gap", problem_id, description)
                gap = {"id": gap_id, "label": description[:180], "record_type": "knowledge_gap", "objective": question,
                       "gap_type": "missing_explanatory_relation", "description": description, "required_for": problem_id,
                       "available_record_ids": [step.get("relation_id") for step in path.get("steps", [])],
                       "resolution_conditions": ["Search internal graph first", "Acquire only from explicitly authorized and license-checked sources", "Rebuild the same problem after new propositions are constructed"],
                       "state": "OPEN", "epistemic_status": "candidate", "provenance_ids": path.get("provenance_ids", [])}
                ctx.store.put_node(gap, "knowledge_gap")
                gaps.append(gap); gap_ids.append(gap_id)
            attempt["gap_ids"] = gap_ids
        acquisition = {"performed": False, "status": "not_requested", "source_body_persisted": False}
        items = payload.get("acquisition_items")
        if path.get("missing_dependencies") and payload.get("allow_acquisition") is True and isinstance(items, list) and items:
            campaign_id = str(payload.get("campaign_id") or stable_identifier("uwg.v027.acquisition", problem_id, len(attempts) + 1))
            created = registry.invoke("scientific_campaign.create", ctx, {"campaign_id": campaign_id, "items": items})
            run = registry.invoke("scientific_campaign.run", ctx, {"campaign_id": campaign_id, "limit": max(1, min(len(items), 30)), "max_characters": int(payload.get("max_characters", 120000))})
            acquisition = {"performed": True, "campaign": created, "result": run, "source_body_persisted": False,
                           "item_count": len(items), "reuse_same_problem_id": True}
            for job in run.get("results", []):
                if job.get("source_id"):
                    registry.invoke("semantic.g1_to_g2", ctx, {"source_id": job["source_id"]})
            path = build_explanatory_path(ctx, {**payload, "question": question})
            attempt["acquisition_campaign_id"] = campaign_id
            attempt["gap_recheck"] = {"previously_open": True, "now_open": bool(path.get("missing_dependencies")), "new_step_count": len(path.get("steps", []))}
        elif path.get("missing_dependencies") and payload.get("allow_acquisition") is True:
            acquisition = {"performed": False, "status": "blocked_no_policy_checked_source_items", "required": ["Explicit source URLs", "allowlisted host", "identified license and terms", "acquisition_compatible=true"], "network_requests_made": 0}
        attempt.update({"path_id": path["id"], "state": "PARTIAL" if path.get("missing_dependencies") else "CANDIDATE_PATH_BUILT",
                        "acquisition": acquisition, "finished_at": utc_now(), "step_count": len(path.get("steps", [])),
                        "inference_performed": path.get("inference_performed", False), "missing_dependencies": path.get("missing_dependencies", [])})
        problem = prior or {"id": problem_id, "label": f"Explanatory problem: {question[:120]}", "record_type": "explanatory_problem",
                            "question": question, "created_at": utc_now(), "epistemic_status": "problem_candidate", "provenance_ids": []}
        problem["attempts"] = [*attempts, attempt]
        problem["state"] = attempt["state"]
        problem["current_path_id"] = path["id"]
        problem["open_gap_ids"] = [item["id"] for item in gaps] if path.get("missing_dependencies") else []
        problem["acquisition_history"] = [*(problem.get("acquisition_history") or []), acquisition]
        problem["provenance_ids"] = sorted(set([*(problem.get("provenance_ids") or []), *path.get("provenance_ids", [])]))
        ctx.store.put_node(problem, "explanatory_problem")
        ctx.store.save_event("reasoning.problem_resolved", {"problem_id": problem_id, "path_id": path["id"], "state": problem["state"], "acquisition_performed": acquisition.get("performed", False), "gap_count": len(problem["open_gap_ids"])})
        return {"problem_id": problem_id, "question": question, "status": problem["state"], "path": path, "gaps": gaps,
                "acquisition": acquisition, "problem_history": problem["attempts"], "same_problem_identity_preserved": True}

    registry.register(CapabilityDescriptor(name="reasoning.problem.solve", version="0.27", description="Resolve a question, persist its explanatory dependencies, optionally acquire only explicit policy-checked sources, then resume the same problem", inputs=["question", "allow_acquisition", "acquisition_items"], outputs=["persisted problem, candidate path, open gaps, acquisition and resumed path"]), solve_question)

    def explain(ctx, payload):
        structure = ctx.store.get_node(str(payload.get("structure_id", "")))
        if not structure or ctx.store.node_kind(structure["id"]) != "phenomenon_structure_candidate":
            raise ValueError("structure_id must identify a G3 phenomenon_structure_candidate")
        steps = []
        lines = [f"Candidate model for {structure.get('objective') or structure['label']}."]
        for edge in structure.get("edges", [])[:30]:
            s = ctx.store.get_node(edge["subject_id"]) or {}; o = ctx.store.get_node(edge["object_id"]) or {}
            condition_text = "; conditions: " + ", ".join(str(c.get("text", c)) if isinstance(c, dict) else str(c) for c in edge.get("conditions", [])) if edge.get("conditions") else ""
            source = f" source {edge.get('provenance_source_id')} at {edge.get('source_proposition_id')}" if edge.get("provenance_source_id") else ""
            line = f"{s.get('label', edge['subject_id'])} —{edge['predicate']}→ {o.get('label', edge['object_id'])}{condition_text} [source-linked candidate; source-attributed candidate{source}]."
            lines.append(line)
            steps.append({"subject_id": edge["subject_id"], "subject": s.get("label"), "relation_type": edge["predicate"], "object_id": edge["object_id"], "object": o.get("label"), "conditions": edge.get("conditions", []), "source_id": edge.get("provenance_source_id"), "proposition_id": edge.get("source_proposition_id"), "epistemic_status": edge.get("epistemic_status", "candidate")})
        transition_summaries = []
        for transition in structure.get("state_transformations", [])[:30]:
            source_node = ctx.store.get_node(transition.get("source_endpoint_id", "")) or {}
            target_node = ctx.store.get_node(transition.get("target_endpoint_id", "")) or {}
            row = {"id": transition.get("id"), "source": source_node.get("label", transition.get("source_endpoint_id")),
                   "transformation_relation": transition.get("transformation_relation"),
                   "target": target_node.get("label", transition.get("target_endpoint_id")),
                   "conditions": transition.get("conditions", []), "epistemic_status": transition.get("epistemic_status"),
                   "execution_status": transition.get("execution_status"), "provenance_ids": transition.get("provenance_ids", [])}
            transition_summaries.append(row)
            lines.append(f"Candidate descriptive transformation: {row['source']} —{row['transformation_relation']}→ {row['target']}; no physical simulation or state interpretation is established.")
        result = {"id": stable_identifier("uwg.v026.explanation", structure["id"]), "record_type": "native_explanation_candidate",
                  "structure_id": structure["id"], "explanation": " ".join(lines),
                  "steps": steps, "conditions": structure.get("conditions", []),
                  "state_transformations": transition_summaries,
                  "knowledge_ids": structure.get("knowledge_ids", []), "provenance_ids": structure.get("provenance_ids", []),
                  "epistemic_status": "candidate_explanation", "scientific_validation": "not_independently_evaluated",
                  "inference_performed": False, "missing_information": ["completeness and scientific validity of included relations"]}
        ctx.store.put_node(result, "native_explanation_candidate")
        ctx.store.save_event("summary.explain_g3", {"summary_id": result["id"], "structure_id": structure["id"]})
        return result

    registry.register(CapabilityDescriptor(name="summary.explain_g3", description="Compose a provenance-linked explanation from a stored G3 structure and its G2 relations", inputs=["structure_id"], outputs=["native explanation candidate"]), explain)

    def answer_composed(ctx, payload):
        question = str(payload.get("question", "")).strip()
        if not question:
            raise ValueError("question is required")
        path = build_explanatory_path(ctx, {"question": question, "source_id": payload.get("source_id", ""),
            "use_memories": payload.get("use_memories", True), "use_experiences": payload.get("use_experiences", True),
            "max_relations": payload.get("max_relations", payload.get("limit", 12)),
            "max_depth": payload.get("max_depth", 12), "visit_budget": payload.get("visit_budget", 5000)})
        # Historical persisted summaries are a separate memory contribution:
        # retrieve them through the native summary consumer and retain their
        # source links and candidate status in the composed answer.
        summary_result = registry.invoke("summary.retrieve", ctx, {"query": question, "limit": 5})
        summary_contributions = []
        for item in summary_result.get("items", []):
            summary = item.get("summary", {})
            if not summary.get("id") or not summary.get("provenance_ids"):
                continue
            claim_texts = [claim.get("text", "").strip() for claim in summary.get("context", {}).get("claims", [])
                           if isinstance(claim, dict) and isinstance(claim.get("text"), str) and claim.get("text", "").strip()]
            if not claim_texts and isinstance(summary.get("content"), str) and summary["content"].strip():
                claim_texts = [summary["content"].strip()]
            if not claim_texts:
                continue
            summary_contributions.append({"summary_id": summary["id"], "label": summary.get("label", "historical summary"),
                "record_type": summary.get("record_type", "knowledge_summary"), "provenance_ids": summary["provenance_ids"],
                "epistemic_status": summary.get("epistemic_status", "candidate"), "candidate_texts": claim_texts[:3],
                "retrieval_score": item.get("score", 0), "consumed_by": "native_answer_composer"})
        selected = path.get("steps", [])
        definitions = []
        for step in selected:
            sid = step.get("subject_id")
            if not sid or ctx.store.node_kind(str(sid)) != "concept":
                continue
            if not (_tokens(step.get("subject")) & (_tokens(question) - {"water", "cycle", "process", "system", "phenomenon"})):
                continue
            existing = [item for item in _all_records(ctx, "concept_characterization_candidate") if item.get("concept_id") == sid]
            if existing:
                definitions.extend(existing[:1])
            else:
                try:
                    definitions.append(characterize_from_evidence(ctx, {"concept_id": sid}))
                except (ValueError, KeyError):
                    pass
        answer_parts = []
        for contribution in summary_contributions:
            for text in contribution["candidate_texts"]:
                answer_parts.append(f"Persisted source-linked summary candidate ({contribution['label']}): {text}")
        if definitions:
            represented_definitions = {_identity_label(step.get("object")) for step in selected
                                       if step.get("relation_type") in {"classification_relation_candidate", "identity_relation_candidate"}}
            for item in definitions[:3]:
                candidate = next(iter(item.get("definition_candidates", [])), None)
                if candidate and candidate.get("object") and _identity_label(candidate.get("object")) not in represented_definitions:
                    answer_parts.append(f"{item.get('concept_label')} is described as {candidate['object']} (definition candidate).")
        if selected:
            if path.get("path_closed_in_scope") and path.get("objective_type") in {"mechanism", "explain", "relation"}:
                answer_parts.append("The candidate evidence separates into these roles:")
            shown_relations = set()
            for step in selected:
                relation_key = " ".join(re.findall(r"[\w\u00c0-\u00ff]+", f"{step.get('subject','')} {step.get('predicate','')} {step.get('object','')}".casefold()))
                relation_key = relation_key.replace("leads_to", "lead_to").replace("leads to", "lead to")
                if relation_key in shown_relations:
                    continue
                shown_relations.add(relation_key)
                condition_text = " Conditions recorded: " + "; ".join(str(item.get("text", item)) if isinstance(item, dict) else str(item) for item in step.get("conditions", [])) + "." if step.get("conditions") else ""
                answer_parts.append(f"{step.get('subject')} has the candidate relation {step.get('predicate')} to {step.get('object')}.{condition_text}")
        if path.get("inferences"):
            for inference in path["inferences"]:
                answer_parts.append(f"A {inference['rule']} composition is available as a candidate inference, supported by premises {', '.join(inference['premise_ids'])}; conditions are preserved.")
        quantitative_memory_used = False
        for contribution in path.get("memory_context_contributions", []):
            if contribution.get("memory_type") != "PointCloudComparisonV029":
                continue
            for field in contribution.get("information_extracted", []):
                if field.get("field") != "payload.deltas" or not isinstance(field.get("value"), dict):
                    continue
                for axis, delta in field["value"].items():
                    if not isinstance(delta, dict) or not isinstance(delta.get("delta"), (int, float)):
                        continue
                    dimension = delta.get("dimension", {})
                    unit = dimension.get("unit") if isinstance(dimension, dict) else None
                    if not isinstance(unit, str) or not unit.strip() or "\ufffd" in unit:
                        continue
                    answer_parts.append(
                        f"Persisted measurement comparison for {axis}: {delta.get('before')} to {delta.get('after')} {unit}, "
                        f"delta {delta.get('delta')} {unit} between records {contribution.get('left_point_id')} and "
                        f"{contribution.get('right_point_id')}; this comparison establishes neither temporal order nor causality."
                    )
                    quantitative_memory_used = True
                    contribution["status"] = "CONTRIBUTION_CONSUMED"
                    contribution["consumer"] = "native_answer_composer"
                    contribution["decision_effect"] = "persisted quantitative delta rendered into the answer with its non-causal limit"
        if path.get("missing_dependencies"):
            answer_parts.append("Unresolved dependency: " + " ".join(path["missing_dependencies"]))
        if selected:
            answer_parts.append("The included relations remain source-attributed candidates and are not independently validated.")
        answer = " ".join(answer_parts) if selected or path.get("path_found_between_anchors") or quantitative_memory_used or summary_contributions else None
        memory_lines = [{"memory_id": item.get("memory_id"), "memory_type": item.get("memory_type"),
                         "status": item.get("status"), "consumed_relation_ids": item.get("consumed_relation_ids", []),
                         "provenance_ids": item.get("provenance_ids", [])}
                        for item in path.get("memory_context_contributions", [])]
        result = {"id": stable_identifier("uwg.v027.answer", question, path["id"]), "record_type": "native_answer_candidate",
                  "question": question, "objective_type": path.get("objective_type"), "answer": answer,
                  "status": "explanation_composed_from_candidates" if path.get("path_closed_in_scope") else "PARTIAL" if answer else "abstention_insufficient_internal_evidence",
                  "evidence": selected, "definitions": definitions, "path_id": path["id"],
                  "path": {"id": path["id"], "status": path.get("status"), "path_found_between_anchors": path.get("path_found_between_anchors"),
                           "steps": path.get("steps", []), "compositions": path.get("compositions", []), "path_closed_in_scope": path.get("path_closed_in_scope", False),
                           "missing_dependencies": path.get("missing_dependencies", []), "dependency_details": path.get("dependency_details", []),
                           "search_status": path.get("search_status"),
                           "experience_reuse": path.get("experience_reuse", {}),
                           "memory_activation": path.get("memory_activation", {}),
                           "memory_context_contributions": path.get("memory_context_contributions", [])},
                  "premises": [step.get("relation_id") for step in selected], "rules": [item.get("rule") for item in path.get("inferences", [])],
                  "conditions": [condition for step in selected for condition in step.get("conditions", [])],
                  "inference_performed": path.get("inference_performed", False),
                  "quantitative_memory_consumed": quantitative_memory_used,
                  "historical_summary_contributions": summary_contributions,
                  "memory_contributions": memory_lines,
                  "verification": {"structural_argument_continuity": path.get("path_found_between_anchors", False), "scientific_validation": "not_independently_evaluated"},
                  "missing_information": path.get("missing_dependencies", []), "provenance_ids": path.get("provenance_ids", []),
                  "epistemic_note": "The answer is organized from characterized source-linked records and explicit candidate compositions, not a claim of complete or independent scientific validation."}
        experience = {"id": stable_identifier("uwg.v027.explanatory-experience", question, path["id"], result["status"]),
                      "label": f"Explanatory path experience: {question[:100]}", "record_type": "explanatory_path_experience",
                      "payload": {"question": question, "objective_type": path.get("objective_type"), "objective_terms": sorted(_tokens(question)),
                                  "relation_ids": [step.get("relation_id") for step in selected],
                                  "relation_families": sorted({str((ctx.store.get_node(step.get("relation_id", "")) or {}).get("relation_interpretation", {}).get("selected_family")) for step in selected}),
                                  "conditions": result["conditions"], "path_id": path["id"], "outcome": "partial" if path.get("missing_dependencies") else "candidate_path",
                                  "answer_status": result["status"], "result_digest": stable_identifier("uwg.v027.answer-digest", answer),
                                  "methods": ["native_objective_search", "relation_compatibility_screen", "condition_preserving_composition"],
                                  "reusable_as_evidence": False, "preference_only": True},
                      "created_at": utc_now(), "epistemic_status": "observed_process", "provenance_ids": result["provenance_ids"],
                      "context": {"scientific_truth_inferred": False, "path_found_between_anchors": path.get("path_found_between_anchors", False)}}
        ctx.store.put_node(experience, "explanatory_path_experience")
        result["experience"] = experience
        ctx.store.put_node(result, "native_answer_candidate")
        ctx.store.save_event("knowledge.answer_composed", result)
        return result

    registry.register(CapabilityDescriptor(name="knowledge.answer_composed", description="Compose a cautious response from source-linked G2 records and expose evidence and candidate status", inputs=["question"], outputs=["composed candidate answer or abstention"]), answer_composed)

    def execute_math_segment(ctx, payload):
        expression_id = str(payload.get("expression_id", ""))
        item = ctx.store.get_node(expression_id)
        if not item or ctx.store.node_kind(expression_id) != "math_expression_segment":
            raise ValueError("expression_id must identify a parsed math_expression_segment")
        expression = item["parsed_expression"]
        variable = str(payload.get("variable") or (item.get("symbols") or ["x"])[0])
        objective = str(payload.get("objective") or payload.get("operation") or "differentiate")
        operation_aliases = {"differentiate": "math.differentiate", "derivative": "math.differentiate",
                             "integrate": "math.integrate", "integral": "math.integrate",
                             "simplify": "math.simplify", "solve": "math.solve"}
        requested_operation = operation_aliases.get(objective.casefold(), objective if objective.startswith("math.") else None)
        if requested_operation not in {"math.differentiate", "math.integrate", "math.simplify", "math.solve"}:
            raise ValueError("operation must name a supported, allowlisted symbolic method")
        selection = registry.invoke("method.select", ctx, {"query": f"{requested_operation.replace('.', ' ')} symbolic expression",
            "required_inputs": ["expression"] + ([] if requested_operation == "math.simplify" else ["variable"]), "limit": 10})
        chosen = next((x for x in selection["candidates"] if x["operation"] == requested_operation and x.get("compatible")), None)
        if not chosen:
            return {"status": "no_compatible_method", "selection": selection, "expression_id": expression_id}
        execution_inputs = {"operation": chosen["operation"], "expression": expression, "variable": variable,
                            "conditions": payload.get("conditions", []), "domain": item.get("domain"), "source_id": item.get("source_id")}
        execution = registry.invoke("method.execute", ctx, execution_inputs)
        result_id = stable_identifier("uwg.v028.math_segment_result", expression_id, execution["execution"]["id"])
        conditions = list(payload.get("conditions", []))
        result_record = {"id": result_id, "label": f"Result of {chosen['operation']} on {item.get('expression', expression)[:90]}",
            "record_type": "math_segment_result", "expression_id": expression_id,
            "original_expression": item.get("expression", expression), "reconstructed_expression": expression,
            "objective": objective, "operation": chosen["operation"], "variable": variable,
            "conditions": conditions, "execution_id": execution["execution"]["id"], "result": execution["result"],
            "verification": {"deterministic_result_check": execution["result"].get("verified", False),
                "scientific_applicability": "not_established", "assumptions_preserved": conditions},
            "source_code_executed": False, "epistemic_status": "computed_candidate",
            "provenance_ids": [item.get("source_id")] if item.get("source_id") else [],
            "source_locator": item.get("source_locator")}
        ctx.store.put_node(result_record, "math_segment_result")
        linked_problem_id = str(payload.get("problem_id") or "")
        if linked_problem_id:
            problem = ctx.store.get_node(linked_problem_id)
            if not problem:
                raise ValueError("problem_id must reference a stored cognitive problem")
            result_ids = list(problem.get("method_result_ids", []))
            if result_id not in result_ids:
                result_ids.append(result_id)
            problem["method_result_ids"] = result_ids
            ctx.store.put_node(problem, ctx.store.node_kind(linked_problem_id) or "explanatory_problem")
        result = {"status": execution["status"], "expression_id": expression_id, "original_expression": item.get("expression", expression),
                  "reconstructed_expression": expression, "objective": objective, "selection": chosen,
                  "execution": execution, "result_record": result_record, "reintegrated_problem_id": linked_problem_id or None,
                  "input_provenance": {"source_id": item.get("source_id"), "source_locator": item.get("source_locator")},
                  "source_code_executed": False, "scientific_applicability": "not_established"}
        ctx.store.save_event("method.execute_from_math_segment", {"expression_id": expression_id, "result_id": result_id,
            "execution_id": execution["execution"]["id"], "operation": chosen["operation"], "verified": execution["result"].get("verified", False)})
        return result

    registry.register(CapabilityDescriptor(name="method.execute_from_math_segment", description="Select and execute an allowlisted native symbolic operation from a persisted safe math segment, preserving source and conditions", inputs=["expression_id", "variable"], outputs=["method selection and persisted symbolic execution"]), execute_math_segment)
