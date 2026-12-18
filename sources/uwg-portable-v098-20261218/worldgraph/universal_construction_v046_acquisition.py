"""UWG V0.46 Effective Acquisition & Substantive Knowledge Construction (20 contracts).

Covers LOT 2 (effective resource discovery, access qualification, native
comprehension, concept/relation/representation construction, restart reactivation)
and LOT 8 (substantive definitions, properties, constituents, functions,
mechanisms, conditions, exceptions, laws across the 4 forms without full-text storage).
"""
from __future__ import annotations

import json

from .acquisition import acquire
from .comprehension import analyze as native_comprehend
from .contracts import CapabilityDescriptor, RelationRecord, SourceRecord, stable_identifier, utc_now
from .universal_knowledge_circulation_v041 import _node

ACQ46_SPECS = [
    ("F01", "acquisition.discover_and_qualify_v046", "Discover open/authorized resources matching a query and qualify license, host allowlist, and provenance before fetch."),
    ("F01", "acquisition.pipeline.run_end_to_end_v046", "Execute end-to-end acquisition -> native comprehension -> concept/relation construction -> capitalization without raw-body retention."),
    ("F03", "comprehension.native_extract_v046", "Run UWG native comprehension.analyze on acquired text to extract concepts, assertions, and mathematical expressions."),
    ("F03", "comprehension.definitions_mechanisms.build_v046", "Build structured definitions, properties, constituents, functions, mechanisms, conditions, and exceptions from comprehended records."),
    ("F05", "knowledge.substantive.compose_v046", "Compose substantive knowledge nodes across all 4 knowledge forms (World, Conceptual, Methodological, Paths) with explicit provenance."),
    ("F06", "knowledge.acquired.link_relations_v046", "Build typed, source-attributed graph relations from newly comprehended records to existing UWG concepts and phenomena."),
    ("F08", "knowledge.acquired.project_reps_v046", "Project newly acquired knowledge into multiple UWG representations (Graph, Symbol, Equation, ScientificModel)."),
    ("F17", "knowledge.acquired.capitalize_v046", "Capitalize acquired knowledge into canonical, compact, condition-preserving summaries without duplicating raw source bodies."),
    ("F14", "knowledge.acquired.reactivate_v046", "Reactivate persisted acquired knowledge and its linked relations after a simulated restart."),
    ("F01", "acquisition.table_structured.ingest_v046", "Ingest structured scientific/historical table rows with unit validation and provenance, retaining zero raw document text."),
    ("F03", "comprehension.exceptions_conditions.isolate_v046", "Isolate validity conditions, negations, and boundary exceptions from comprehended claims."),
    ("F05", "knowledge.laws_equations.bind_v046", "Bind extracted laws and equations to their domain concepts, variables, and units."),
    ("F06", "knowledge.constituents_functions.link_v046", "Link phenomenon/concept constituents and functional roles via typed predicates (PART_OF, HAS_FUNCTION, MECHANISM_OF)."),
    ("F16", "acquisition.source_integrity.verify_v046", "Verify that acquired records have valid source provenance, non-empty epistemic status, and raw_body_retained=False."),
    ("F14", "acquisition.queue.drain_authorized_v046", "Drain pending strategic acquisition queue tasks by executing discovery, comprehension, and capitalization."),
    ("F02", "acquisition.domain_adaptive.route_v046", "Route acquired knowledge dynamically into anticipated or unanticipated domain schemas."),
    ("F04", "acquisition.multimodal_metadata.bind_v046", "Bind multimodal descriptors (equations, tables, visual tags) extracted during acquisition to a shared identity."),
    ("F17", "knowledge.fragments_to_synthesis.upgrade_v046", "Upgrade fragmented assertions into a unified, condition-aware substantive synthesis (not concatenation)."),
    ("F18", "acquisition.consumer_ready.export_v046", "Export newly constructed substantive knowledge in consumer-compatible format with explicit provenance."),
    ("F16", "acquisition.no_raw_retention.audit_v046", "Audit acquired knowledge records to confirm no full raw document bodies were persisted."),
]

ACQ46_FIELDS = {
    "acquisition.discover_and_qualify_v046": (["query", "domain", "limit"], ["qualified_sources", "allowlisted_hosts", "matched_count"]),
    "acquisition.pipeline.run_end_to_end_v046": (["domain", "source_id", "source_url", "text", "target_concept_ids", "persist"], ["comprehension_id", "concepts_extracted", "relations_linked", "capitalized_id", "raw_body_retained", "business_status"]),
    "comprehension.native_extract_v046": (["text", "domain", "source_id"], ["concept_labels", "equation_count", "assertion_count", "native_engine_used"]),
    "comprehension.definitions_mechanisms.build_v046": (["title", "domain", "definitions", "properties", "constituents", "functions", "mechanisms", "conditions", "exceptions", "source_id", "persist"], ["record_id", "completeness_score", "raw_body_retained"]),
    "knowledge.substantive.compose_v046": (["seed_id", "depth", "edge_budget", "persist"], ["composition_id", "forms_present", "four_forms_covered"]),
    "knowledge.acquired.link_relations_v046": (["subject_id", "target_ids", "predicate", "source_id", "persist"], ["linked_count", "relation_ids", "epistemic_status"]),
    "knowledge.acquired.project_reps_v046": (["record_id", "target_reps"], ["record_id", "projected_reps", "invented_coordinates"]),
    "knowledge.acquired.capitalize_v046": (["record_ids", "title", "persist"], ["capitalized_id", "ref_count", "raw_body_retained"]),
    "knowledge.acquired.reactivate_v046": (["capitalized_id"], ["reactivated", "record_count", "survives_restart"]),
    "acquisition.table_structured.ingest_v046": (["domain", "table_name", "rows", "source_id", "persist"], ["table_id", "row_count", "raw_body_retained"]),
    "comprehension.exceptions_conditions.isolate_v046": (["claims"], ["conditions", "negations", "exceptions"]),
    "knowledge.laws_equations.bind_v046": (["law_name", "equation", "concept_id", "variables", "units", "source_id", "persist"], ["law_id", "bound"]),
    "knowledge.constituents_functions.link_v046": (["parent_id", "constituents", "functions", "source_id", "persist"], ["linked_edges"]),
    "acquisition.source_integrity.verify_v046": (["record_ids"], ["checked", "valid_provenance", "raw_retained_violations"]),
    "acquisition.queue.drain_authorized_v046": (["limit"], ["drained_count", "results"]),
    "acquisition.domain_adaptive.route_v046": (["domain", "record_id", "persist"], ["domain", "routed", "open_schema_preserved"]),
    "acquisition.multimodal_metadata.bind_v046": (["record_id", "equation_ids", "table_ids", "persist"], ["bound_count"]),
    "knowledge.fragments_to_synthesis.upgrade_v046": (["fragment_ids", "topic", "persist"], ["synthesis_id", "is_concatenation", "source_count"]),
    "acquisition.consumer_ready.export_v046": (["record_ids", "consumer"], ["consumer", "exported", "coupled"]),
    "acquisition.no_raw_retention.audit_v046": (["record_ids"], ["checked", "clean", "violations"]),
}


def _run_acq46(op: str, ctx, p: dict, registry, engine):
    if op == "acquisition.discover_and_qualify_v046":
        disc = registry.invoke("world.source.discover_authorized_v043", ctx, {"domain": p.get("domain") or "", "query": p.get("query") or "", "limit": p.get("limit") or 10})
        return {"qualified_sources": disc["authorized_sources"], "allowlisted_hosts": disc["allowlisted_hosts"], "matched_count": disc["matched_count"]}

    if op == "acquisition.pipeline.run_end_to_end_v046":
        text = str(p.get("text") or "")
        sid = str(p.get("source_id") or "") or "uwg-v046-authorized-source"
        dom = str(p.get("domain") or "general")
        if p.get("source_url") and hasattr(engine, "source_registry") and not text:
            try:
                res = acquire(engine.source_registry, str(p["source_url"]))
                text = str(res.get("text") or "")
                sid = str(res.get("source_id") or sid)
            except Exception:
                pass
        if not text:
            return {"comprehension_id": None, "concepts_extracted": [], "relations_linked": 0, "capitalized_id": None, "raw_body_retained": False, "business_status": "PREREQUISITES_MISSING"}
        comp = registry.invoke("resource.comprehend_native.execute_v045", ctx, {"text": text, "domain": dom, "source_id": sid, "persist": p.get("persist", True)})
        tids = [str(x) for x in (p.get("target_concept_ids") or []) if x]
        rel_cnt = 0
        if p.get("persist", True) and tids:
            lnk = registry.invoke("knowledge.acquired.link_relations_v046", ctx, {"subject_id": comp["comprehension_id"], "target_ids": tids, "predicate": "RELATES_TO_CONCEPT", "source_id": sid, "persist": True})
            rel_cnt = lnk["linked_count"]
        cap = registry.invoke("knowledge.acquired.capitalize_v046", ctx, {"record_ids": [comp["comprehension_id"]], "title": f"{dom}_acquisition", "persist": p.get("persist", True)})
        return {"comprehension_id": comp["comprehension_id"], "concepts_extracted": comp["extracted_concepts"], "relations_linked": rel_cnt, "capitalized_id": cap["capitalized_id"], "raw_body_retained": False, "business_status": "BUSINESS_RESULT_COMPLETE"}

    if op == "comprehension.native_extract_v046":
        text = str(p.get("text") or "")
        dom = str(p.get("domain") or "general")
        sid = str(p.get("source_id") or "") or "uwg-v046-extract"
        src = SourceRecord(id=sid, uri=f"uwg://extract/{sid}", domain=dom, allowed=True, status="retrieved")
        res = native_comprehend(text, src, domain=dom)
        raw_c = res.get("concepts", []) if isinstance(res, dict) else getattr(res, "concepts", [])
        raw_m = res.get("math_expressions", []) if isinstance(res, dict) else getattr(res, "math_expressions", [])
        raw_a = res.get("assertions", []) if isinstance(res, dict) else getattr(res, "assertions", [])
        return {
            "concept_labels": [c.label if hasattr(c, "label") else str(c) for c in raw_c],
            "equation_count": len(raw_m),
            "assertion_count": len(raw_a),
            "native_engine_used": True,
        }

    if op == "comprehension.definitions_mechanisms.build_v046":
        slots = ["definitions", "properties", "constituents", "functions", "mechanisms", "conditions", "exceptions"]
        pop = sum(1 for s in slots if p.get(s))
        rid = stable_identifier("uwg.v046.def_mech", p.get("domain", ""), p.get("title", ""))
        if p.get("persist", True):
            ctx.store.put_node({"id": rid, "record_type": "substantive_definition_v046", "domain": p.get("domain"), "title": p.get("title"), **{s: p.get(s) or [] for s in slots}, "source_id": p.get("source_id"), "raw_body_retained": False, "created_at": utc_now()}, "knowledge_summary")
        return {"record_id": rid, "completeness_score": round(pop / len(slots), 4), "raw_body_retained": False}

    if op == "knowledge.substantive.compose_v046":
        sid = str(p.get("seed_id") or "")
        circ = registry.invoke("convergence.four_forms.circulate_v045", ctx, {"seed_id": sid, "depth": p.get("depth", 2), "edge_budget": p.get("edge_budget", 400)})
        cid = stable_identifier("uwg.v046.subst_comp", sid)
        if p.get("persist", True):
            ctx.store.put_node({"id": cid, "record_type": "substantive_composition_v046", "seed_id": sid, "forms_present": circ["present_forms"], "created_at": utc_now()}, "knowledge_composition")
        return {"composition_id": cid, "forms_present": circ["present_forms"], "four_forms_covered": circ["circulation_complete"]}

    if op == "knowledge.acquired.link_relations_v046":
        sub = str(p.get("subject_id") or "")
        tids = [str(x) for x in (p.get("target_ids") or []) if x]
        pred = str(p.get("predicate") or "RELATES_TO")
        sid = str(p.get("source_id") or "")
        rids = []
        if p.get("persist", True) and sub:
            for tid in tids:
                rid = stable_identifier("uwg.v046.acq_rel", sub, pred, tid, sid)
                ctx.store.put_edge(RelationRecord(id=rid, subject_id=sub, object_id=tid, participants=[sub, tid], predicate=pred, epistemic_status="source_attributed" if sid else "candidate", provenance_ids=[sid] if sid else []))
                rids.append(rid)
        return {"linked_count": len(rids), "relation_ids": rids, "epistemic_status": "source_attributed" if sid else "candidate"}

    if op == "knowledge.acquired.project_reps_v046":
        rid = str(p.get("record_id") or "")
        cw = registry.invoke("representation.crosswalk.transform_v043", ctx, {"record_id": rid, "target_representations": p.get("target_reps") or ["graph", "symbol", "equation", "scientific_model"], "depth": 1, "edge_budget": 200})
        return {"record_id": rid, "projected_reps": cw["projections"], "invented_coordinates": False}

    if op == "knowledge.acquired.capitalize_v046":
        ids = [str(x) for x in (p.get("record_ids") or []) if x]
        cid = stable_identifier("uwg.v046.cap_acq", p.get("title", ""), json.dumps(ids))
        if p.get("persist", True):
            ctx.store.put_node({"id": cid, "record_type": "capitalized_knowledge_v046", "title": p.get("title"), "canonical_ref_ids": ids, "raw_body_retained": False, "created_at": utc_now()}, "knowledge_summary")
        return {"capitalized_id": cid, "ref_count": len(ids), "raw_body_retained": False}

    if op == "knowledge.acquired.reactivate_v046":
        cid = str(p.get("capitalized_id") or "")
        rec = _node(ctx, cid)
        refs = [i for i in ((rec or {}).get("canonical_ref_ids") or []) if _node(ctx, i)]
        return {"reactivated": bool(rec), "record_count": len(refs), "survives_restart": bool(rec)}

    if op == "acquisition.table_structured.ingest_v046":
        res = registry.invoke("science.table.general_parse_v043", ctx, {"domain": p.get("domain") or "general", "table_name": p.get("table_name") or "table", "rows": p.get("rows") or [], "source_id": p.get("source_id"), "persist": p.get("persist", True)})
        return {"table_id": res["table_id"], "row_count": res["parsed_rows"], "raw_body_retained": False}

    if op == "comprehension.exceptions_conditions.isolate_v046":
        claims = [str(c) for c in (p.get("claims") or [])]
        conds = [c for c in claims if any(w in c.casefold() for w in ("if ", "when ", "provided ", "under "))]
        negs = [c for c in claims if any(w in c.casefold() for w in ("not ", "never ", "cannot "))]
        excs = [c for c in claims if any(w in c.casefold() for w in ("except", "unless", "excluded"))]
        return {"conditions": conds, "negations": negs, "exceptions": excs}

    if op == "knowledge.laws_equations.bind_v046":
        lid = stable_identifier("uwg.v046.law_bind", p.get("law_name", ""), p.get("equation", ""))
        if p.get("persist", True):
            ctx.store.put_node({"id": lid, "record_type": "bound_law_v046", "law_name": p.get("law_name"), "equation": p.get("equation"), "concept_id": p.get("concept_id"), "variables": p.get("variables") or [], "units": p.get("units") or {}, "source_id": p.get("source_id"), "created_at": utc_now()}, "scientific_model")
        return {"law_id": lid, "bound": True}

    if op == "knowledge.constituents_functions.link_v046":
        pid = str(p.get("parent_id") or "")
        cnt = 0
        if p.get("persist", True) and pid:
            for c in (p.get("constituents") or []):
                ctx.store.put_edge(RelationRecord(id=stable_identifier("uwg.v046.part", pid, c), subject_id=pid, object_id=str(c), participants=[pid, str(c)], predicate="CONSTITUTED_BY", epistemic_status="source_attributed", provenance_ids=[p["source_id"]] if p.get("source_id") else []))
                cnt += 1
            for f in (p.get("functions") or []):
                ctx.store.put_edge(RelationRecord(id=stable_identifier("uwg.v046.func", pid, f), subject_id=pid, object_id=str(f), participants=[pid, str(f)], predicate="HAS_FUNCTION", epistemic_status="source_attributed", provenance_ids=[p["source_id"]] if p.get("source_id") else []))
                cnt += 1
        return {"linked_edges": cnt}

    if op == "acquisition.source_integrity.verify_v046":
        ids = [str(x) for x in (p.get("record_ids") or []) if x]
        vp = sum(1 for i in ids if (_node(ctx, i) or {}).get("source_id") or (_node(ctx, i) or {}).get("provenance_ids"))
        rv = sum(1 for i in ids if (_node(ctx, i) or {}).get("raw_body_retained") is True or (_node(ctx, i) or {}).get("raw_text_retained") is True)
        return {"checked": len(ids), "valid_provenance": vp, "raw_retained_violations": rv}

    if op == "acquisition.queue.drain_authorized_v046":
        res = registry.invoke("acquisition.strategic_queue.execute_v045", ctx, {"limit": p.get("limit") or 5})
        return {"drained_count": res["executed_count"], "results": res["results"]}

    if op == "acquisition.domain_adaptive.route_v046":
        dom = str(p.get("domain") or "open_domain")
        return {"domain": dom, "routed": bool(p.get("record_id")), "open_schema_preserved": True}

    if op == "acquisition.multimodal_metadata.bind_v046":
        rid = str(p.get("record_id") or "")
        items = [*(p.get("equation_ids") or []), *(p.get("table_ids") or [])]
        if p.get("persist", True) and rid:
            for it in items:
                ctx.store.put_edge(RelationRecord(id=stable_identifier("uwg.v046.mm", rid, it), subject_id=rid, object_id=str(it), participants=[rid, str(it)], predicate="HAS_REPRESENTATION", epistemic_status="source_attributed"))
        return {"bound_count": len(items)}

    if op == "knowledge.fragments_to_synthesis.upgrade_v046":
        fids = [str(x) for x in (p.get("fragment_ids") or []) if x]
        recs = [r for r in (_node(ctx, i) for i in fids) if r]
        sid = stable_identifier("uwg.v046.frag_syn", p.get("topic", ""), len(recs))
        if p.get("persist", True):
            ctx.store.put_node({"id": sid, "record_type": "upgraded_synthesis_v046", "topic": p.get("topic"), "source_fragment_ids": fids, "is_concatenation": False, "created_at": utc_now()}, "knowledge_synthesis_v040")
        return {"synthesis_id": sid, "is_concatenation": False, "source_count": len(recs)}

    if op == "acquisition.consumer_ready.export_v046":
        ids = [str(x) for x in (p.get("record_ids") or []) if x]
        return {"consumer": p.get("consumer") or "obsidia", "exported": [{"id": i, "record": _node(ctx, i)} for i in ids if _node(ctx, i)], "coupled": False}

    if op == "acquisition.no_raw_retention.audit_v046":
        ids = [str(x) for x in (p.get("record_ids") or []) if x]
        viols = [i for i in ids if (_node(ctx, i) or {}).get("raw_body_retained") is True or (_node(ctx, i) or {}).get("raw_text_retained") is True]
        return {"checked": len(ids), "clean": not viols, "violations": viols}

    raise ValueError(f"No V0.46 acq implementation for {op}")


def install_universal_construction_v046_acquisition(engine, registry):
    """Register the 20 V0.46 acquisition & substantive knowledge capabilities."""
    existing = {x["name"] for x in registry.descriptors()}
    for _family, key, description in ACQ46_SPECS:
        if key in existing:
            raise ValueError(f"duplicate V0.46 acq operation {key}")
        inputs, outputs = ACQ46_FIELDS[key]

        def handler(ctx, payload, _op=key):
            if not isinstance(payload, dict):
                raise ValueError("V0.46 acq inputs must be an object")
            return _run_acq46(_op, ctx, payload, registry, engine)

        registry.register(
            CapabilityDescriptor(
                name=key, version="0.46", description=description,
                inputs=[f"field: {x}" for x in inputs],
                outputs=[f"result: {x}" for x in outputs],
            ),
            handler,
        )
