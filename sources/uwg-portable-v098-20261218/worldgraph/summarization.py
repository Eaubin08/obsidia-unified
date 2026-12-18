"""Bounded, source-grounded document condensation for the shared UWG graph.

This module deliberately produces extractive summaries and attributed candidates.
It does not claim general semantic understanding or verify source assertions.
"""
from __future__ import annotations

import hashlib
import re
from collections import Counter
from typing import Any

from .contracts import ConceptRecord, ContentCoverage, EvidenceRecord, KnowledgeRecord, KnowledgeSummary, MethodRecord, ProvenanceRecord, RelationRecord, stable_identifier, utc_now

HEADING = re.compile(r"^\s{0,3}(?:#{1,6}\s+(.+?)\s*#*|(?:\d+(?:\.\d+)+\s+)(.{2,120})\s*)$")
DEFINITION = re.compile(r"(?P<term>[\wÀ-ÿ][\wÀ-ÿ -]{1,70}?)\s+(?:is defined as|means|denotes|is a type of|est défini(?:e)? comme|désigne|signifie|correspond à)\s+(?P<body>[^.;\n]{4,500})", re.I)
NUMBERED_STEP = re.compile(r"^\s*(\d{1,2})[.)]\s+(.{5,500})$")
EQUATION = re.compile(r"(?<!\w)([A-Za-zα-ωΑ-Ω][A-Za-z0-9_{}^]*\s*=\s*[^\n;]{1,160})")
LAW = re.compile(r"\b((?:law|theorem|principle|equation|loi|théorème|principe|équation)\s+(?:of|de|du|des)?\s*[\wÀ-ÿ-]+(?:\s+[\wÀ-ÿ-]+){0,5})", re.I)
SYMBOL = re.compile(r"(?<!\w)(?:[α-ωΑ-Ω]|[A-Za-z][A-Za-z0-9_]{0,5}\s*=|[≤≥∑∫∂∇∞→↔])")
SENTENCE = re.compile(r"(?<=[.!?])\s+(?=[A-ZÀ-Þ0-9])")
STOP = set("the and for with from that this into over under were are was has have its their which when where then than can may could should using used such each some more most not est une des les aux dans pour par avec qui que quoi dont sur sous cette cet ses son sont etre avoir comme donc alors ainsi".split())


def _sentences(text: str) -> list[str]:
    result=[]
    for paragraph in re.split(r"\n\s*\n", text):
        value=paragraph.strip()
        if not value:
            continue
        result.extend(part.strip() for part in SENTENCE.split(value) if part.strip())
    return result


def _extractive_summary(sentences: list[str], title: str, limit: int) -> list[dict[str, Any]]:
    if not sentences:
        return []
    tokens=[re.findall(r"[\wÀ-ÿ-]{3,}", sentence.casefold()) for sentence in sentences]
    freq=Counter(token for row in tokens for token in row if token not in STOP and not token.isdigit())
    scored=[]
    title_tokens={x for x in re.findall(r"[\wÀ-ÿ-]{3,}", title.casefold()) if x not in STOP}
    for i,(sentence,row) in enumerate(zip(sentences,tokens)):
        significant=[word for word in row if word not in STOP and not word.isdigit()]
        if not significant or len(sentence)>1000:
            continue
        centrality=sum(1+min(freq[word],5) for word in significant)/len(significant)
        title_overlap=sum(word in title_tokens for word in significant)/max(1,len(significant))
        structure_bonus=0.15 if re.search(r"\b(definition|defined|therefore|because|equation|theorem|law|method|résultat|défini|équation|loi|méthode|conclusion)\b",sentence,re.I) else 0
        lead_bonus=0.20 if i==0 else 0
        scored.append((centrality+title_overlap+structure_bonus+lead_bonus,i,sentence))
    count=max(1,min(limit, len(sentences), max(1, round(len(sentences)*0.18))))
    chosen=sorted(scored,key=lambda x:(-x[0],x[1]))[:count]
    chosen.sort(key=lambda x:x[1])
    return [{"sentence_index":i+1,"text":sentence,"selection":"extractive_salience_candidate"} for _,i,sentence in chosen]


def _lexical_digest(sentence: str, limit: int = 12) -> list[str]:
    """Condense an extractive candidate to salient terms, not a stored quote."""
    tokens=[x.casefold() for x in re.findall(r"[\w-]{3,}",sentence)]
    counts=Counter(x for x in tokens if x not in STOP and not x.isdigit())
    return [term for term,_ in counts.most_common(limit)]


def comprehend_and_persist(ctx, payload: dict) -> dict:
    source_id=str(payload.get("source_id", ""))
    source=ctx.store.get_node(source_id)
    if not source or ctx.store.node_kind(source_id)!="source":
        raise ValueError("content comprehension requires an existing source record in the shared graph")
    text=payload.get("text", "")
    if not isinstance(text,str) or not text.strip():
        return {"status":"partial","source_id":source_id,"summary_ids":[],"candidate_ids":[],"coverage":{"accessible_characters":0,"interpreted_characters":0,"retained_raw_content":False},"limitations":["No extractable text was available; title or metadata is not treated as content comprehension."]}
    max_chars=max(1000,min(int(payload.get("max_characters",300000)),1_000_000))
    original=text
    text=text[:max_chars]
    domain=str(payload.get("domain") or source.get("domain") or "unknown")
    title=str(payload.get("title") or source.get("title") or source.get("uri") or "Untitled source")[:500]
    digest=hashlib.sha256(text.encode("utf-8")).hexdigest()
    lines=text.splitlines()
    sections=[]; active={"title":title,"start_line":1,"lines":[]}
    for number,line in enumerate(lines,1):
        match=HEADING.match(line)
        if match:
            if active["lines"]:
                sections.append(active)
            active={"title":(match.group(1) or match.group(2)).strip()[:200],"start_line":number,"lines":[]}
        else:
            active["lines"].append((number,line))
    if active["lines"]:
        sections.append(active)
    if not sections:
        sections=[{"title":title,"start_line":1,"lines":list(enumerate(lines,1))}]
    total_sentences=0; section_results=[]; definitions=[]; methods=[]; equations=[]; laws=[]; symbols=[]
    for section_index,section in enumerate(sections[:250]):
        section_text="\n".join(line for _,line in section["lines"])
        sentences=_sentences(section_text)
        if not sentences:
            continue
        total_sentences+=len(sentences)
        chosen=_extractive_summary(sentences,section["title"],int(payload.get("max_summary_sentences",12)))
        first_line=section["start_line"]
        section_results.append({"title":section["title"],"start_line":first_line,"sentence_count":len(sentences),"summary":chosen,"coverage":"text_section_partially_sampled" if len(chosen)<len(sentences) else "all_extractable_sentences"})
        for match in DEFINITION.finditer(section_text):
            definitions.append({"term":match.group("term").strip(),"definition":match.group("body").strip(),"section":section["title"],"locator":f"line:{first_line}","status":"asserted_in_source","extraction":"definition_pattern_candidate"})
        step_run=[]
        for offset,line in enumerate(section_text.splitlines()):
            step=NUMBERED_STEP.match(line)
            if step:
                step_run.append({"number":int(step.group(1)),"text":step.group(2).strip(),"line":first_line+offset})
            elif len(step_run)>=2:
                methods.append({"label":section["title"],"steps":step_run,"status":"documented_procedure_candidate"}); step_run=[]
            else:
                step_run=[]
        if len(step_run)>=2:
            methods.append({"label":section["title"],"steps":step_run,"status":"documented_procedure_candidate"})
        for match in EQUATION.finditer(section_text):
            expr=match.group(1).strip()
            equations.append({"expression":expr,"section":section["title"],"status":"source_expression_unverified"})
        for match in LAW.finditer(section_text):
            laws.append({"label":match.group(1).strip(),"section":section["title"],"status":"law_or_theorem_mention_candidate"})
        for match in SYMBOL.finditer(section_text):
            symbols.append({"symbol":match.group(0).strip(),"section":section["title"],"status":"notation_candidate"})
    section_results=section_results[:200]
    all_sentences=_sentences(text)
    document_selected=_extractive_summary(all_sentences,title,int(payload.get("document_summary_sentences",20)))
    locator_map={}
    for section in section_results:
        for item in section["summary"]:
            item["locator"]={"section":section["title"],"line_start":section["start_line"],"source_id":source_id}
    for collection in (definitions,methods,equations,laws,symbols):
        del collection[1000:]
    coverage=ContentCoverage(source_id=source_id,accessible_characters=len(original),interpreted_characters=len(text),truncated=len(original)>len(text),section_count=len(section_results),sentence_count=total_sentences,summarized_sentence_count=sum(len(s["summary"]) for s in section_results),coverage_status="partial" if len(original)>len(text) or not section_results else "bounded_extractive_coverage",retained_raw_content=False).model_dump()
    coverage.update({"title":title,"domain":domain,"content_hash":source.get("content_hash"),"processed_text_sha256":digest})
    summary_id=stable_identifier("worldgraph.native_summary",source_id,digest,"v0.14")
    claims=[]
    for item in document_selected:
        evidence_id=stable_identifier("worldgraph.summary_evidence",summary_id,item["sentence_index"])
        terms=_lexical_digest(item["text"])
        claim_text="Source lexical themes: "+", ".join(terms)
        evidence=EvidenceRecord(id=evidence_id,claim_id=summary_id,source_id=source_id,excerpt="",stance="asserted_in_source",locator=f"sentence:{item['sentence_index']}",subject=title,predicate="contains_selected_lexical_themes",object_value=";".join(terms),context={"production":"UWG deterministic lexical condensation","source_processed_digest":digest,"source_text_retained":False,"selected_term_count":len(terms)})
        ctx.store.put_node(evidence,"evidence"); item["evidence_id"]=evidence_id
        claims.append({"text":claim_text,"terms":terms,"evidence_ids":[evidence_id],"source_ids":[source_id],"epistemic_status":"asserted_in_source"})
    summary_text="\n".join(item["text"] for item in claims)
    stored_sections=[{"title":section["title"],"start_line":section["start_line"],"sentence_count":section["sentence_count"],"coverage":section["coverage"],"selected_sentence_indices":[item["sentence_index"] for item in section["summary"]],"selected_terms":list(dict.fromkeys(term for item in section["summary"] for term in _lexical_digest(item["text"])))} for section in section_results]
    summary=KnowledgeSummary(id=summary_id,label=f"Lexical condensation: {title}",content=summary_text,domain=domain,epistemic_status="derived_from_source",uncertainty=0.5,provenance_ids=[source_id],record_type="knowledge_summary",context={"summary_type":"UWG_extractive","condensation_format":"lexical_themes","source_id":source_id,"source_content_hash":source.get("content_hash"),"processed_text_sha256":digest,"coverage":coverage,"sections":stored_sections,"claims":claims,"production_method":"deterministic_salience_selection_and_term_condensation","not_deep_understanding":True,"not_source_provided":True,"source_sentences_persisted":False})
    ctx.store.put_node(summary,"knowledge_summary")
    prov=ProvenanceRecord(activity="native_comprehension.extractive_summary",input_ids=[source_id],output_ids=[summary_id,*[x["evidence_id"] for x in document_selected]],source_hash=source.get("content_hash", ""),details={"processed_text_sha256":digest,"coverage":coverage,"model_used":False,"raw_content_persisted":False})
    ctx.store.put_node(prov,"provenance")
    link=RelationRecord(subject_id=source_id,object_id=summary_id,participants=[source_id,summary_id],predicate="SOURCE_FOR",semantic={"role":"lexically_condensed_content"},epistemic_status="asserted_in_source",uncertainty=0.1,provenance_ids=[prov.id],evidence_ids=[x["evidence_id"] for x in document_selected],context={"summary_is_extractive":True,"summary_is_lexically_condensed":True,"source_text_persisted":False})
    ctx.store.put_edge(link)
    candidate_ids=[]; concept_ids=[]; method_ids=[]; expression_ids=[]
    for item in definitions:
        record=ConceptRecord(id=stable_identifier("worldgraph.definition_candidate",source_id,item["term"].casefold(),item["definition"],item["locator"]),label=item["term"],definition=item["definition"],domain=domain,uncertainty=0.45,epistemic_status="asserted_in_source",meaning_scope="source_contextual",context={"source_locator":item["locator"],"section":item["section"],"extraction":item["extraction"],"definition_is_verified":False},provenance_ids=[source_id])
        ctx.store.put_node(record,"concept"); candidate_ids.append(record.id); concept_ids.append(record.id)
        ctx.store.put_edge(RelationRecord(subject_id=record.id,object_id=summary_id,participants=[record.id,summary_id],predicate="APPEARS_IN_SUMMARY",epistemic_status="asserted_in_source",uncertainty=0.35,provenance_ids=[source_id],context={"source_locator":item["locator"]}))
    for item in methods:
        record=MethodRecord(id=stable_identifier("worldgraph.method_summary_candidate",source_id,item["label"],item["steps"]),label=item["label"] or "Numbered procedure",steps=[x["text"] for x in item["steps"]],preconditions=["Source-context conditions require review."],domain=domain,uncertainty=0.65,epistemic_status="documented_candidate",context={"source_locator":f"line:{item['steps'][0]['line']}","execution_status":"not_executable_from_extraction_alone","extraction":"numbered_steps"},provenance_ids=[source_id])
        ctx.store.put_node(record,"method"); candidate_ids.append(record.id); method_ids.append(record.id)
    law_ids=[]
    for idx,item in enumerate(laws):
        record=KnowledgeRecord(id=stable_identifier("worldgraph.scientific_law_mention",source_id,item["label"],idx),label=item["label"],content=f"Source mentions this law/principle/theorem label in section {item['section']}; its statement and validity were not extracted.",domain=domain,epistemic_status="asserted_in_source",uncertainty=0.85,provenance_ids=[source_id],record_type="scientific_law_mention_candidate",context={"section":item["section"],"statement_extracted":False,"validity_checked":False})
        ctx.store.put_node(record,"knowledge"); candidate_ids.append(record.id); law_ids.append(record.id)
    for idx,item in enumerate(equations):
        record=KnowledgeRecord(id=stable_identifier("worldgraph.math_expression_candidate",source_id,item["expression"],idx),label=f"Mathematical expression in {item['section']}",content=item["expression"],domain=domain,epistemic_status="asserted_in_source",uncertainty=0.6,provenance_ids=[source_id],record_type="mathematical_expression_candidate",context={"notation_status":item["status"],"formal_validation":False,"section":item["section"]})
        ctx.store.put_node(record,"knowledge"); candidate_ids.append(record.id); expression_ids.append(record.id)
    ctx.store.save_event("content.comprehended",{"source_id":source_id,"summary_id":summary_id,"candidate_ids":candidate_ids,"coverage":coverage,"definitions":len(definitions),"methods":len(methods),"equations":len(equations),"laws_mentioned":len(laws),"symbol_candidates":len(symbols),"raw_content_retained":False})
    return {"status":"summarized" if document_selected else "partial","source_id":source_id,"summary":summary.model_dump(),"summary_id":summary_id,"provenance":prov.model_dump(),"coverage":coverage,"sections":section_results,"definitions":definitions,"methods":methods,"equations":equations,"law_mentions":laws,"law_candidate_ids":law_ids,"symbol_candidates":symbols[:200],"candidate_ids":candidate_ids,"concept_ids":concept_ids,"method_ids":method_ids,"expression_ids":expression_ids,"limitations":["Summary is UWG-generated and extractive; salience ranking is not deep semantic comprehension.","Definition, law, method and equation records remain source-attributed candidates; no theorem, law or procedure is independently validated.","Only text exposed to this request was processed; inaccessible book sections and figures are not covered.","Raw source text is transient and was not persisted; reproducibility requires reacquisition or a lawful retained excerpt."]+(["Input exceeded the configured character bound; coverage is partial."] if coverage["truncated"] else [])}


def install_summarization_capabilities(engine, registry) -> None:
    from .contracts import CapabilityDescriptor
    import json
    from .semantic_composition import install_semantic_composition
    install_semantic_composition(engine, registry)

    def comprehend(ctx, payload):
        result=comprehend_and_persist(ctx,payload)
        if not result.get("summary_id"):
            return result
        summary_id=result["summary_id"]; source_id=result["source_id"]; source=ctx.store.get_node(source_id)
        semantic=registry.invoke("semantics.compose",ctx,{"source_id":source_id,"text":payload.get("text",""),"title":payload.get("title",source.get("title","") if source else ""),"domain":payload.get("domain",source.get("domain","unknown") if source else "unknown"),"coverage":result.get("coverage",{})})
        result["semantic_composition"]=semantic
        result["semantic_summary_id"]=semantic.get("summary_id","")
        # The lexical salience record is an index aid.  Once a proposition-based
        # summary exists, expose that as the primary comprehension result while
        # retaining the lexical artifact by its own identifier and type.
        result["lexical_summary_id"]=summary_id
        semantic_content=semantic.get("content") or (semantic.get("summary") or {}).get("content","")
        if semantic.get("summary_id") and semantic_content:
            result["summary"]=semantic["summary"]
            result["summary_id"]=semantic["summary_id"]
            result["summary_kind"]="proposition_composition"
        else:
            result["summary_kind"]="lexical_index_only"
            result["limitations"].append("No proposition-based summary was produced; the primary stored result is only a lexical index, not an intelligible content summary.")
        result["semantic_proposition_ids"]=semantic.get("proposition_ids",[])
        result["semantic_assertion_ids"]=semantic.get("assertion_ids",[])
        result["limitations"].extend(semantic.get("limitations",[]))
        primary_summary_id=result.get("summary_id",summary_id)
        references=list(dict.fromkeys([primary_summary_id,summary_id,*result.get("candidate_ids",[])]))
        representation=registry.invoke("native_memory.record",ctx,{"id":stable_identifier("worldgraph.summary.memory_representation",primary_summary_id),"category":"representation","label":f"Native representation for {source.get('title','content') if source else 'content'}","referenced_ids":references,"provenance_ids":[source_id],"epistemic_status":"candidate","context":{"domain":source.get("domain","unknown") if source else "unknown","source_id":source_id,"summary_id":primary_summary_id,"lexical_index_summary_id":summary_id},"payload":{"summary_type":result.get("summary_kind","lexical_index_only"),"coverage":result["coverage"],"content_dimensions":["document","section","extract"]}})
        native_ids=[representation["id"]]
        fractal=registry.invoke("native_memory.record",ctx,{"id":stable_identifier("worldgraph.summary.multiscale",primary_summary_id),"category":"fractal","label":"Document-section-knowledge multiscale representation","referenced_ids":references,"provenance_ids":[source_id],"epistemic_status":"candidate","context":{"source_id":source_id,"summary_id":primary_summary_id,"multiscale_representation":True,"mathematical_fractality_claimed":False},"payload":{"levels":[{"level":"document","record_id":primary_summary_id,"lexical_index_record_id":summary_id},{"level":"section","items":[{"title":item["title"],"start_line":item["start_line"]} for item in result["sections"]]},{"level":"extracted_knowledge","record_ids":result.get("candidate_ids",[])}],"transformations_preserve_source":True,"fractal_invariance_established":False}})
        native_ids.append(fractal["id"])
        if result.get("method_ids"):
            method_memory=registry.invoke("native_memory.record",ctx,{"id":stable_identifier("worldgraph.summary.method_memory",primary_summary_id),"category":"method_memory","label":"Methods extracted from source","referenced_ids":[primary_summary_id,*result["method_ids"]],"provenance_ids":[source_id],"epistemic_status":"candidate","context":{"source_id":source_id,"execution_verified":False},"payload":{"method_record_ids":result["method_ids"],"selection":"numbered_steps_only","transfer_assessed":False}})
            native_ids.append(method_memory["id"])
        symbol_ids=[]
        for symbol in list(dict.fromkeys(item["symbol"] for item in result.get("symbol_candidates",[]) if item.get("symbol")))[:20]:
            symbol_record=registry.invoke("native_memory.record",ctx,{"category":"symbol","label":symbol,"referenced_ids":[summary_id],"provenance_ids":[source_id],"epistemic_status":"candidate","context":{"source_id":source_id,"notation_context":"document section","meaning_unresolved":True},"payload":{"notation":symbol,"form":symbol,"interpretation_status":"candidate_only"}})
            interpretation=registry.invoke("native_memory.record",ctx,{"category":"symbol_interpretation","label":f"Unresolved source-context interpretation for {symbol}","referenced_ids":[symbol_record["id"],summary_id],"provenance_ids":[source_id],"epistemic_status":"candidate","context":{"source_id":source_id,"meaning_resolved":False},"payload":{"symbol_id":symbol_record["id"],"interpretation":"Unresolved; no meaning inferred from shape alone."}})
            native_ids.extend([symbol_record["id"],interpretation["id"]]); symbol_ids.append(symbol_record["id"])
        if symbol_ids:
            ars=registry.invoke("native_memory.record",ctx,{"id":stable_identifier("worldgraph.summary.ars",summary_id),"category":"ars","label":"Source symbol structure candidates","referenced_ids":[summary_id,*symbol_ids],"provenance_ids":[source_id],"epistemic_status":"candidate","context":{"source_id":source_id,"historical_ars_engine_recovered":False},"payload":{"symbol_ids":symbol_ids,"interpretations_remain_contextual":True,"implementation":"new typed record; historical mechanism not asserted"}})
            ard=registry.invoke("native_memory.record",ctx,{"id":stable_identifier("worldgraph.summary.ard",summary_id),"category":"ard","label":"Context state for unresolved source symbols","referenced_ids":[summary_id,ars["id"]],"provenance_ids":[source_id],"epistemic_status":"candidate","context":{"source_id":source_id,"contextual_state_only":True},"payload":{"state":"symbols observed; interpretations unresolved","source_digest":result["coverage"].get("processed_text_sha256"),"historical_ard_engine_recovered":False}})
            native_ids.extend([ars["id"],ard["id"]])
        continuity=registry.invoke("native_memory.record",ctx,{"id":stable_identifier("worldgraph.summary.continuum_context",primary_summary_id),"category":"continuum_context","label":f"Understanding state after {source.get('title','source') if source else 'source'}","referenced_ids":[primary_summary_id,summary_id,*result.get("candidate_ids",[])],"provenance_ids":[source_id],"epistemic_status":"candidate","context":{"source_id":source_id,"understanding_event":"content_comprehended"},"payload":{"summary_id":primary_summary_id,"lexical_index_summary_id":summary_id,"coverage":result["coverage"],"open_questions":["Check interpretation and source coverage before deeper claims."],"raw_source_retained":False}})
        native_ids.append(continuity["id"])
        previous=ctx.store.list_nodes("ContinuumContext",2)
        prior=next((item for item in previous if item.get("id")!=continuity["id"]),None)
        if prior:
            transition=registry.invoke("native_memory.continuum_transition",ctx,{"from_context_id":prior["id"],"label":"Comprehension state transition","reason":"A new source-linked summary and candidate representations were added.","referenced_ids":[summary_id,*result.get("candidate_ids",[])],"state":{"summary_id":summary_id,"source_id":source_id},"context":{"transition_basis":"new_source_comprehension"}})
            native_ids.append(transition["transition"]["id"])
        path=registry.invoke("exploration.record",ctx,{"question":f"Comprehend source: {source.get('title','') if source else source_id}","domain":source.get("domain","unknown") if source else "unknown","source_ids":[source_id],"strategies":["authorized source acquisition","bounded extractive summary","typed candidate extraction"],"results":[summary_id,*result.get("candidate_ids",[])[:30]],"open_questions":["Semantic fidelity and completeness require review against the accessible source."],"relevant_sources":[source_id]})
        path_memory=registry.invoke("native_memory.record",ctx,{"id":stable_identifier("worldgraph.summary.path_memory",summary_id),"category":"path_memory","label":"Path used to comprehend source","referenced_ids":[path["id"],source_id,summary_id],"provenance_ids":[source_id],"epistemic_status":"observed","context":{"source_id":source_id,"path_id":path["id"]},"payload":{"access":"read_only_source","steps":["acquire","extract structure","summarize","record candidates"],"outcome":"summary_and_candidates_persisted"}})
        native_ids.extend([path["id"],path_memory["id"]])
        native_ids.extend(semantic.get("native_representation_ids",[]))
        result["native_enrichment_ids"]=native_ids
        result["continuum_context_id"]=continuity["id"]
        result["exploration_path_id"]=path["id"]
        return result

    def retrieve(ctx, payload):
        query=str(payload.get("query","")).strip()
        limit=max(1,min(int(payload.get("limit",20)),200))
        rows=ctx.store.db.execute("SELECT payload FROM nodes WHERE kind='knowledge_summary' ORDER BY updated_at DESC LIMIT 5000").fetchall()
        values=[]
        terms=[x.casefold() for x in re.findall(r"[\wÀ-ÿ-]{2,}",query)]
        for row in rows:
            item=json.loads(row[0]); context=item.get("context",{})
            source=ctx.store.get_node(context.get("source_id","")) or {}
            hay=" ".join((item.get("label",""),item.get("content",""),item.get("domain",""),source.get("title",""))).casefold()
            score=sum(2 if term in item.get("label","").casefold() else 1 for term in terms if term in hay)
            if item.get("record_type")=="native_semantic_summary":
                score+=2
            if not query or score:
                values.append({"score":score,"summary":item,"source":source,"coverage":context.get("coverage",{}),"evidence_ids":list(dict.fromkeys(eid for claim in context.get("claims",[]) for eid in claim.get("evidence_ids",[])))})
        # A proposition-composed representation is the primary cognitive result;
        # the lexical record remains retrievable as an indexing aid.
        values.sort(key=lambda x:(-x["score"],
            0 if x["summary"].get("record_type")=="native_semantic_summary" else 1,
            x["summary"].get("id","")))
        return {"status":"retrieved" if values else "empty","items":values[:limit],"query":query,"shared_graph":True,"limitations":["Lexical matching retrieves candidates only; it does not rank semantic equivalence."]}

    def enrich(ctx, payload):
        ids=list(dict.fromkeys(str(x) for x in payload.get("summary_ids",[]) if isinstance(x,str)))
        if len(ids)<2 or len(ids)>20:
            raise ValueError("summary enrichment requires 2 to 20 persisted summary IDs")
        summaries=[]
        for sid in ids:
            if ctx.store.node_kind(sid)!="knowledge_summary":
                raise ValueError(f"Not a persisted knowledge summary: {sid}")
            summaries.append(ctx.store.get_node(sid))
        source_ids=list(dict.fromkeys(sid for item in summaries for sid in item.get("provenance_ids",[])))
        claims=[]; seen={}
        for item in summaries:
            for claim in item.get("context",{}).get("claims",[]):
                key=" ".join(claim.get("text","").casefold().split())
                if key in seen:
                    seen[key]["occurrences"].append(item["id"])
                else:
                    copied={**claim,"occurrences":[item["id"]]}; seen[key]=copied; claims.append(copied)
        sid=stable_identifier("worldgraph.cumulative_summary",*sorted(ids))
        body="\n".join(x["text"] for x in claims)
        summary=KnowledgeSummary(id=sid,label=str(payload.get("label","Cumulative source-linked summary")),content=body,domain=str(payload.get("domain") or summaries[0].get("domain","unknown")),epistemic_status="derived_from_sources",uncertainty=0.4,provenance_ids=source_ids,record_type="cumulative_knowledge_summary",context={"summary_type":"cumulative_extracts","input_summary_ids":ids,"claims":claims,"source_ids":source_ids,"versions_preserved":True,"independence_not_implied":True,"production_method":"merge_source_linked_extractive_claims"})
        ctx.store.put_node(summary,"knowledge_summary")
        for previous in summaries:
            ctx.store.put_edge(RelationRecord(subject_id=sid,object_id=previous["id"],participants=[sid,previous["id"]],predicate="DERIVED_FROM_SUMMARY",epistemic_status="candidate",uncertainty=0.35,provenance_ids=source_ids,context={"prior_version_preserved":True}))
        ctx.store.save_event("summary.enriched",{"summary_id":sid,"input_summary_ids":ids,"source_ids":source_ids,"claim_count":len(claims)})
        return {"summary":summary.model_dump(),"claims":claims,"source_ids":source_ids,"prior_versions_preserved":True,"independence_established":False,"limitations":["Cumulative summary combines source-linked extracts; repeated passages are deduplicated and are not independent corroboration."]}

    registry.register(CapabilityDescriptor(name="content.comprehend",version="0.15",description="Analyze transient source text into source-linked lexical and semantic summaries plus typed proposition candidates in the shared graph",inputs=["existing source_id","transient extracted text"],outputs=["lexical knowledge_summary","semantic propositions","semantic knowledge_summary","native representations","evidence","provenance"]),comprehend)
    registry.register(CapabilityDescriptor(name="summary.retrieve",version="0.14",description="Retrieve persisted source-linked summaries from the shared graph",inputs=["query","limit"],outputs=["summaries","source references","coverage"]),retrieve)
    registry.register(CapabilityDescriptor(name="summary.enrich",version="0.14",description="Create a cumulative summary revision from persisted source-linked summaries without overwriting prior versions",inputs=["summary_ids"],outputs=["cumulative summary","source-linked claims"]),enrich)
