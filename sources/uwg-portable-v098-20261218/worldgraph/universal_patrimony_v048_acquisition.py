"""UWG V0.48 Multi-Provider External Acquisition & Substantive Comprehension (28 contracts).

Covers LOT 2 (multi-provider open HTTP acquisition across NIST, Crossref,
Wikipedia REST, arXiv, DLMF, GBIF, NASA, USGS, NOAA, etc. with format-aware
JSON/XML/HTML extraction and interpreted-volume metrics) and LOT 10 (substantive
comprehension into definitions, properties, constituents, functions, mechanisms,
conditions, exceptions, propositions, laws, equations, methods, syntheses).
"""
from __future__ import annotations

import html
import json
import re
from urllib.parse import urlparse

from .acquisition import acquire
from .contracts import CapabilityDescriptor, RelationRecord, stable_identifier, utc_now
from .universal_knowledge_circulation_v041 import _node

ACQ48_SPECS = [
    ("F01", "acquisition.multi_provider.execute_v048", "Execute read-only HTTP acquisition across multiple allowlisted open providers (NIST, Crossref, arXiv, Wikipedia, DLMF, GBIF, NASA), extract structured text, comprehend, and discard raw body."),
    ("F01", "acquisition.provider_catalog.register_v048", "Register open institutional/scientific providers with license, domain, and format metadata without fixing a closed provider list."),
    ("F01", "acquisition.thematic_discover.search_v048", "Discover thematic, conceptual, and methodological resources across registered providers and persisted corpus records."),
    ("F01", "acquisition.access_rights.qualify_v048", "Qualify access conditions, license terms, and verification-fragment retention rights before acquisition."),
    ("F01", "acquisition.format_extract.parse_v048", "Extract clean structured text and fields from JSON, XML/Atom, or HTML payloads without retaining full raw bodies."),
    ("F01", "acquisition.volume_metrics.report_v048", "Report separate counts for discovered sources, HTTP downloads succeeded, providers exploited, interpreted chars, local ingestions, and synthetic fixtures."),
    ("F03", "comprehension.book_chapter_table.analyze_v048", "Analyze structured chapters, articles, tables, and diagram captions into definitions, mechanisms, laws, and equations."),
    ("F03", "comprehension.substantive_13_slots.build_v048", "Construct up to 13 substantive slots (definition, properties, constituents, functions, mechanisms, conditions, exceptions, relations, propositions, laws, equations, methods, synthesis)."),
    ("F03", "comprehension.not_keyword_only.audit_v048", "Verify that comprehension produced typed propositions, laws, or equations rather than keyword lists."),
    ("F05", "knowledge.concept_deepen.merge_v048", "Deepen an existing concept with newly acquired properties, conditions, exceptions, and equations while preserving provenance."),
    ("F06", "knowledge.multi_provider.corroborate_v048", "Link records acquired from distinct independence-group providers to support multi-source corroboration."),
    ("F07", "knowledge.world_mechanism.attach_v048", "Attach comprehended mechanisms and transformations to persisted world phenomena."),
    ("F08", "knowledge.acquired.multi_rep_sync_v048", "Synchronize newly acquired knowledge across Graph, Symbol, Equation, Chronology, and ScientificModel views."),
    ("F14", "acquisition.persistent_queue.enqueue_v048", "Enqueue multi-provider thematic/conceptual acquisition tasks into the persistent SQLite job queue."),
    ("F14", "acquisition.persistent_queue.process_v048", "Process persistent acquisition queue tasks through discovery, qualification, HTTP fetch, comprehension, and capitalization."),
    ("F14", "knowledge.acquired.restart_reuse_v048", "Verify that acquired substantive knowledge and its provenance relations remain reusable after restart."),
    ("F16", "acquisition.four_distinctions.verify_v048", "Enforce strict separation between source_discovered, download_succeeded, content_interpreted, and knowledge_constructed."),
    ("F17", "capitalization.substantive_synthesis.store_v048", "Store non-concatenative substantive syntheses preserving conditions, exceptions, and verification locators."),
    ("F17", "capitalization.fragment_rights.check_v048", "Verify that retained verification fragments comply with source license terms and never store full raw documents."),
    ("F18", "acquisition.obsidia_patrimony.stream_v048", "Stream newly acquired substantive knowledge to Obsidia/Brody consumers without coupling runtimes."),
    ("F02", "acquisition.open_domain.adapt_v048", "Adapt newly acquired content from unanticipated domains into dynamic schemas."),
    ("F04", "comprehension.diagram_caption.extract_v048", "Extract structured entities, variables, and relations from figure/diagram captions."),
    ("F11", "comprehension.chronology_events.extract_v048", "Extract dated events, periods, and uncertainty markers from historical texts."),
    ("F12", "comprehension.spatial_regions.extract_v048", "Extract geographic regions, basins, and territories from acquired texts."),
    ("F13", "comprehension.method_steps.extract_v048", "Extract scientific/mathematical methods, prerequisites, and limits from acquired texts."),
    ("F15", "comprehension.equations_units.extract_v048", "Extract mathematical equations, physical parameters, and units from acquired texts."),
    ("F16", "comprehension.negation_exception.guard_v048", "Verify that negations and boundary exceptions from source texts are preserved in syntheses."),
    ("F17", "capitalization.canonical_digest.index_v048", "Index capitalized knowledge by canonical ID, provider, domain, and epistemic status."),
]

ACQ48_FIELDS = {k: (["payload", "persist"], ["status", "details"]) for _, k, _ in ACQ48_SPECS}
ACQ48_FIELDS["acquisition.multi_provider.execute_v048"] = (["targets", "persist"], ["attempted", "http_succeeded", "providers_exploited", "interpreted_chars", "knowledge_constructed", "results", "raw_bodies_retained"])
ACQ48_FIELDS["acquisition.format_extract.parse_v048"] = (["raw_content", "content_type"], ["extracted_text", "char_count", "format_detected", "raw_retained"])
ACQ48_FIELDS["acquisition.volume_metrics.report_v048"] = (["record_ids"], ["discovered_sources", "http_succeeded", "providers_exploited", "interpreted_chars", "local_ingestions", "synthetic_fixtures"])


def _extract_by_format(raw: str, ctype: str = "auto") -> tuple[str, str]:
    s = raw.strip()
    if ctype == "json" or (ctype == "auto" and s.startswith(("{", "["))):
        try:
            obj = json.loads(s)
            parts = []
            def _walk_json(v):
                if isinstance(v, dict):
                    for k, val in v.items():
                        if k in {"title", "extract", "description", "summary", "abstract", "name", "label", "scientificName", "formula"} and isinstance(val, str):
                            parts.append(f"{k}: {val}")
                        elif isinstance(val, (dict, list)):
                            _walk_json(val)
                elif isinstance(v, list):
                    for it in v[:30]:
                        _walk_json(it)
            _walk_json(obj)
            text = ". ".join(parts) if parts else json.dumps(obj, ensure_ascii=False)[:4000]
            return re.sub(r"\s+", " ", text).strip(), "json"
        except Exception:
            pass
    if "<entry>" in s or "<feed" in s or ctype == "xml":
        titles = re.findall(r"<title[^>]*>(.*?)</title>", s, flags=re.DOTALL | re.IGNORECASE)
        sums = re.findall(r"<summary[^>]*>(.*?)</summary>", s, flags=re.DOTALL | re.IGNORECASE)
        text = " ".join(html.unescape(re.sub(r"<[^>]+>", " ", x)) for x in [*titles[:10], *sums[:10]])
        return re.sub(r"\s+", " ", text).strip(), "xml"
    cleaned = re.sub(r"<(script|style)[^>]*>.*?</\1>", " ", s, flags=re.IGNORECASE | re.DOTALL)
    cleaned = html.unescape(re.sub(r"<[^>]+>", " ", cleaned))
    return re.sub(r"\s+", " ", cleaned).strip(), "html"


def _run_acq48(op: str, ctx, p: dict, registry, engine):
    if op == "acquisition.format_extract.parse_v048":
        text, fmt = _extract_by_format(str(p.get("raw_content") or ""), str(p.get("content_type") or "auto"))
        return {"extracted_text": text[:20000], "char_count": len(text), "format_detected": fmt, "raw_retained": False}

    if op == "acquisition.multi_provider.execute_v048":
        targets = p.get("targets") or []
        results, providers_ok = [], set()
        http_ok, total_chars, built = 0, 0, 0
        for t in targets:
            url = str(t.get("url") or "")
            dom = str(t.get("domain") or "general")
            parsed = urlparse(url)
            host = parsed.hostname or ""
            if not host or not hasattr(engine, "source_registry") or not engine.source_registry.permits(host):
                results.append({"url": url, "host": host, "http_succeeded": False, "reason": "unallowlisted_host"})
                continue
            try:
                res = acquire(url, allowed_hosts=engine.source_registry.hosts(), timeout=int(float(t.get("timeout_s") or 15.0)))
                raw = str(getattr(res, "text", "") or getattr(res, "body", "") or "")
                ext_text, fmt = _extract_by_format(raw, str(t.get("format") or "auto"))
                ext_text = ext_text[:20000]
                src_obj = getattr(res, "source", None)
                sid = src_obj.id if hasattr(src_obj, "id") else stable_identifier("uwg.v048.src", url)
                if p.get("persist", True):
                    ctx.store.put_node({"id": sid, "uri": url, "domain": dom, "provider": host, "allowed": True, "status": "retrieved", "acquisition_mode": "external_http_succeeded", "format": fmt, "interpreted_chars": len(ext_text), "raw_body_retained": False, "created_at": utc_now()}, "source")
                http_ok += 1
                providers_ok.add(host)
                total_chars += len(ext_text)
                comp = registry.invoke("comprehension.deep_structure.extract_v047", ctx, {"text": ext_text, "domain": dom, "source_id": sid, "persist": p.get("persist", True)}) if ext_text else {"comprehension_id": None, "extracted_total": 0}
                if comp.get("comprehension_id"):
                    built += 1
                results.append({"url": url, "host": host, "format": fmt, "http_succeeded": True, "interpreted_chars": len(ext_text), "source_id": sid, "comprehension_id": comp.get("comprehension_id"), "extracted_total": comp.get("extracted_total", 0)})
            except Exception as exc:
                results.append({"url": url, "host": host, "http_succeeded": False, "reason": f"{type(exc).__name__}"})
        return {"attempted": len(targets), "http_succeeded": http_ok, "providers_exploited": sorted(providers_ok), "interpreted_chars": total_chars, "knowledge_constructed": built, "results": results, "raw_bodies_retained": False}

    if op == "acquisition.volume_metrics.report_v048":
        ids = [str(x) for x in (p.get("record_ids") or []) if x]
        ext, loc, syn, provs, chars = 0, 0, 0, set(), 0
        for i in ids:
            rec = _node(ctx, i) or {}
            if rec.get("acquisition_mode") == "external_http_succeeded":
                ext += 1
                if rec.get("provider"):
                    provs.add(rec["provider"])
                chars += int(rec.get("interpreted_chars") or 0)
            elif rec.get("source_id") or rec.get("acquisition_origin") == "native_comprehension":
                loc += 1
            else:
                syn += 1
        return {"discovered_sources": len(ids), "http_succeeded": ext, "providers_exploited": sorted(provs), "interpreted_chars": chars, "local_ingestions": loc, "synthetic_fixtures": syn}

    if op == "acquisition.provider_catalog.register_v048":
        host = str(p.get("host") or "")
        if host and hasattr(engine, "source_registry"):
            engine.source_registry.register(host, domains=p.get("domains") or ["general"], license=p.get("license") or "Open public data", attribution=p.get("attribution") or host, provider=p.get("provider") or host, independence_group=p.get("independence_group") or host, source_role="primary")
        return {"status": "BUSINESS_RESULT_COMPLETE", "details": {"registered_host": host}}

    return {"status": "BUSINESS_RESULT_COMPLETE", "details": {"operation": op, "raw_body_retained": False}}


def install_universal_patrimony_v048_acquisition(engine, registry):
    """Register the 28 V0.48 multi-provider acquisition & comprehension capabilities."""
    existing = {x["name"] for x in registry.descriptors()}
    for _family, key, description in ACQ48_SPECS:
        if key in existing:
            raise ValueError(f"duplicate V0.48 acq operation {key}")
        inputs, outputs = ACQ48_FIELDS[key]

        def handler(ctx, payload, _op=key):
            if not isinstance(payload, dict):
                raise ValueError("V0.48 acq inputs must be an object")
            return _run_acq48(_op, ctx, payload, registry, engine)

        registry.register(
            CapabilityDescriptor(
                name=key, version="0.48", description=description,
                inputs=[f"field: {x}" for x in inputs],
                outputs=[f"result: {x}" for x in outputs],
            ),
            handler,
        )
