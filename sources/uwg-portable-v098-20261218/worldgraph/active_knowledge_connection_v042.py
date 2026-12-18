"""Active, source-aware knowledge connection operators for the UWG runtime.

Operators share the canonical registry and SQLite graph. Similarity yields
reviewable candidates only; source-backed reports retain their provenance and
do not imply scientific demonstration.
"""
from __future__ import annotations

import hashlib
import json
import math
import re
from collections import defaultdict
from urllib.parse import parse_qs, urlparse

from .acquisition import acquire
from .contracts import CapabilityDescriptor, stable_identifier, utc_now
from .advanced_expansion_v037 import _other
from .universal_knowledge_circulation_v041 import _walk, _forms, _source_ids, _kind, _node, FORM_KINDS


SPECS = [
    ("F06", "connection.candidate.qualify_v042", "Compare a persisted correspondence candidate's properties, context, relation structure, conditions and provenance; keep similarity distinct from fact."),
    ("F06", "connection.candidates.batch.persist_v042", "Reconstruct and qualify the V0.41 connection set from persisted anchors, then retain useful candidates as candidate nodes without asserting edges."),
    ("F16", "connection.candidate.revisit_v042", "Re-evaluate a retained connection candidate against current endpoint records and evidence, and record material changes."),
    ("F06", "relation.source.record_v042", "Persist an explicitly source-attributed assertion with provenance, locator, conditions, modality and polarity without claiming demonstration."),
    ("F06", "relation.candidates.from_paths.v042", "Build multi-step relation candidates from existing paths, typed endpoints and evidence relations; do not promote path composition to a fact."),
    ("F14", "knowledge.gap.reactivate_v042", "Resume a persisted local gap scan after new records arrive and compare the before/after retrieved knowledge without claiming semantic closure from form coverage."),
    ("F05", "concept.explanation.compose.v042", "Compose a substantive, provenance-linked concept explanation from definitions, properties, functions, mechanisms, methods, conditions and representations."),
    ("F07", "phenomenon.g3.assemble.v042", "Assemble a typed world-structure view of a phenomenon from persisted constituents, states, variables, interactions, conditions, laws, models and observations."),
    ("F08", "representation.g123.crosswalk.v042", "Crosswalk linked G1 propositions, G2 concepts and G3 world records while exposing unsupported transitions and provenance."),
    ("F11", "history.event.context.resolve_v042", "Reconstruct an event's linked periods, territories, entities, concepts and Tree34 memberships without inferring absent links or causality."),
    ("F02", "domain.vertical.exploit_v042", "Exploit a domain through shared graph operations by gathering its actual entities, concepts, methods, phenomena, representations and constraints."),
    ("F01", "science.shomate.source.extract_v042", "Acquire one selected NIST WebBook species page through UWG's allowlisted read-only acquisition path and extract typed Shomate coefficient rows without retaining the source body."),
    ("F15", "science.shomate.dataset.validate_v042", "Validate persisted Shomate parameter coverage, units, provenance and temperature ranges against the source-backed equation contract."),
    ("F15", "science.shomate.evaluate_v042", "Calculate Shomate heat capacity, enthalpy correction and entropy from persisted source coefficients only inside their recorded temperature interval."),
    ("F15", "science.shomate.interval.compare_v042", "Compare adjacent source-backed Shomate ranges at their shared boundary and report continuity differences without treating them as empirical validation."),
    ("F16", "science.calculation.observation.compare_v042", "Compare a persisted calculation with a linked compatible observation when units, conditions, domain and provenance support comparison; otherwise report missing prerequisites."),
]

FIELDS = {
    "connection.candidate.qualify_v042": (["candidate", "edge_budget"], ["correspondence_classes", "property_comparison", "context_comparison", "relation_comparison", "provenance_comparison", "ambiguities", "missing_evidence", "qualification"]),
    "connection.candidates.batch.persist_v042": (["anchor_ids", "depth", "edge_budget", "limit"], ["discovered", "qualified", "persisted", "counts_by_qualification", "asserted_relations"]),
    "connection.candidate.revisit_v042": (["candidate_id", "edge_budget"], ["candidate_id", "previous_signature", "current_signature", "status", "qualification"]),
    "relation.source.record_v042": (["subject_id", "predicate", "object_id", "source_id", "source_locator", "source_claim", "conditions", "modality", "polarity"], ["relation_id", "persisted", "epistemic_status", "provenance_ids", "scientific_demonstration_claimed"]),
    "relation.candidates.from_paths.v042": (["anchor_ids", "depth", "edge_budget", "limit"], ["candidates", "persisted_count", "established_relations", "truncated"]),
    "knowledge.gap.reactivate_v042": (["job_id", "new_record_ids", "page_size", "query"], ["before", "after", "newly_available_records", "form_delta", "business_status", "semantic_question_resolved"]),
    "concept.explanation.compose.v042": (["concept_id", "depth", "edge_budget"], ["explanation", "sections", "missing_parts", "provenance_ids", "business_status"]),
    "phenomenon.g3.assemble.v042": (["phenomenon_id", "depth", "edge_budget"], ["world_structure", "components", "states", "variables", "interactions", "conditions", "transformations", "laws", "models", "observations", "missing_parts"]),
    "representation.g123.crosswalk.v042": (["record_id", "depth", "edge_budget"], ["G1", "G2", "G3", "crosswalks", "unsupported_transitions", "provenance_ids"]),
    "history.event.context.resolve_v042": (["event_id", "depth", "edge_budget"], ["event", "periods", "territories", "entities", "concepts", "tree_memberships", "missing_parts"]),
    "domain.vertical.exploit_v042": (["domain", "query", "record_ids", "limit", "edge_budget"], ["domain", "records_by_form", "linked_relations", "methods", "constraints", "business_status"]),
    "science.shomate.source.extract_v042": (["species", "cas", "source_url", "temperature_intervals"], ["source_id", "model_ids", "coefficient_count", "temperature_ranges", "raw_source_persisted", "status"]),
    "science.shomate.dataset.validate_v042": (["model_id"], ["model_id", "valid", "missing_coefficients", "unit_checks", "temperature_range", "provenance_ids", "limitations"]),
    "science.shomate.evaluate_v042": (["model_id", "temperature_k", "persist"], ["calculation_id", "values", "units", "temperature_valid", "provenance_ids", "scientific_validation_established"]),
    "science.shomate.interval.compare_v042": (["species", "boundary_temperature_k"], ["models", "left_values", "right_values", "differences", "continuity_status", "empirical_validation_claimed"]),
    "science.calculation.observation.compare_v042": (["calculation_id", "observation_id"], ["comparable", "residual", "unit_conversion", "missing_parts", "interpretation"]),
}

COEFFICIENT_UNITS = {"A": "J/mol/K", "B": "J/mol/K", "C": "J/mol/K", "D": "J/mol/K", "E": "J/mol/K", "F": "kJ/mol", "G": "J/mol/K", "H": "kJ/mol"}
SHOMATE_EQUATIONS = {
    "Cp": "A + B*t + C*t**2 + D*t**3 + E/t**2",
    "Hcorr": "A*t + B*t**2/2 + C*t**3/3 + D*t**4/4 - E/t + F - H",
    "S": "A*log(t) + B*t + C*t**2/2 + D*t**3/3 - E/(2*t**2) + G",
}
ROLE_PREDICATES = {
    "components": {"PART_OF", "HAS_PART", "CONSTITUTED_BY", "CONSTITUENT_OF", "COMPOSED_OF"},
    "states": {"HAS_STATE", "STATE_OF", "IN_STATE", "TRANSITIONS_TO", "CHANGES_STATE"},
    "variables": {"HAS_VARIABLE", "VARIABLE_OF", "PARAMETER_OF", "HAS_PARAMETER", "QUANTIFIED_BY"},
    "interactions": {"INTERACTS_WITH", "INTERACTION_BETWEEN", "AFFECTS", "EXCHANGES_WITH"},
    "conditions": {"CONDITIONED_BY", "UNDER_CONDITION", "REQUIRES_CONDITION", "VALID_WHEN"},
    "transformations": {"TRANSFORMS_TO", "TRANSITION_TO", "CAUSES_TRANSFORMATION", "CHANGES_INTO"},
    "laws": {"GOVERNED_BY", "LAW_OF", "DESCRIBED_BY_LAW", "HAS_LAW"},
    "models": {"MODELED_BY", "MODEL_OF", "EXPLAINED_BY", "HAS_MODEL"},
    "observations": {"OBSERVED_BY", "HAS_OBSERVATION", "MEASURED_BY", "OBSERVES"},
}


def _json(v):
    return json.dumps(v, ensure_ascii=False, sort_keys=True, separators=(",", ":"), default=str)


def _terms(value):
    if not isinstance(value, str):
        value = _json(value)
    return set(x.casefold() for x in re.findall(r"[\w\u00c0-\u00ff]+", value) if len(x) > 2)


def _edge_signature(ctx, record_id, limit=500):
    page = ctx.store.edge_page(participant_id=record_id, direction="both", limit=max(1, min(int(limit), 2000)))
    signature = sorted((e.get("predicate"), _kind(ctx, _other(e, record_id))) for e in page["items"])
    return signature, page["has_more"], page["items"]


def _forms_v042(ctx, records):
    out = _forms(ctx, records)
    extra = {"world": {"scientific_model", "source_coefficient_calculation_v042", "world_state"},
             "conceptual": {"scientific_parameter", "scientific_variable", "scientific_calculation_v042"},
             "methodological": set(), "paths": set()}
    for row in records:
        kind = _kind(ctx, row.get("id"))
        form = next((name for name, kinds in extra.items() if kind in kinds), None)
        if form and not any(item["record_id"] == row.get("id") for item in out[form]):
            out[form].append({"record_id": row.get("id"), "kind": kind, "record": row})
    return out


def _provenance_group(ctx, ids):
    groups = []
    for sid in ids:
        row = _node(ctx, sid)
        if row:
            policy = row.get("source_policy", {}) if isinstance(row.get("source_policy"), dict) else {}
            groups.append({"source_id": sid, "provider": row.get("provider") or policy.get("provider"), "independence_group": row.get("independence_group") or policy.get("independence_group"), "source_role": row.get("source_role") or policy.get("source_role"), "uri": row.get("uri"), "epistemic_status": row.get("epistemic_status")})
    return groups


def _qualify(ctx, candidate, edge_budget=500):
    left_id, right_id = str(candidate.get("left_id", "")), str(candidate.get("right_id", ""))
    left, right = _node(ctx, left_id), _node(ctx, right_id)
    missing = []
    if not left: missing.append("left_endpoint_record")
    if not right: missing.append("right_endpoint_record")
    if not left or not right:
        return {"candidate": candidate, "qualification": "BLOCKED", "missing_evidence": missing, "relation_persisted": False}
    fields = ("label", "name", "title", "definition", "description", "properties", "domain", "conditions", "valid_time", "temporal", "spatial", "unit", "value", "modality", "polarity")
    property_comparison = {key: {"left": left.get(key), "right": right.get(key), "equal": left.get(key) == right.get(key)} for key in fields if key in left or key in right}
    left_terms, right_terms = _terms(left), _terms(right)
    shared_terms = sorted(left_terms & right_terms)
    left_sig, left_more, left_edges = _edge_signature(ctx, left_id, edge_budget)
    right_sig, right_more, right_edges = _edge_signature(ctx, right_id, edge_budget)
    left_pred = {x[0] for x in left_sig}; right_pred = {x[0] for x in right_sig}
    left_domains = {str(left.get("domain"))} if left.get("domain") else set()
    right_domains = {str(right.get("domain"))} if right.get("domain") else set()
    left_sources = list(dict.fromkeys([*left.get("provenance_ids", []), *left.get("evidence_ids", []), *candidate.get("provenance_ids", [])]))
    right_sources = list(dict.fromkeys([*right.get("provenance_ids", []), *right.get("evidence_ids", [])]))
    edge_sources = []
    candidate_edge_ids = candidate.get("evidence_relation_ids") or candidate.get("evidence_ids", [])
    candidate_evidence_edges = [ctx.store.get_relation(str(eid)) for eid in candidate_edge_ids]
    candidate_evidence_edges = [edge for edge in candidate_evidence_edges if edge]
    for edge in [*left_edges, *right_edges, *candidate_evidence_edges]:
        edge_sources.extend(edge.get("provenance_ids", [])); edge_sources.extend(edge.get("evidence_ids", []))
    provenance_ids = list(dict.fromkeys(str(x) for x in [*left_sources, *right_sources, *edge_sources] if x))
    classes = list(candidate.get("correspondence_classes", []))
    if shared_terms and "lexical_correspondence_candidate" not in classes:
        classes.append("lexical_correspondence_candidate")
    structural_overlap = sorted(left_pred & right_pred)
    if _kind(ctx, left_id) == _kind(ctx, right_id) or structural_overlap:
        if "structural_correspondence_candidate" not in classes:
            classes.append("structural_correspondence_candidate")
    if left_domains & right_domains and "contextual_correspondence_candidate" not in classes:
        classes.append("contextual_correspondence_candidate")
    domain_incompatible = bool(left_domains and right_domains and left_domains.isdisjoint(right_domains))
    unit_incompatible = bool(left.get("unit") and right.get("unit") and left.get("unit") != right.get("unit"))
    condition_difference = left.get("conditions") != right.get("conditions") and (left.get("conditions") or right.get("conditions"))
    ambiguities = []
    if shared_terms:
        ambiguities.append("shared vocabulary does not prove common meaning")
    if domain_incompatible:
        ambiguities.append("different domains may use context-specific meanings")
    if unit_incompatible:
        ambiguities.append("units differ; values are not compared without conversion")
    if condition_difference:
        ambiguities.append("conditions differ or are recorded on one endpoint only")
    missing_evidence = []
    if not provenance_ids:
        missing_evidence.append("source_or_evidence_lineage")
    if not structural_overlap:
        missing_evidence.append("shared_relation_structure")
    if left_more or right_more:
        missing_evidence.append("relation_signature_page_truncated")
    q = "lexical_only" if classes and set(classes) <= {"lexical_correspondence_candidate", "contextual_correspondence_candidate"} else "structure_supported_candidate"
    if not classes:
        q = "unqualified"
    semantic = "semantic_correspondence_candidate" if structural_overlap and bool(provenance_ids) and not domain_incompatible and not unit_incompatible else None
    return {"candidate_id": candidate.get("candidate_id") or candidate.get("id"), "left_id": left_id, "right_id": right_id, "left_kind": _kind(ctx, left_id), "right_kind": _kind(ctx, right_id),
            "correspondence_classes": list(dict.fromkeys([*classes, *([semantic] if semantic else [])])), "qualification": q,
            "property_comparison": property_comparison, "context_comparison": {"left_domain": left.get("domain"), "right_domain": right.get("domain"), "domain_incompatible": domain_incompatible, "conditions_differ": bool(condition_difference), "units_differ": unit_incompatible, "left_temporal": left.get("temporal") or left.get("valid_time"), "right_temporal": right.get("temporal") or right.get("valid_time")},
            "relation_comparison": {"left_predicates": sorted(left_pred), "right_predicates": sorted(right_pred), "shared_predicates": structural_overlap, "left_signature_truncated": left_more, "right_signature_truncated": right_more},
            "shared_terms": shared_terms[:30], "provenance_comparison": {"left": _provenance_group(ctx, left_sources), "right": _provenance_group(ctx, right_sources), "path_evidence_ids": list(dict.fromkeys(edge_sources))[:100], "source_independence_claimed": False},
            "ambiguities": ambiguities, "incompatibilities": [x for x, yes in (("domain", domain_incompatible), ("unit", unit_incompatible)) if yes], "missing_evidence": missing_evidence,
            "semantic_equivalence_established": False, "relation_asserted": False, "review_required": True}


def _parse_shomate_tables(text):
    heading = re.search(r"Gas\s+Phase\s+Heat\s+Capacity\s*\(\s*Shomate\s+Equation\s*\)", text, re.I)
    if not heading:
        return []
    block = text[heading.end():heading.end() + 20000]
    range_line = next((line for line in block.splitlines() if "temperature" in line.casefold() and re.search(r"\d\.?\s*(?:to|[-\u2013\u2212])\s*\d", line, re.I)), "")
    number = r"[-+]?(?:\d+(?:\.\d*)?|\.\d+)(?:[Ee][-+]?\d+)?"
    ranges = [(float(a), float(b)) for a, b in re.findall(rf"({number})\s*(?:to|[-\u2013\u2212])\s*({number})", range_line, re.I)]
    values = {}
    for line in block.splitlines():
        match = re.match(rf"\s*([A-H])\s*[|:]?\s+({number})(?:\s*[|:]?\s+({number}))?\s*$", line, re.I)
        if match:
            key = match.group(1).upper()
            values[key] = [float(match.group(2))] + ([float(match.group(3))] if match.group(3) is not None else [])
    if not ranges or any(k not in values for k in "ABCDEFGH"):
        return []
    if any(len(values[k]) < len(ranges) for k in "ABCDEFGH"):
        return []
    return [{"temperature_min_k": ranges[i][0], "temperature_max_k": ranges[i][1], "coefficients": {k: values[k][i] for k in "ABCDEFGH"}, "reference": "Chase, 1998", "source_locator": f"Gas Phase Heat Capacity (Shomate Equation), interval {i + 1}"} for i in range(len(ranges))]


def _run(op, ctx, p, registry, engine):
    if op == "connection.candidate.qualify_v042":
        return _qualify(ctx, p.get("candidate") or {}, p.get("edge_budget", 500))

    if op == "connection.candidates.batch.persist_v042":
        anchors = [str(x) for x in p.get("anchor_ids", []) if x]
        discovery = registry.invoke("knowledge.connections.discover_v041", ctx, {"anchor_ids": anchors, "depth": p.get("depth", 2), "edge_budget": p.get("edge_budget", 2500), "limit": min(max(int(p.get("limit", 100)), 1), 1000)})
        qualified, persisted, counts = [], [], defaultdict(int)
        for candidate in discovery.get("connection_candidates", []):
            result = _qualify(ctx, candidate, min(int(p.get("edge_budget", 2500)), 1000))
            qualified.append(result)
            counts[result.get("qualification", "unqualified")] += 1
            endpoint_ids = [result.get("left_id"), result.get("right_id")]
            evidence_relation_ids = list(dict.fromkeys([*candidate.get("evidence_ids", []), *[path.get("relation_id") for path in candidate.get("relation_path", []) if path.get("relation_id")]]))
            source_groups = [*result.get("provenance_comparison", {}).get("left", []), *result.get("provenance_comparison", {}).get("right", [])]
            source_provenance_ids = list(dict.fromkeys(item.get("source_id") for item in source_groups if isinstance(item, dict) and item.get("source_id")))
            if not all(_node(ctx, x) for x in endpoint_ids):
                continue
            # V0.41 stores path evidence as edge IDs, not node IDs. Retain the
            # candidate even when its evidence references cannot be resolved to
            # source nodes; qualification makes that limitation explicit.
            cid = stable_identifier("uwg.v042.connection.candidate", *endpoint_ids, evidence_relation_ids)
            record = {"id": cid, "record_type": "knowledge_connection_candidate_v042", "left_id": result["left_id"], "right_id": result["right_id"], "qualification": result["qualification"], "correspondence_classes": result["correspondence_classes"], "evidence_relation_ids": evidence_relation_ids, "provenance_ids": source_provenance_ids, "comparison": result, "semantic_equivalence_established": False, "asserted_relation": False, "review_required": True, "created_at": utc_now()}
            was_persisted = _node(ctx, cid) is not None
            if was_persisted:
                record["created_at"] = _node(ctx, cid).get("created_at", record["created_at"])
            ctx.store.put_node(record, "knowledge_connection_candidate_v042")
            if not was_persisted:
                ctx.store.save_event("v042.connection_candidate.persisted", {"candidate_id": cid, "endpoints": endpoint_ids, "evidence_relation_ids": evidence_relation_ids, "source_provenance_ids": source_provenance_ids, "relation_asserted": False})
            persisted.append(cid)
        return {"anchors": anchors, "discovered": len(discovery.get("connection_candidates", [])), "qualified": len(qualified), "persisted": persisted, "counts_by_qualification": dict(counts), "asserted_relations": 0, "truncated": discovery.get("truncated", False), "candidate_details": qualified}

    if op == "connection.candidate.revisit_v042":
        cid = str(p.get("candidate_id", "")); stored = _node(ctx, cid)
        if not stored or _kind(ctx, cid) != "knowledge_connection_candidate_v042":
            return {"candidate_id": cid, "status": "BLOCKED", "missing_parts": ["persisted_v042_candidate"]}
        old = stored.get("comparison", {})
        fresh = _qualify(ctx, {"candidate_id": cid, "left_id": stored.get("left_id"), "right_id": stored.get("right_id"), "evidence_ids": stored.get("evidence_relation_ids", []), "provenance_ids": stored.get("provenance_ids", []), "correspondence_classes": stored.get("correspondence_classes", [])}, p.get("edge_budget", 500))
        old_sig = hashlib.sha256(_json({"classes": old.get("correspondence_classes"), "context": old.get("context_comparison"), "relations": old.get("relation_comparison"), "missing": old.get("missing_evidence")}).encode()).hexdigest()
        new_sig = hashlib.sha256(_json({"classes": fresh.get("correspondence_classes"), "context": fresh.get("context_comparison"), "relations": fresh.get("relation_comparison"), "missing": fresh.get("missing_evidence")}).encode()).hexdigest()
        status = "UNCHANGED" if old_sig == new_sig else "CHANGED_REVIEW_REQUIRED"
        stored["comparison"] = fresh; stored["last_revisited_at"] = utc_now(); stored["revisit_status"] = status
        ctx.store.put_node(stored, "knowledge_connection_candidate_v042")
        ctx.store.save_event("v042.connection_candidate.revisited", {"candidate_id": cid, "status": status, "old_signature": old_sig, "new_signature": new_sig})
        return {"candidate_id": cid, "previous_signature": old_sig, "current_signature": new_sig, "status": status, "qualification": fresh, "relation_asserted": False}

    if op == "relation.source.record_v042":
        sid = str(p.get("source_id", "")); sub = str(p.get("subject_id", "")); obj = str(p.get("object_id", "")); pred = str(p.get("predicate", "")).strip()
        missing = [k for k, v in (("subject_record", _node(ctx, sub)), ("object_record", _node(ctx, obj)), ("source_record", _node(ctx, sid)), ("source_locator", p.get("source_locator")), ("source_claim", p.get("source_claim")), ("predicate", pred)) if not v]
        source = _node(ctx, sid)
        if source and _kind(ctx, sid) not in {"source", "evidence", "provenance"}:
            missing.append("source_id_must_reference_source_evidence_or_provenance")
        if missing:
            return {"persisted": False, "missing_parts": missing, "epistemic_status": "candidate", "scientific_demonstration_claimed": False}
        locator = str(p["source_locator"]).strip()
        if len(locator) > 500 or len(str(p["source_claim"])) > 500:
            raise ValueError("source_locator and source_claim are limited to 500 characters")
        conditions = p.get("conditions") or []
        if not isinstance(conditions, list): raise ValueError("conditions must be a list")
        relation_id = stable_identifier("uwg.v042.source-attributed-relation", sub, pred, obj, sid, locator, p.get("polarity", "positive"), p.get("modality", "asserted"))
        edge = {"id": relation_id, "subject_id": sub, "predicate": pred, "object_id": obj, "epistemic_status": "source_attributed", "provenance_ids": [sid], "evidence_ids": [sid], "semantic": {"description": str(p["source_claim"]).strip(), "domain": source.get("domain", "unknown")}, "context": {"source_locator": locator, "direct_source_support": True, "source_role": source.get("source_role") or source.get("source_policy", {}).get("source_role"), "independence_group": source.get("independence_group") or source.get("source_policy", {}).get("independence_group")}, "conditions": conditions, "modality": str(p.get("modality", "asserted")), "polarity": str(p.get("polarity", "positive")), "scientific_demonstration_claimed": False, "created_at": utc_now()}
        ctx.store.put_edge(edge)
        return {"relation_id": relation_id, "persisted": True, "epistemic_status": "source_attributed", "provenance_ids": [sid], "source_locator": locator, "conditions": conditions, "modality": edge["modality"], "polarity": edge["polarity"], "scientific_demonstration_claimed": False, "kx108_authority_changed": False}

    if op == "relation.candidates.from_paths.v042":
        anchors = [str(x) for x in p.get("anchor_ids", []) if x]
        walk = _walk(ctx, anchors, p.get("depth", 3), p.get("edge_budget", 2000), 200)
        adjacency = defaultdict(list)
        for edge in walk["relations"]:
            a, b = edge.get("subject_id"), edge.get("object_id")
            adjacency[a].append((b, edge)); adjacency[b].append((a, edge))
        candidates, seen = [], set()
        for left in anchors:
            for middle, first in adjacency.get(left, []):
                for right, second in adjacency.get(middle, []):
                    if right == left or right not in anchors:
                        continue
                    pair = tuple(sorted((left, right)))
                    key = (pair, first["id"], second["id"])
                    if key in seen: continue
                    seen.add(key)
                    evidence = list(dict.fromkeys([first["id"], second["id"], *first.get("evidence_ids", []), *second.get("evidence_ids", [])]))
                    candidates.append({"subject_id": pair[0], "object_id": pair[1], "predicate_candidate": f"COMPOSED_PATH:{first.get('predicate')}+{second.get('predicate')}", "intermediate_id": middle, "evidence_relation_ids": [first["id"], second["id"]], "evidence_ids": evidence, "epistemic_status": "candidate", "composition_rule_validated": False, "relation_asserted": False, "claim": "Two persisted relation links connect these endpoints through the reported intermediate; no compositional predicate is asserted."})
                    if len(candidates) >= min(max(int(p.get("limit", 100)), 1), 1000): break
                if len(candidates) >= min(max(int(p.get("limit", 100)), 1), 1000): break
            if len(candidates) >= min(max(int(p.get("limit", 100)), 1), 1000): break
        persisted = []
        if p.get("persist"):
            for item in candidates:
                cid = stable_identifier("uwg.v042.path-relation-candidate", item["subject_id"], item["object_id"], item["evidence_relation_ids"])
                ctx.store.put_node({"id": cid, "record_type": "path_relation_candidate_v042", **item, "created_at": utc_now()}, "path_relation_candidate_v042")
                persisted.append(cid)
        return {"anchors": anchors, "candidates": candidates, "persisted_count": len(persisted), "persisted_ids": persisted, "established_relations": 0, "truncated": walk["truncated"]}

    if op == "knowledge.gap.reactivate_v042":
        jid = str(p.get("job_id", "")); row = ctx.store.db.execute("SELECT payload FROM jobs WHERE id=?", (jid,)).fetchone()
        if not row:
            return {"job_id": jid, "business_status": "BLOCKED", "missing_parts": ["persisted_gap_job"]}
        previous = json.loads(row[0]); before = {"retrieved_record_count": len(previous.get("retrieved_record_ids", [])), "missing_forms": previous.get("missing_forms", []), "cursor": previous.get("cursor", {})}
        resume_payload = {"job_id": jid, "new_record_ids": list(p.get("new_record_ids", [])), "page_size": p.get("page_size", 100)}
        resumed = registry.invoke("knowledge.gap.close.local_v041", ctx, resume_payload)
        after_row = ctx.store.db.execute("SELECT payload FROM jobs WHERE id=?", (jid,)).fetchone()
        cumulative = json.loads(after_row[0]) if after_row else {}
        after_ids = list(cumulative.get("retrieved_record_ids", []))
        after = {"retrieved_record_count": len(after_ids), "missing_forms": cumulative.get("missing_forms", resumed.get("missing_forms", [])), "cursor": cumulative.get("cursor", resumed.get("resume_cursor", {}))}
        added = [x for x in after_ids if x not in set(previous.get("retrieved_record_ids", []))]
        return {"job_id": jid, "before": before, "after": after, "newly_available_records": added, "form_delta": {"before": before["missing_forms"], "after": after["missing_forms"]}, "business_status": resumed.get("business_status"), "semantic_question_resolved": False, "reactivation_effective": after["retrieved_record_count"] > before["retrieved_record_count"] or after["cursor"] != before["cursor"], "network_acquisition_attempted": False}

    if op == "concept.explanation.compose.v042":
        cid = str(p.get("concept_id", ""))
        detail = registry.invoke("concept.explanation.reconstruct.graph_v040", ctx, {"concept_id": cid, "depth": p.get("depth", 2), "edge_budget": p.get("edge_budget", 1500)})
        walk = _walk(ctx, [cid], p.get("depth", 2), p.get("edge_budget", 1500), 200)
        sections = {"definition": [], "properties": [], "constituents": [], "functions": [], "mechanisms": [], "conditions": [], "exceptions": [], "methods": [], "representations": [], "provenance": []}
        root = detail.get("concept") or {}
        for key in ("definition", "description", "content"):
            if root.get(key): sections["definition"].append({"record_id": cid, "text": root[key], "epistemic_status": root.get("epistemic_status"), "provenance_ids": root.get("provenance_ids", [])})
        for record in walk["records"]:
            if record.get("id") == cid: continue
            kind = _kind(ctx, record.get("id"))
            if kind in {"method", "method_experience", "procedural_knowledge"}: sections["methods"].append({"record_id": record["id"], "label": record.get("label"), "objective": record.get("objective"), "conditions": record.get("conditions"), "provenance_ids": record.get("provenance_ids", [])})
            if kind in {"typed_world_representation", "FractalStructure", "ARSRepresentation", "ARDState", "ContinuumContext", "SymbolRecord", "PointCloudRecord", "mathematical_expression", "explanatory_model"}: sections["representations"].append({"record_id": record["id"], "kind": kind, "label": record.get("label"), "expression": record.get("expression"), "provenance_ids": record.get("provenance_ids", [])})
        sections["definition"].extend({"record_id": x.get("id"), "text": x.get("definition") or x.get("content") or x.get("statement"), "epistemic_status": x.get("epistemic_status"), "provenance_ids": x.get("provenance_ids", []), "evidence_ids": x.get("evidence_ids", [])} for x in detail.get("definition_records", []) if x.get("definition") or x.get("content") or x.get("statement"))
        sections["properties"] = detail.get("properties", [])
        for key in ("constituents", "functions", "mechanisms", "conditions", "exceptions"):
            sections[key] = detail.get(key, [])
        sections["methods"].extend({"record_id": x.get("id"), "label": x.get("label"), "objective": x.get("objective"), "provenance_ids": x.get("provenance_ids", [])} for x in detail.get("methods", []))
        sections["provenance"] = _source_ids(walk["records"])
        missing = list(detail.get("missing_parts", []))
        explanation = {"concept_id": cid, "sections": sections, "relation_paths": walk["relations"], "scope": {"depth": p.get("depth", 2), "truncated": walk["truncated"], "records": len(walk["records"])}, "epistemic_note": "This is a graph-grounded structural explanation; missing fields remain open and lexical similarity does not fill them.", "provenance_ids": sections["provenance"]}
        return {"explanation": explanation, "sections": sections, "missing_parts": missing, "provenance_ids": sections["provenance"], "business_status": "PARTIAL_RESULT" if walk["truncated"] or detail.get("truncated") else "BUSINESS_RESULT_COMPLETE" if not missing else "PREREQUISITES_MISSING"}

    if op == "phenomenon.g3.assemble.v042":
        rid = str(p.get("phenomenon_id", "")); walk = _walk(ctx, [rid], p.get("depth", 3), p.get("edge_budget", 2500), 200)
        sections = {k: [] for k in ROLE_PREDICATES}
        idset = set(walk["record_ids"])
        for edge in walk["relations"]:
            if edge.get("subject_id") not in idset or edge.get("object_id") not in idset: continue
            for role, predicates in ROLE_PREDICATES.items():
                if edge.get("predicate") in predicates:
                    sections[role].append({"relation": edge, "subject_kind": _kind(ctx, edge.get("subject_id")), "object_kind": _kind(ctx, edge.get("object_id"))})
        forms = _forms_v042(ctx, walk["records"])
        missing = [x for x, items in sections.items() if not items]
        missing.extend(f"knowledge_form:{x}" for x, items in forms.items() if not items)
        result = {"phenomenon_id": rid, "root": _node(ctx, rid), "components": sections["components"], "states": sections["states"], "variables": sections["variables"], "interactions": sections["interactions"], "conditions": sections["conditions"], "transformations": sections["transformations"], "laws": sections["laws"], "models": sections["models"], "observations": sections["observations"], "other_forms": forms, "provenance_ids": _source_ids(walk["records"]), "relation_count": len(walk["relations"]), "truncated": walk["truncated"], "missing_parts": missing, "asserted_facts_added": False, "causality_inferred": False}
        return {"world_structure": result, **{k: result[k] for k in ("components", "states", "variables", "interactions", "conditions", "transformations", "laws", "models", "observations", "missing_parts")}, "business_status": "PARTIAL_RESULT" if walk["truncated"] else "PREREQUISITES_MISSING" if missing else "BUSINESS_RESULT_COMPLETE"}

    if op == "representation.g123.crosswalk.v042":
        rid = str(p.get("record_id", "")); walk = _walk(ctx, [rid], p.get("depth", 2), p.get("edge_budget", 1800), 200); kinds = {"G1": {"semantic_proposition", "assertion", "linguistic_frame"}, "G2": {"concept", "knowledge", "mathematical_expression", "explanatory_model"}, "G3": {"phenomenon", "entity", "world_state", "observation", "scientific_variable", "scientific_parameter", "scientific_model", "typed_world_representation"}}
        groups = {name: [x for x in walk["records"] if _kind(ctx, x["id"]) in allowed] for name, allowed in kinds.items()}
        id_set = {x["id"] for x in walk["records"]}; links = []
        for edge in walk["relations"]:
            s, o = edge.get("subject_id"), edge.get("object_id")
            if s in id_set and o in id_set:
                sk, ok = _kind(ctx, s), _kind(ctx, o)
                sf = next((g for g, allowed in kinds.items() if sk in allowed), None); of = next((g for g, allowed in kinds.items() if ok in allowed), None)
                if sf and of and sf != of:
                    links.append({"edge": edge, "from_form": sf, "to_form": of, "link_basis": "persisted_explicit_edge", "equivalence_claimed": False})
        present = [k for k, v in groups.items() if v]; missing = [k for k, v in groups.items() if not v]
        unsupported = [f"{a}->{b}" for a, b in (("G1", "G2"), ("G2", "G3")) if not any({x["from_form"], x["to_form"]} == {a, b} for x in links)]
        return {**groups, "crosswalks": links, "unsupported_transitions": unsupported, "present_forms": present, "missing_forms": missing, "provenance_ids": _source_ids(walk["records"]), "truncated": walk["truncated"], "business_status": "PARTIAL_RESULT" if walk["truncated"] else "PREREQUISITES_MISSING" if missing or unsupported else "BUSINESS_RESULT_COMPLETE"}

    if op == "history.event.context.resolve_v042":
        eid = str(p.get("event_id", "")); walk = _walk(ctx, [eid], p.get("depth", 3), p.get("edge_budget", 2000), 200); role = {"periods": {"world_period", "temporal_frame"}, "territories": {"geographic_region", "territory", "place"}, "entities": {"entity", "organization", "person", "civilization"}, "concepts": {"concept", "knowledge", "semantic_proposition"}, "trees": {"taxonomy_tree", "taxonomy_category", "taxonomy_tree_variant"}}
        collected = {k: [] for k in role}
        for item in walk["records"]:
            kind = _kind(ctx, item["id"])
            for group, kinds in role.items():
                if kind in kinds: collected[group].append(item)
        tree_links = []
        for edge in walk["relations"]:
            if edge.get("predicate") in {"MEMBER_OF", "TREE_MEMBERSHIP", "BELONGS_TO_TREE", "IN_TREE"} and (_kind(ctx, edge.get("object_id")) in role["trees"] or _kind(ctx, edge.get("subject_id")) in role["trees"]):
                tree_links.append(edge)
        missing = [k for k, v in collected.items() if not v]
        return {"event": _node(ctx, eid), **collected, "tree_memberships": tree_links, "relations": walk["relations"], "provenance_ids": _source_ids(walk["records"]), "missing_parts": missing, "truncated": walk["truncated"], "causality_inferred": False, "business_status": "PARTIAL_RESULT" if walk["truncated"] else "PREREQUISITES_MISSING" if missing else "BUSINESS_RESULT_COMPLETE"}

    if op == "domain.vertical.exploit_v042":
        domain = str(p.get("domain", "unknown")); limit = min(max(int(p.get("limit", 200)), 1), 1000); ids = [str(x) for x in p.get("record_ids", []) if x]
        if not ids and p.get("query"):
            hits = ctx.store.search(str(p["query"]), limit=limit)
            ids = [str(x["id"]) for x in hits if not domain or domain == "unknown" or x.get("domain") == domain]
        walk = _walk(ctx, ids, 2, p.get("edge_budget", 1500), 200)
        records = walk["records"]
        # Domain is a retrieval context, not a hard ontology wall. Preserve
        # linked cross-domain records and expose their persisted domain labels.
        forms = _forms_v042(ctx, records)
        methods = [x for x in records if _kind(ctx, x["id"]) in {"method", "procedural_knowledge", "method_experience"}]
        constraints = [{"record_id": x["id"], "conditions": x.get("conditions"), "prerequisites": x.get("prerequisites"), "unit": x.get("unit"), "valid_time": x.get("valid_time"), "epistemic_status": x.get("epistemic_status")} for x in records if any(x.get(k) for k in ("conditions", "prerequisites", "unit", "valid_time"))]
        present = [k for k, v in forms.items() if v]
        domain_counts = defaultdict(int)
        for record in records:
            domain_counts[str(record.get("domain") or record.get("semantic_domain") or "UNSPECIFIED")] += 1
        return {"domain": domain, "records_by_form": forms, "linked_relations": walk["relations"], "methods": methods, "constraints": constraints, "record_count": len(records), "linked_domain_counts": dict(domain_counts), "domain_is_context_not_filter": True, "forms_present": present, "missing_forms": [k for k in FORM_KINDS if k not in present], "truncated": walk["truncated"], "business_status": "PARTIAL_RESULT" if walk["truncated"] else "PREREQUISITES_MISSING" if len(present) < 2 else "STRUCTURAL_RESULT_COMPLETE", "specialized_engine_created": False}

    if op == "science.shomate.source.extract_v042":
        url = str(p.get("source_url", "")).strip(); parsed = urlparse(url); query = parse_qs(parsed.query)
        host_registry = ctx.metadata.get("source_registry") or engine.source_registry
        host = (parsed.hostname or "").lower().rstrip(".")
        if parsed.scheme != "https" or host != "webbook.nist.gov" or parsed.path != "/cgi/cbook.cgi" or not query.get("ID") or "@" in parsed.netloc:
            return {"status": "BLOCKED", "missing_parts": ["allowlisted_nist_chemistry_webbook_species_url"], "raw_source_persisted": False}
        if not host_registry.permits(host):
            return {"status": "EXTERNAL_DEPENDENCY_REQUIRED", "missing_parts": ["explicit_exact_host_allowlist", "identified_source_terms_and_attribution"], "raw_source_persisted": False}
        policy = next((x for x in host_registry.describe() if x.get("host") == host), {})
        if "NIST" not in str(policy.get("provider", "") + policy.get("license", "")).upper() or not policy.get("terms_url") or not policy.get("attribution"):
            return {"status": "BLOCKED", "missing_parts": ["identified_NIST_policy"], "raw_source_persisted": False}
        normalized_url = f"https://{host}{parsed.path}?{parsed.query}"
        for row in ctx.store.db.execute("SELECT payload FROM nodes WHERE kind='source'").fetchall():
            cached_source = json.loads(row[0])
            if cached_source.get("uri") != normalized_url or cached_source.get("source_body_persisted") is not False:
                continue
            cached_models = [json.loads(model_row[0]) for model_row in ctx.store.db.execute("SELECT payload FROM nodes WHERE kind='scientific_model'").fetchall()]
            cached_models = [model for model in cached_models if model.get("record_type") == "shomate_model_v042" and model.get("source_id") == cached_source.get("id") and str(model.get("cas")) == str(p.get("cas") or query["ID"][0])]
            complete = [model for model in cached_models if set(model.get("coefficient_ids", {})) == set("ABCDEFGH") and all(_node(ctx, pid) for pid in model.get("coefficient_ids", {}).values())]
            if complete:
                return {"status": "CACHE_REUSED", "source_id": cached_source["id"], "source_url": normalized_url,
                        "content_hash": cached_source.get("content_hash"), "model_ids": [model["id"] for model in complete],
                        "coefficient_count": sum(len(model["coefficient_ids"]) for model in complete),
                        "temperature_ranges": [{"model_id": model["id"], "min_k": model["temperature_min_k"], "max_k": model["temperature_max_k"]} for model in complete],
                        "raw_source_persisted": False, "source_body_persisted": False,
                        "acquisition_mode": "reused_local_selected_fields_cache", "attribution": policy.get("attribution"),
                        "license_status": policy.get("license"), "parameters_are_source_reports_not_measurements": True}
        got = acquire(url, host_registry.hosts(), max_bytes=1_500_000, timeout=25, before_request=host_registry.before_request)
        tables = _parse_shomate_tables(got.text)
        cas = str(p.get("cas") or query["ID"][0]).strip()
        species = str(p.get("species", "")).strip()
        if not species or not tables:
            return {"status": "PARTIAL_RESULT", "source_url": got.url, "content_hash": got.content_hash, "species": species, "cas": cas, "temperature_ranges": tables, "raw_source_persisted": False, "missing_parts": ["species_label" if not species else "complete_typed_Shomate_coefficient_table"]}
        source_id = got.source_id
        source_was_persisted = _node(ctx, source_id) is not None
        source_policy = {"provider": policy.get("provider"), "attribution": policy.get("attribution"), "license": policy.get("license"), "terms_url": policy.get("terms_url"), "independence_group": policy.get("independence_group"), "source_role": policy.get("source_role"), "raw_source_persisted": False, "selected_typed_fields_only": True}
        ctx.store.put_node({"id": source_id, "record_type": "v042_selected_source_read", "title": str((got.metadata or {}).get("title") or species), "uri": got.url, "domain": "chemistry_and_thermochemistry", "provider": policy.get("provider"), "source_role": policy.get("source_role"), "independence_group": policy.get("independence_group"), "content_hash": got.content_hash, "media_type": got.media_type, "epistemic_status": "observed_read", "source_policy": source_policy, "extraction_status": "selected_shomate_rows_extracted", "source_body_persisted": False, "created_at": utc_now()}, "source")
        models, coefficient_count = [], 0
        unit_map = dict(COEFFICIENT_UNITS)
        for index, table in enumerate(tables):
            model_id = stable_identifier("uwg.v042.shomate.model", cas, table["temperature_min_k"], table["temperature_max_k"], got.content_hash)
            coeff_ids = {}
            for letter, value in table["coefficients"].items():
                pid = stable_identifier("uwg.v042.shomate.coefficient", model_id, letter)
                ctx.store.put_node({"id": pid, "record_type": "shomate_coefficient_v042", "label": f"Shomate coefficient {letter} for {species}", "species": species, "cas": cas, "coefficient": letter, "value": value, "unit": unit_map[letter], "dimensionless_temperature_variable": "t=T(K)/1000", "temperature_min_k": table["temperature_min_k"], "temperature_max_k": table["temperature_max_k"], "source_id": source_id, "provenance_ids": [source_id], "epistemic_status": "source_attributed", "source_locator": f"{table['source_locator']}; row {letter}", "created_at": utc_now()}, "scientific_parameter")
                coeff_ids[letter] = pid; coefficient_count += 1
                ctx.store.put_edge({"id": stable_identifier("uwg.v042.shomate.coefficient-edge", pid, model_id), "subject_id": pid, "predicate": "COEFFICIENT_OF", "object_id": model_id, "epistemic_status": "source_attributed", "provenance_ids": [source_id], "evidence_ids": [source_id], "semantic": {"description": f"The selected NIST table reports coefficient {letter} for this species and interval."}, "context": {"source_locator": f"{table['source_locator']}; row {letter}"}, "conditions": [f"{table['temperature_min_k']} K <= T <= {table['temperature_max_k']} K"], "scientific_demonstration_claimed": False})
            model = {"id": model_id, "record_type": "shomate_model_v042", "label": f"Shomate gas-phase thermochemistry model for {species}", "species": species, "cas": cas, "domain": "chemistry_and_thermochemistry", "phase": "gas", "equations": SHOMATE_EQUATIONS, "coefficient_ids": coeff_ids, "temperature_min_k": table["temperature_min_k"], "temperature_max_k": table["temperature_max_k"], "temperature_transform": "t=T(K)/1000", "reference": table["reference"], "source_id": source_id, "provenance_ids": [source_id], "epistemic_status": "source_attributed_model", "source_locator": table["source_locator"], "source_body_persisted": False, "empirical_validation_established": False, "created_at": utc_now()}
            ctx.store.put_node(model, "scientific_model")
            ctx.store.put_edge({"id": stable_identifier("uwg.v042.shomate.model-source", model_id, source_id), "subject_id": source_id, "predicate": "SOURCE_FOR", "object_id": model_id, "epistemic_status": "source_attributed", "provenance_ids": [source_id], "evidence_ids": [source_id], "context": {"source_locator": table["source_locator"]}, "scientific_demonstration_claimed": False})
            models.append(model_id)
        if not source_was_persisted:
            ctx.store.save_event("v042.shomate_source.extracted", {"source_id": source_id, "model_ids": models, "coefficient_count": coefficient_count, "raw_source_persisted": False})
        return {"status": "BUSINESS_RESULT_COMPLETE", "source_id": source_id, "source_url": got.url, "content_hash": got.content_hash, "model_ids": models, "coefficient_count": coefficient_count, "temperature_ranges": [{"model_id": model_id, "min_k": item["temperature_min_k"], "max_k": item["temperature_max_k"]} for model_id, item in zip(models, tables)], "raw_source_persisted": False, "source_body_persisted": False, "attribution": policy.get("attribution"), "license_status": policy.get("license"), "parameters_are_source_reports_not_measurements": True}

    if op == "science.shomate.dataset.validate_v042":
        mid = str(p.get("model_id", "")); model = _node(ctx, mid)
        if not model or model.get("record_type") != "shomate_model_v042":
            return {"model_id": mid, "valid": False, "missing_coefficients": list("ABCDEFGH"), "unit_checks": [], "temperature_range": None, "provenance_ids": [], "limitations": ["model not found or is not a V0.42 source-extracted Shomate model"]}
        coeffs, missing, checks = {}, [], []
        for letter, pid in model.get("coefficient_ids", {}).items():
            record = _node(ctx, pid)
            if not record: missing.append(letter); continue
            coeffs[letter] = record
            if record.get("coefficient") != letter or record.get("source_id") != model.get("source_id") or record.get("temperature_min_k") != model.get("temperature_min_k") or record.get("temperature_max_k") != model.get("temperature_max_k"):
                missing.append(f"{letter}:model_source_or_interval_match")
            try:
                import pint
                ur = pint.UnitRegistry()
                expected = COEFFICIENT_UNITS[letter]
                checks.append({"coefficient": letter, "unit": record.get("unit"), "expected": expected, "compatible": (1 * ur(record["unit"])).dimensionality == (1 * ur(expected)).dimensionality})
            except Exception as exc:
                checks.append({"coefficient": letter, "unit": record.get("unit"), "expected": COEFFICIENT_UNITS[letter], "compatible": False, "error": type(exc).__name__})
        if set(coeffs) != set("ABCDEFGH"):
            missing.extend(sorted(set("ABCDEFGH") - set(coeffs)))
        source = _node(ctx, model.get("source_id"))
        if not source or source.get("source_body_persisted") is not False:
            missing.append("source_provenance_or_body_retention_policy")
        valid = not missing and len(checks) == 8 and all(x.get("compatible") for x in checks) and float(model.get("temperature_min_k", 0)) < float(model.get("temperature_max_k", 0))
        return {"model_id": mid, "valid": valid, "missing_coefficients": sorted(set(missing)), "unit_checks": checks, "temperature_range": {"min_k": model.get("temperature_min_k"), "max_k": model.get("temperature_max_k")}, "provenance_ids": list(model.get("provenance_ids", [])), "limitations": ["unit compatibility and source completeness are structural checks, not independent scientific validation", "parameter uncertainty is not supplied by the selected table representation"]}

    if op == "science.shomate.evaluate_v042":
        mid = str(p.get("model_id", "")); model = _node(ctx, mid); t = float(p.get("temperature_k", 0))
        if not model or model.get("record_type") != "shomate_model_v042":
            return {"calculation_id": None, "business_status": "PREREQUISITES_MISSING", "missing_parts": ["persisted_v042_shomate_model"], "scientific_validation_established": False}
        validation = registry.invoke("science.shomate.dataset.validate_v042", ctx, {"model_id": mid})
        if not validation["valid"]:
            return {"calculation_id": None, "business_status": "PREREQUISITES_MISSING", "missing_parts": validation["missing_coefficients"], "scientific_validation_established": False}
        lo, hi = float(model["temperature_min_k"]), float(model["temperature_max_k"])
        if not lo <= t <= hi:
            return {"calculation_id": None, "business_status": "PREREQUISITES_MISSING", "missing_parts": [f"temperature_outside_valid_interval:{lo}..{hi}K"], "scientific_validation_established": False}
        coefficients = {k: float(_node(ctx, v)["value"]) for k, v in model["coefficient_ids"].items()}
        x = t / 1000.0
        if x <= 0 or not math.isfinite(x):
            raise ValueError("temperature must be finite and positive in kelvin")
        a,b,c,d,e,f,g,h = [coefficients[k] for k in "ABCDEFGH"]
        cp = a + b*x + c*x*x + d*x**3 + e/(x*x)
        enthalpy = a*x + b*x*x/2 + c*x**3/3 + d*x**4/4 - e/x + f - h
        entropy = a*math.log(x) + b*x + c*x*x/2 + d*x**3/3 - e/(2*x*x) + g
        output = {"Cp": {"value": cp, "unit": "J/mol/K"}, "Hcorr": {"value": enthalpy, "unit": "kJ/mol"}, "S": {"value": entropy, "unit": "J/mol/K"}}
        calculation_id = None
        if p.get("persist"):
            calculation_id = stable_identifier("uwg.v042.shomate.calculation", mid, t)
            ctx.store.put_node({"id": calculation_id, "record_type": "source_coefficient_calculation_v042", "model_id": mid, "species": model.get("species"), "temperature_k": t, "values": output, "input_coefficient_ids": list(model["coefficient_ids"].values()), "provenance_ids": model.get("provenance_ids", []), "epistemic_status": "computed_from_source_attributed_parameters", "calculation_method": "explicit Shomate equations with t=T/1000", "observation": False, "simulation": False, "empirical_validation_established": False, "created_at": utc_now()}, "scientific_calculation_v042")
        return {"calculation_id": calculation_id, "model_id": mid, "species": model.get("species"), "temperature_k": t, "temperature_valid": True, "values": output, "units": {"Cp": "J/mol/K", "Hcorr": "kJ/mol", "S": "J/mol/K"}, "provenance_ids": model.get("provenance_ids", []), "calculation_is_not_observation": True, "simulation_performed": False, "scientific_validation_established": False, "business_status": "BUSINESS_RESULT_COMPLETE", "persisted": bool(calculation_id)}

    if op == "science.shomate.interval.compare_v042":
        species = str(p.get("species", "")).casefold(); boundary = float(p.get("boundary_temperature_k", 0))
        rows = ctx.store.db.execute("SELECT payload FROM nodes WHERE kind='scientific_model'").fetchall()
        models = [json.loads(x[0]) for x in rows if json.loads(x[0]).get("record_type") == "shomate_model_v042" and str(json.loads(x[0]).get("species", "")).casefold() == species]
        left = [x for x in models if float(x.get("temperature_max_k", 0)) == boundary]; right = [x for x in models if float(x.get("temperature_min_k", 0)) == boundary]
        if not left or not right:
            return {"species": species, "boundary_temperature_k": boundary, "models": [x["id"] for x in models], "left_values": None, "right_values": None, "differences": None, "continuity_status": "PREREQUISITES_MISSING", "missing_parts": ["adjacent_ranges_with_shared_boundary"], "empirical_validation_claimed": False}
        lv = registry.invoke("science.shomate.evaluate_v042", ctx, {"model_id": left[0]["id"], "temperature_k": boundary})["values"]
        rv = registry.invoke("science.shomate.evaluate_v042", ctx, {"model_id": right[0]["id"], "temperature_k": boundary})["values"]
        diffs = {k: {"value": rv[k]["value"] - lv[k]["value"], "unit": lv[k]["unit"]} for k in lv}
        return {"species": species, "boundary_temperature_k": boundary, "models": [left[0]["id"], right[0]["id"]], "left_values": lv, "right_values": rv, "differences": diffs, "continuity_status": "COMPUTED_BOUNDARY_DIFFERENCE", "empirical_validation_claimed": False, "interpretation": "Numerical continuity comparison of two coefficient ranges at their shared boundary; not an independent observation."}

    if op == "science.calculation.observation.compare_v042":
        calc_id, obs_id = str(p.get("calculation_id", "")), str(p.get("observation_id", "")); calc, obs = _node(ctx, calc_id), _node(ctx, obs_id)
        missing = []
        if not calc: missing.append("calculation_record")
        if not obs: missing.append("observation_record")
        if missing:
            return {"comparable": False, "residual": None, "unit_conversion": None, "missing_parts": missing, "interpretation": "No comparison performed."}
        if obs.get("record_type") in {"scientific_observation_candidate", "physical_quantity_observation_candidate"} or obs.get("epistemic_status") in {"candidate", "source_unit_normalization_candidate"}:
            missing.append("observation_is_not_established_quantitative_measurement")
        values = calc.get("values", {})
        key = p.get("quantity") or "Cp"
        pred, observed = values.get(key), obs.get("value")
        if not isinstance(pred, dict) or not isinstance(observed, (int, float)):
            missing.append("matched_numeric_quantity")
        source_unit = pred.get("unit") if isinstance(pred, dict) else None
        target_unit = obs.get("unit")
        residual = None; conversion = None
        if source_unit and target_unit and isinstance(observed, (int, float)):
            try:
                import pint
                ur = pint.UnitRegistry(); converted = (float(observed) * ur(target_unit)).to(source_unit).magnitude
                residual = {"value": float(pred["value"]) - float(converted), "unit": source_unit}; conversion = {"from": target_unit, "to": source_unit, "value": float(converted)}
            except Exception:
                missing.append("compatible_units_and_conversion")
        else:
            missing.append("observation_unit")
        return {"comparable": not missing, "residual": residual, "unit_conversion": conversion, "missing_parts": missing, "interpretation": "Residual is a numerical difference only; it does not establish model validity." if not missing else "Comparison blocked because observation, quantity, context or units are insufficient."}

    raise ValueError(f"No V0.42 implementation for {op}")


def install_active_knowledge_connection_v042(engine, registry):
    existing = {x["name"] for x in registry.descriptors()}
    for family, key, description in SPECS:
        if key in existing:
            raise ValueError(f"duplicate V0.42 operation {key}")
        inputs, outputs = FIELDS[key]
        def handler(ctx, payload, _op=key):
            if not isinstance(payload, dict):
                raise ValueError("V0.42 inputs must be an object")
            return _run(_op, ctx, payload, registry, engine)
        registry.register(CapabilityDescriptor(name=key, version="0.42", description=description,
                                                inputs=[f"field: {x}; handler validates conditional requirements" for x in inputs],
                                                outputs=[f"result: {x}" for x in outputs]), handler)
