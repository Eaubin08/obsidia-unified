"""Schema-aware provider interpretation; transport fields never become concepts."""
from __future__ import annotations

import re
from datetime import datetime
from typing import Any

from .contracts import (
    AssertionRecord, EntityRecord, EvidenceRecord, KnowledgeRecord, MathematicalExpression, ObservationRecord, OriginRecord,
    RelationRecord, SourceInterpretationResult, stable_identifier, utc_now,
)

SCHEMAS={
    "Wikidata":"wikidata.entity-search.v1",
    "GBIF":"gbif.species-match.v1",
    "Paleobiology Database":"pbdb.data-service.v1",
    "Europe PMC":"europepmc.search-core.v1",
    "OpenAlex":"openalex.works.v1",
    "Crossref":"crossref.works.v1",
    "NCBI E-utilities":"ncbi.esearch.v1",
    "NASA EONET":"nasa.eonet.events.v3",
}

def _doi(value: Any) -> str:
    text=str(value or "").strip().casefold()
    text=re.sub(r"^https?://(?:dx\.)?doi\.org/", "", text)
    return text if re.fullmatch(r"10\.\d{4,9}/\S+",text) else ""


def _jats_text(value: Any) -> str:
    """Recover ordered human text from the transient, bounded JATS tree."""
    if isinstance(value, str):
        return value
    if isinstance(value, list):
        return " ".join(part for part in (_jats_text(item) for item in value) if part)
    if not isinstance(value, dict):
        return ""
    parts = []
    if isinstance(value.get("#text"), str):
        parts.append(value["#text"])
    for key, child in value.items():
        if key.startswith("@") or key == "#text" or key in {"ref-list", "fig", "graphic", "media"}:
            continue
        text = _jats_text(child)
        if text:
            parts.append(text)
    return " ".join(parts)


def _jats_find(value: Any, tag: str) -> list[Any]:
    """Find bounded JATS descendants by local tag name without resolving DTDs."""
    found = []
    if isinstance(value, list):
        for item in value:
            found.extend(_jats_find(item, tag))
    elif isinstance(value, dict):
        for key, child in value.items():
            if key == tag:
                found.extend(child if isinstance(child, list) else [child])
            elif not key.startswith("@") and key != "#text":
                found.extend(_jats_find(child, tag))
    return found


def _interpret_europepmc_jats(payload: Any, source: dict, domain: str):
    """Turn one Europe PMC OA full-text JATS article into bounded semantic input.

    The source text remains transient. Only article identity, licence/coverage
    metadata, and downstream UWG-generated candidates are persisted.
    """
    roots = payload if isinstance(payload, list) else [payload]
    article = None
    for root in roots:
        if isinstance(root, dict) and isinstance(root.get("article"), (dict, list)):
            article = root.get("article")
            break
    source_id = source["id"]
    records = []
    origins = []
    semantic_text = []
    warnings = []
    if article is None:
        return None

    titles = [item for item in _jats_find(article, "article-title") if _jats_text(item)]
    title = _jats_text(titles[0])[:500] if titles else str(source.get("title") or "Europe PMC open-access article")
    article_ids = _jats_find(article, "article-id")
    doi = ""
    pmcid = ""
    for item in article_ids:
        if not isinstance(item, dict):
            continue
        id_type = str((item.get("@attributes") or {}).get("pub-id-type", "")).casefold()
        value = _jats_text(item).strip()
        if id_type == "doi":
            doi = _doi(value)
        elif id_type in {"pmc", "pmcid"}:
            pmcid = value if value.startswith("PMC") else ("PMC" + value if value.isdigit() else value)

    article_identity = doi or pmcid or source_id
    entity_id = stable_identifier("uwg.europepmc.fulltext.article", article_identity)
    add_record = EntityRecord(
        id=entity_id,
        label=title,
        entity_type="open_access_full_text_publication_candidate",
        domain=domain,
        confidence=0.55,
        context={
            "doi": doi or None,
            "pmcid": pmcid or None,
            "schema_id": "europepmc.fulltext-jats.v1",
            "article_identity_only": True,
            "full_text_persisted": False,
        },
        provenance_ids=[source_id],
    )
    records.append({"kind": "entity", "record": add_record})
    if doi:
        origins.append(_origin(source_id, "doi", doi, title))
    if pmcid:
        origins.append(_origin(source_id, "europepmc_pmcid", pmcid, title))

    licenses = _jats_find(article, "license")
    license_uris = []
    for item in licenses[:20]:
        attrs = item.get("@attributes", {}) if isinstance(item, dict) else {}
        href = attrs.get("href") or attrs.get("xlink:href")
        if isinstance(href, str) and href.startswith("https://"):
            license_uris.append(href)
    abstract_nodes = _jats_find(article, "abstract")
    if abstract_nodes:
        abstract = _jats_text(abstract_nodes[0]).strip()
        if abstract:
            semantic_text.append({
                "locator": "JATS:article/front/article-meta/abstract",
                "text": abstract[:12000],
                "epistemic_status": "asserted_in_source",
                "publication_id": entity_id,
                "text_role": "abstract",
            })

    # Keep section boundaries and locators so definitions and claims can be
    # traced to their surrounding methods/results/discussion.
    sections = []
    body_nodes = _jats_find(article, "body")
    if body_nodes:
        for sec_index, sec in enumerate(_jats_find(body_nodes[0], "sec")[:100]):
            headings = _jats_find(sec, "title")
            heading = _jats_text(headings[0])[:300] if headings else f"Section {sec_index + 1}"
            paragraphs = [_jats_text(item).strip() for item in _jats_find(sec, "p")]
            content = "\n".join(text for text in paragraphs if text)
            if content:
                sections.append((heading, content))
                semantic_text.append({
                    "locator": f"JATS:article/body/sec[{sec_index + 1}]/{heading[:100]}",
                    "text": (heading + "\n" + content)[:16000],
                    "epistemic_status": "asserted_in_source",
                    "publication_id": entity_id,
                    "text_role": "body_section",
                })
            if len(semantic_text) >= 70:
                break

    equations = []
    for tag in ("disp-formula", "inline-formula"):
        for index, node in enumerate(_jats_find(article, tag)[:200]):
            formula = _jats_text(node).strip()
            if not formula:
                continue
            equations.append(formula[:4000])
            semantic_text.append({
                "locator": f"JATS:article/{tag}[{index + 1}]",
                "text": "Explicit source equation or formula: " + formula[:4000],
                "epistemic_status": "asserted_in_source",
                "publication_id": entity_id,
                "text_role": "explicit_equation",
            })
            if len(semantic_text) >= 90:
                break
        if len(semantic_text) >= 90:
            break

    table_wraps = []
    for index, table in enumerate(_jats_find(article, "table-wrap")[:80]):
        table_text = _jats_text(table).strip()
        if table_text:
            table_wraps.append(table_text[:8000])
            semantic_text.append({
                "locator": f"JATS:article/body/table-wrap[{index + 1}]",
                "text": "Source table (values remain source-reported; measurement/model role unresolved): " + table_text[:8000],
                "epistemic_status": "asserted_in_source",
                "publication_id": entity_id,
                "text_role": "source_table",
            })
            if len(semantic_text) >= 100:
                break

    chars = sum(len(item["text"]) for item in semantic_text)
    if not semantic_text:
        warnings.append("JATS article identity was present, but no bounded abstract/body/formula/table text was extracted.")
    result = SourceInterpretationResult(
        source_id=source_id,
        provider="Europe PMC",
        schema_id="europepmc.fulltext-jats.v1",
        status="interpreted" if semantic_text else "partially_interpreted",
        semantic_record_ids=[entity_id],
        warnings=warnings,
        counts={
            "records": len(records),
            "origins": len(origins),
            "semantic_text_segments": len(semantic_text),
            "characters_exposed_to_analyzer": chars,
            "section_segments": len(sections),
            "equation_segments": len(equations),
            "table_segments": len(table_wraps),
            "license_uris": len(set(license_uris)),
            "full_text_persisted": 0,
        },
    )
    return {"result": result, "records": records, "edges": [], "origins": origins,
            "semantic_text": semantic_text}


def _interpret_europepmc_jats_xml(raw_text: str, source: dict, domain: str):
    """Full fidelity, bounded JATS extraction while the source body is transient."""
    from xml.etree import ElementTree as ET

    root = ET.fromstring(raw_text)
    local = lambda tag: str(tag).rsplit("}", 1)[-1]
    articles = [root] if local(root.tag) == "article" else [x for x in root.iter() if local(x.tag) == "article"]
    if not articles:
        return None
    article = articles[0]
    def children(node, name):
        return [x for x in node.iter() if local(x.tag) == name]
    def text(node):
        return " ".join(part.strip() for part in node.itertext() if part and part.strip())
    title_nodes = children(article, "article-title")
    title = text(title_nodes[0])[:500] if title_nodes else str(source.get("title") or "Europe PMC open-access article")
    doi, pmcid = "", ""
    for node in children(article, "article-id"):
        kind = str(node.attrib.get("pub-id-type", "")).casefold()
        value = text(node)
        if kind == "doi": doi = _doi(value)
        elif kind in {"pmc", "pmcid"}: pmcid = value if value.startswith("PMC") else ("PMC" + value if value.isdigit() else value)
    source_id = source["id"]
    article_identity = doi or pmcid or source_id
    entity_id = stable_identifier("uwg.europepmc.fulltext.article", article_identity)
    publication = EntityRecord(
        id=entity_id, label=title, entity_type="open_access_full_text_publication_candidate",
        domain=domain, confidence=0.55,
        context={"doi": doi or None, "pmcid": pmcid or None,
                 "schema_id": "europepmc.fulltext-jats.v1", "article_identity_only": True,
                 "full_text_persisted": False},
        provenance_ids=[source_id],
    )
    records = [{"kind": "entity", "record": publication}]
    origins = []
    if doi: origins.append(_origin(source_id, "doi", doi, title))
    if pmcid: origins.append(_origin(source_id, "europepmc_pmcid", pmcid, title))
    license_uris = set()
    for license_node in children(article, "license")[:20]:
        href = license_node.attrib.get("{http://www.w3.org/1999/xlink}href") or license_node.attrib.get("href")
        if isinstance(href, str) and re.match(r"^https?://creativecommons\.org/licenses/", href, re.I):
            canonical_href = "https://" + href.split("://", 1)[1]
            license_uris.add(canonical_href)
            origins.append(_origin(source_id, "creative_commons_license", canonical_href, canonical_href.rsplit("/", 1)[-1]))
    # Europe PMC's OA subset includes licenses with different reuse terms. Only
    # an article-level CC BY grant may enter the text-mining/semantic path here.
    # Preserve identity and license provenance for everything else as a
    # distinct reference-only status, without exposing its body to analyzers.
    cc_by = any(re.search(r"creativecommons\.org/licenses/by/(?:2\.0|2\.5|3\.0|4\.0)/?$", uri, re.I)
                for uri in license_uris)
    policy = (source.get("metadata", {}) or {}).get("source_policy", {})
    article_license = policy.get("article_license_verification", {}) if isinstance(policy, dict) else {}
    if not cc_by and isinstance(article_license, dict):
        evidence_uri = str(article_license.get("evidence_uri") or "")
        verified_pmcid = str(article_license.get("article_id") or "")
        license_uri = str(article_license.get("license_uri") or "")
        evidence_host = re.match(r"^https://(?:pmc\.ncbi\.nlm\.nih\.gov|[a-z0-9.-]+\.peerj\.com)/", evidence_uri)
        article_match = bool(pmcid and verified_pmcid.casefold() == pmcid.casefold()
                             and pmcid.casefold() in evidence_uri.casefold())
        license_match = bool(re.search(r"creativecommons\.org/licenses/by/(?:2\.0|2\.5|3\.0|4\.0)/?$", license_uri, re.I))
        if article_match and evidence_host and license_match and article_license.get("verification_status") == "verified":
            canonical_license = "https://" + license_uri.split("://", 1)[-1]
            license_uris.add(canonical_license)
            origins.append(_origin(source_id, "creative_commons_license", canonical_license, canonical_license.rsplit("/", 1)[-1]))
            origins.append(_origin(source_id, "article_license_evidence", evidence_uri, f"Article-level license evidence for {pmcid}"))
            cc_by = True
    if not cc_by:
        result = SourceInterpretationResult(
            source_id=source_id, provider="Europe PMC", schema_id="europepmc.fulltext-jats.v1",
            status="FACT_REFERENCE_ONLY",
            semantic_record_ids=[entity_id],
            warnings=["Article-level license was absent or not CC BY; full text was excluded from semantic ingestion."],
            counts={"records": len(records), "origins": len(origins), "semantic_text_segments": 0,
                    "full_text_persisted": 0, "full_text_exposed_to_analyzer": 0,
                    "license_uris": len(license_uris), "cc_by_authorized": 0},
        )
        return {"result": result, "records": records, "edges": [], "origins": origins,
                "semantic_text": []}
    semantic_text = []
    abstract_nodes = children(article, "abstract")
    if abstract_nodes and text(abstract_nodes[0]):
        semantic_text.append({"locator": "JATS:article/front/article-meta/abstract",
                              "text": text(abstract_nodes[0])[:16000],
                              "epistemic_status": "asserted_in_source", "publication_id": entity_id,
                              "text_role": "abstract"})
    body = next((node for node in article if local(node.tag) == "body"), None)
    section_count = 0
    if body is not None:
        def append_sections(container, path="body"):
            nonlocal section_count
            for index, sec in enumerate([x for x in container if local(x.tag) == "sec"]):
                section_count += 1
                sec_no = section_count
                heading_nodes = [x for x in sec if local(x.tag) == "title"]
                heading = text(heading_nodes[0])[:300] if heading_nodes else f"Section {sec_no}"
                paragraphs = []
                def collect_paragraphs(node):
                    for child in list(node):
                        child_tag = local(child.tag)
                        if child_tag == "sec":
                            continue
                        if child_tag == "p":
                            paragraph = text(child)
                            if paragraph:
                                paragraphs.append(paragraph)
                        else:
                            collect_paragraphs(child)
                collect_paragraphs(sec)
                content = "\n".join(x for x in paragraphs if x)
                if content and len(semantic_text) < 70:
                    semantic_text.append({"locator": f"JATS:article/body/sec[{sec_no}]/{heading[:100]}",
                                          "text": (heading + "\n" + content)[:18000],
                                          "epistemic_status": "asserted_in_source", "publication_id": entity_id,
                                          "text_role": "body_section"})
                append_sections(sec, f"{path}/sec[{index + 1}]")
        append_sections(body)
    equation_count = 0
    seen_variables = set()
    for index, node in enumerate([x for x in article.iter() if local(x.tag) in {"disp-formula", "inline-formula"}][:250]):
        tex_nodes = [x for x in node.iter() if local(x.tag) == "tex-math"]
        formula = text(tex_nodes[0]) if tex_nodes else text(node)
        if formula:
            equation_count += 1
            locator = f"JATS:article/formula[{index + 1}]"
            try:
                from .method_engine import _expr
                # JATS commonly stores equations (lhs = rhs), while the
                # existing safe parser accepts arithmetic expressions only.
                # Parse both sides independently; never evaluate the source.
                parser_formula = formula.replace("^", "**")
                if parser_formula.count("=") == 1:
                    left_text, right_text = parser_formula.split("=", 1)
                    left_expr, right_expr = _expr(left_text.strip()), _expr(right_text.strip())
                    symbols = sorted({str(symbol) for symbol in left_expr.free_symbols | right_expr.free_symbols})
                    parse_status = "explicit_equation_sides_parsed_not_scientifically_validated"
                    parsed_text = f"{left_expr} = {right_expr}"
                else:
                    parsed = _expr(parser_formula)
                    symbols = sorted(str(symbol) for symbol in parsed.free_symbols)
                    parse_status = "explicit_expression_parsed_not_scientifically_validated"
                    parsed_text = str(parsed)
            except Exception as exc:
                symbols = []
                parse_status = f"unparsed_source_formula:{type(exc).__name__}"
                parsed_text = ""
            expression_id = stable_identifier("uwg.europepmc.fulltext.expression", source_id, locator, formula)
            expression = MathematicalExpression(
                id=expression_id, source_id=source_id, expression=formula[:5000], variables=symbols,
                syntax_tree={"parsed_expression": parsed_text, "parse_status": parse_status},
                assumptions=[], domain=domain, source_locator=locator,
                epistemic_status="asserted_in_source", formal_validation=False,
                context={"equation_role": "equation_in_source_not_verified", "textmining_only": True,
                         "units_status": "not_extracted_from_formula_alone", "publication_id": entity_id,
                         "raw_article_persisted": False},
            )
            records.append({"kind": "mathematical_expression", "record": expression})
            for symbol in symbols:
                if symbol in seen_variables or len(symbol) > 40:
                    continue
                seen_variables.add(symbol)
                records.append({"kind": "scientific_variable", "record": {
                    "id": stable_identifier("uwg.europepmc.variable", source_id, symbol),
                    "record_type": "scientific_variable_candidate", "symbol": symbol,
                    "label": f"Unresolved source variable {symbol}", "domain": domain,
                    "source_id": source_id, "expression_id": expression_id,
                    "source_locator": locator, "epistemic_status": "unresolved_candidate",
                    "context": {"definition_extracted": False, "units_extracted": False,
                                "raw_article_persisted": False},
                    "provenance_ids": [source_id],
                }})
            if len(semantic_text) < 90:
                semantic_text.append({"locator": locator,
                                      "text": "Explicit source equation or formula: " + formula[:5000],
                                      "epistemic_status": "asserted_in_source", "publication_id": entity_id,
                                      "text_role": "explicit_equation", "expression_id": expression_id,
                                      "parse_status": parse_status})
    table_count = 0
    for index, node in enumerate([x for x in article.iter() if local(x.tag) == "table-wrap"][:100]):
        table_content = text(node)
        if table_content and len(semantic_text) < 100:
            table_count += 1
            semantic_text.append({"locator": f"JATS:article/table-wrap[{index + 1}]",
                                  "text": "Source table; observed/modelled status remains unresolved: " + table_content[:10000],
                                  "epistemic_status": "asserted_in_source", "publication_id": entity_id,
                                  "text_role": "source_table"})
    chars = sum(len(item["text"]) for item in semantic_text)
    warnings = [] if semantic_text else ["Article identity extracted, but no abstract/body/formula/table text was available."]
    result = SourceInterpretationResult(
        source_id=source_id, provider="Europe PMC", schema_id="europepmc.fulltext-jats.v1",
        status="interpreted" if semantic_text else "partially_interpreted",
        semantic_record_ids=[item["record"].id if hasattr(item["record"], "id") else item["record"]["id"] for item in records], warnings=warnings,
        counts={"records": len(records), "origins": len(origins), "semantic_text_segments": len(semantic_text),
                "characters_exposed_to_analyzer": chars, "section_segments": section_count,
                "equation_segments": equation_count, "mathematical_expression_records": sum(1 for item in records if item["kind"] == "mathematical_expression"),
                "variable_candidates": sum(1 for item in records if item["kind"] == "scientific_variable"),
                "table_segments": table_count,
                "cc_license_link_count": len(license_uris), "cc_by_authorized": 1,
                "raw_text_persisted": 0},
    )
    return {"result": result, "records": records, "edges": [], "origins": origins,
            "semantic_text": semantic_text}

def _origin(source_id,origin_type,canonical_id,label=""):
    canonical=f"{origin_type}:{canonical_id}"
    return OriginRecord(id=stable_identifier("uwg.origin.v0.13",canonical),origin_type=origin_type,canonical_id=canonical,label=str(label)[:500],source_ids=[source_id],origin_status="identified",context={"discovery":"provider_schema_interpreter"})

def _interpret_jsonld(payload, source, domain):
    """Interpret a bounded JSON-LD graph without dereferencing remote contexts."""
    roots=payload if isinstance(payload,list) else [payload]
    queue=[]
    for root in roots:
        if isinstance(root,dict): queue.extend(root.get("@graph",[]) if isinstance(root.get("@graph"),list) else [root])
    records=[]; edges=[]; origins=[]; warnings=[]; semantic_text=[]; source_id=source["id"]
    for index,node in enumerate(queue[:100]):
        if not isinstance(node,dict) or not isinstance(node.get("@id"),str): continue
        external_id=node["@id"].strip()
        entity_id=stable_identifier("uwg.jsonld.entity",external_id)
        raw_types=node.get("@type",[]); types=raw_types if isinstance(raw_types,list) else [raw_types]
        label=node.get("name") or node.get("label") or external_id
        records.append({"kind":"entity","record":EntityRecord(id=entity_id,label=str(label)[:500],entity_type="jsonld_entity_candidate",domain=domain,confidence=0.35,context={"external_id":external_id,"declared_types":[str(x) for x in types[:20]],"schema_id":"jsonld.graph.v1","remote_context_resolved":False},provenance_ids=[source_id])})
        origins.append(_origin(source_id,"jsonld_id",external_id,str(label)))
        for predicate,value in list(node.items())[:100]:
            if predicate.startswith("@") or predicate in {"name","label"}: continue
            vals=value if isinstance(value,list) else [value]
            for value_index,item in enumerate(vals[:50]):
                locator=f"$[{index}].{predicate}[{value_index}]"
                if isinstance(item,dict) and isinstance(item.get("@id"),str):
                    target_uri=item["@id"]; target_id=stable_identifier("uwg.jsonld.entity",target_uri)
                    records.append({"kind":"entity","record":EntityRecord(id=target_id,label=target_uri[:500],entity_type="jsonld_reference_candidate",domain=domain,confidence=0.25,context={"external_id":target_uri,"schema_id":"jsonld.graph.v1","remote_context_resolved":False},provenance_ids=[source_id])})
                    edges.append(RelationRecord(id=stable_identifier("uwg.jsonld.relation",external_id,predicate,target_uri),subject_id=entity_id,object_id=target_id,participants=[entity_id,target_id],predicate="JSONLD:"+predicate[:300],epistemic_status="asserted_in_source",uncertainty=0.4,provenance_ids=[source_id],context={"schema_id":"jsonld.graph.v1","source_locator":locator,"remote_context_resolved":False,"relation_semantics_unresolved":True}))
                else:
                    value_object=item.get("@value") if isinstance(item,dict) and "@value" in item else item
                    datatype=item.get("@type") if isinstance(item,dict) else None
                    language=item.get("@language") if isinstance(item,dict) else None
                    claim_id=stable_identifier("uwg.jsonld.assertion",external_id,predicate,value_object,datatype,language)
                    assertion=AssertionRecord(id=claim_id,subject=str(label),predicate="JSONLD:"+predicate[:300],object_value=value_object,domain=domain,epistemic_status="asserted_in_source",uncertainty=0.5,provenance_ids=[source_id],canonical_subject_candidate=entity_id,location={"source_id":source_id,"locator":locator},context={"schema_id":"jsonld.graph.v1","external_subject_id":external_id,"datatype":datatype,"language":language,"remote_context_resolved":False,"predicate_semantics_unresolved":True})
                    proof=EvidenceRecord(id=stable_identifier("uwg.jsonld.evidence",source_id,claim_id),claim_id=claim_id,source_id=source_id,locator=locator,stance="asserted_in_source",subject=str(label),predicate=assertion.predicate,object_value=value_object,context={"schema_id":"jsonld.graph.v1","source_locator":locator},epistemic_status="asserted_in_source")
                    assertion.evidence_ids=[proof.id]; records.extend([{"kind":"assertion","record":assertion},{"kind":"evidence","record":proof}])
    return records,edges,origins,semantic_text,warnings

def interpret_provider_payload(provider: str, payload: Any, source: dict, domain: str, raw_source_text: str = ""):
    """Return typed records/edges and a schema report; ``payload`` stays transient."""
    source_id=source["id"]; schema=SCHEMAS.get(provider)
    records=[]; edges=[]; origins=[]; semantic_text=[]; warnings=[]; unresolved=[]; technical=[]
    if provider == "Europe PMC" and isinstance(raw_source_text, str) and "<article" in raw_source_text[:5000]:
        fulltext = _interpret_europepmc_jats_xml(raw_source_text, source, domain)
        if fulltext is not None:
            return fulltext
    def add(kind,record): records.append({"kind":kind,"record":record})
    if not isinstance(payload,(dict,list)):
        result=SourceInterpretationResult(source_id=source_id,provider=provider,schema_id=schema or "unregistered.structured.v1",status="uninterpreted",warnings=["No registered provider schema matched; structured data was not converted into domain concepts."])
        return {"result":result,"records":records,"edges":edges,"origins":origins,"semantic_text":semantic_text}
    if not schema:
        has_jsonld=(isinstance(payload,dict) and ("@graph" in payload or ("@id" in payload and ("@type" in payload or len(payload)>1)))) or (isinstance(payload,list) and any(isinstance(x,dict) and "@id" in x for x in payload))
        if has_jsonld:
            records,edges,origins,semantic_text,warnings=_interpret_jsonld(payload,source,domain)
            schema="jsonld.graph.v1"
        else:
            result=SourceInterpretationResult(source_id=source_id,provider=provider,schema_id="unregistered.structured.v1",status="uninterpreted",warnings=["No registered provider schema matched; structured data was not converted into domain concepts."])
            return {"result":result,"records":records,"edges":edges,"origins":origins,"semantic_text":semantic_text}

    if provider=="Wikidata":
        if isinstance(payload,dict) and isinstance(payload.get("entities"),dict):
            for qid,item in list(payload["entities"].items())[:30]:
                if not re.fullmatch(r"Q\d+",str(qid)) or not isinstance(item,dict): continue
                labels=item.get("labels",{}); label=(labels.get("en") or next(iter(labels.values()),{})).get("value",qid) if isinstance(labels,dict) else qid
                entity_id=stable_identifier("uwg.entity.wikidata",qid)
                add("entity",EntityRecord(id=entity_id,label=str(label),entity_type="wikidata_entity_candidate",domain=domain,confidence=0.5,context={"external_id":str(qid),"description":(item.get("descriptions",{}).get("en",{}) or {}).get("value",""),"epistemic_status":"asserted_by_aggregator","schema_id":"wikidata.entity-claims.v1"},provenance_ids=[source_id]))
                origins.append(_origin(source_id,"wikidata_entity",str(qid),str(label)))
                aliases=item.get("aliases",{}); alias_items=aliases.get("en",[]) if isinstance(aliases,dict) else []
                for alias in alias_items[:30] if isinstance(alias_items,list) else []:
                    if isinstance(alias,dict) and alias.get("value"):
                        add("knowledge",KnowledgeRecord(id=stable_identifier("uwg.wikidata.alias",qid,alias["value"]),label=f"Alias of {label}",content=str(alias["value"])[:300],domain=domain,record_type="alias_candidate",epistemic_status="asserted_in_source",uncertainty=0.3,provenance_ids=[source_id],context={"entity_id":entity_id,"external_id":qid,"schema_id":"wikidata.entity-claims.v1"}))
                claims=item.get("claims",{})
                if not isinstance(claims,dict): continue
                for prop,statements in list(claims.items())[:150]:
                    if not re.fullmatch(r"P\d+",str(prop)) or not isinstance(statements,list): continue
                    for statement_index,statement in enumerate(statements[:30]):
                        if not isinstance(statement,dict): continue
                        mainsnak=statement.get("mainsnak",{}); datavalue=mainsnak.get("datavalue",{}) if isinstance(mainsnak,dict) else {}
                        value=datavalue.get("value") if isinstance(datavalue,dict) else None
                        if value is None: continue
                        unit=""; target_id=""
                        if isinstance(value,dict):
                            if "amount" in value: unit=str(value.get("unit","")).rsplit("/",1)[-1]; value=value.get("amount")
                            elif "time" in value: value={"time":value.get("time"),"precision":value.get("precision"),"calendarmodel":value.get("calendarmodel")}
                            elif isinstance(value.get("id"),str) and re.fullmatch(r"Q\d+",value["id"]):
                                target_qid=value["id"]; target_id=stable_identifier("uwg.entity.wikidata",target_qid)
                                add("entity",EntityRecord(id=target_id,label=f"Wikidata entity {target_qid}",entity_type="wikidata_entity_reference",domain=domain,confidence=0.25,context={"external_id":target_qid,"schema_id":"wikidata.entity-claims.v1"},provenance_ids=[source_id]))
                                value=target_qid
                        qualifiers=statement.get("qualifiers",{})
                        normalized_qualifiers={key:[(snak.get("datavalue") or {}).get("value") for snak in vals[:10] if isinstance(snak,dict)] for key,vals in list(qualifiers.items())[:30] if isinstance(vals,list)} if isinstance(qualifiers,dict) else {}
                        rank=str(statement.get("rank","normal"))
                        aid=stable_identifier("uwg.wikidata.assertion",qid,prop,statement_index,value,normalized_qualifiers)
                        locator=f"$.entities.{qid}.claims.{prop}[{statement_index}]"
                        assertion=AssertionRecord(id=aid,subject=str(label),predicate=str(prop),object_value=value,unit=unit,domain=domain,epistemic_status="asserted_in_source",uncertainty=0.35 if rank=="preferred" else 0.5,provenance_ids=[source_id],canonical_subject_candidate=entity_id,location={"source_id":source_id,"locator":locator},context={"external_subject_id":qid,"external_property_id":prop,"rank":rank,"qualifiers":normalized_qualifiers,"reference_count":len(statement.get("references",[])) if isinstance(statement.get("references"),list) else 0,"schema_id":"wikidata.entity-claims.v1","aggregator_assertion_not_independent_validation":True})
                        reference_keys=[]
                        for reference in statement.get("references",[])[:20] if isinstance(statement.get("references"),list) else []:
                            snaks=reference.get("snaks",{}) if isinstance(reference,dict) else {}
                            for ref_prop,ref_values in snaks.items() if isinstance(snaks,dict) else []:
                                if not isinstance(ref_values,list): continue
                                for ref_snak in ref_values[:10]:
                                    dv=(ref_snak.get("datavalue") or {}).get("value") if isinstance(ref_snak,dict) else None
                                    if ref_prop in {"P248","P854","P4656"} and dv is not None: reference_keys.append({"property":ref_prop,"value":dv})
                        proof=EvidenceRecord(id=stable_identifier("uwg.wikidata.evidence",source_id,aid),claim_id=aid,source_id=source_id,excerpt=f"{qid} {prop} {str(value)[:250]}",locator=locator,stance="asserted_in_source",subject=str(label),predicate=str(prop),object_value=value,unit=unit,context={"rank":rank,"qualifiers":normalized_qualifiers,"reference_keys":reference_keys,"source_is_aggregator":True},epistemic_status="asserted_in_source")
                        assertion.evidence_ids=[proof.id]; add("assertion",assertion); add("evidence",proof)
                        if target_id and target_id != entity_id:
                            edges.append(RelationRecord(id=stable_identifier("uwg.wikidata.property.edge",aid),subject_id=entity_id,object_id=target_id,participants=[entity_id,target_id],predicate=str(prop),epistemic_status="asserted_in_source",uncertainty=assertion.uncertainty,provenance_ids=[source_id],evidence_ids=[proof.id],context={"qualifiers":normalized_qualifiers,"rank":rank,"external_property_id":prop,"candidate_relation":True}))
            if not payload["entities"]: warnings.append("Wikidata entity response contained no entity records.")
            technical=["$.entities.*.lastrevid", "$.entities.*.ns", "$.entities.*.pageid"]
            items=[]
        else:
            items=payload.get("search",[]) if isinstance(payload,dict) else []
        if not isinstance(items,list): items=[]; warnings.append("Expected Wikidata search array was absent or invalid.")
        for item in items[:30]:
            if not isinstance(item,dict) or not re.fullmatch(r"Q\d+",str(item.get("id",""))): unresolved.append("$.search[].id"); continue
            qid=str(item["id"]); label=str(item.get("label") or qid); rid=stable_identifier("uwg.entity.wikidata",qid)
            entity=EntityRecord(id=rid,label=label,entity_type="wikidata_entity_candidate",domain=domain,confidence=0.4,context={"external_id":qid,"description":str(item.get("description", ""))[:700],"epistemic_status":"search_candidate","schema_id":schema},provenance_ids=[source_id])
            add("entity",entity)
            origins.append(_origin(source_id,"wikidata_entity",qid,label))
            for alias in item.get("aliases",[])[:20] if isinstance(item.get("aliases"),list) else []:
                if isinstance(alias,dict) and alias.get("value"):
                    add("knowledge",KnowledgeRecord(id=stable_identifier("uwg.wikidata.alias",qid,alias["value"]),label=f"Alias of {label}",content=str(alias["value"])[:300],domain=domain,record_type="alias_candidate",epistemic_status="asserted_in_source",uncertainty=0.35,provenance_ids=[source_id],context={"entity_id":rid,"external_id":qid,"schema_id":schema}))
        technical=["$.search[].repository_metadata"]
    elif provider=="GBIF":
        response=payload if isinstance(payload,dict) else {}
        item=response.get("usage",response) if isinstance(response.get("usage",response),dict) else {}
        confidence=response.get("confidence",item.get("confidence"))
        match_type=response.get("matchType",item.get("matchType"))
        name=str(item.get("scientificName") or item.get("canonicalName") or item.get("name") or "").strip()
        if name:
            external=item.get("usageKey") or item.get("taxonID") or item.get("key")
            key=str(external or name.casefold()); rid=stable_identifier("uwg.entity.gbif.taxon",key)
            entity=EntityRecord(id=rid,label=name,entity_type="taxon_candidate",domain=domain,confidence=0.45,context={"external_id":str(external or ""),"taxonomic_rank":item.get("rank"),"taxonomic_status":item.get("status"),"schema_id":schema,"epistemic_status":"asserted_in_source"},provenance_ids=[source_id])
            add("entity",entity)
            for field,predicate in (("rank","has_taxonomic_rank"),("status","has_taxonomic_status"),("kingdom","classified_in_kingdom"),("phylum","classified_in_phylum"),("class","classified_in_class"),("order","classified_in_order"),("family","classified_in_family"),("genus","classified_in_genus"),("species","has_species_name")):
                value=item.get(field)
                if value is None or value=="": continue
                aid=stable_identifier("uwg.assertion.gbif",key,predicate,value)
                assertion=AssertionRecord(id=aid,subject=name,predicate=predicate,object_value=value,domain=domain,epistemic_status="asserted_in_source",uncertainty=0.35,provenance_ids=[source_id],canonical_subject_candidate=rid,location={"source_id":source_id,"locator":"$."+field},context={"schema_id":schema,"external_id":str(external or ""),"observation_kind":"taxonomic_match"})
                locator=("$.usage." if "usage" in response else "$." )+field
                proof=EvidenceRecord(id=stable_identifier("uwg.evidence.gbif",source_id,aid,field),claim_id=aid,source_id=source_id,excerpt=f"{field}={str(value)[:350]}",locator=locator,stance="asserted_in_source",subject=name,predicate=predicate,object_value=value,context={"schema_id":schema,"structured_field":field},epistemic_status="asserted_in_source")
                assertion.evidence_ids=[proof.id]; add("evidence",proof)
                add("assertion",assertion)
            parent=item.get("parentKey")
            if parent:
                parent_id=stable_identifier("uwg.entity.gbif.taxon",str(parent))
                add("entity",EntityRecord(id=parent_id,label=f"GBIF taxon {parent}",entity_type="external_taxon_reference",domain=domain,confidence=0.25,context={"external_id":str(parent),"epistemic_status":"identifier_reference"},provenance_ids=[source_id]))
                edges.append(RelationRecord(id=stable_identifier("uwg.gbif.parent",rid,parent_id),subject_id=rid,object_id=parent_id,participants=[rid,parent_id],predicate="TAXONOMIC_PARENT_CANDIDATE",epistemic_status="asserted_in_source",uncertainty=0.4,provenance_ids=[source_id],context={"schema_id":schema,"automatic_taxon_validation":False}))
            attrs={k:item.get(k) for k in ("key","usageKey","taxonID","name","scientificName","canonicalName","rank","status","taxonomicStatus","kingdom","phylum","class","order","family","genus","species","parentKey") if item.get(k) is not None}
            if confidence is not None: attrs["confidence"]=confidence
            if match_type is not None: attrs["matchType"]=match_type
            add("observation",ObservationRecord(id=stable_identifier("uwg.gbif.match.observation",source_id,key),source_id=source_id,modality="structured_api",observation_type="taxonomic_match_result",attributes=attrs,locator="$.usage" if "usage" in response else "$.",provenance_ids=[source_id],context={"schema_id":schema,"is_occurrence_observation":False,"ecological_relation_inferred":False,"api_match_confidence":confidence,"api_match_type":match_type}))
            taxon_id=item.get("usageKey") or item.get("taxonID") or item.get("key")
            if taxon_id: origins.append(_origin(source_id,"gbif_taxon",str(taxon_id),name))
        else: warnings.append("No canonical/scientific taxon name was present; no taxon entity was created.")
        technical=["$.confidence is match confidence, not ecological certainty"] if confidence is not None else []
    elif provider=="Paleobiology Database":
        # PBDB's JSON rows are retained as source-attributed taxon/occurrence
        # candidates. The transient response body is never copied into graph.
        items=payload.get("records",[]) if isinstance(payload,dict) else []
        if not isinstance(items,list): items=[]; warnings.append("Expected PBDB records array was absent or invalid.")
        data_info=payload.get("datainfo",[]) if isinstance(payload,dict) else []
        data_info=data_info if isinstance(data_info,list) else []
        for index,item in enumerate(items[:200]):
            if not isinstance(item,dict): continue
            taxon_id=str(item.get("orig_no") or item.get("taxon_no") or item.get("oid") or "")
            name=str(item.get("taxon_name") or item.get("accepted_name") or item.get("name") or "").strip()
            occurrence_id=str(item.get("occurrence_no") or item.get("collection_no") or item.get("oid") or index)
            if not name and not taxon_id: continue
            label=name or f"PBDB taxon {taxon_id}"
            entity_id=stable_identifier("uwg.entity.pbdb",taxon_id or label.casefold())
            add("entity",EntityRecord(id=entity_id,label=label,entity_type="paleontological_taxon_candidate",domain=domain,confidence=0.4,context={"external_id":taxon_id,"schema_id":schema,"epistemic_status":"asserted_in_source","scientific_validation":False},provenance_ids=[source_id]))
            attrs={key:item[key] for key in ("occurrence_no","collection_no","taxon_no","accepted_no","taxon_name","accepted_name","rank","early_interval","late_interval","max_ma","min_ma","formation","member","country","lat","lng","reference_no","author") if item.get(key) is not None}
            if attrs:
                add("observation",ObservationRecord(id=stable_identifier("uwg.pbdb.observation",source_id,occurrence_id),source_id=source_id,modality="structured_api",observation_type="paleontological_occurrence_or_taxon_range_candidate",attributes=attrs,locator=f"$.records[{index}]",provenance_ids=[source_id],context={"schema_id":schema,"geological_ages_are_source_reported":True,"not_a_complete_occurrence_census":True,"datainfo":data_info[:10]}))
            origins.append(_origin(source_id,"pbdb_taxon",taxon_id or occurrence_id,label))
            semantic_text.append("; ".join(f"{key}={value}" for key,value in attrs.items())[:1800])
        technical=["PBDB record field selection is bounded to 200 rows","per-response datainfo retained as attribution context; no license generalized across all records"]
        if not items: warnings.append("No PBDB records were returned; no fossil occurrence was inferred.")
    elif provider=="NASA EONET":
        items=payload.get("events",[]) if isinstance(payload,dict) else []
        if not isinstance(items,list): items=[]; warnings.append("Expected EONET events array was absent or invalid.")
        for item in items[:30]:
            if not isinstance(item,dict) or not item.get("id"): continue
            eid=str(item["id"]); title=str(item.get("title") or eid); rid=stable_identifier("uwg.entity.eonet",eid)
            add("entity",EntityRecord(id=rid,label=title,entity_type="reported_natural_event",domain=domain,confidence=0.45,context={"external_id":eid,"categories":item.get("categories",[]),"epistemic_status":"reported_by_feed","schema_id":schema},provenance_ids=[source_id]))
            geoms=item.get("geometry",[]); geoms=geoms if isinstance(geoms,list) else []
            for index,g in enumerate(geoms[:20]):
                if not isinstance(g,dict): continue
                add("observation",ObservationRecord(id=stable_identifier("uwg.eonet.geometry",eid,index,g.get("date")),source_id=source_id,modality="geospatial_api",observation_type="event_geometry_observation",attributes={k:g.get(k) for k in ("date","type","coordinates") if g.get(k) is not None},locator=f"$.events[{index}].geometry[{index}]",provenance_ids=[source_id],context={"event_id":eid,"event_record_id":rid,"schema_id":schema,"cause_inferred":False}))
            for category in item.get("categories",[])[:20] if isinstance(item.get("categories"),list) else []:
                if isinstance(category,dict) and category.get("id"):
                    cid=stable_identifier("uwg.eonet.category",category["id"])
                    add("entity",EntityRecord(id=cid,label=str(category.get("title") or category["id"]),entity_type="eonet_event_category",domain=domain,confidence=0.5,context={"external_id":str(category["id"]),"epistemic_status":"classification_label"},provenance_ids=[source_id]))
                    edges.append(RelationRecord(id=stable_identifier("uwg.eonet.category.edge",eid,category["id"]),subject_id=rid,object_id=cid,participants=[rid,cid],predicate="CLASSIFIED_UNDER_SOURCE_CATEGORY",epistemic_status="asserted_in_source",uncertainty=0.3,provenance_ids=[source_id],context={"schema_id":schema,"causal_relation":False}))
            origins.append(_origin(source_id,"nasa_eonet_event",eid,title))
    elif provider=="OpenAlex":
        items=(payload.get("results",[]) or payload.get("data",[])) if isinstance(payload,dict) else []
        if not isinstance(items,list): items=[]; warnings.append("Expected OpenAlex results array was absent or invalid.")
        for item in items[:30]:
            if not isinstance(item,dict): continue
            doi=_doi(item.get("doi")); ext=str(item.get("id") or "")
            if not doi and not ext: continue
            canonical=doi or ext; title=str(item.get("title") or canonical); rid=stable_identifier("uwg.publication",canonical)
            add("entity",EntityRecord(id=rid,label=title,entity_type="scholarly_publication_record",domain=domain,confidence=0.4,context={"doi":doi or None,"external_id":ext,"publication_year":item.get("publication_year"),"work_type":item.get("type"),"epistemic_status":"bibliographic_record","citation_is_not_confirmation":True,"schema_id":schema},provenance_ids=[source_id]))
            origins.append(_origin(source_id,"doi" if doi else "openalex_work",doi or ext,title))
            for au in item.get("authorships",[])[:20] if isinstance(item.get("authorships"),list) else []:
                author=(au.get("author") or {}) if isinstance(au,dict) else {}; name=author.get("display_name")
                if not name: continue
                aid=stable_identifier("uwg.author.openalex",author.get("id") or name.casefold())
                add("entity",EntityRecord(id=aid,label=str(name)[:300],entity_type="author_candidate",domain="scholarly_metadata",confidence=0.3,context={"external_id":author.get("id"),"epistemic_status":"bibliographic_record"},provenance_ids=[source_id]))
                edges.append(RelationRecord(id=stable_identifier("uwg.author_of",aid,rid),subject_id=aid,object_id=rid,participants=[aid,rid],predicate="AUTHORSHIP_RECORDED",epistemic_status="asserted_in_source",uncertainty=0.35,provenance_ids=[source_id],context={"schema_id":schema,"role":au.get("author_position") if isinstance(au,dict) else None}))
    elif provider=="Crossref":
        msg=payload.get("message",{}) if isinstance(payload,dict) else {}; items=msg.get("items",[]) if isinstance(msg,dict) else []
        if not isinstance(items,list): items=[]; warnings.append("Expected Crossref message.items array was absent or invalid.")
        for item in items[:30]:
            if not isinstance(item,dict): continue
            doi=_doi(item.get("DOI")); title_value=item.get("title",[""]); title=str(title_value[0] if isinstance(title_value,list) and title_value else title_value or doi)
            if not doi: unresolved.append("$.message.items[].DOI"); continue
            rid=stable_identifier("uwg.publication",doi)
            add("entity",EntityRecord(id=rid,label=title or doi,entity_type="scholarly_publication_record",domain=domain,confidence=0.4,context={"doi":doi,"publisher":item.get("publisher"),"published":item.get("published-print") or item.get("published-online"),"epistemic_status":"bibliographic_record","citation_is_not_confirmation":True,"schema_id":schema},provenance_ids=[source_id]))
            origins.append(_origin(source_id,"doi",doi,title))
            for ref in item.get("reference",[])[:100] if isinstance(item.get("reference"),list) else []:
                rdoi=_doi(ref.get("DOI")) if isinstance(ref,dict) else ""
                if rdoi:
                    oid=OriginRecord(id=stable_identifier("uwg.origin.v0.13",f"doi:{rdoi}"),origin_type="doi_reference",canonical_id=rdoi,label=str(ref.get("article-title") or ""),source_ids=[],origin_status="partially_identified",context={"reported_by_source_ids":[source_id],"not_directly_consulted":True})
                    add("origin",oid)
                    edges.append(RelationRecord(id=stable_identifier("uwg.cites.doi",doi,rdoi),subject_id=rid,object_id=oid.id,participants=[rid,oid.id],predicate="BIBLIOGRAPHIC_REFERENCE_RECORDED",epistemic_status="asserted_in_source",uncertainty=0.3,provenance_ids=[source_id],context={"schema_id":schema,"citation_is_not_confirmation":True,"cited_publication_not_consulted":True}))
    elif provider=="Europe PMC":
        items=(payload.get("resultList",{}) or {}).get("result",[]) if isinstance(payload,dict) else []
        if not isinstance(items,list): items=[]; warnings.append("Expected resultList.result array was absent or invalid.")
        for item in items[:30]:
            if not isinstance(item,dict): continue
            doi=_doi(item.get("doi")); ext=str(item.get("id") or item.get("pmid") or item.get("pmcid") or "")
            if not doi and not ext: continue
            canonical=doi or f"europepmc:{ext}"; title=str(item.get("title") or canonical); rid=stable_identifier("uwg.publication",canonical)
            add("entity",EntityRecord(id=rid,label=title,entity_type="scholarly_publication_record",domain=domain,confidence=0.4,context={"doi":doi or None,"external_id":ext,"publication_date":item.get("firstPublicationDate"),"publication_types":item.get("pubTypeList",{}),"epistemic_status":"bibliographic_record","abstract_not_treated_as_verified_result":True,"schema_id":schema},provenance_ids=[source_id]))
            origins.append(_origin(source_id,"doi" if doi else "europepmc_record",doi or ext,title))
            abstract=item.get("abstractText")
            if isinstance(abstract,str) and abstract.strip():
                semantic_text.append({"locator":f"$.resultList.result[{ext}].abstractText","text":abstract[:5000],"epistemic_status":"asserted_in_source","publication_id":rid})
    elif provider=="NCBI E-utilities":
        esearch=payload.get("esearchresult",{}) if isinstance(payload,dict) else {}
        id_list=esearch.get("idlist",{}) if isinstance(esearch,dict) else {}
        ids=id_list.get("id",[]) if isinstance(id_list,dict) else id_list
        if isinstance(ids,str): ids=[ids]
        if isinstance(ids,list):
            for value in ids[:100]:
                if str(value).isdigit():
                    add("knowledge",KnowledgeRecord(id=stable_identifier("uwg.ncbi.search-id",value,source_id),label="NCBI search result identifier",content=f"Identifier {value} returned by an ESearch query.",domain=domain,record_type="external_identifier_reference",epistemic_status="observed",uncertainty=0.2,provenance_ids=[source_id],context={"identifier":str(value),"database":esearch.get("db"),"not_a_taxonomic_fact":True,"schema_id":schema}))
        technical=[f"$.esearchresult.{key}" for key in ("count","retmax","retstart","querykey","webenv","translationset","translationstack","warninglist","errorlist","phrasesnotfound") if isinstance(esearch,dict) and key in esearch]
        if not ids: warnings.append("ESearch returned no identifiers; no biological entity or relation was inferred.")

    record_ids=[item["record"].id for item in records]
    status="interpreted" if records else "partially_interpreted" if warnings or unresolved else "uninterpreted"
    result=SourceInterpretationResult(source_id=source_id,provider=provider,schema_id=schema,status=status,semantic_record_ids=record_ids,technical_field_paths=technical,unresolved_paths=unresolved,warnings=warnings,counts={"records":len(records),"edges":len(edges),"origins":len(origins),"semantic_text_segments":len(semantic_text)})
    return {"result":result,"records":records,"edges":edges,"origins":origins,"semantic_text":semantic_text}

def merge_origin(store, origin: OriginRecord):
    prior=store.get_node(origin.id)
    if prior:
        origin.source_ids=sorted(set([*prior.get("source_ids",[]),*origin.source_ids]))
        origin.dependency_origin_ids=sorted(set([*prior.get("dependency_origin_ids",[]),*origin.dependency_origin_ids]))
    store.put_node(origin,"origin")

def install_source_interpreters(engine, registry):
    from .contracts import CapabilityDescriptor, EvidenceRecord
    def interpret(ctx,payload):
        source_id=str(payload.get("source_id","")); source=ctx.store.get_node(source_id)
        if not source or ctx.store.node_kind(source_id)!="source": raise ValueError("source_id must identify a persisted source")
        data=interpret_provider_payload(str(payload.get("provider") or source.get("provider") or ""),payload.get("structured_payload"),source,str(payload.get("domain") or source.get("domain") or "unknown"),str(payload.get("raw_source_text") or ""))
        result=data["result"]
        ctx.store.put_node(result,"source_interpretation")
        for item in data["records"]:
            record=item["record"]; kind=item["kind"]
            if kind=="origin": merge_origin(ctx.store,record)
            else: ctx.store.put_node(record,kind)
            record_id = record.get("id") if isinstance(record, dict) else record.id
            link=RelationRecord(id=stable_identifier("uwg.source.interprets",source_id,record_id),subject_id=source_id,object_id=record_id,participants=[source_id,record_id],predicate="SOURCE_INTERPRETS_AS",epistemic_status="observed",uncertainty=0.1,provenance_ids=[source_id],context={"schema_id":result.schema_id,"record_role":kind,"raw_source_body_retained":False})
            ctx.store.put_edge(link)
        for edge in data["edges"]: ctx.store.put_edge(edge)
        for origin in data["origins"]:
            merge_origin(ctx.store,origin)
            link=RelationRecord(id=stable_identifier("uwg.source.reports.origin",source_id,origin.id),subject_id=source_id,object_id=origin.id,participants=[source_id,origin.id],predicate="SOURCE_REPORTS_ORIGIN",epistemic_status="observed",uncertainty=0.2,provenance_ids=[source_id],context={"origin_identified_by":"provider_schema","independence_claimed":False})
            ctx.store.put_edge(link)
        provenance={"schema_version":"1.0","id":stable_identifier("uwg.source.interpretation.provenance",source_id,result.schema_id,source.get("content_hash","")),"activity":"provider_schema_interpretation","agent":"worldgraph.source_interpreters","input_ids":[source_id],"output_ids":[result.id,*result.semantic_record_ids],"source_hash":source.get("content_hash",""),"details":{"schema_id":result.schema_id,"raw_payload_persisted":False,"status":result.status}}
        ctx.store.put_node(provenance,"provenance")
        ctx.store.save_event("source.schema_interpreted",{"source_id":source_id,"interpretation_id":result.id,"schema_id":result.schema_id,"status":result.status,"counts":result.counts})
        return {"result":result.model_dump(),"records":[{"record":item["record"].model_dump(),"graph_kind":item["kind"],"kind":item["kind"]} for item in data["records"]],"edges":[item.model_dump() for item in data["edges"]],"origins":[ctx.store.get_node(item.id) for item in data["origins"]],"semantic_text":data["semantic_text"],"raw_payload_persisted":False}
    registry.register(CapabilityDescriptor(name="acquisition.interpret",version="0.13",description="Interpret supported structured source schemas into typed shared-graph records without persisting raw payloads",inputs=["source_id","structured_payload","provider"],outputs=["SourceInterpretationResult","typed records","origin records"]),interpret)

