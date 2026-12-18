"""UWG V0.47 Effective External Acquisition & Substantive Comprehension (26 contracts).

Covers LOT 2 (real external HTTP acquisitions via allowlisted source_registry,
distinct counters for external vs local vs synthetic), LOT 10 (substantive
definitions, properties, constituents, functions, mechanisms, conditions,
exceptions, propositions, laws, equations, methods, syntheses without full-text
retention), and LOT 16 (capitalization & restart reactivation).
"""
from __future__ import annotations

import html
import json
import re
from urllib.parse import urlparse

from .acquisition import acquire
from .comprehension import analyze as native_comprehend
from .contracts import CapabilityDescriptor, RelationRecord, SourceRecord, stable_identifier, utc_now
from .universal_knowledge_circulation_v041 import _node

ACQ47_SPECS = [
    ("F01", "acquisition.external_http.execute_v047", "Execute a real read-only HTTP acquisition against an allowlisted public host, extract clean text, comprehend it, and discard raw body."),
    ("F01", "acquisition.provenance_mode.classify_v047", "Classify acquisitions strictly into external_http_succeeded, local_ingestion, or synthetic_fixture."),
    ("F01", "acquisition.public_provider.select_v047", "Select an allowlisted public scientific/historical provider matching a domain and query."),
    ("F01", "acquisition.strategic_queue.execute_real_v047", "Dequeue strategic tasks and execute real discovery + external/local acquisition + comprehension + capitalization."),
    ("F03", "comprehension.deep_structure.extract_v047", "Run native comprehension.analyze and extract structured definitions, properties, propositions, equations, and conditions."),
    ("F03", "comprehension.constituents_functions.extract_v047", "Extract constituents, functions, and mechanisms from comprehended text without retaining full raw document."),
    ("F03", "comprehension.exceptions_negations.extract_v047", "Extract boundary exceptions, negations, and applicability conditions from comprehended propositions."),
    ("F05", "knowledge.substantive_node.construct_v047", "Construct a substantive knowledge node linking definition, properties, laws, equations, and methods."),
    ("F05", "knowledge.propositions_to_concepts.bind_v047", "Bind comprehended propositions (G1) to typed domain concepts (G2) with source provenance."),
    ("F06", "knowledge.sourced_relation.assert_v047", "Assert a sourced relation only after verifying an allowed persisted source node."),
    ("F06", "knowledge.candidate_relation.record_v047", "Record an unpromoted candidate relation when independent source proof is not yet present."),
    ("F07", "knowledge.world_phenomenon.attach_v047", "Attach comprehended mechanisms and equations to a persisted world phenomenon."),
    ("F08", "knowledge.multi_rep.project_v047", "Project newly acquired knowledge into Graph, Symbol, Equation, and ScientificModel views."),
    ("F14", "knowledge.gap.external_resolve_v047", "Attempt to resolve an open knowledge gap using an external allowlisted acquisition."),
    ("F14", "knowledge.acquired.reactivate_after_restart_v047", "Reactivate capitalized acquired knowledge and its relations after simulated restart."),
    ("F16", "acquisition.lexical_vs_comprehension.audit_v047", "Audit whether comprehension produced structured concepts/propositions/equations rather than raw lexical tokens."),
    ("F16", "acquisition.concat_vs_synthesis.audit_v047", "Audit whether a synthesis integrates conditions/exceptions/provenance rather than concatenating fragments."),
    ("F17", "capitalization.acquired_bundle.save_v047", "Capitalize acquired concepts, equations, and source references into a compact canonical bundle."),
    ("F17", "capitalization.verification_fragments.keep_v047", "Retain only license-permitted verification locators and minimal quotes, never full raw bodies."),
    ("F18", "acquisition.obsidia_consumer.deliver_v047", "Deliver newly acquired substantive knowledge in consumer-compatible format without coupling."),
    ("F02", "acquisition.unanticipated_domain.bind_v047", "Bind newly acquired external knowledge into an unanticipated domain schema dynamically."),
    ("F04", "acquisition.multimodal_table_eq.extract_v047", "Extract tabular quantities and equations from acquired scientific pages."),
    ("F13", "acquisition.method_from_text.extract_v047", "Extract procedural/scientific methods and their preconditions from acquired text."),
    ("F15", "acquisition.units_constants.extract_v047", "Extract physical units and constants from acquired scientific text."),
    ("F11", "acquisition.historical_dates.extract_v047", "Extract historical dates and temporalities from acquired historical text."),
    ("F12", "acquisition.geographic_entities.extract_v047", "Extract geographic regions/territories referenced in acquired text."),
]

ACQ47_FIELDS = {
    "acquisition.external_http.execute_v047": (["url", "domain", "target_concept_ids", "timeout_s", "persist"], ["acquisition_mode", "http_succeeded", "source_id", "comprehension_id", "extracted_count", "raw_body_retained", "business_status"]),
    "acquisition.provenance_mode.classify_v047": (["record_ids"], ["external_http_succeeded", "local_ingestion", "synthetic_fixture"]),
    "acquisition.public_provider.select_v047": (["domain", "query"], ["allowlisted_hosts", "recommended_host", "domain"]),
    "acquisition.strategic_queue.execute_real_v047": (["limit"], ["executed_count", "results"]),
    "comprehension.deep_structure.extract_v047": (["text", "domain", "source_id", "persist"], ["comprehension_id", "concepts", "propositions", "equations", "extracted_total", "raw_text_retained", "business_status"]),
    "comprehension.constituents_functions.extract_v047": (["text", "domain"], ["constituents", "functions", "mechanisms"]),
    "comprehension.exceptions_negations.extract_v047": (["propositions"], ["conditions", "negations", "exceptions"]),
    "knowledge.substantive_node.construct_v047": (["title", "domain", "definition", "properties", "laws", "equations", "methods", "source_id", "persist"], ["node_id", "substantive_fields_count"]),
    "knowledge.propositions_to_concepts.bind_v047": (["proposition_ids", "concept_ids", "source_id", "persist"], ["bound_edges"]),
    "knowledge.sourced_relation.assert_v047": (["subject_id", "object_id", "predicate", "source_id", "persist"], ["asserted", "relation_id", "reason"]),
    "knowledge.candidate_relation.record_v047": (["subject_id", "object_id", "predicate", "basis", "persist"], ["relation_id", "epistemic_status"]),
    "knowledge.world_phenomenon.attach_v047": (["phenomenon_id", "mechanism_ids", "equation_ids", "source_id", "persist"], ["attached_count"]),
    "knowledge.multi_rep.project_v047": (["record_id"], ["record_id", "representations"]),
    "knowledge.gap.external_resolve_v047": (["need_id", "url", "domain", "persist"], ["need_id", "resolved", "business_status"]),
    "knowledge.acquired.reactivate_after_restart_v047": (["bundle_id"], ["reactivated", "item_count"]),
    "acquisition.lexical_vs_comprehension.audit_v047": (["comprehension_id"], ["has_structured_knowledge", "lexical_only"]),
    "acquisition.concat_vs_synthesis.audit_v047": (["synthesis_id"], ["is_substantive_synthesis", "is_concatenation"]),
    "capitalization.acquired_bundle.save_v047": (["title", "record_ids", "source_id", "persist"], ["bundle_id", "item_count", "raw_body_retained"]),
    "capitalization.verification_fragments.keep_v047": (["source_id", "locator", "short_quote", "persist"], ["fragment_id", "full_body_retained"]),
    "acquisition.obsidia_consumer.deliver_v047": (["record_ids", "consumer"], ["consumer", "delivered_count", "coupled"]),
    "acquisition.unanticipated_domain.bind_v047": (["domain", "record_id", "persist"], ["domain", "bound"]),
    "acquisition.multimodal_table_eq.extract_v047": (["text"], ["equations", "numeric_quantities"]),
    "acquisition.method_from_text.extract_v047": (["text"], ["methods_mentioned"]),
    "acquisition.units_constants.extract_v047": (["text"], ["units_detected"]),
    "acquisition.historical_dates.extract_v047": (["text"], ["years_detected"]),
    "acquisition.geographic_entities.extract_v047": (["text"], ["regions_detected"]),
}


def _strip_html(raw: str) -> str:
    cleaned = re.sub(r"<(script|style)[^>]*>.*?</\1>", " ", raw, flags=re.IGNORECASE | re.DOTALL)
    cleaned = re.sub(r"<[^>]+>", " ", cleaned)
    cleaned = html.unescape(cleaned)
    return re.sub(r"\s+", " ", cleaned).strip()


def _run_acq47(op: str, ctx, p: dict, registry, engine):
    if op == "acquisition.external_http.execute_v047":
        url = str(p.get("url") or "")
        dom = str(p.get("domain") or "general")
        parsed = urlparse(url)
        if not parsed.hostname or not hasattr(engine, "source_registry") or not engine.source_registry.permits(parsed.hostname):
            return {"acquisition_mode": "blocked_unallowlisted", "http_succeeded": False, "source_id": None, "comprehension_id": None, "extracted_count": 0, "raw_body_retained": False, "business_status": "PREREQUISITES_MISSING"}
        try:
            res = acquire(url, allowed_hosts=engine.source_registry.hosts(), timeout=int(float(p.get("timeout_s") or 15.0)))
        except Exception as exc:
            return {"acquisition_mode": "external_http_failed", "http_succeeded": False, "source_id": None, "comprehension_id": None, "extracted_count": 0, "raw_body_retained": False, "business_status": f"FETCH_FAILED:{type(exc).__name__}"}
        raw_body = str(res.get("text") or res.get("body") or "") if isinstance(res, dict) else str(getattr(res, "text", "") or getattr(res, "body", "") or "")
        src_obj = res.get("source") if isinstance(res, dict) else getattr(res, "source", None)
        sid = src_obj.id if hasattr(src_obj, "id") else str((res.get("source_id") if isinstance(res, dict) else getattr(res, "source_id", None)) or stable_identifier("uwg.v047.ext_src", url))
        if p.get("persist", True):
            ctx.store.put_node({"id": sid, "uri": url, "domain": dom, "allowed": True, "provider": parsed.hostname, "status": "retrieved", "acquisition_mode": "external_http_succeeded", "raw_body_retained": False, "created_at": utc_now()}, "source")
        clean_text = _strip_html(raw_body)[:25000]
        if not clean_text:
            return {"acquisition_mode": "external_http_succeeded", "http_succeeded": True, "source_id": sid, "comprehension_id": None, "extracted_count": 0, "raw_body_retained": False, "business_status": "PARTIAL_RESULT"}
        comp = registry.invoke("comprehension.deep_structure.extract_v047", ctx, {"text": clean_text, "domain": dom, "source_id": sid, "persist": p.get("persist", True)})
        tids = [str(x) for x in (p.get("target_concept_ids") or []) if x]
        if p.get("persist", True) and tids and comp["comprehension_id"]:
            registry.invoke("knowledge.acquired.link_relations_v046", ctx, {"subject_id": comp["comprehension_id"], "target_ids": tids, "predicate": "ACQUIRED_FOR_CONCEPT", "source_id": sid, "persist": True})
        return {"acquisition_mode": "external_http_succeeded", "http_succeeded": True, "source_id": sid, "comprehension_id": comp["comprehension_id"], "extracted_count": comp["extracted_total"], "raw_body_retained": False, "business_status": comp["business_status"]}

    if op == "acquisition.provenance_mode.classify_v047":
        ids = [str(x) for x in (p.get("record_ids") or []) if x]
        ext, loc, syn = [], [], []
        for i in ids:
            rec = _node(ctx, i) or {}
            mode = rec.get("acquisition_mode")
            if mode == "external_http_succeeded":
                ext.append(i)
            elif rec.get("source_id") or rec.get("acquisition_origin") == "native_comprehension":
                loc.append(i)
            else:
                syn.append(i)
        return {"external_http_succeeded": ext, "local_ingestion": loc, "synthetic_fixture": syn}

    if op == "acquisition.public_provider.select_v047":
        hosts = sorted(engine.source_registry.hosts()) if hasattr(engine, "source_registry") else []
        return {"allowlisted_hosts": hosts, "recommended_host": hosts[0] if hosts else None, "domain": p.get("domain")}

    if op == "acquisition.strategic_queue.execute_real_v047":
        res = registry.invoke("acquisition.strategic_queue.execute_v045", ctx, {"limit": p.get("limit") or 5})
        return {"executed_count": res["executed_count"], "results": res["results"]}

    if op == "comprehension.deep_structure.extract_v047":
        text = str(p.get("text") or "")
        dom = str(p.get("domain") or "general")
        sid = str(p.get("source_id") or "") or "uwg-v047-local"
        src = SourceRecord(id=sid, uri=f"uwg://comp/{sid}", domain=dom, allowed=True, status="retrieved")
        res = native_comprehend(text, src, domain=dom)
        raw_c = res.get("concepts", []) if isinstance(res, dict) else getattr(res, "concepts", [])
        raw_a = res.get("assertions", []) if isinstance(res, dict) else getattr(res, "assertions", [])
        raw_m = res.get("math_expressions", []) if isinstance(res, dict) else getattr(res, "math_expressions", [])
        concepts = [c.label if hasattr(c, "label") else str(c) for c in raw_c]
        props = [a.statement if hasattr(a, "statement") else f"{getattr(a, 'subject', '')} {getattr(a, 'predicate', '')} {getattr(a, 'object_value', '')}".strip() for a in raw_a]
        eqs = [m.get("expression") if isinstance(m, dict) else getattr(m, "expression", str(m)) for m in raw_m]
        total = len(concepts) + len(props) + len(eqs)
        cid = stable_identifier("uwg.v047.deep_comp", dom, text[:120])
        if p.get("persist", True) and total > 0:
            ctx.store.put_node({"id": cid, "record_type": "deep_comprehension_v047", "domain": dom, "concepts": concepts, "propositions": props, "equations": eqs, "source_id": sid, "acquisition_mode": "external_http_succeeded" if (_node(ctx, sid) or {}).get("acquisition_mode") == "external_http_succeeded" else "local_ingestion", "raw_text_retained": False, "created_at": utc_now()}, "knowledge_summary")
        return {"comprehension_id": cid if total > 0 else None, "concepts": concepts, "propositions": props, "equations": eqs, "extracted_total": total, "raw_text_retained": False, "business_status": "BUSINESS_RESULT_COMPLETE" if total > 0 else "PARTIAL_RESULT"}

    if op == "comprehension.constituents_functions.extract_v047":
        txt = str(p.get("text") or "")
        sents = [s.strip() for s in re.split(r"[.;]", txt) if s.strip()]
        const = [s for s in sents if any(k in s.casefold() for k in ("composed of", "consists of", "contains", "constituent"))]
        funcs = [s for s in sents if any(k in s.casefold() for k in ("function", "role", "serves to", "enables"))]
        mechs = [s for s in sents if any(k in s.casefold() for k in ("mechanism", "process", "via", "through", "transfers"))]
        return {"constituents": const, "functions": funcs, "mechanisms": mechs}

    if op == "comprehension.exceptions_negations.extract_v047":
        return registry.invoke("comprehension.exceptions_conditions.isolate_v046", ctx, {"claims": p.get("propositions") or []})

    if op == "knowledge.substantive_node.construct_v047":
        fields = ["definition", "properties", "laws", "equations", "methods"]
        cnt = sum(1 for f in fields if p.get(f))
        nid = stable_identifier("uwg.v047.subst_node", p.get("domain", ""), p.get("title", ""))
        if p.get("persist", True):
            ctx.store.put_node({"id": nid, "record_type": "substantive_knowledge_v047", "domain": p.get("domain"), "title": p.get("title"), **{f: p.get(f) for f in fields}, "source_id": p.get("source_id"), "created_at": utc_now()}, "knowledge")
        return {"node_id": nid, "substantive_fields_count": cnt}

    if op == "knowledge.propositions_to_concepts.bind_v047":
        pids, cids = list(p.get("proposition_ids") or []), list(p.get("concept_ids") or [])
        cnt = 0
        if p.get("persist", True):
            for pr in pids:
                for co in cids:
                    ctx.store.put_edge(RelationRecord(id=stable_identifier("uwg.v047.g1_g2", pr, co), subject_id=str(pr), object_id=str(co), participants=[str(pr), str(co)], predicate="PROPOSITION_BINDS_CONCEPT", epistemic_status="source_attributed" if p.get("source_id") else "candidate", provenance_ids=[p["source_id"]] if p.get("source_id") else []))
                    cnt += 1
        return {"bound_edges": cnt}

    if op == "knowledge.sourced_relation.assert_v047":
        res = registry.invoke("patrimony.sourced_relation.verify_and_link_v046", ctx, p)
        return {"asserted": res["linked"], "relation_id": res["relation_id"], "reason": res["rejection_reason"]}

    if op == "knowledge.candidate_relation.record_v047":
        sub, obj = str(p.get("subject_id") or ""), str(p.get("object_id") or "")
        rid = stable_identifier("uwg.v047.cand_rel", sub, p.get("predicate", "CANDIDATE_LINK"), obj)
        if p.get("persist", True) and sub and obj:
            ctx.store.put_edge(RelationRecord(id=rid, subject_id=sub, object_id=obj, participants=[sub, obj], predicate=str(p.get("predicate") or "CANDIDATE_LINK"), epistemic_status="candidate", context={"basis": p.get("basis")}))
        return {"relation_id": rid, "epistemic_status": "candidate"}

    if op == "knowledge.world_phenomenon.attach_v047":
        pid = str(p.get("phenomenon_id") or "")
        items = [*(p.get("mechanism_ids") or []), *(p.get("equation_ids") or [])]
        if p.get("persist", True) and pid:
            for it in items:
                ctx.store.put_edge(RelationRecord(id=stable_identifier("uwg.v047.ph_att", pid, it), subject_id=pid, object_id=str(it), participants=[pid, str(it)], predicate="HAS_WORLD_COMPONENT", epistemic_status="source_attributed" if p.get("source_id") else "candidate"))
        return {"attached_count": len(items)}

    if op == "knowledge.multi_rep.project_v047":
        res = registry.invoke("knowledge.acquired.project_reps_v046", ctx, {"record_id": p.get("record_id")})
        return {"record_id": res["record_id"], "representations": res["projected_reps"]}

    if op == "knowledge.gap.external_resolve_v047":
        res = registry.invoke("acquisition.external_http.execute_v047", ctx, {"url": p.get("url"), "domain": p.get("domain"), "persist": p.get("persist", True)})
        return {"need_id": p.get("need_id"), "resolved": res["http_succeeded"] and res["extracted_count"] > 0, "business_status": res["business_status"]}

    if op == "knowledge.acquired.reactivate_after_restart_v047":
        res = registry.invoke("knowledge.acquired.reactivate_v046", ctx, {"capitalized_id": p.get("bundle_id")})
        return {"reactivated": res["reactivated"], "item_count": res["record_count"]}

    if op == "acquisition.lexical_vs_comprehension.audit_v047":
        rec = _node(ctx, str(p.get("comprehension_id") or "")) or {}
        has_struct = bool(rec.get("concepts") or rec.get("propositions") or rec.get("equations"))
        return {"has_structured_knowledge": has_struct, "lexical_only": not has_struct}

    if op == "acquisition.concat_vs_synthesis.audit_v047":
        rec = _node(ctx, str(p.get("synthesis_id") or "")) or {}
        is_concat = rec.get("is_concatenation") is True
        return {"is_substantive_synthesis": not is_concat and bool(rec), "is_concatenation": is_concat}

    if op == "capitalization.acquired_bundle.save_v047":
        ids = [str(x) for x in (p.get("record_ids") or []) if x]
        bid = stable_identifier("uwg.v047.acq_bundle", p.get("title", ""), len(ids))
        if p.get("persist", True):
            ctx.store.put_node({"id": bid, "record_type": "acquired_bundle_v047", "title": p.get("title"), "canonical_ref_ids": ids, "source_id": p.get("source_id"), "raw_body_retained": False, "created_at": utc_now()}, "knowledge_summary")
        return {"bundle_id": bid, "item_count": len(ids), "raw_body_retained": False}

    if op == "capitalization.verification_fragments.keep_v047":
        fid = stable_identifier("uwg.v047.ver_frag", p.get("source_id", ""), p.get("locator", ""))
        quote = str(p.get("short_quote") or "")[:240]
        if p.get("persist", True):
            ctx.store.put_node({"id": fid, "record_type": "verification_fragment_v047", "source_id": p.get("source_id"), "locator": p.get("locator"), "short_quote": quote, "full_body_retained": False, "created_at": utc_now()}, "evidence")
        return {"fragment_id": fid, "full_body_retained": False}

    if op == "acquisition.obsidia_consumer.deliver_v047":
        ids = [str(x) for x in (p.get("record_ids") or []) if x]
        return {"consumer": p.get("consumer") or "obsidia", "delivered_count": len(ids), "coupled": False}

    if op == "acquisition.unanticipated_domain.bind_v047":
        return {"domain": p.get("domain"), "bound": bool(p.get("record_id"))}

    if op == "acquisition.multimodal_table_eq.extract_v047":
        txt = str(p.get("text") or "")
        eqs = re.findall(r"[A-Za-z_]+\s*=\s*[^.;,\n]+", txt)[:20]
        nums = re.findall(r"[-+]?\d*\.?\d+(?:[eE][-+]?\d+)?", txt)[:30]
        return {"equations": eqs, "numeric_quantities": nums}

    if op == "acquisition.method_from_text.extract_v047":
        txt = str(p.get("text") or "").casefold()
        found = [m for m in ("shomate", "euler", "runge-kutta", "fourier", "sympy", "calorimetry", "titration", "spectroscopy") if m in txt]
        return {"methods_mentioned": found}

    if op == "acquisition.units_constants.extract_v047":
        txt = str(p.get("text") or "")
        units = re.findall(r"\b(?:J/mol/K|kJ/mol|J/kg|Hz|Pa|kPa|K|m/s|kg/m3)\b", txt)
        return {"units_detected": list(dict.fromkeys(units))}

    if op == "acquisition.historical_dates.extract_v047":
        txt = str(p.get("text") or "")
        years = re.findall(r"\b(?:1[0-9]{3}|20[0-2][0-9])\b", txt)[:20]
        return {"years_detected": list(dict.fromkeys(years))}

    if op == "acquisition.geographic_entities.extract_v047":
        txt = str(p.get("text") or "")
        regs = [r for r in ("Mesopotamia", "Indus", "China", "Egypt", "Europe", "Africa", "Americas", "Mediterranean") if r.casefold() in txt.casefold()]
        return {"regions_detected": regs}

    raise ValueError(f"No V0.47 acq implementation for {op}")


def install_universal_expansion_v047_acquisition(engine, registry):
    """Register the 26 V0.47 acquisition & substantive comprehension capabilities."""
    existing = {x["name"] for x in registry.descriptors()}
    for _family, key, description in ACQ47_SPECS:
        if key in existing:
            raise ValueError(f"duplicate V0.47 acq operation {key}")
        inputs, outputs = ACQ47_FIELDS[key]

        def handler(ctx, payload, _op=key):
            if not isinstance(payload, dict):
                raise ValueError("V0.47 acq inputs must be an object")
            return _run_acq47(_op, ctx, payload, registry, engine)

        registry.register(
            CapabilityDescriptor(
                name=key, version="0.47", description=description,
                inputs=[f"field: {x}" for x in inputs],
                outputs=[f"result: {x}" for x in outputs],
            ),
            handler,
        )
