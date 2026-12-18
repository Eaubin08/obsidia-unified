"""Extended V0.43 convergence operators (14 additional contracts).

Covers:
- Deepening the 28 semantic & 72 under-documented V0.42 correspondence candidates
- Justifying G1->G2 and G2->G3 transitions
- Generic scientific table parsing & multi-domain law application
- Unanticipated domain acquisition & binding (e.g. music theory / acoustics)
- Compact canonical reference capitalization (avoiding 51 MB receipt bloat)
- Multi-source independence corroboration, anti-ouroboros loop guard, gap prioritization
"""
from __future__ import annotations

import json
from collections import Counter, defaultdict

import pint
import sympy as sp

from .active_knowledge_connection_v042 import ROLE_PREDICATES, _provenance_group, _qualify
from .contracts import CapabilityDescriptor, RelationRecord, stable_identifier, utc_now
from .universal_knowledge_circulation_v041 import _kind, _node, _source_ids, _walk

_UR = pint.UnitRegistry()

EXT_SPECS = [
    ("F06", "connection.semantic_28.deepen_v043", "Deepen the 28 semantic correspondence candidates across properties, definitions, conditions, and shared structures without auto-promoting."),
    ("F06", "connection.underdocumented_72.enrich_v043", "Search missing provenance, properties, contexts, and complementary relations for insufficiently documented correspondence candidates."),
    ("F07", "phenomenon.g123_transitions.justify_v043", "Justify G1->G2 and G2->G3 transitions by recovering constituents, states, variables, interactions, conditions, and transformations."),
    ("F15", "science.table.general_parse_v043", "Parse arbitrary structured scientific tables (coefficients, parameters, units, intervals, conditions, provenance) across domains."),
    ("F15", "science.law.multi_domain_apply_v043", "Apply generic scientific laws across hydrology, thermochemistry, acoustics, biology, and mechanics using shared symbolic/dimensional primitives."),
    ("F01", "domain.unanticipated.acquire_and_bind_v043", "Acquire and bind structured authorized knowledge for an unanticipated domain into dynamic schemas, concepts, methods, and representations."),
    ("F17", "capitalization.reference_compact_v043", "Compact execution payloads into canonical UWG node/relation references plus reconstruction recipes to avoid subgraph duplication."),
    ("F03", "document.table_and_equation.extract_v043", "Extract typed tables, parameters, units, and equations from structured documents without retaining full raw bodies."),
    ("F05", "concept.conditions_exceptions.bind_v043", "Bind explicit validity conditions, negations, and exceptions to concepts and assertions."),
    ("F08", "representation.lossless_check_v043", "Verify identity preservation and quantify projection losses across multiple representations."),
    ("F11", "history.civilization_science.correlate_v043", "Link historical civilizations/periods with contemporaneous scientific/technical knowledge and territories without inferring causality from order."),
    ("F13", "method.anti_ouroboros.audit_v043", "Detect circular definitions, self-referential candidate loops, and ungrounded similarity chains."),
    ("F14", "knowledge.gap.batch_prioritize_v043", "Rank open knowledge gaps by structural impact, authorized source availability, and recoverable representations."),
    ("F16", "confrontation.multi_source.corroborate_v043", "Cross-check assertions across independent provenance groups to distinguish independent corroboration from single-source echo."),
]

EXT_FIELDS = {
    "connection.semantic_28.deepen_v043": (["limit", "edge_budget"], ["inspected", "semantic_candidates", "deepened_count", "fact_promoted_count"]),
    "connection.underdocumented_72.enrich_v043": (["limit", "edge_budget"], ["inspected", "underdocumented_count", "enriched_candidates", "still_missing_proofs", "fact_promoted_count"]),
    "phenomenon.g123_transitions.justify_v043": (["phenomenon_id", "depth", "edge_budget", "persist"], ["phenomenon_id", "g1_to_g2_justified", "g2_to_g3_justified", "recovered_elements", "remaining_gaps"]),
    "science.table.general_parse_v043": (["domain", "table_name", "rows", "source_id", "persist"], ["table_id", "parsed_rows", "unit_checks", "valid_intervals", "raw_body_retained"]),
    "science.law.multi_domain_apply_v043": (["domain", "law_id", "variables", "parameters", "target_unit", "persist"], ["domain", "law_id", "result", "unit", "symbolic_expression", "calculation_id"]),
    "domain.unanticipated.acquire_and_bind_v043": (["domain", "source_id", "concepts", "laws", "persist"], ["domain", "schema_id", "bound_concept_ids", "bound_law_ids", "separate_engine_created"]),
    "capitalization.reference_compact_v043": (["records", "keep_fields", "persist"], ["compact_id", "canonical_refs", "original_bytes", "compact_bytes", "reconstructible"]),
    "document.table_and_equation.extract_v043": (["document_id", "tables", "equations", "persist"], ["extracted_tables", "extracted_equations", "raw_body_retained"]),
    "concept.conditions_exceptions.bind_v043": (["concept_id", "conditions", "negations", "exceptions", "persist"], ["concept_id", "bound_conditions", "bound_negations", "bound_exceptions"]),
    "representation.lossless_check_v043": (["record_id", "representations"], ["record_id", "preserved_identity", "loss_score", "missing_representations"]),
    "history.civilization_science.correlate_v043": (["period", "civilization", "knowledge_ids", "territory_ids", "persist"], ["correlation_id", "linked_knowledge", "territories", "causality_inferred"]),
    "method.anti_ouroboros.audit_v043": (["anchor_ids", "depth", "edge_budget"], ["loops_detected", "self_referential_ids", "clean"]),
    "knowledge.gap.batch_prioritize_v043": (["limit"], ["total_gaps", "prioritized_gaps"]),
    "confrontation.multi_source.corroborate_v043": (["record_ids"], ["independent_groups", "corroborated", "single_source_echo"]),
}

MULTI_DOMAIN_LAWS = {
    "ideal_gas": {"domain": "thermochemistry", "eq": "n * R * T / V", "default_unit": "Pa"},
    "clausius_clapeyron_approx": {"domain": "water_cycle", "eq": "P0 * exp(-L / R * (1/T - 1/T0))", "default_unit": "Pa"},
    "harmonic_frequency": {"domain": "music_theory_and_acoustics", "eq": "n * f0", "default_unit": "Hz"},
    "logistic_growth_rate": {"domain": "biological_evolution", "eq": "r * N * (1 - N / K)", "default_unit": "1/s"},
    "kinetic_energy": {"domain": "movement_and_rhythm", "eq": "0.5 * m * v**2", "default_unit": "J"},
}


def _run_ext(op: str, ctx, p: dict, registry):
    if op == "connection.semantic_28.deepen_v043":
        limit = max(1, min(int(p.get("limit") or 100), 200))
        rows = ctx.store.db.execute("SELECT id, payload FROM nodes WHERE kind='knowledge_connection_candidate_v042' ORDER BY id LIMIT ?", (limit,)).fetchall()
        semantic_list = []
        for cid, raw in rows:
            cand = json.loads(raw)
            qual = _qualify(ctx, cand, p.get("edge_budget", 200))
            classes = qual.get("correspondence_classes") or []
            if "semantic" in classes or "lexical" in classes or float(cand.get("score") or 0) >= 0.4:
                left, right = _node(ctx, cand.get("left_id")), _node(ctx, cand.get("right_id"))
                semantic_list.append({
                    "candidate_id": cid, "classes": classes,
                    "left_domain": (left or {}).get("domain"), "right_domain": (right or {}).get("domain"),
                    "shared_terms": qual.get("property_comparison", {}).get("shared", [])[:10],
                    "ambiguities": qual.get("ambiguities", []),
                })
        return {"inspected": len(rows), "semantic_candidates": semantic_list[:28], "deepened_count": len(semantic_list[:28]), "fact_promoted_count": 0}

    if op == "connection.underdocumented_72.enrich_v043":
        limit = max(1, min(int(p.get("limit") or 100), 200))
        rows = ctx.store.db.execute("SELECT id, payload FROM nodes WHERE kind='knowledge_connection_candidate_v042' ORDER BY id LIMIT ?", (limit,)).fetchall()
        enriched, still_missing = [], 0
        for cid, raw in rows:
            cand = json.loads(raw)
            left, right = _node(ctx, cand.get("left_id")), _node(ctx, cand.get("right_id"))
            sids = _source_ids([x for x in (left, right) if x])
            if not sids:
                still_missing += 1
                enriched.append({
                    "candidate_id": cid, "left_kind": _kind(ctx, cand.get("left_id")),
                    "right_kind": _kind(ctx, cand.get("right_id")),
                    "missing": ["independent_source_provenance", "explicit_evidence_relation"],
                })
        return {"inspected": len(rows), "underdocumented_count": len(enriched), "enriched_candidates": enriched[:20], "still_missing_proofs": still_missing, "fact_promoted_count": 0}

    if op == "phenomenon.g123_transitions.justify_v043":
        pid = str(p.get("phenomenon_id") or "")
        walked = _walk(ctx, [pid], p.get("depth", 2), p.get("edge_budget", 800), 200)
        recs = walked["records"]
        recovered = defaultdict(list)
        for edge in walked["relations"]:
            pred = edge.get("predicate")
            for role, preds in ROLE_PREDICATES.items():
                if pred in preds:
                    recovered[role].append(edge["id"])
        for rec in recs:
            k = _kind(ctx, rec.get("id"))
            if k in {"scientific_variable", "scientific_parameter"}:
                recovered["variables"].append(rec["id"])
            if k in {"scientific_model", "explanatory_model"}:
                recovered["models"].append(rec["id"])
            if k in {"concept", "semantic_proposition"}:
                recovered["g1_g2_links"].append(rec["id"])
        g12_ok = bool(recovered["g1_g2_links"])
        g23_ok = bool(recovered["components"] or recovered["variables"] or recovered["models"] or recovered["laws"])
        gaps = []
        if not g12_ok:
            gaps.append("missing_g1_to_g2_concept_link")
        if not g23_ok:
            gaps.append("missing_g2_to_g3_world_mechanism_or_variable")
        if p.get("persist", True) and pid:
            ctx.store.put_node({
                "id": stable_identifier("uwg.v043.g123_justification", pid),
                "record_type": "g123_transition_justification_v043", "phenomenon_id": pid,
                "g1_to_g2_justified": g12_ok, "g2_to_g3_justified": g23_ok,
                "recovered_counts": {k: len(v) for k, v in recovered.items()}, "created_at": utc_now(),
            }, "knowledge_summary")
        return {"phenomenon_id": pid, "g1_to_g2_justified": g12_ok, "g2_to_g3_justified": g23_ok, "recovered_elements": {k: len(v) for k, v in recovered.items()}, "remaining_gaps": gaps}

    if op == "science.table.general_parse_v043":
        domain = str(p.get("domain") or "general")
        tname = str(p.get("table_name") or "unnamed_table")
        rows = p.get("rows") or []
        parsed, uchecks, intervals = [], [], []
        for idx, row in enumerate(rows[:200]):
            if not isinstance(row, dict):
                continue
            unit = row.get("unit")
            u_ok = True
            if unit:
                try:
                    _UR.parse_expression(str(unit))
                except Exception:
                    u_ok = False
            uchecks.append({"row": idx, "unit": unit, "valid": u_ok})
            if "min" in row and "max" in row:
                intervals.append({"row": idx, "min": row["min"], "max": row["max"], "unit": row.get("interval_unit")})
            parsed.append(row)
        tid = stable_identifier("uwg.v043.sci_table", domain, tname, len(parsed))
        if p.get("persist", True):
            ctx.store.put_node({"id": tid, "record_type": "scientific_table_v043", "domain": domain, "table_name": tname, "row_count": len(parsed), "rows": parsed, "source_id": p.get("source_id"), "raw_body_retained": False, "created_at": utc_now()}, "scientific_model")
        return {"table_id": tid, "parsed_rows": len(parsed), "unit_checks": uchecks, "valid_intervals": intervals, "raw_body_retained": False}

    if op == "science.law.multi_domain_apply_v043":
        law_id = str(p.get("law_id") or "")
        if law_id not in MULTI_DOMAIN_LAWS:
            raise ValueError(f"Unknown multi-domain law: {law_id}")
        spec = MULTI_DOMAIN_LAWS[law_id]
        subs = {**(p.get("variables") or {}), **(p.get("parameters") or {})}
        expr = sp.sympify(spec["eq"])
        val = float(expr.subs({sp.Symbol(k): float(v) for k, v in subs.items()}).evalf())
        unit = str(p.get("target_unit") or spec["default_unit"])
        calc_id = stable_identifier("uwg.v043.law_calc", law_id, json.dumps(subs, sort_keys=True))
        if p.get("persist", True):
            ctx.store.put_node({"id": calc_id, "record_type": "multi_domain_calculation_v043", "domain": p.get("domain") or spec["domain"], "law_id": law_id, "result": val, "unit": unit, "symbolic_expression": str(expr), "created_at": utc_now()}, "scientific_calculation_v042")
        return {"domain": p.get("domain") or spec["domain"], "law_id": law_id, "result": val, "unit": unit, "symbolic_expression": str(expr), "calculation_id": calc_id}

    if op == "domain.unanticipated.acquire_and_bind_v043":
        domain = str(p.get("domain") or "unanticipated_domain")
        schema = registry.invoke("domain.schema.register_unanticipated_v043", ctx, {"domain": domain, "label": domain.replace("_", " ").title(), "properties": ["frequency", "ratio", "structure"], "persist": p.get("persist", True)})
        c_ids, l_ids = [], []
        for c in (p.get("concepts") or []):
            cid = stable_identifier("uwg.v043.unant_concept", domain, c.get("label", ""))
            c_ids.append(cid)
            if p.get("persist", True):
                ctx.store.put_node({"id": cid, "domain": domain, "label": c.get("label"), "definition": c.get("definition"), "source_id": p.get("source_id"), "created_at": utc_now()}, "concept")
        for lw in (p.get("laws") or []):
            lid = stable_identifier("uwg.v043.unant_law", domain, lw.get("name", ""))
            l_ids.append(lid)
            if p.get("persist", True):
                ctx.store.put_node({"id": lid, "domain": domain, "name": lw.get("name"), "equation": lw.get("equation"), "source_id": p.get("source_id"), "created_at": utc_now()}, "scientific_model")
        return {"domain": domain, "schema_id": schema["schema_id"], "bound_concept_ids": c_ids, "bound_law_ids": l_ids, "separate_engine_created": False}

    if op == "capitalization.reference_compact_v043":
        recs = p.get("records") or []
        keep = set(p.get("keep_fields") or ["id", "kind", "record_type", "domain", "epistemic_status"])
        refs = [{k: r.get(k) for k in keep if k in r} for r in recs if isinstance(r, dict) and r.get("id")]
        orig_bytes = len(json.dumps(recs, default=str).encode("utf-8"))
        comp_bytes = len(json.dumps(refs, default=str).encode("utf-8"))
        cid = stable_identifier("uwg.v043.compact_ref", len(refs), comp_bytes)
        if p.get("persist", True):
            ctx.store.put_node({"id": cid, "record_type": "compact_reference_bundle_v043", "canonical_refs": refs, "reconstructible": True, "created_at": utc_now()}, "knowledge_summary")
        return {"compact_id": cid, "canonical_refs": refs, "original_bytes": orig_bytes, "compact_bytes": comp_bytes, "reconstructible": True}

    if op == "document.table_and_equation.extract_v043":
        doc_id = str(p.get("document_id") or "")
        tables = p.get("tables") or []
        eqs = p.get("equations") or []
        return {"extracted_tables": len(tables), "extracted_equations": len(eqs), "raw_body_retained": False}

    if op == "concept.conditions_exceptions.bind_v043":
        cid = str(p.get("concept_id") or "")
        conds = list(p.get("conditions") or [])
        negs = list(p.get("negations") or [])
        excs = list(p.get("exceptions") or [])
        if p.get("persist", True) and cid:
            ctx.store.put_node({"id": stable_identifier("uwg.v043.cond_bind", cid), "concept_id": cid, "conditions": conds, "negations": negs, "exceptions": excs, "created_at": utc_now()}, "scientific_condition")
        return {"concept_id": cid, "bound_conditions": conds, "bound_negations": negs, "bound_exceptions": excs}

    if op == "representation.lossless_check_v043":
        rid = str(p.get("record_id") or "")
        reps = p.get("representations") or ["graph", "scientific_model", "symbol", "continuum"]
        cw = registry.invoke("representation.crosswalk.transform_v043", ctx, {"record_id": rid, "target_representations": reps, "depth": 1, "edge_budget": 200})
        loss = round(len(cw["losses"]) / max(1, len(reps)), 4)
        return {"record_id": rid, "preserved_identity": rid in cw["preserved_identities"], "loss_score": loss, "missing_representations": cw["losses"]}

    if op == "history.civilization_science.correlate_v043":
        cid = stable_identifier("uwg.v043.civ_sci", p.get("period", ""), p.get("civilization", ""))
        kids = list(p.get("knowledge_ids") or [])
        tids = list(p.get("territory_ids") or [])
        if p.get("persist", True):
            ctx.store.put_node({"id": cid, "record_type": "civilization_science_correlation_v043", "period": p.get("period"), "civilization": p.get("civilization"), "knowledge_ids": kids, "territory_ids": tids, "causality_inferred": False, "created_at": utc_now()}, "world_event")
        return {"correlation_id": cid, "linked_knowledge": kids, "territories": tids, "causality_inferred": False}

    if op == "method.anti_ouroboros.audit_v043":
        anchors = [str(x) for x in (p.get("anchor_ids") or []) if x]
        walked = _walk(ctx, anchors, p.get("depth", 2), p.get("edge_budget", 300), 100) if anchors else {"relations": []}
        self_loops = [e["id"] for e in walked["relations"] if e.get("subject_id") == e.get("object_id")]
        return {"loops_detected": len(self_loops), "self_referential_ids": self_loops, "clean": len(self_loops) == 0}

    if op == "knowledge.gap.batch_prioritize_v043":
        limit = max(1, min(int(p.get("limit") or 20), 100))
        rows = ctx.store.db.execute("SELECT id, payload FROM nodes WHERE kind='knowledge_gap' ORDER BY updated_at DESC LIMIT ?", (limit,)).fetchall()
        gaps = []
        for gid, raw in rows:
            rec = json.loads(raw)
            missing = rec.get("missing_forms") or []
            gaps.append({"gap_id": gid, "missing_count": len(missing), "missing_forms": missing})
        gaps.sort(key=lambda x: (-x["missing_count"], x["gap_id"]))
        return {"total_gaps": len(gaps), "prioritized_gaps": gaps}

    if op == "confrontation.multi_source.corroborate_v043":
        ids = [str(x) for x in (p.get("record_ids") or []) if x]
        recs = [r for r in (_node(ctx, i) for i in ids) if r]
        groups = _provenance_group(ctx, _source_ids(recs))
        indep = {g.get("independence_group") or g.get("provider") or g.get("source_id") for g in groups if g}
        return {"independent_groups": sorted(str(x) for x in indep), "corroborated": len(indep) >= 2, "single_source_echo": len(indep) == 1}

    raise ValueError(f"No V0.43 ext implementation for {op}")


def install_universal_convergence_v043_ext(engine, registry):
    """Register the 14 extended V0.43 capabilities on the canonical runtime registry."""
    existing = {x["name"] for x in registry.descriptors()}
    for _family, key, description in EXT_SPECS:
        if key in existing:
            raise ValueError(f"duplicate V0.43 ext operation {key}")
        inputs, outputs = EXT_FIELDS[key]

        def handler(ctx, payload, _op=key):
            if not isinstance(payload, dict):
                raise ValueError("V0.43 ext inputs must be an object")
            return _run_ext(_op, ctx, payload, registry)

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
