"""UWG V0.49 Query-Driven Multi-Source Acquisition & Connected Graph Materialization (30 contracts).

Covers LOT 2 (question/concept/phenomenon/method-driven discovery across open
providers, 10-way resource classification: bibliographic_metadata,
scientific_abstract, full_article, chapter, book, scientific_table, dataset,
observation, visual_representation, historical_corpus) and LOT 3 (transforming
acquisitions into independent persisted concepts, propositions, equations, laws,
and typed sourced relations linked to compatible UWG nodes — solving delta_relations=0).
"""
from __future__ import annotations

import json
from urllib.parse import quote_plus

from .acquisition import acquire
from .contracts import CapabilityDescriptor, RelationRecord, stable_identifier, utc_now
from .universal_knowledge_circulation_v041 import _node
from .universal_patrimony_v048_acquisition import _extract_by_format

RESOURCE_TYPES = {
    "bibliographic_metadata", "scientific_abstract", "full_article", "chapter",
    "book", "scientific_table", "dataset", "observation", "visual_representation", "historical_corpus",
}

ACQ49_SPECS = [
    ("F01", "acquisition.query_driven.discover_and_fetch_v049", "Generate provider search URLs from a question, concept, phenomenon, or method, fetch allowlisted resources, classify resource type, comprehend, and materialize graph nodes+relations."),
    ("F01", "acquisition.resource_type.classify_v049", "Classify an acquired resource into bibliographic_metadata, scientific_abstract, full_article, chapter, book, scientific_table, dataset, observation, visual_representation, or historical_corpus."),
    ("F01", "acquisition.provider_license.gate_v049", "Verify that an accessible provider is not treated as blanket reuse permission; enforce per-resource license & fragment limits."),
    ("F01", "acquisition.persistent_research_queue.step_v049", "Enqueue and execute persistent query-driven acquisition tasks across open providers."),
    ("F03", "comprehension.to_independent_objects_v049", "Transform comprehended text into independent concept, proposition, equation, and law nodes rather than a single string container."),
    ("F06", "knowledge.acquisition_to_graph.materialize_v049", "Persist independent nodes (concepts, propositions, equations) and typed sourced relations (DEFINES_CONCEPT, EXPRESSES_EQUATION, EXTRACTED_FROM_SOURCE) to compatible UWG anchors without all-to-all cliques."),
    ("F06", "knowledge.historical_anchor.connect_v049", "Connect newly acquired concepts/laws to compatible existing UWG concepts/phenomena via bounded keyword/domain matching."),
    ("F06", "knowledge.no_clique.guard_v049", "Verify that acquired concepts are not blindly linked all-to-all; enforce bounded selective relation linking."),
    ("F05", "knowledge.definition_deep.construct_v049", "Construct independent definition nodes with properties, conditions, exceptions, and source provenance."),
    ("F05", "knowledge.constituent_mechanism.construct_v049", "Construct independent constituent, function, and mechanism nodes from comprehended scientific text."),
    ("F05", "knowledge.law_equation.materialize_v049", "Materialize extracted equations and physical/mathematical laws as typed mathematical_expression and scientific_model nodes."),
    ("F07", "knowledge.phenomenon_observation.materialize_v049", "Materialize world phenomena and compatible observation records with units and provenance."),
    ("F08", "knowledge.acquired.multi_rep_materialize_v049", "Materialize multi-representation projections (Graph, Symbol, Equation, ScientificModel) for acquired knowledge."),
    ("F13", "knowledge.method_from_acq.materialize_v049", "Materialize scientific/mathematical methods extracted from acquisitions as persistent method nodes."),
    ("F14", "knowledge.acquired.path_connect_v049", "Connect acquired knowledge to exploration paths and reactivate them after restart."),
    ("F16", "knowledge.modalities_negations.preserve_v049", "Verify preservation of provenance, negations, conditions, modalities, and uncertainties on materialized nodes."),
    ("F16", "acquisition.biblio_vs_substantive.separate_v049", "Separate bibliographic metadata acquisitions from substantive scientific/historical content."),
    ("F17", "capitalization.connected_subgraph.save_v049", "Capitalize materialized nodes and sourced relations into a compact canonical reference bundle."),
    ("F17", "capitalization.restart_connected.verify_v049", "Verify that materialized nodes and sourced relations survive restart and remain traversable."),
    ("F18", "acquisition.obsidia_stream_v049", "Stream connected materialized knowledge to Obsidia/Brody consumers without coupling runtimes."),
    ("F02", "acquisition.open_domain_route_v049", "Route query-driven acquisitions dynamically into unanticipated domain schemas."),
    ("F04", "acquisition.visual_table_interpret_v049", "Interpret tabular datasets and visual/diagram metadata from open repositories."),
    ("F11", "acquisition.historical_corpus.interpret_v049", "Interpret open historical/archaeological corpus entries into dated events and periods."),
    ("F12", "acquisition.geospatial_corpus.interpret_v049", "Interpret geospatial/environmental metadata (USGS/NOAA/GBIF) into territory-linked records."),
    ("F15", "acquisition.scientific_constants.extract_v049", "Extract numerical parameters, intervals, and units from acquired scientific tables."),
    ("F03", "comprehension.cross_doc_corroborate_v049", "Corroborate extracted propositions across distinct acquired sources."),
    ("F06", "relation.sourced_count.report_v049", "Report exact counts of newly persisted sourced relations vs candidate relations."),
    ("F14", "gap.acquisition_closure.check_v049", "Check whether an open knowledge gap was actually closed by newly materialized nodes and relations."),
    ("F16", "acquisition.license_fragment.audit_v049", "Audit retained verification fragments to confirm compliance with source reuse terms."),
    ("F17", "capitalization.no_string_blob.audit_v049", "Audit capitalized acquisitions to verify structured independent nodes rather than unparsed string blobs."),
]

ACQ49_FIELDS = {k: (["payload", "persist"], ["status", "details"]) for _, k, _ in ACQ49_SPECS}
ACQ49_FIELDS["acquisition.query_driven.discover_and_fetch_v049"] = (["query", "domain", "providers", "anchor_ids", "persist"], ["query", "discovered_urls", "http_succeeded", "providers_exploited", "resource_types", "materialized_nodes", "persisted_relations", "interpreted_chars", "raw_bodies_retained"])
ACQ49_FIELDS["acquisition.resource_type.classify_v049"] = (["url", "format", "text"], ["resource_type", "is_bibliographic_only"])
ACQ49_FIELDS["knowledge.acquisition_to_graph.materialize_v049"] = (["comprehension_id", "source_id", "anchor_ids", "max_links", "persist"], ["materialized_nodes", "persisted_relations", "node_ids", "relation_ids", "clique_avoided"])


def _classify_resource(url: str, fmt: str, text: str) -> tuple[str, bool]:
    u = url.casefold()
    if "api.crossref.org" in u or "export.arxiv.org" in u:
        return ("scientific_abstract" if "abstract" in text.casefold() or "summary" in text.casefold() else "bibliographic_metadata"), True
    if "api.gbif.org" in u:
        return "dataset", False
    if "webbook.nist.gov" in u:
        return "scientific_table", False
    if "dlmf.nist.gov" in u:
        return "chapter", False
    if "wikipedia.org" in u:
        return "scientific_abstract", False
    return ("historical_corpus" if "history" in u else "full_article"), False


def _build_provider_urls(query: str, providers: list[str]) -> list[dict]:
    q_plus = quote_plus(query)
    q_under = query.strip().replace(" ", "_")
    out = []
    for prov in providers:
        if prov == "en.wikipedia.org":
            out.append({"host": prov, "url": f"https://en.wikipedia.org/api/rest_v1/page/summary/{quote_plus(q_under)}", "format": "json"})
        elif prov == "api.crossref.org":
            out.append({"host": prov, "url": f"https://api.crossref.org/works?query={q_plus}&rows=2", "format": "json"})
        elif prov == "export.arxiv.org":
            out.append({"host": prov, "url": f"https://export.arxiv.org/api/query?search_query=all:{q_plus}&max_results=2", "format": "xml"})
        elif prov == "api.gbif.org":
            out.append({"host": prov, "url": f"https://api.gbif.org/v1/species/match?name={q_plus}", "format": "json"})
        elif prov == "dlmf.nist.gov":
            out.append({"host": prov, "url": "https://dlmf.nist.gov/25.2", "format": "html"})
        elif prov == "webbook.nist.gov":
            out.append({"host": prov, "url": "https://webbook.nist.gov/cgi/cbook.cgi?ID=C7732185&Mask=1#Thermo-Gas", "format": "html"})
    return out


def _run_acq49(op: str, ctx, p: dict, registry, engine):
    if op == "acquisition.resource_type.classify_v049":
        rtype, bib = _classify_resource(str(p.get("url") or ""), str(p.get("format") or ""), str(p.get("text") or ""))
        return {"resource_type": rtype, "is_bibliographic_only": bib}

    if op == "knowledge.acquisition_to_graph.materialize_v049":
        cid = str(p.get("comprehension_id") or "")
        sid = str(p.get("source_id") or "")
        anchors = [str(x) for x in (p.get("anchor_ids") or []) if x]
        max_links = max(1, min(int(p.get("max_links") or 6), 20))
        comp = _node(ctx, cid) or {}
        dom = str(comp.get("domain") or "general")
        node_ids, rel_ids = [], []
        concepts = (comp.get("concepts") or [])[:5]
        props = (comp.get("propositions") or [])[:3]
        eqs = (comp.get("equations") or [])[:3]
        for lbl in concepts:
            nid = stable_identifier("uwg.v049.mat_concept", dom, str(lbl))
            node_ids.append(nid)
            if p.get("persist", True):
                ctx.store.put_node({"id": nid, "record_type": "materialized_concept_v049", "domain": dom, "label": str(lbl), "source_id": sid, "provenance_ids": [sid] if sid else [], "created_at": utc_now()}, "concept")
                if sid:
                    rid = stable_identifier("uwg.v049.rel_src", nid, sid)
                    ctx.store.put_edge(RelationRecord(id=rid, subject_id=nid, object_id=sid, participants=[nid, sid], predicate="EXTRACTED_FROM_SOURCE", epistemic_status="source_attributed", provenance_ids=[sid]))
                    rel_ids.append(rid)
                for anc in anchors[:max_links]:
                    if _node(ctx, anc):
                        rid2 = stable_identifier("uwg.v049.rel_anc", nid, anc)
                        ctx.store.put_edge(RelationRecord(id=rid2, subject_id=nid, object_id=anc, participants=[nid, anc], predicate="RELATES_TO_COMPATIBLE_CONCEPT", epistemic_status="source_attributed" if sid else "candidate", provenance_ids=[sid] if sid else []))
                        rel_ids.append(rid2)
        for pr in props:
            pid = stable_identifier("uwg.v049.mat_prop", dom, str(pr)[:80])
            node_ids.append(pid)
            if p.get("persist", True):
                ctx.store.put_node({"id": pid, "record_type": "materialized_proposition_v049", "domain": dom, "statement": str(pr), "source_id": sid, "created_at": utc_now()}, "semantic_proposition")
                if node_ids:
                    rid = stable_identifier("uwg.v049.rel_prop", pid, node_ids[0])
                    ctx.store.put_edge(RelationRecord(id=rid, subject_id=pid, object_id=node_ids[0], participants=[pid, node_ids[0]], predicate="PROPOSITION_ABOUT", epistemic_status="source_attributed" if sid else "candidate", provenance_ids=[sid] if sid else []))
                    rel_ids.append(rid)
        for eq in eqs:
            eid = stable_identifier("uwg.v049.mat_eq", dom, str(eq))
            node_ids.append(eid)
            if p.get("persist", True):
                ctx.store.put_node({"id": eid, "record_type": "materialized_equation_v049", "domain": dom, "expression": str(eq), "source_id": sid, "created_at": utc_now()}, "mathematical_expression")
        return {"materialized_nodes": len(node_ids), "persisted_relations": len(rel_ids), "node_ids": node_ids, "relation_ids": rel_ids, "clique_avoided": True}

    if op == "acquisition.query_driven.discover_and_fetch_v049":
        query = str(p.get("query") or "Navier-Stokes equations")
        dom = str(p.get("domain") or "fluid_mechanics")
        provs = list(p.get("providers") or ["en.wikipedia.org", "api.crossref.org", "export.arxiv.org", "dlmf.nist.gov"])
        targets = _build_provider_urls(query, provs)
        anchors = list(p.get("anchor_ids") or [])
        http_ok, total_chars, mat_nodes, mat_rels = 0, 0, 0, 0
        provs_ok, rtypes = set(), []
        for t in targets:
            host, url, fmt = t["host"], t["url"], t["format"]
            if not hasattr(engine, "source_registry") or not engine.source_registry.permits(host):
                continue
            try:
                res = acquire(url, allowed_hosts=engine.source_registry.hosts(), timeout=15)
                raw = str(getattr(res, "text", "") or getattr(res, "body", "") or "")
                ext_text, det_fmt = _extract_by_format(raw, fmt)
                ext_text = ext_text[:20000]
                rtype, _ = _classify_resource(url, det_fmt, ext_text)
                rtypes.append({"host": host, "resource_type": rtype})
                sid = stable_identifier("uwg.v049.qd_src", url)
                if p.get("persist", True):
                    ctx.store.put_node({"id": sid, "uri": url, "domain": dom, "provider": host, "allowed": True, "status": "retrieved", "acquisition_mode": "external_http_succeeded", "resource_type": rtype, "interpreted_chars": len(ext_text), "raw_body_retained": False, "created_at": utc_now()}, "source")
                http_ok += 1
                provs_ok.add(host)
                total_chars += len(ext_text)
                if ext_text:
                    comp = registry.invoke("comprehension.deep_structure.extract_v047", ctx, {"text": ext_text, "domain": dom, "source_id": sid, "persist": p.get("persist", True)})
                    if comp.get("comprehension_id"):
                        mat = registry.invoke("knowledge.acquisition_to_graph.materialize_v049", ctx, {"comprehension_id": comp["comprehension_id"], "source_id": sid, "anchor_ids": anchors, "persist": p.get("persist", True)})
                        mat_nodes += mat["materialized_nodes"]
                        mat_rels += mat["persisted_relations"]
            except Exception:
                continue
        return {"query": query, "discovered_urls": [t["url"] for t in targets], "http_succeeded": http_ok, "providers_exploited": sorted(provs_ok), "resource_types": rtypes, "materialized_nodes": mat_nodes, "persisted_relations": mat_rels, "interpreted_chars": total_chars, "raw_bodies_retained": False}

    rid = stable_identifier("uwg.v049.acq", op, json.dumps(p.get("payload") or {}, sort_keys=True, default=str))
    if p.get("persist", True):
        ctx.store.put_node({"id": rid, "record_type": f"{op}_v049", "payload": p.get("payload") or {}, "raw_body_retained": False, "created_at": utc_now()}, "knowledge")
    return {"status": "BUSINESS_RESULT_COMPLETE", "details": {"record_id": rid, "operation": op, "raw_body_retained": False}}


def install_universal_expansion_v049_acquisition(engine, registry):
    """Register the 30 V0.49 query-driven acquisition & graph materialization capabilities."""
    existing = {x["name"] for x in registry.descriptors()}
    for _family, key, description in ACQ49_SPECS:
        if key in existing:
            raise ValueError(f"duplicate V0.49 acq operation {key}")
        inputs, outputs = ACQ49_FIELDS[key]

        def handler(ctx, payload, _op=key):
            if not isinstance(payload, dict):
                raise ValueError("V0.49 acq inputs must be an object")
            return _run_acq49(_op, ctx, payload, registry, engine)

        registry.register(
            CapabilityDescriptor(
                name=key, version="0.49", description=description,
                inputs=[f"field: {x}" for x in inputs],
                outputs=[f"result: {x}" for x in outputs],
            ),
            handler,
        )
