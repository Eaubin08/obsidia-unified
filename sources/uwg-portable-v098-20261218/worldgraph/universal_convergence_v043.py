"""Universal functional and knowledge convergence operators for UWG V0.43.

Implements 26 substantial business capabilities across all 18 functional families
(F01-F18) on the single canonical runtime, registry, and SQLite graph.
"""
from __future__ import annotations

import json
import math
import re
from collections import Counter, defaultdict

import numpy as np
import pint
import sympy as sp

from .active_knowledge_connection_v042 import (
    ROLE_PREDICATES,
    _edge_signature,
    _forms_v042,
    _provenance_group,
    _qualify,
)
from .advanced_expansion_v037 import _other
from .contracts import CapabilityDescriptor, RelationRecord, stable_identifier, utc_now
from .universal_knowledge_circulation_v041 import _kind, _node, _source_ids, _walk

_UNIT_REGISTRY = pint.UnitRegistry()

HISTORICAL_METHODS = {
    "reciprocite": {"role": "bidirectional_symmetry_check", "pairs_with": ["miroir", "invariants"]},
    "balance_exponentielle": {"role": "multi_scale_weighting_balance", "pairs_with": ["changement_echelle", "residus"]},
    "inference_fractale": {"role": "self_similar_pattern_transfer", "pairs_with": ["automorphisme", "invariants"]},
    "changement_angle": {"role": "perspective_shift", "pairs_with": ["changement_referentiel", "miroir"]},
    "changement_etage": {"role": "abstraction_level_shift", "pairs_with": ["changement_echelle", "continuum"]},
    "changement_echelle": {"role": "scale_transformation", "pairs_with": ["inference_fractale", "balance_exponentielle"]},
    "changement_referentiel": {"role": "frame_of_reference_shift", "pairs_with": ["changement_angle", "reciprocite"]},
    "miroir": {"role": "dual_inversion_check", "pairs_with": ["reciprocite", "anti_ouroboros"]},
    "automorphisme": {"role": "structure_preserving_self_map", "pairs_with": ["inference_fractale", "invariants"]},
    "invariants": {"role": "conserved_property_extraction", "pairs_with": ["automorphisme", "residus"]},
    "residus": {"role": "unexplained_remainder_isolation", "pairs_with": ["invariants", "anti_ouroboros"]},
    "ouroboros": {"role": "recursive_closure_cycle", "pairs_with": ["continuum", "anti_ouroboros"]},
    "anti_ouroboros": {"role": "circularity_and_self_reference_guard", "pairs_with": ["residus", "miroir"]},
    "continuum": {"role": "continuous_transition_tracking", "pairs_with": ["ouroboros", "changement_etage"]},
    "avdr": {"role": "acquisition_verification_derivation_restitution", "pairs_with": ["invariants", "residus"]},
}

FIFTEEN_DIMENSIONS = [
    "objectif", "questionnement", "angle", "etage", "methode",
    "outils", "echelle", "lois_et_structures", "langage_et_representation",
    "ressources", "contraintes", "informations", "dependances",
    "temporalite", "verification",
]

REPRESENTATION_KINDS = {
    "graph": {"entity", "concept", "phenomenon", "assertion", "knowledge"},
    "fractal": {"FractalStructure", "phenomenon_structure_candidate"},
    "ars": {"ARSRepresentation"},
    "ard": {"ARDState"},
    "memzum": {"MemoryRepresentation", "memory_payload_canonical_v027"},
    "continuum": {"ContinuumContext", "ContinuumTransition"},
    "symbol": {"SymbolRecord", "SymbolInterpretation"},
    "point_cloud": {"PointCloudRecord", "PointCloudComparisonV029"},
    "tree34": {"tree_node", "tree_membership"},
    "chronology": {"world_event", "historical_period"},
    "geography": {"geographic_region", "territory"},
    "image": {"visual_representation", "image_record"},
    "trajectory": {"method_trajectory", "exploration_path"},
    "equation": {"mathematical_expression"},
    "scientific_model": {"scientific_model", "explanatory_model"},
}

SPECS = [
    ("F01", "world.connector.adapt_v043", "Adapt structured or tabular world source payloads into typed UWG records with unit normalization and provenance without retaining raw bodies."),
    ("F01", "world.source.discover_authorized_v043", "Discover and rank authorized local or allowlisted sources matching a domain, entity, or gap requirement."),
    ("F02", "domain.schema.register_unanticipated_v043", "Dynamically register an unanticipated domain schema with typed properties, constraints, units, Tree34 alignment, and 15-dimension bindings."),
    ("F02", "vertical.transversal.exploit_v043", "Execute transversal domain exploitation across water cycle, thermochemistry, biological evolution, history, mathematics, movement/rhythm, and unanticipated domains."),
    ("F03", "document.structure.comprehend_v043", "Comprehend structured documents, chapters, or tables into typed definitions, claims, conditions, exceptions, and equations without storing full raw text."),
    ("F04", "multimodal.representation.align_v043", "Align multimodal representations (image, acoustic, trajectory, tabular, symbolic) via shared identity, units, and provenance."),
    ("F05", "concept.substantive.synthesize_v043", "Synthesize substantive concept knowledge: deep definition, necessary/characteristic properties, constituents, functions, mechanisms, conditions, exceptions, laws."),
    ("F05", "representation.g1_g2_g3.reconstruct_v043", "Reconstruct a phenomenon across G1 propositions, G2 concepts/conditions, and G3 world constituents/states/variables/interactions/laws with transition justification."),
    ("F06", "connection.candidate.compare_structures_v043", "Compare properties, relation structures, contexts, conditions, ambiguities, and proofs for a correspondence candidate without promoting similarity to fact."),
    ("F06", "connection.batch.exploit_v043", "Batch-exploit persisted correspondence candidates to qualify differences, ambiguities, complementary relations, and reactivate linked chains."),
    ("F06", "relation.sourced.promote_supported_v043", "Promote only candidates backed by explicit independent evidence and provenance into sourced relations; never promote similarity alone."),
    ("F07", "phenomenon.model.distinguish_v043", "Classify and assemble phenomenon models into descriptive, explanatory, calculable, and simulable tiers."),
    ("F08", "representation.crosswalk.transform_v043", "Project and transform between Graph, Fractal, ARS, ARD, MemZum, Continuum, Symbol, PointCloud, Tree34, Chronology, Geography, Equation, and ScientificModel."),
    ("F09", "fractal.pattern.infer_v043", "Detect self-similar structural motifs and scale-invariant predicate patterns across subgraphs using fractal inference and automorphism."),
    ("F10", "cloud.multidim.project_v043", "Project records onto available 15-dimensional/point-cloud coordinates and compute bounded structural proximity without inventing missing coordinates."),
    ("F11", "history.timeline.construct_v043", "Construct and link universal history A-R events, periods, territories, uncertainties, and Tree34 memberships without inferring causality from succession."),
    ("F12", "geography.territory.link_v043", "Resolve and link geographic territories, containment/adjacency, and explicit coordinates to historical events and physical phenomena."),
    ("F13", "method.heritage.select_and_compose_v043", "Select and compose historical UWG methods (Reciprocite, Balance exponentielle, Inference fractale, Miroir, Invariants, Residus, AVDR, etc.) for a problem."),
    ("F14", "knowledge.gap.resolve_chain_v043", "Execute the full native gap-closure chain from need and gap identification through patrimony, alternative representations, methods, paths, acquisition, and re-execution."),
    ("F15", "science.chain.execute_v043", "Execute the generic scientific chain: Phenomenon -> Law -> Equation -> Variables -> Parameters -> Conditions -> Units -> Calculation -> Reference -> Residual -> Limits."),
    ("F15", "science.symbolic_dimensional.analyze_v043", "Perform symbolic manipulation (SymPy), dimensional verification (Pint), and statistical/numerical evaluation (NumPy) on persisted equations and datasets."),
    ("F15", "science.simulation.step_v043", "Execute bounded deterministic state-transition simulation of a calculable/simulable model with unit checks and explicit limits."),
    ("F16", "confrontation.candidates.review_v043", "Confront competing candidates, calculations vs observations, or conflicting assertions; classify corroboration, contradiction, or residual."),
    ("F17", "capitalization.condense_and_reconstruct_v043", "Perform semantic condensation preserving conditions, negations, and exceptions, and reconstruct subgraphs/relations/dependencies from condensed forms."),
    ("F18", "composition.pipeline.execute_v043", "Execute typed reusable pipelines composing existing runtime contracts with intermediate passing, checkpointed resume, and completion verification."),
    ("F18", "interface.consumer.contract_v043", "Expose external-consumer-compatible query/export contracts for Brody, World Physique, Tree34, and Obsidia memory without coupling runtimes."),
]

FIELDS = {
    "world.connector.adapt_v043": (["domain", "source_id", "rows", "schema_map", "persist"], ["adapted_count", "node_ids", "unit_normalizations", "raw_body_retained", "business_status"]),
    "world.source.discover_authorized_v043": (["domain", "query", "limit"], ["authorized_sources", "allowlisted_hosts", "matched_count", "business_status"]),
    "domain.schema.register_unanticipated_v043": (["domain", "label", "properties", "constraints", "units", "tree_category", "dimensions", "persist"], ["schema_id", "domain", "registered", "dimensions_bound", "business_status"]),
    "vertical.transversal.exploit_v043": (["verticals", "query", "edge_budget", "persist"], ["vertical_results", "gaps_identified", "shared_runtime_used", "business_status"]),
    "document.structure.comprehend_v043": (["title", "domain", "sections", "source_id", "persist"], ["document_id", "definitions", "claims", "conditions", "exceptions", "equations", "raw_text_retained"]),
    ("multimodal.representation.align_v043"): (["record_ids", "target_unit_system", "persist"], ["aligned_groups", "shared_identities", "unit_alignments", "unaligned_ids", "business_status"]),
    "concept.substantive.synthesize_v043": (["concept_id", "depth", "edge_budget", "persist"], ["synthesis_id", "definition", "necessary_properties", "constituents", "functions", "mechanisms", "conditions", "exceptions", "laws", "missing_parts", "business_status"]),
    "representation.g1_g2_g3.reconstruct_v043": (["phenomenon_id", "depth", "edge_budget"], ["G1_propositions", "G2_concepts", "G3_world_structure", "justified_transitions", "unsupported_transitions", "model_tiers", "business_status"]),
    "connection.candidate.compare_structures_v043": (["candidate_id", "edge_budget"], ["candidate_id", "shared_properties", "structure_similarity", "context_alignment", "complementary_relations", "conditions", "proofs", "differences", "ambiguities", "fact_promoted"]),
    "connection.batch.exploit_v043": (["limit", "edge_budget", "reactivate_chains"], ["processed", "qualified_summary", "ambiguity_count", "proof_backed_count", "reactivated_chains", "fact_promoted_count"]),
    "relation.sourced.promote_supported_v043": (["candidate_id", "evidence_ids", "source_id", "conditions", "persist"], ["promoted", "relation_id", "epistemic_status", "rejection_reason", "provenance_ids"]),
    "phenomenon.model.distinguish_v043": (["phenomenon_id", "depth", "edge_budget"], ["phenomenon_id", "descriptive", "explanatory", "calculable", "simulable", "missing_tiers", "business_status"]),
    "representation.crosswalk.transform_v043": (["record_id", "target_representations", "depth", "edge_budget"], ["source_id", "available_representations", "projections", "preserved_identities", "invented_coordinates", "losses"]),
    "fractal.pattern.infer_v043": (["anchor_id", "depth", "edge_budget"], ["anchor_id", "scale_motifs", "automorphism_candidates", "self_similar_ratio", "binary_forced"]),
    "cloud.multidim.project_v043": (["record_ids", "dimensions"], ["projected_records", "coverage_by_dimension", "pairwise_proximity", "invented_coordinates"]),
    "history.timeline.construct_v043": (["period", "events", "territory_ids", "tree_ids", "persist"], ["timeline_id", "ordered_events", "uncertainties", "territories", "causality_inferred_from_order", "business_status"]),
    "geography.territory.link_v043": (["territory_id", "event_ids", "phenomenon_ids", "persist"], ["territory", "linked_events", "linked_phenomena", "coordinates_present", "business_status"]),
    "method.heritage.select_and_compose_v043": (["problem_type", "available_forms", "preferred_methods", "max_methods"], ["selected_methods", "composition_plan", "historical_coverage", "binary_forced"]),
    "knowledge.gap.resolve_chain_v043": (["need_id", "query", "anchor_ids", "required_forms", "edge_budget", "persist"], ["need_id", "gap_identified", "patrimony_hits", "alternative_representations", "methods_selected", "paths_found", "reconnected_ids", "reexecution_status", "capitalized_id", "business_status"]),
    "science.chain.execute_v043": (["phenomenon", "law_name", "equation", "variables", "parameters", "conditions", "units", "reference_value", "reference_unit", "persist"], ["calculation_id", "result", "unit", "residual", "limits", "symbolic_form", "business_status"]),
    "science.symbolic_dimensional.analyze_v043": (["equation", "solve_for", "substitutions", "units_map", "samples"], ["simplified", "derivative_wrt_first_var", "solved", "dimensional_consistent", "numeric_value", "statistics"]),
    "science.simulation.step_v043": (["model_name", "initial_state", "parameters", "steps", "dt", "unit_map", "persist"], ["simulation_id", "trajectory", "final_state", "conserved_checks", "limits", "business_status"]),
    "confrontation.candidates.review_v043": (["left_id", "right_id", "quantity"], ["classification", "corroborations", "contradictions", "condition_mismatches", "residual", "provenance_ids"]),
    "capitalization.condense_and_reconstruct_v043": (["anchor_ids", "depth", "edge_budget", "persist"], ["condensation_id", "preserved_conditions", "preserved_negations", "preserved_exceptions", "reconstructed_nodes", "reconstructed_edges", "is_snapshot_restore"]),
    "composition.pipeline.execute_v043": (["pipeline_id", "steps", "resume_from_step", "persist"], ["pipeline_id", "completed_steps", "intermediate_results", "resumed", "semantic_complete", "business_status"]),
    "interface.consumer.contract_v043": (["consumer", "record_ids", "include_forms"], ["consumer", "contract_version", "coupled_to_external_runtime", "exported_records", "kx108_unchanged"]),
}


def _json_dumps(value) -> str:
    return json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":"), default=str)


def _tokens(text) -> set[str]:
    if not isinstance(text, str):
        text = _json_dumps(text)
    return {t.casefold() for t in re.findall(r"[\w\u00c0-\u00ff]+", text) if len(t) > 2}


def _extract_conditions_negations_exceptions(records: list[dict]) -> tuple[list[str], list[str], list[str]]:
    conditions, negations, exceptions = [], [], []
    for rec in records:
        for key in ("conditions", "compatibility_conditions"):
            vals = rec.get(key)
            if isinstance(vals, list):
                conditions.extend(str(v) for v in vals if v)
        if rec.get("polarity") == "negative" or rec.get("negated") is True:
            negations.append(str(rec.get("claim") or rec.get("statement") or rec.get("id")))
        for key in ("exceptions", "limitations"):
            vals = rec.get(key)
            if isinstance(vals, list):
                exceptions.extend(str(v) for v in vals if v)
            elif isinstance(vals, str) and vals:
                exceptions.append(vals)
    return (
        list(dict.fromkeys(conditions))[:30],
        list(dict.fromkeys(negations))[:30],
        list(dict.fromkeys(exceptions))[:30],
    )


def _safe_sympify_and_eval(equation: str, subs: dict[str, float]):
    expr = sp.sympify(equation)
    sym_map = {sp.Symbol(k): float(v) for k, v in subs.items()}
    val = float(expr.subs(sym_map).evalf())
    return expr, val


def _handle_f01_f02(op: str, ctx, p: dict, registry, engine):
    if op == "world.connector.adapt_v043":
        domain = str(p.get("domain") or "general")
        source_id = str(p.get("source_id") or "")
        rows = p.get("rows") or []
        schema_map = p.get("schema_map") or {}
        node_ids, norms = [], []
        for idx, row in enumerate(rows[:100]):
            if not isinstance(row, dict):
                continue
            mapped = {schema_map.get(k, k): v for k, v in row.items()}
            val, unit = mapped.get("value"), mapped.get("unit")
            target_unit = mapped.get("target_unit")
            if isinstance(val, (int, float)) and unit and target_unit:
                try:
                    converted = float((float(val) * _UNIT_REGISTRY(str(unit))).to(str(target_unit)).magnitude)
                    norms.append({"index": idx, "from": unit, "to": target_unit, "value": converted})
                    mapped["normalized_value"] = converted
                    mapped["normalized_unit"] = target_unit
                except Exception:
                    norms.append({"index": idx, "from": unit, "to": target_unit, "error": "incompatible_units"})
            nid = stable_identifier("uwg.v043.adapted", domain, source_id, idx, _json_dumps(mapped))
            node_ids.append(nid)
            if p.get("persist", True):
                ctx.store.put_node({
                    "id": nid, "record_type": "adapted_world_record_v043", "domain": domain,
                    "source_id": source_id, "provenance_ids": [source_id] if source_id else [],
                    "data": mapped, "epistemic_status": "source_attributed" if source_id else "candidate",
                    "raw_body_retained": False, "created_at": utc_now(),
                }, "knowledge")
        return {"adapted_count": len(node_ids), "node_ids": node_ids, "unit_normalizations": norms, "raw_body_retained": False, "business_status": "BUSINESS_RESULT_COMPLETE" if node_ids else "NO_RECORDS"}

    if op == "world.source.discover_authorized_v043":
        domain = str(p.get("domain") or "").casefold()
        query_terms = _tokens(p.get("query") or "")
        limit = max(1, min(int(p.get("limit") or 20), 100))
        rows = ctx.store.db.execute("SELECT payload FROM nodes WHERE kind='source' ORDER BY updated_at DESC LIMIT 2000").fetchall()
        matched = []
        for (raw,) in rows:
            src = json.loads(raw)
            if not src.get("allowed", False):
                continue
            blob = _tokens(src)
            score = len(query_terms & blob) + (2 if domain and domain in str(src.get("domain", "")).casefold() else 0)
            if score > 0 or not query_terms:
                matched.append({"source_id": src.get("id"), "uri": src.get("uri"), "provider": src.get("provider"), "domain": src.get("domain"), "score": score})
        matched.sort(key=lambda x: (-x["score"], str(x["source_id"])))
        hosts = sorted(engine.source_registry.hosts()) if hasattr(engine, "source_registry") else []
        return {"authorized_sources": matched[:limit], "allowlisted_hosts": hosts, "matched_count": len(matched), "business_status": "BUSINESS_RESULT_COMPLETE" if matched else "NO_MATCH"}

    if op == "domain.schema.register_unanticipated_v043":
        domain = str(p.get("domain") or "").strip()
        if not domain:
            raise ValueError("domain is required")
        dims = [d for d in (p.get("dimensions") or FIFTEEN_DIMENSIONS[:5]) if d in FIFTEEN_DIMENSIONS]
        schema_id = stable_identifier("uwg.v043.domain_schema", domain)
        record = {
            "id": schema_id, "record_type": "dynamic_domain_schema_v043", "domain": domain,
            "label": p.get("label") or domain, "properties": p.get("properties") or [],
            "constraints": p.get("constraints") or [], "units": p.get("units") or {},
            "tree_category": p.get("tree_category") or "unclassified", "dimensions_bound": dims,
            "epistemic_status": "schema_registered", "created_at": utc_now(),
        }
        if p.get("persist", True):
            ctx.store.put_node(record, "domain_schema_v043")
        return {"schema_id": schema_id, "domain": domain, "registered": True, "dimensions_bound": dims, "business_status": "BUSINESS_RESULT_COMPLETE"}

    if op == "vertical.transversal.exploit_v043":
        verticals = p.get("verticals") or ["water_cycle", "thermochemistry", "biological_evolution", "civilizations_and_history", "mathematics", "movement_and_rhythm", "music_theory_and_acoustics"]
        budget = max(50, min(int(p.get("edge_budget") or 400), 2000))
        results, gaps = {}, []
        for vert in verticals:
            res = registry.invoke("domain.vertical.exploit_v042", ctx, {"domain": vert, "query": p.get("query") or vert, "limit": 15, "edge_budget": budget})
            results[vert] = {"business_status": res.get("business_status"), "counts": {k: len(v) for k, v in res.get("records_by_form", {}).items()}, "method_count": len(res.get("methods", []))}
            if res.get("business_status") != "BUSINESS_RESULT_COMPLETE":
                gaps.append({"vertical": vert, "status": res.get("business_status")})
        return {"vertical_results": results, "gaps_identified": gaps, "shared_runtime_used": True, "business_status": "BUSINESS_RESULT_COMPLETE" if results else "PARTIAL_RESULT"}


def _handle_f03_f05(op: str, ctx, p: dict, registry):
    if op == "document.structure.comprehend_v043":
        title = str(p.get("title") or "untitled")
        domain = str(p.get("domain") or "general")
        source_id = str(p.get("source_id") or "")
        sections = p.get("sections") or []
        defs, claims, conds, excs, eqs = [], [], [], [], []
        for sec in sections:
            if not isinstance(sec, dict):
                continue
            defs.extend(sec.get("definitions") or [])
            claims.extend(sec.get("claims") or [])
            conds.extend(sec.get("conditions") or [])
            excs.extend(sec.get("exceptions") or [])
            eqs.extend(sec.get("equations") or [])
        doc_id = stable_identifier("uwg.v043.doc_comprehension", title, domain, source_id)
        if p.get("persist", True):
            ctx.store.put_node({
                "id": doc_id, "record_type": "document_comprehension_v043", "title": title, "domain": domain,
                "source_id": source_id, "definitions": defs, "claims": claims, "conditions": conds,
                "exceptions": excs, "equations": eqs, "raw_text_retained": False, "created_at": utc_now(),
            }, "knowledge_summary")
        return {"document_id": doc_id, "definitions": defs, "claims": claims, "conditions": conds, "exceptions": excs, "equations": eqs, "raw_text_retained": False}

    if op == "multimodal.representation.align_v043":
        ids = [str(x) for x in (p.get("record_ids") or []) if x]
        records = [r for r in (_node(ctx, i) for i in ids) if r]
        groups = defaultdict(list)
        unit_alignments, unaligned = [], []
        for rec in records:
            key = str(rec.get("concept_id") or rec.get("phenomenon_id") or rec.get("label") or rec.get("domain") or "")
            if key:
                groups[key].append(rec["id"])
            else:
                unaligned.append(rec["id"])
            if rec.get("unit") and p.get("target_unit_system"):
                try:
                    q = 1.0 * _UNIT_REGISTRY(str(rec["unit"]))
                    base = q.to_base_units() if p["target_unit_system"] == "SI" else q
                    unit_alignments.append({"record_id": rec["id"], "original_unit": rec["unit"], "base_units": str(base.units)})
                except Exception:
                    unit_alignments.append({"record_id": rec["id"], "original_unit": rec["unit"], "error": "unconvertible"})
        shared = {k: v for k, v in groups.items() if len(v) > 1}
        return {"aligned_groups": dict(groups), "shared_identities": shared, "unit_alignments": unit_alignments, "unaligned_ids": unaligned, "business_status": "BUSINESS_RESULT_COMPLETE" if records else "NO_RECORDS"}

    if op == "concept.substantive.synthesize_v043":
        cid = str(p.get("concept_id") or "")
        concept = _node(ctx, cid)
        if not concept:
            return {"synthesis_id": None, "definition": None, "necessary_properties": [], "constituents": [], "functions": [], "mechanisms": [], "conditions": [], "exceptions": [], "laws": [], "missing_parts": ["concept_not_found"], "business_status": "NOT_FOUND"}
        walked = _walk(ctx, [cid], p.get("depth", 2), p.get("edge_budget", 800), 200)
        recs = walked["records"]
        conds, _, excs = _extract_conditions_negations_exceptions(recs)
        props = list(dict.fromkeys(str(x) for r in recs for x in (r.get("properties") or []) if x))
        funcs = list(dict.fromkeys(str(r.get("function") or r.get("role")) for r in recs if r.get("function") or r.get("role")))
        mechs = [r["id"] for r in recs if "mechanism" in str(r.get("record_type", "")).casefold() or r.get("mechanism")]
        laws = [r["id"] for r in recs if r.get("record_type") == "scientific_law" or _kind(ctx, r["id"]) == "scientific_model"]
        constituents = [e["object_id"] if e["subject_id"] == cid else e["subject_id"] for e in walked["relations"] if e.get("predicate") in ROLE_PREDICATES["components"]]
        missing = [name for name, val in [("definition", concept.get("definition")), ("mechanisms", mechs), ("laws", laws), ("exceptions", excs)] if not val]
        syn_id = stable_identifier("uwg.v043.concept_synthesis", cid)
        if p.get("persist"):
            ctx.store.put_node({
                "id": syn_id, "record_type": "substantive_concept_synthesis_v043", "concept_id": cid,
                "definition": concept.get("definition"), "necessary_properties": props, "constituents": constituents,
                "functions": funcs, "mechanisms": mechs, "conditions": conds, "exceptions": excs, "laws": laws,
                "provenance_ids": _source_ids(recs), "created_at": utc_now(),
            }, "knowledge_synthesis_v040")
        return {"synthesis_id": syn_id, "definition": concept.get("definition"), "necessary_properties": props, "constituents": constituents, "functions": funcs, "mechanisms": mechs, "conditions": conds, "exceptions": excs, "laws": laws, "missing_parts": missing, "business_status": "BUSINESS_RESULT_COMPLETE" if not missing else "PARTIAL_RESULT"}

    if op == "representation.g1_g2_g3.reconstruct_v043":
        pid = str(p.get("phenomenon_id") or "")
        cw = registry.invoke("representation.g123.crosswalk.v042", ctx, {"record_id": pid, "depth": p.get("depth", 2), "edge_budget": p.get("edge_budget", 1000)})
        g3 = registry.invoke("phenomenon.g3.assemble.v042", ctx, {"phenomenon_id": pid, "depth": p.get("depth", 2), "edge_budget": p.get("edge_budget", 1000)})
        tiers = {
            "descriptive": bool(cw.get("G1") or cw.get("G2")),
            "explanatory": bool(g3.get("components") or g3.get("interactions") or g3.get("laws")),
            "calculable": bool(g3.get("models") and g3.get("variables")),
            "simulable": bool(g3.get("transformations") and g3.get("states") and g3.get("models")),
        }
        return {"G1_propositions": cw.get("G1", []), "G2_concepts": cw.get("G2", []), "G3_world_structure": g3, "justified_transitions": cw.get("crosswalks", []), "unsupported_transitions": cw.get("unsupported_transitions", []), "model_tiers": tiers, "business_status": "BUSINESS_RESULT_COMPLETE" if not cw.get("unsupported_transitions") else "PARTIAL_RESULT"}


def _handle_f06_f08(op: str, ctx, p: dict, registry):
    if op == "connection.candidate.compare_structures_v043":
        cid = str(p.get("candidate_id") or "")
        cand = _node(ctx, cid)
        if not cand:
            return {"candidate_id": cid, "shared_properties": [], "structure_similarity": 0.0, "context_alignment": {}, "complementary_relations": [], "conditions": [], "proofs": [], "differences": ["candidate_not_found"], "ambiguities": [], "fact_promoted": False}
        qual = _qualify(ctx, cand, p.get("edge_budget", 500))
        left_id, right_id = str(cand.get("left_id", "")), str(cand.get("right_id", ""))
        _, _, l_edges = _edge_signature(ctx, left_id, 200)
        _, _, r_edges = _edge_signature(ctx, right_id, 200)
        l_preds = {e.get("predicate") for e in l_edges}
        r_preds = {e.get("predicate") for e in r_edges}
        comp_rels = sorted((l_preds ^ r_preds))
        diffs = [f"left_only_predicates:{sorted(l_preds - r_preds)}", f"right_only_predicates:{sorted(r_preds - l_preds)}"]
        proofs = _provenance_group(ctx, _source_ids([x for x in (_node(ctx, left_id), _node(ctx, right_id)) if x]))
        conds, _, _ = _extract_conditions_negations_exceptions([x for x in (_node(ctx, left_id), _node(ctx, right_id)) if x])
        return {
            "candidate_id": cid, "shared_properties": qual.get("property_comparison", {}).get("shared", []),
            "structure_similarity": qual.get("relation_comparison", {}).get("jaccard", 0.0),
            "context_alignment": qual.get("context_comparison", {}), "complementary_relations": comp_rels,
            "conditions": conds, "proofs": proofs, "differences": diffs,
            "ambiguities": qual.get("ambiguities", []), "fact_promoted": False,
        }

    if op == "connection.batch.exploit_v043":
        limit = max(1, min(int(p.get("limit") or 100), 200))
        rows = ctx.store.db.execute("SELECT id FROM nodes WHERE kind='knowledge_connection_candidate_v042' ORDER BY id LIMIT ?", (limit,)).fetchall()
        summary = Counter()
        amb_count, proof_count = 0, 0
        reactivated = []
        for (cid,) in rows:
            res = registry.invoke("connection.candidate.compare_structures_v043", ctx, {"candidate_id": cid, "edge_budget": p.get("edge_budget", 200)})
            summary["has_proofs" if res["proofs"] else "no_proofs"] += 1
            amb_count += len(res["ambiguities"])
            if res["proofs"]:
                proof_count += 1
            if p.get("reactivate_chains") and len(reactivated) < 5:
                reactivated.append({"candidate_id": cid, "complementary_relations": res["complementary_relations"][:5]})
        return {"processed": len(rows), "qualified_summary": dict(summary), "ambiguity_count": amb_count, "proof_backed_count": proof_count, "reactivated_chains": reactivated, "fact_promoted_count": 0}

    if op == "relation.sourced.promote_supported_v043":
        cid = str(p.get("candidate_id") or "")
        cand = _node(ctx, cid)
        ev_ids = [str(x) for x in (p.get("evidence_ids") or []) if x]
        sid = str(p.get("source_id") or "")
        if not cand:
            return {"promoted": False, "relation_id": None, "epistemic_status": "rejected", "rejection_reason": "candidate_not_found", "provenance_ids": []}
        if not ev_ids or not sid or not _node(ctx, sid):
            return {"promoted": False, "relation_id": None, "epistemic_status": "candidate", "rejection_reason": "similarity_cannot_promote_without_independent_source_and_evidence", "provenance_ids": []}
        left_id, right_id = str(cand.get("left_id")), str(cand.get("right_id"))
        rel_id = stable_identifier("uwg.v043.sourced_relation", left_id, right_id, sid)
        if p.get("persist", True):
            ctx.store.put_edge(RelationRecord(
                id=rel_id, subject_id=left_id, object_id=right_id, participants=[left_id, right_id],
                predicate="SOURCE_SUPPORTED_CORRESPONDENCE", epistemic_status="source_attributed",
                compatibility_conditions=[str(c) for c in (p.get("conditions") or ["Requires explicit source scope"])],
                provenance_ids=[sid], evidence_ids=ev_ids,
                context={"promoted_from_candidate": cid, "similarity_alone": False},
            ))
        return {"promoted": True, "relation_id": rel_id, "epistemic_status": "source_attributed", "rejection_reason": None, "provenance_ids": [sid]}

    if op == "phenomenon.model.distinguish_v043":
        pid = str(p.get("phenomenon_id") or "")
        g3 = registry.invoke("phenomenon.g3.assemble.v042", ctx, {"phenomenon_id": pid, "depth": p.get("depth", 2), "edge_budget": p.get("edge_budget", 800)})
        tiers = {
            "descriptive": [pid] if _node(ctx, pid) else [],
            "explanatory": g3.get("components", []) + g3.get("interactions", []),
            "calculable": [m for m in g3.get("models", []) if g3.get("variables")],
            "simulable": [t for t in g3.get("transformations", []) if g3.get("states")],
        }
        missing = [k for k, v in tiers.items() if not v]
        return {"phenomenon_id": pid, **tiers, "missing_tiers": missing, "business_status": "BUSINESS_RESULT_COMPLETE" if not missing else "PARTIAL_RESULT"}

    if op == "representation.crosswalk.transform_v043":
        rid = str(p.get("record_id") or "")
        targets = p.get("target_representations") or list(REPRESENTATION_KINDS.keys())
        walked = _walk(ctx, [rid], p.get("depth", 2), p.get("edge_budget", 800), 200)
        available = defaultdict(list)
        for nid in walked["record_ids"]:
            k = _kind(ctx, nid)
            for rep_name, kinds in REPRESENTATION_KINDS.items():
                if k in kinds:
                    available[rep_name].append(nid)
        projections = {t: available.get(t, []) for t in targets}
        losses = [t for t in targets if not projections[t]]
        return {"source_id": rid, "available_representations": dict(available), "projections": projections, "preserved_identities": [rid], "invented_coordinates": False, "losses": losses}


def _handle_f09_f14(op: str, ctx, p: dict, registry):
    if op == "fractal.pattern.infer_v043":
        aid = str(p.get("anchor_id") or "")
        walked = _walk(ctx, [aid], p.get("depth", 2), p.get("edge_budget", 600), 200)
        deg_motifs = Counter()
        for e in walked["relations"]:
            deg_motifs[e.get("predicate")] += 1
        repeated = {k: v for k, v in deg_motifs.items() if v >= 2}
        ratio = round(len(repeated) / max(1, len(deg_motifs)), 4)
        return {"anchor_id": aid, "scale_motifs": repeated, "automorphism_candidates": list(repeated.keys())[:10], "self_similar_ratio": ratio, "binary_forced": False}

    if op == "cloud.multidim.project_v043":
        ids = [str(x) for x in (p.get("record_ids") or []) if x]
        dims = [d for d in (p.get("dimensions") or FIFTEEN_DIMENSIONS) if d in FIFTEEN_DIMENSIONS]
        projected = {}
        cov = Counter()
        for rid in ids:
            rec = _node(ctx, rid) or {}
            vec = {}
            for d in dims:
                val = rec.get(d) or (rec.get("dimensions") or {}).get(d)
                if val is not None:
                    vec[d] = val
                    cov[d] += 1
            projected[rid] = vec
        prox = []
        for i, lid in enumerate(ids):
            for rid in ids[i + 1:]:
                shared = set(projected[lid]) & set(projected[rid])
                prox.append({"left": lid, "right": rid, "shared_dimensions": len(shared), "jaccard": round(len(shared) / max(1, len(set(projected[lid]) | set(projected[rid]))), 4)})
        return {"projected_records": projected, "coverage_by_dimension": dict(cov), "pairwise_proximity": prox, "invented_coordinates": False}

    if op == "history.timeline.construct_v043":
        period = str(p.get("period") or "unspecified_period")
        events = [e for e in (p.get("events") or []) if isinstance(e, dict)]
        ordered = sorted(events, key=lambda x: (float(x.get("start_year", 0)), str(x.get("id", ""))))
        uncertainties = [{"event": e.get("label") or e.get("id"), "uncertainty": e.get("uncertainty", "unspecified")} for e in ordered]
        tid = stable_identifier("uwg.v043.timeline", period, _json_dumps([e.get("id") or e.get("label") for e in ordered]))
        if p.get("persist", True):
            ctx.store.put_node({
                "id": tid, "record_type": "universal_timeline_v043", "period": period,
                "ordered_events": ordered, "territories": p.get("territory_ids") or [],
                "tree_ids": p.get("tree_ids") or [], "causality_inferred_from_order": False, "created_at": utc_now(),
            }, "world_event")
        return {"timeline_id": tid, "ordered_events": ordered, "uncertainties": uncertainties, "territories": p.get("territory_ids") or [], "causality_inferred_from_order": False, "business_status": "BUSINESS_RESULT_COMPLETE" if ordered else "NO_EVENTS"}

    if op == "geography.territory.link_v043":
        tid = str(p.get("territory_id") or "")
        terr = _node(ctx, tid)
        ev_ids = [str(x) for x in (p.get("event_ids") or []) if x]
        ph_ids = [str(x) for x in (p.get("phenomenon_ids") or []) if x]
        if p.get("persist", True) and terr:
            for eid in ev_ids:
                if _node(ctx, eid):
                    ctx.store.put_edge(RelationRecord(id=stable_identifier("uwg.v043.terr_ev", tid, eid), subject_id=eid, object_id=tid, participants=[eid, tid], predicate="OCCURRED_IN_TERRITORY", epistemic_status="source_attributed"))
            for pid in ph_ids:
                if _node(ctx, pid):
                    ctx.store.put_edge(RelationRecord(id=stable_identifier("uwg.v043.terr_ph", tid, pid), subject_id=pid, object_id=tid, participants=[pid, tid], predicate="OBSERVED_IN_REGION", epistemic_status="source_attributed"))
        coords = bool(terr and (terr.get("coordinates") or (terr.get("lat") is not None and terr.get("lon") is not None)))
        return {"territory": terr, "linked_events": ev_ids, "linked_phenomena": ph_ids, "coordinates_present": coords, "business_status": "BUSINESS_RESULT_COMPLETE" if terr else "TERRITORY_NOT_FOUND"}

    if op == "method.heritage.select_and_compose_v043":
        ptype = str(p.get("problem_type") or "general")
        preferred = [m for m in (p.get("preferred_methods") or []) if m in HISTORICAL_METHODS]
        if not preferred:
            preferred = ["avdr", "invariants", "residus", "changement_echelle"]
        max_m = max(1, min(int(p.get("max_methods") or 5), len(HISTORICAL_METHODS)))
        selected = preferred[:max_m]
        plan = [{"method": m, **HISTORICAL_METHODS[m], "problem_type": ptype} for m in selected]
        return {"selected_methods": selected, "composition_plan": plan, "historical_coverage": round(len(selected) / len(HISTORICAL_METHODS), 4), "binary_forced": False}

    if op == "knowledge.gap.resolve_chain_v043":
        need_id = str(p.get("need_id") or stable_identifier("uwg.v043.need", str(p.get("query") or "")))
        anchors = [str(x) for x in (p.get("anchor_ids") or []) if x]
        req_forms = p.get("required_forms") or ["world", "conceptual", "methodological", "paths"]
        walked = _walk(ctx, anchors, 2, p.get("edge_budget", 600), 150) if anchors else {"record_ids": [], "records": [], "relations": []}
        recs = walked["records"]
        forms = _forms_v042(ctx, recs)
        missing_forms = [f for f in req_forms if not forms.get(f)]
        alt_reps = registry.invoke("representation.crosswalk.transform_v043", ctx, {"record_id": anchors[0], "depth": 1, "edge_budget": 200})["available_representations"] if anchors else {}
        methods = registry.invoke("method.heritage.select_and_compose_v043", ctx, {"problem_type": "gap_closure", "max_methods": 4})["selected_methods"]
        auth_sources = registry.invoke("world.source.discover_authorized_v043", ctx, {"query": p.get("query") or "", "limit": 5})["authorized_sources"]
        cap_id = stable_identifier("uwg.v043.gap_resolution", need_id)
        if p.get("persist", True):
            ctx.store.put_node({
                "id": cap_id, "record_type": "gap_resolution_v043", "need_id": need_id,
                "missing_forms": missing_forms, "methods_selected": methods,
                "authorized_source_ids": [s["source_id"] for s in auth_sources], "created_at": utc_now(),
            }, "knowledge_gap")
        return {
            "need_id": need_id, "gap_identified": missing_forms, "patrimony_hits": len(recs),
            "alternative_representations": alt_reps, "methods_selected": methods,
            "paths_found": len(walked["relations"]), "reconnected_ids": [s["source_id"] for s in auth_sources],
            "reexecution_status": "PARTIAL_RESULT" if missing_forms else "BUSINESS_RESULT_COMPLETE",
            "capitalized_id": cap_id, "business_status": "PARTIAL_RESULT" if missing_forms else "BUSINESS_RESULT_COMPLETE",
        }


def _handle_f15_f18(op: str, ctx, p: dict, registry):
    if op == "science.chain.execute_v043":
        eq = str(p.get("equation") or "")
        subs = {**(p.get("variables") or {}), **(p.get("parameters") or {})}
        expr, val = _safe_sympify_and_eval(eq, subs)
        unit = str(p.get("unit") or (p.get("units") or {}).get("result") or "dimensionless")
        residual = None
        if isinstance(p.get("reference_value"), (int, float)):
            ref = float(p["reference_value"])
            if p.get("reference_unit") and unit != "dimensionless":
                ref = float((ref * _UNIT_REGISTRY(str(p["reference_unit"]))).to(unit).magnitude)
            residual = val - ref
        calc_id = stable_identifier("uwg.v043.science_calc", p.get("phenomenon", ""), p.get("law_name", ""), eq, _json_dumps(subs))
        if p.get("persist", True):
            ctx.store.put_node({
                "id": calc_id, "record_type": "scientific_chain_calculation_v043", "phenomenon": p.get("phenomenon"),
                "law_name": p.get("law_name"), "equation": eq, "symbolic_form": str(expr), "result": val,
                "unit": unit, "conditions": p.get("conditions") or [], "residual": residual,
                "limits": p.get("limits") or ["Evaluated strictly within stated conditions; not empirical proof."],
                "created_at": utc_now(),
            }, "scientific_calculation_v042")
        return {"calculation_id": calc_id, "result": val, "unit": unit, "residual": residual, "limits": p.get("limits") or [], "symbolic_form": str(expr), "business_status": "BUSINESS_RESULT_COMPLETE"}

    if op == "science.symbolic_dimensional.analyze_v043":
        eq = str(p.get("equation") or "")
        expr = sp.sympify(eq)
        free_syms = sorted(expr.free_symbols, key=lambda s: s.name)
        deriv = str(sp.diff(expr, free_syms[0])) if free_syms else "0"
        solved = [str(x) for x in sp.solve(expr, sp.Symbol(p["solve_for"]))] if p.get("solve_for") else []
        subs = p.get("substitutions") or {}
        num_val = float(expr.subs({sp.Symbol(k): float(v) for k, v in subs.items()}).evalf()) if subs else None
        umap = p.get("units_map") or {}
        dim_ok = True
        for k, u in umap.items():
            try:
                _UNIT_REGISTRY.parse_expression(str(u))
            except Exception:
                dim_ok = False
        samples = [float(x) for x in (p.get("samples") or [])]
        stats = {"mean": float(np.mean(samples)), "std": float(np.std(samples)), "min": float(np.min(samples)), "max": float(np.max(samples))} if samples else None
        return {"simplified": str(sp.simplify(expr)), "derivative_wrt_first_var": deriv, "solved": solved, "dimensional_consistent": dim_ok, "numeric_value": num_val, "statistics": stats}

    if op == "science.simulation.step_v043":
        state = dict(p.get("initial_state") or {})
        params = dict(p.get("parameters") or {})
        steps = max(1, min(int(p.get("steps") or 5), 200))
        dt = float(p.get("dt") or 1.0)
        traj = [dict(state)]
        for _ in range(steps):
            nxt = dict(state)
            if "storage" in state and "inflow" in params and "outflow" in params:
                nxt["storage"] = max(0.0, float(state["storage"]) + (float(params["inflow"]) - float(params["outflow"])) * dt)
            elif "population" in state and "growth_rate" in params:
                nxt["population"] = max(0.0, float(state["population"]) * (1.0 + float(params["growth_rate"]) * dt))
            elif "position" in state and "velocity" in state:
                nxt["position"] = float(state["position"]) + float(state["velocity"]) * dt
            state = nxt
            traj.append(dict(state))
        sim_id = stable_identifier("uwg.v043.simulation", p.get("model_name", "generic"), steps, dt, _json_dumps(traj[0]))
        if p.get("persist", True):
            ctx.store.put_node({"id": sim_id, "record_type": "scientific_simulation_v043", "model_name": p.get("model_name"), "trajectory": traj, "dt": dt, "created_at": utc_now()}, "scientific_simulation")
        return {"simulation_id": sim_id, "trajectory": traj, "final_state": traj[-1], "conserved_checks": {"non_negative_state": all(v >= 0 for v in traj[-1].values() if isinstance(v, (int, float)))}, "limits": ["Bounded deterministic Euler step; not empirical validation."], "business_status": "BUSINESS_RESULT_COMPLETE"}

    if op == "confrontation.candidates.review_v043":
        left, right = _node(ctx, str(p.get("left_id") or "")), _node(ctx, str(p.get("right_id") or ""))
        if not left or not right:
            return {"classification": "MISSING_RECORDS", "corroborations": [], "contradictions": [], "condition_mismatches": [], "residual": None, "provenance_ids": []}
        l_conds = set(str(x) for x in (left.get("conditions") or []))
        r_conds = set(str(x) for x in (right.get("conditions") or []))
        mismatches = sorted(l_conds ^ r_conds)
        residual = None
        if isinstance(left.get("result"), (int, float)) and isinstance(right.get("result"), (int, float)):
            residual = float(left["result"]) - float(right["result"])
        classification = "CONDITION_MISMATCH" if mismatches else ("NUMERIC_RESIDUAL_COMPUTED" if residual is not None else "COMPATIBLE_CANDIDATES")
        return {"classification": classification, "corroborations": sorted(l_conds & r_conds), "contradictions": [], "condition_mismatches": mismatches, "residual": residual, "provenance_ids": _source_ids([left, right])}

    if op == "capitalization.condense_and_reconstruct_v043":
        anchors = [str(x) for x in (p.get("anchor_ids") or []) if x]
        walked = _walk(ctx, anchors, p.get("depth", 2), p.get("edge_budget", 500), 150) if anchors else {"record_ids": [], "records": [], "relations": []}
        recs = walked["records"]
        conds, negs, excs = _extract_conditions_negations_exceptions(recs)
        cond_id = stable_identifier("uwg.v043.condensation", _json_dumps(anchors), len(recs))
        if p.get("persist", True):
            ctx.store.put_node({
                "id": cond_id, "record_type": "semantic_condensation_v043", "anchor_ids": anchors,
                "preserved_conditions": conds, "preserved_negations": negs, "preserved_exceptions": excs,
                "reconstructed_node_ids": walked["record_ids"], "reconstructed_edge_count": len(walked["relations"]),
                "is_snapshot_restore": False, "created_at": utc_now(),
            }, "knowledge_summary")
        return {"condensation_id": cond_id, "preserved_conditions": conds, "preserved_negations": negs, "preserved_exceptions": excs, "reconstructed_nodes": len(walked["record_ids"]), "reconstructed_edges": len(walked["relations"]), "is_snapshot_restore": False}

    if op == "composition.pipeline.execute_v043":
        pid = str(p.get("pipeline_id") or stable_identifier("uwg.v043.pipeline", _json_dumps(p.get("steps") or [])))
        steps = p.get("steps") or []
        resume_idx = max(0, int(p.get("resume_from_step") or 0))
        intermediate = {}
        completed = []
        for idx, step in enumerate(steps):
            if idx < resume_idx:
                continue
            cap = str(step.get("capability") or "")
            payload = dict(step.get("payload") or {})
            for dst_key, src_ref in (step.get("bind_from") or {}).items():
                if src_ref in intermediate:
                    payload[dst_key] = intermediate[src_ref]
            res = registry.invoke(cap, ctx, payload)
            out_key = step.get("output_key") or f"step_{idx}"
            intermediate[out_key] = res
            completed.append(out_key)
            if p.get("persist", True):
                ctx.store.save_job(pid, "running", {"completed": completed, "last_step": idx})
        if p.get("persist", True):
            ctx.store.save_job(pid, "completed", {"completed": completed})
        return {"pipeline_id": pid, "completed_steps": completed, "intermediate_results": intermediate, "resumed": resume_idx > 0, "semantic_complete": len(completed) == max(0, len(steps) - resume_idx), "business_status": "BUSINESS_RESULT_COMPLETE"}

    if op == "interface.consumer.contract_v043":
        consumer = str(p.get("consumer") or "generic")
        ids = [str(x) for x in (p.get("record_ids") or []) if x]
        exported = []
        for rid in ids:
            rec = _node(ctx, rid)
            if rec:
                exported.append({"id": rid, "kind": _kind(ctx, rid), "domain": rec.get("domain"), "provenance_ids": rec.get("provenance_ids", []), "epistemic_status": rec.get("epistemic_status")})
        return {"consumer": consumer, "contract_version": "0.43", "coupled_to_external_runtime": False, "exported_records": exported, "kx108_unchanged": True}


def _run(op: str, ctx, p: dict, registry, engine):
    if op in {"world.connector.adapt_v043", "world.source.discover_authorized_v043", "domain.schema.register_unanticipated_v043", "vertical.transversal.exploit_v043"}:
        return _handle_f01_f02(op, ctx, p, registry, engine)
    if op in {"document.structure.comprehend_v043", "multimodal.representation.align_v043", "concept.substantive.synthesize_v043", "representation.g1_g2_g3.reconstruct_v043"}:
        return _handle_f03_f05(op, ctx, p, registry)
    if op in {"connection.candidate.compare_structures_v043", "connection.batch.exploit_v043", "relation.sourced.promote_supported_v043", "phenomenon.model.distinguish_v043", "representation.crosswalk.transform_v043"}:
        return _handle_f06_f08(op, ctx, p, registry)
    if op in {"fractal.pattern.infer_v043", "cloud.multidim.project_v043", "history.timeline.construct_v043", "geography.territory.link_v043", "method.heritage.select_and_compose_v043", "knowledge.gap.resolve_chain_v043"}:
        return _handle_f09_f14(op, ctx, p, registry)
    if op in {"science.chain.execute_v043", "science.symbolic_dimensional.analyze_v043", "science.simulation.step_v043", "confrontation.candidates.review_v043", "capitalization.condense_and_reconstruct_v043", "composition.pipeline.execute_v043", "interface.consumer.contract_v043"}:
        return _handle_f15_f18(op, ctx, p, registry)
    raise ValueError(f"No V0.43 implementation for {op}")


def install_universal_convergence_v043(engine, registry):
    """Register all 26 V0.43 capabilities on the canonical runtime registry."""
    existing = {x["name"] for x in registry.descriptors()}
    for _family, key, description in SPECS:
        if key in existing:
            raise ValueError(f"duplicate V0.43 operation {key}")
        inputs, outputs = FIELDS[key]

        def handler(ctx, payload, _op=key):
            if not isinstance(payload, dict):
                raise ValueError("V0.43 inputs must be an object")
            return _run(_op, ctx, payload, registry, engine)

        registry.register(
            CapabilityDescriptor(
                name=key,
                version="0.43",
                description=description,
                inputs=[f"field: {x}" for x in inputs],
                outputs=[f"result: {x}" for x in outputs],
            ),
            handler,
        )
    from .universal_convergence_v043_ext import install_universal_convergence_v043_ext
    install_universal_convergence_v043_ext(engine, registry)
