"""Deterministic and optional local-model candidate comprehension."""
from __future__ import annotations
import re
from dataclasses import dataclass, field
from .contracts import AssertionRecord, ConceptRecord, EntityRecord, KnowledgeRecord, MethodRecord, RelationRecord, ProvenanceRecord, SourceRecord, EvidenceRecord, ObservationRecord, stable_identifier
from .local_model import LocalModelError
from .semantic_alignment import extract_measurement_assertions, normalize_quantity

STOP={"this","that","with","from","into","their","there","which","what","when","where","while","have","will","would","could","should","then","than","also","such","using","used","each","more","most","some","only","about","between","under","over","after","before","because","these","those","being","were","been","are","was","the","and","for","not","but"}
METHOD=re.compile(r"\b(?:first|next|then|finally|step\s+\d+|algorithm|procedure|method|to\s+calculate|to\s+measure|ensuite|premi[eè]rement|enfin|[eé]tape\s+\d+|m[eé]thode|proc[eé]dure|calculer|mesurer)\b",re.I)
HYPOTHESIS=re.compile(r"\b(?:hypothesis|hypotheses|may|might|could|possibly|suggests?|potentially|hypoth[eè]se|pourrait|peut-[eê]tre|semble|supposons)\b",re.I)
ENTITY=re.compile(r"\b(?:[A-Z][A-Za-zÀ-ÖØ-öø-ÿ0-9'-]{2,}(?:\s+[A-Z][A-Za-zÀ-ÖØ-öø-ÿ0-9'-]{2,}){0,2})\b")
QUANTITY=re.compile(r"\b\d+(?:[.,]\d+)?\s?(?:km|cm|mm|m|kg|g|mg|s|sec|min|h|hz|°c|°f|pa|kpa|mpa|j|w|v|a)\b",re.I)
YEAR=re.compile(r"\b(?:1[0-9]{3}|20[0-9]{2})\b")
RELATION_PATTERNS=(
    (re.compile(r"\b(?P<a>[\wÀ-ÿ-]+(?:\s+[\wÀ-ÿ-]+){0,2})\s+(?P<p>causes?|caused by|influences?|contains?|is part of|precedes?|follows?|relates to|provoque|influence|contient|pr[eé]c[eè]de|suit|fait partie de)\s+(?P<b>[\wÀ-ÿ-]+(?:\s+[\wÀ-ÿ-]+){0,2})\b",re.I),"linguistic_relation_candidate"),
)

# Unicode escapes avoid locale-dependent source decoding on Windows shells.
METHOD=re.compile(r"\b(?:first|next|then|finally|step\s+\d+|algorithm|procedure|method|to\s+calculate|to\s+measure|ensuite|premi(?:e|\u00e8)rement|enfin|\u00e9tape\s+\d+|m\u00e9thode|proc\u00e9dure|calculer|mesurer)\b",re.I)
HYPOTHESIS=re.compile(r"\b(?:hypothesis|hypotheses|may|might|could|possibly|suggests?|potentially|hypoth\u00e8se|pourrait|peut-\u00eatre|semble|supposons)\b",re.I)
ENTITY=re.compile(r"\b(?:[A-Z][A-Za-z\u00c0-\u00ff0-9'-]{2,}(?:\s+[A-Z][A-Za-z\u00c0-\u00ff0-9'-]{2,}){0,2})\b")
QUANTITY=re.compile(r"\b\d+(?:[.,]\d+)?\s?(?:km|cm|mm|m|kg|g|mg|s|sec|min|h|hz|\u00b0c|\u00b0f|pa|kpa|mpa|j|w|v|a|m/s|km/h)\b",re.I)
DEFINITION=re.compile(r"(?P<label>[\w\u00c0-\u00ff][\w\u00c0-\u00ff -]{1,70}?)\s+(?:is defined as|means|denotes|est d\u00e9fini comme|d\u00e9signe|signifie)\s+(?P<definition>[^.;]{2,300})",re.I)
EQUATION=re.compile(r"\b(?P<lhs>[A-Za-z][A-Za-z0-9_]{0,20})\s*=\s*(?P<rhs>[^.;,]{1,80})")
PROPERTY=re.compile(r"(?P<subject>[A-Z][\w\u00c0-\u00ff-]*(?:\s+[a-z][\w\u00c0-\u00ff-]*){0,3})\s+(?P<predicate>is|was|has a value of|equals|est|vaut|mesure)\s+(?P<value>-?\d+(?:[.,]\d+)?)\s*(?P<unit>km/h|m/s|km|cm|mm|kg|mg|g|sec|min|ms|h|Hz|\u00b0C|\u00b0F|Pa|kPa|MPa|J|W|V|A|m|s)?\b",re.I)
RELATION_PATTERNS=((re.compile(r"\b(?P<a>[\w\u00c0-\u00ff-]+(?:\s+[\w\u00c0-\u00ff-]+){0,2})\s+(?P<p>causes?|caused by|influences?|contains?|is part of|precedes?|follows?|relates to|depends on|transforms? into|changes? into|increases?|reduces?|provoque|influence|contient|pr\u00e9c\u00e8de|suit|fait partie de|d\u00e9pend de|se transforme en|devient)\s+(?P<b>[\w\u00c0-\u00ff-]+(?:\s+[\w\u00c0-\u00ff-]+){0,2})\b",re.I),"linguistic_relation_candidate"),)
PROOF=re.compile(r"\b(?:proof|prove|proven|theorem|demonstration|preuve|d\u00e9monstration|d\u00e9montrer|th\u00e9or\u00e8me)\b",re.I)
EVENT=re.compile(r"\b(?:occurred|happened|was born|was signed|was founded|began|ended|elected|est survenu|a eu lieu|est n\u00e9|sign\u00e9|fond\u00e9|commence|s'ach\u00e8ve)\b",re.I)
PHENOMENON=re.compile(r"\b(?:phenomen(?:on|a)|effect|process|phenom\u00e8ne|processus|effet)\b",re.I)
STATE_TEXT=re.compile(r"(?P<subject>\b[A-Z][\w\u00c0-\u00ff-]*(?:\s+[a-z][\w\u00c0-\u00ff-]*){0,3})\s+(?:is|was|becomes|became|remains|est|devient|reste)\s+(?P<state>solid|liquid|gas|open|closed|active|inactive|hot|cold|stable|unstable|alive|dead|solide|liquide|gazeux|ouverte?|ferm[eé]|actif|inactive?|chaud|froide?|stable|instable|vivant|morte?)\b",re.I)
STEP_LINE=re.compile(r"^\s*(?:(?:step|etape)\s*)?(\d{1,2})\s*[.):\-]\s*(.{3,500})$",re.I)

@dataclass
class ComprehensionResult:
    knowledge: KnowledgeRecord
    entities: list[EntityRecord]
    concepts: list[ConceptRecord]
    methods: list[MethodRecord]
    relations: list[RelationRecord]
    hypotheses: list[KnowledgeRecord]
    evidence: list[EvidenceRecord]
    provenance: ProvenanceRecord
    assertions: list[AssertionRecord]
    observations: list[ObservationRecord]
    phenomena: list[KnowledgeRecord]
    segment_summaries: list[KnowledgeRecord] = field(default_factory=list)
    def __iter__(self):
        # Preserve V0.2 eight-item unpacking for existing in-process callers.
        yield from (self.knowledge,self.entities,self.concepts,self.methods,self.relations,self.hypotheses,self.evidence,self.provenance)

def _entity(records: dict[str,EntityRecord], label: str, entity_type: str, source: SourceRecord, domain: str, locator: str):
    clean=label.strip(" ,.;:()[]{}").strip()
    if len(clean)<2 or len(records)>=200: return None
    key=clean.casefold()
    if key in records: return records[key]
    item=EntityRecord(id=stable_identifier("worldgraph.entity",source.content_hash,domain,entity_type,key),label=clean,entity_type=entity_type,domain=domain,confidence=0.4 if "candidate" in entity_type else 0.3,context={"candidate_only":True,"source_locator":locator},provenance_ids=[source.id])
    records[key]=item; return item

def _validate_model_output(raw: dict, sentence_count: int):
    allowed={"entities","concepts","methods","relations","assertions","hypotheses"}; output={}
    for kind in allowed:
        values=raw.get(kind,[])
        if not isinstance(values,list): raise LocalModelError(f"Model field {kind} must be a list")
        clean=[]
        for item in values[:25]:
            if not isinstance(item,dict): continue
            citation=item.get("sentence_id")
            if not isinstance(citation,int) or citation<1 or citation>sentence_count: continue
            filtered={k:v for k,v in item.items() if isinstance(v,(str,int,float,bool,list,dict))}
            if kind=="assertions":
                if not all(isinstance(item.get(key),str) and item[key].strip() for key in ("subject","predicate")): continue
                if not isinstance(item.get("object_value"),(str,int,float,bool)): continue
                conditions=item.get("conditions",[]); conditions=conditions if isinstance(conditions,list) else []
                filtered={"subject":item["subject"][:160],"predicate":item["predicate"][:100],"object_value":item["object_value"][:500] if isinstance(item["object_value"],str) else item["object_value"],"unit":item.get("unit","")[:40] if isinstance(item.get("unit",""),str) else "","period":item.get("period",{}) if isinstance(item.get("period",{}),dict) else {},"context":item.get("context",{}) if isinstance(item.get("context",{}),dict) else {},"conditions":[value[:300] for value in conditions[:12] if isinstance(value,str)],"sentence_id":citation}
            elif kind in {"entities","concepts","methods","relations","hypotheses"}:
                label_value=item.get("label",item.get("subject"))
                if not isinstance(label_value,str) or not label_value.strip(): continue
                for key in ("label","entity_type","definition_candidate","domain","predicate","object","statement_candidate"):
                    if key in filtered and isinstance(filtered[key],str): filtered[key]=filtered[key][:600]
                for key in ("steps_candidate","preconditions","compatibility_conditions"):
                    if key in filtered: filtered[key]=[value[:300] for value in filtered[key][:12] if isinstance(value,str)] if isinstance(filtered[key],list) else []
            clean.append({**filtered,"sentence_id":citation})
        output[kind]=clean
    return output

def _analyze_segment(text: str, source: SourceRecord, *, domain: str | None=None, model_client=None, locator_prefix: str = ""):
    max_characters=2_000_000
    original_characters=len(text); text=text[:max_characters]
    domain=domain or source.domain or "unknown"
    words=re.findall(r"\b[\w][\w'-]{2,}\b",text,flags=re.UNICODE)
    freq={}
    for word in words:
        key=word.casefold()
        if key not in STOP and not key.isdigit(): freq[key]=freq.get(key,0)+1
    all_sentences=[s.strip() for s in re.split(r"(?<=[.!?])\s+",text) if s.strip()]
    if source.media_type.startswith("image/"): all_sentences=[]
    bounded_sentences=all_sentences[:20000]
    source_indices=[]; sentences=[]; occurrence_indices={}; seen_sentence={}
    for source_index, sentence in enumerate(bounded_sentences):
        key=" ".join(sentence.casefold().split())
        first=seen_sentence.get(key)
        if first is None:
            first=len(sentences); seen_sentence[key]=first; source_indices.append(source_index); sentences.append(sentence); occurrence_indices[first]=[source_index]
        else:
            occurrence_indices[first].append(source_index)
    def format_location(source_index): return f"{locator_prefix}/sentence:{source_index+1}" if locator_prefix else f"sentence:{source_index+1}"
    def location(index): return format_location(source_indices[index] if index < len(source_indices) else index)
    input_truncated=original_characters>max_characters or len(all_sentences)>len(bounded_sentences)
    entities:dict[str,EntityRecord]={}
    for index,sentence in enumerate(sentences):
        locator=location(index)
        for match in ENTITY.finditer(sentence):
            label=match.group(0)
            if label.casefold() not in {"the","this","that","first","next","then","finally","le","la","les","theorem","figure","table"}:
                _entity(entities,label,"named_entity_candidate",source,domain,locator)
        for match in QUANTITY.finditer(sentence): _entity(entities,match.group(0),"quantity_candidate",source,domain,locator)
        for match in YEAR.finditer(sentence): _entity(entities,match.group(0),"year_candidate",source,domain,locator)
    concepts=[]
    for term,count in sorted(freq.items(),key=lambda item:(-item[1],item[0]))[:16]:
        if count>=2: concepts.append(ConceptRecord(id=stable_identifier("worldgraph.concept",source.content_hash,domain,"lexical",term),label=term,definition="Frequency-based concept candidate; meaning not inferred.",domain=domain,uncertainty=0.65,context={"frequency":count,"disambiguation":"unresolved"},provenance_ids=[source.id]))
    methods=[]; relations=[]; hypotheses=[]; evidence=[]; assertions=[]; observations=[]; phenomena=[]
    for index,sentence in enumerate(sentences):
        locator=location(index)
        measurement_assertions=extract_measurement_assertions(sentence,source,domain,locator)
        assertions.extend(measurement_assertions)
        for definition in DEFINITION.finditer(sentence):
            label=definition.group("label").strip(" ,.;:")
            concepts.append(ConceptRecord(id=stable_identifier("worldgraph.concept",source.content_hash,domain,locator,label.casefold()),label=label[:160],definition=definition.group("definition").strip()[:600],domain=domain,uncertainty=0.55,epistemic_status="asserted_in_source",meaning_scope="source_contextual",context={"source_locator":locator,"extraction":"definition_pattern","candidate_only":True},provenance_ids=[source.id]))
        for match in PROPERTY.finditer(sentence):
            subject=match.group("subject").strip(); predicate=match.group("predicate").casefold(); value=float(match.group("value").replace(",",".")); unit=(match.group("unit") or "").strip()
            parsed=normalize_quantity(value,unit)
            if not unit and re.search(r"\d{1,3}(?:[\s\u00a0]\d{3}){2}",sentence): continue
            if re.match(r"\s+\d",sentence[match.end():]): continue
            if any((not unit and float(measurement.object_value)==value) or (measurement.context.get("quantity_normalization",{}).get("dimension")==parsed.get("dimension") and measurement.context.get("quantity_normalization",{}).get("normalized_value")==parsed.get("normalized_value")) for measurement in measurement_assertions): continue
            assertions.append(AssertionRecord(id=stable_identifier("worldgraph.assertion",source.content_hash,locator,subject.casefold(),predicate,value,unit),subject=subject,predicate=predicate,object_value=value,unit=unit,domain=domain,uncertainty=0.45,epistemic_status="asserted_in_source",source_excerpt=sentence[:500],location={"source_id":source.id,"locator":locator},context={"source_locator":locator,"extraction":"explicit_property_pattern"},provenance_ids=[source.id]))
        for match in STATE_TEXT.finditer(sentence):
            subject=re.sub(r"^(?:the|a|an|le|la|les|un|une)\s+","",match.group("subject").strip(),flags=re.I)
            assertions.append(AssertionRecord(id=stable_identifier("worldgraph.state_assertion",source.content_hash,locator,subject.casefold(),match.group("state").casefold()),subject=subject,predicate="has_state",object_value=match.group("state").casefold(),domain=domain,uncertainty=0.6,epistemic_status="asserted_in_source",source_excerpt=sentence[:500],location={"source_id":source.id,"locator":locator},context={"source_locator":locator,"extraction":"explicit_state_lexicon"},provenance_ids=[source.id]))
        for match in EQUATION.finditer(sentence):
            lhs=match.group("lhs"); rhs=match.group("rhs").strip()
            assertions.append(AssertionRecord(id=stable_identifier("worldgraph.assertion",source.content_hash,locator,lhs,"equals",rhs),subject=lhs,predicate="equals",object_value=rhs,domain=domain,uncertainty=0.5,epistemic_status="asserted_in_source",source_excerpt=sentence[:500],location={"source_id":source.id,"locator":locator},context={"source_locator":locator,"representation":"mathematical_notation","formal_proof":False},provenance_ids=[source.id]))
        years=YEAR.findall(sentence)
        if years and EVENT.search(sentence):
            cue=EVENT.search(sentence).start(); subject=sentence[:cue].strip(" ,:;-") or "Unspecified event"
            year=years[-1]
            assertions.append(AssertionRecord(id=stable_identifier("worldgraph.assertion",source.content_hash,locator,subject.casefold(),"occurred_in_year",year),subject=subject[:160],predicate="occurred_in_year",object_value=int(year),period={"start":year,"end":year},domain=domain,uncertainty=0.55,epistemic_status="asserted_in_source",source_excerpt=sentence[:500],location={"source_id":source.id,"locator":locator},context={"source_locator":locator,"extraction":"explicit_event_date"},provenance_ids=[source.id]))
    for index,sentence in enumerate(sentences):
        locator=location(index)
        if METHOD.search(sentence) or PROOF.search(sentence):
            cue=(METHOD.search(sentence) or PROOF.search(sentence)).group(0).casefold()
            methods.append(MethodRecord(id=stable_identifier("worldgraph.method",source.content_hash,domain,locator,cue),label=f"Method candidate ({cue}) at {locator}",steps=["Method/proof cue detected; complete steps and validity are not extracted by this rule."],preconditions=[f"Consult source at {locator} before reuse."],domain=domain,uncertainty=0.8,epistemic_status="method_proposal",context={"extraction":"lexical_marker","formal_proof_verified":False},provenance_ids=[source.id]))
        if HYPOTHESIS.search(sentence):
            cue=HYPOTHESIS.search(sentence).group(0).casefold()
            hypotheses.append(KnowledgeRecord(id=stable_identifier("worldgraph.hypothesis",source.content_hash,locator,cue),label=f"Hypothesis candidate ({cue}) at {locator}",content=f"Uncertainty marker detected in source at {locator}; proposition has not been extracted or verified.",domain=domain,epistemic_status="hypothesis_candidate",uncertainty=0.9,provenance_ids=[source.id],context={"locator":locator},record_type="hypothesis"))
        if PHENOMENON.search(sentence):
            cue=PHENOMENON.search(sentence).group(0).casefold()
            phenomena.append(KnowledgeRecord(id=stable_identifier("worldgraph.phenomenon",source.content_hash,domain,locator,cue),label=f"Phenomenon candidate ({cue}) at {locator}",content=f"Explicit phenomenon/process cue detected at {locator}; definition and mechanism require review.",domain=domain,epistemic_status="candidate",uncertainty=0.8,provenance_ids=[source.id],context={"source_locator":locator,"extraction":"lexical_marker"},record_type="phenomenon_candidate"))
        for pattern,predicate in RELATION_PATTERNS:
            match=pattern.search(sentence)
            if match:
                left=_entity(entities,match.group("a"),"relation_endpoint_candidate",source,domain,locator)
                right=_entity(entities,match.group("b"),"relation_endpoint_candidate",source,domain,locator)
                if left and right and left.id!=right.id and len(relations)<50:
                    surface=match.group("p").casefold()
                    relation_type=("CAUSES_CANDIDATE" if surface in {"cause","causes","caused by","provoque"} else "TRANSFORMS_INTO_CANDIDATE" if "transform" in surface or "change" in surface or surface in {"devient","se transforme en"} else "DEPENDS_ON_CANDIDATE" if "depend" in surface else "INFLUENCES_CANDIDATE" if surface in {"influences","influence","increases","increase","reduces","reduce"} else f"{predicate}:{surface}")
                    relations.append(RelationRecord(id=stable_identifier("worldgraph.relation",source.content_hash,locator,left.id,relation_type,right.id),subject_id=left.id,object_id=right.id,participants=[left.id,right.id],predicate=relation_type,semantic={"domain":domain,"surface_relation":surface,"context":"surface-pattern candidate"},epistemic_status="candidate",uncertainty=0.8,context={"source_locator":locator,"validated":False},provenance_ids=[source.id]))
        if len(methods)>=20: methods=methods[:20]
        if len(hypotheses)>=20: hypotheses=hypotheses[:20]
    occurrence_locators={location(first):[format_location(item) for item in source_positions] for first,source_positions in occurrence_indices.items()}
    for record in [*entities.values(),*concepts,*methods,*relations,*hypotheses,*evidence,*assertions,*observations,*phenomena]:
        context=getattr(record,"context",None)
        if not isinstance(context,dict):
            continue
        first_locator=str(context.get("source_locator") or getattr(record,"locator",""))
        if first_locator in occurrence_locators:
            context["source_locators"]=occurrence_locators[first_locator]
    # Bridge a defining-constant label and its symbol/value table row when HTML
    # extraction places them in adjacent sentences. The known quantity and c-row
    # value are both required; no label-only relation is accepted.
    if re.search(r"\bspeed of light in vacuum\b",text,re.I) and re.search(r"\bc\s+299[\d\s,]{5,20}\s*m\s*s\s*[-\u2212\u2013]\s*1",text,re.I):
        existing={(item.canonical_subject_candidate,item.object_value,item.unit) for item in assertions}
        for item in extract_measurement_assertions(text,source,domain,"source:constant-table"):
            key=(item.canonical_subject_candidate,item.object_value,item.unit)
            if key not in existing: assertions.append(item); existing.add(key)
    unique_assertions=[]; seen_measurements=set()
    for assertion in assertions:
        if assertion.canonical_subject_candidate:
            normalized=assertion.context.get("quantity_normalization",{})
            key=(assertion.canonical_subject_candidate,assertion.context.get("canonical_property_candidate"),normalized.get("normalized_value"),normalized.get("normalized_unit"),assertion.context.get("radius_definition"),assertion.context.get("reference_frame"),tuple(sorted(assertion.conditions)),tuple(assertion.provenance_ids))
            if key in seen_measurements: continue
            seen_measurements.add(key)
        unique_assertions.append(assertion)
    assertions=unique_assertions
    numbered=[]; step_groups=[]; current=[]; previous_number=None
    for line_number,line in enumerate(text.splitlines(),1):
        match=STEP_LINE.match(line)
        if not match:
            if len(current)>=2: step_groups.append(current)
            current=[]; previous_number=None; continue
        number=int(match.group(1)); step=match.group(2).strip()
        if previous_number is not None and number!=previous_number+1:
            if len(current)>=2: step_groups.append(current)
            current=[]
        current.append((number,step,line_number)); previous_number=number
    if len(current)>=2: step_groups.append(current)
    for group in step_groups[:20]:
        steps=[step for _,step,_ in group]
        preconditions=[]
        prior_lines=text.splitlines()[:max(0,group[0][2]-1)]
        if prior_lines and re.search(r"\b(?:assuming|provided|requires|if|supposant|a condition que|si)\b",prior_lines[-1],re.I): preconditions.append(prior_lines[-1].strip()[:300])
        methods.append(MethodRecord(id=stable_identifier("worldgraph.numbered_method",source.content_hash,group[0][2],steps),label=f"Numbered procedure at line {group[0][2]}",steps=steps,preconditions=preconditions,domain=domain,uncertainty=0.4,epistemic_status="method_proposal",context={"extraction":"numbered_step_sequence","source_locator":f"line:{group[0][2]}","steps_count":len(steps),"conditions_verified":False},provenance_ids=[source.id]))
    methods=methods[:40]
    model_state="disabled"
    model_coverage={"processed_sentences":0,"total_sentences":len(sentences),"truncated":False}
    if model_client is not None and not source.media_type.startswith("image/"):
        try:
            raw_candidates=model_client.extract(sentences); model_coverage=raw_candidates.get("_coverage",model_coverage)
            candidates=_validate_model_output(raw_candidates,len(sentences)); model_state=f"used:{model_client.model}"
            for item in candidates["entities"]:
                ent=_entity(entities,str(item.get("label","")),str(item.get("entity_type","model_entity_candidate")),source,domain,location(item["sentence_id"]-1))
            for item in candidates["concepts"]:
                concepts.append(ConceptRecord(id=stable_identifier("worldgraph.model_concept",source.content_hash,location(item["sentence_id"]-1),item.get("label","")),label=str(item.get("label",""))[:160],definition=str(item.get("definition_candidate",""))[:600],domain=str(item.get("domain") or domain)[:100],uncertainty=0.8,context={"extractor":"local_model","candidate_only":True,"source_locator":location(item["sentence_id"]-1)},provenance_ids=[source.id]))
            for item in candidates["methods"]:
                methods.append(MethodRecord(id=stable_identifier("worldgraph.model_method",source.content_hash,location(item["sentence_id"]-1),item.get("label","")),label=str(item.get("label",""))[:160],steps=[str(s)[:300] for s in item.get("steps_candidate",[])[:12] if isinstance(s,str)],preconditions=[str(s)[:300] for s in item.get("preconditions",[])[:12] if isinstance(s,str)],domain=str(item.get("domain") or domain)[:100],uncertainty=0.8,context={"extractor":"local_model","candidate_only":True,"source_locator":location(item["sentence_id"]-1)},provenance_ids=[source.id]))
            for item in candidates["relations"]:
                left=_entity(entities,str(item.get("subject","")),"model_relation_endpoint_candidate",source,domain,location(item["sentence_id"]-1))
                right=_entity(entities,str(item.get("object","")),"model_relation_endpoint_candidate",source,domain,location(item["sentence_id"]-1))
                if left and right and left.id!=right.id:
                    relations.append(RelationRecord(id=stable_identifier("worldgraph.model_relation",source.content_hash,item["sentence_id"],left.id,item.get("predicate","related_to"),right.id),subject_id=left.id,object_id=right.id,participants=[left.id,right.id],predicate=str(item.get("predicate","related_to"))[:100],semantic={"domain":str(item.get("domain") or domain),"context":"local-model candidate"},compatibility_conditions=[str(s)[:300] for s in item.get("compatibility_conditions",[])[:12] if isinstance(s,str)],uncertainty=0.8,epistemic_status="model_candidate",context={"candidate_only":True,"sentence_id":item["sentence_id"]},provenance_ids=[source.id]))
            for item in candidates["assertions"][:40]:
                sentence_id=item["sentence_id"]
                subject=str(item["subject"])[:160]; predicate=str(item["predicate"])[:100]; unit=str(item.get("unit",""))[:40]; locator=location(sentence_id-1)
                assertions.append(AssertionRecord(id=stable_identifier("worldgraph.assertion",source.content_hash,locator,subject.casefold(),predicate,item["object_value"],unit),subject=subject,predicate=predicate,object_value=item["object_value"],unit=unit,period=item.get("period",{}) if isinstance(item.get("period",{}),dict) else {},context={**(item.get("context",{}) if isinstance(item.get("context",{}),dict) else {}),"source_locator":locator,"extractor":"local_model","candidate_only":True},conditions=[str(c)[:300] for c in item.get("conditions",[])[:12] if isinstance(c,str)],domain=domain,uncertainty=0.7,epistemic_status="asserted_in_source",provenance_ids=[source.id]))
            for item in candidates["hypotheses"]:
                hypotheses.append(KnowledgeRecord(id=stable_identifier("worldgraph.model_hypothesis",source.content_hash,location(item["sentence_id"]-1),item.get("label","")),label=str(item.get("label","Hypothesis candidate"))[:180],content=str(item.get("statement_candidate",""))[:1000],domain=domain,epistemic_status="model_hypothesis_candidate",uncertainty=0.85,provenance_ids=[source.id],context={"extractor":"local_model","candidate_only":True,"source_locator":location(item["sentence_id"]-1)},record_type="hypothesis"))
        except Exception as exc:
            model_state=f"fallback:{type(exc).__name__}"
    sentence_by_locator={location(index):sentence for index,sentence in enumerate(sentences)}
    for assertion in assertions:
        locator=assertion.context.get("source_locator","")
        assertion.source_excerpt=assertion.source_excerpt or sentence_by_locator.get(locator,"")[:500]
        assertion.location=assertion.location or {"source_id":source.id,"locator":locator}
    theme_list=", ".join(term for term,count in sorted(freq.items(),key=lambda item:(-item[1],item[0]))[:16] if count>=2)
    is_image=source.media_type.startswith("image/")
    label="Image structural representation" if is_image else "Acquired source representation"
    representation=text if is_image else f"Lexical theme candidates: {theme_list or 'none identified'}."
    extractor=source.metadata.get("extractor","deterministic-v1")
    coverage={"characters_processed":len(text),"characters_available":original_characters,"sentences_processed":len(sentences),"sentences_available":len(all_sentences),"unique_sentence_contents":len(sentences),"repeated_sentence_occurrences_collapsed":len(bounded_sentences)-len(sentences),"truncated":input_truncated}
    knowledge=KnowledgeRecord(id=stable_identifier("worldgraph.source_representation",source.id,extractor,locator_prefix) if locator_prefix else stable_identifier("worldgraph.source_representation",source.id,extractor),label=f"Source segment representation ({locator_prefix})" if locator_prefix else label,content=representation,domain=domain,epistemic_status="source_summary_candidate",uncertainty=0.85 if is_image else 0.8,provenance_ids=[source.id],context={"extractor":extractor,"segment_locator":locator_prefix or None,"model_state":model_state,"modality":"image" if is_image else source.media_type,"raw_content_retained":False,"source_metadata":source.metadata,"input_coverage":coverage})
    if source.media_type.startswith("image/"):
        observations.append(ObservationRecord(id=stable_identifier("worldgraph.observation",source.content_hash,"image_statistics"),source_id=source.id,modality="image",observation_type="technical_image_measurements",attributes={key:source.metadata.get(key) for key in ("format","width","height","mode","aspect_ratio","mean_rgb","histogram_bins") if key in source.metadata},locator="image:whole-frame-statistics",provenance_ids=[source.id],context={"object_recognition":False,"ocr":False}))
    if source.media_type=="application/json" or source.media_type.endswith(("/json","+json")):
        observations.append(ObservationRecord(id=stable_identifier("worldgraph.observation",source.content_hash,"json_response_shape"),source_id=source.id,modality="json",observation_type="structured_response_shape",attributes={key:source.metadata.get(key) for key in ("top_level_type","top_level_keys","leaf_count") if key in source.metadata},locator="json:$",provenance_ids=[source.id],context={"values_interpreted_as_candidates":True}))
    emitted=[knowledge,*entities.values(),*concepts,*methods,*relations,*hypotheses,*phenomena,*assertions,*observations]
    for record in emitted:
        locator=record.context.get("source_locator") or record.context.get("locator") or record.context.get("segment_locator") or (f"sentence:{record.context['sentence_id']}" if "sentence_id" in record.context else "image:whole-frame-statistics" if is_image else "source:lexical-representation")
        stance="asserted_in_source" if isinstance(record,AssertionRecord) or getattr(record,"epistemic_status","")=="asserted_in_source" else "observed" if isinstance(record,ObservationRecord) else "candidate"
        proof=EvidenceRecord(id=stable_identifier("worldgraph.evidence",source.content_hash,record.id,locator),claim_id=record.id,source_id=source.id,excerpt=record.source_excerpt if isinstance(record,AssertionRecord) else "",locator=locator,stance=stance,subject=record.subject if isinstance(record,AssertionRecord) else "",predicate=record.predicate if isinstance(record,AssertionRecord) else "",object_value=record.object_value if isinstance(record,AssertionRecord) else None,unit=record.unit if isinstance(record,AssertionRecord) else "",period=record.period if isinstance(record,AssertionRecord) else {},context=record.context,conditions=record.conditions if isinstance(record,AssertionRecord) else [],epistemic_status=stance)
        evidence.append(proof)
        if isinstance(record,AssertionRecord): record.evidence_ids.append(proof.id)
        if isinstance(record,RelationRecord): record.evidence_ids.append(proof.id)
        if hasattr(record,"evidence_ids") and not isinstance(record,(AssertionRecord,RelationRecord)): record.evidence_ids.append(proof.id)
    prov=ProvenanceRecord(activity="comprehension_candidate_extraction",agent="worldgraph" if model_state in {"disabled"} or model_state.startswith("fallback:") else f"ollama:{model_client.model}",input_ids=[source.id],output_ids=[record.id for record in emitted],source_hash=source.content_hash,details={"modality":"image" if is_image else source.media_type,"domain":domain,"model_state":model_state,"model_coverage":model_coverage,"input_coverage":coverage,"limitations":["Exact repeated sentences were analyzed once; all source locators are attached to the resulting candidates.","Candidates are unverified and remain linked to source locators.","Image statistics are not object recognition or OCR." if is_image else "Entity/concept/method extraction is lexical or model-proposed, not proof."]})
    return ComprehensionResult(knowledge,list(entities.values()),concepts,methods,relations,hypotheses,evidence,prov,assertions,observations,phenomena,[])


def _bounded_segments(text: str, *, max_chars: int = 32_000):
    """Split long text on paragraph/sentence boundaries with a hard size bound."""
    sentences=[part.strip() for part in re.split(r"(?<!\d[.!?])(?<=[.!?])\s+(?=[A-Z\u00c0-\u00de])|\n{2,}",text) if part.strip()]
    segments=[]; current=[]; size=0
    for sentence in sentences:
        pieces=[sentence[index:index+max_chars] for index in range(0,len(sentence),max_chars)] if len(sentence)>max_chars else [sentence]
        for piece in pieces:
            if current and size+len(piece)+1>max_chars:
                segments.append("\n".join(current)); current=[]; size=0
            current.append(piece); size+=len(piece)+1
    if current: segments.append("\n".join(current))
    return segments or [text]


def analyze(text: str, source: SourceRecord, *, domain: str | None=None, model_client=None,
            max_characters: int = 2_000_000):
    """Progressively analyze bounded segments, then return one shared graph payload."""
    available=len(text)
    try:
        character_limit=max(2_000,min(int(max_characters),2_000_000))
    except (TypeError,ValueError):
        character_limit=300_000
    bounded=text[:character_limit]
    segments=_bounded_segments(bounded)
    if len(segments)==1:
        result=_analyze_segment(segments[0],source,domain=domain,model_client=model_client)
        result.knowledge.context["input_coverage"].update({"characters_available":available,"segments_total":1,"segments_processed":1,"truncated":available>len(bounded) or result.knowledge.context["input_coverage"].get("truncated",False)})
        result.segment_summaries=[]
        return result
    partials=[_analyze_segment(part,source,domain=domain,model_client=model_client,locator_prefix=f"segment:{index+1:04d}") for index,part in enumerate(segments)]
    def unique(field_name):
        output=[]; seen=set()
        for part in partials:
            for record in getattr(part,field_name):
                if record.id not in seen: seen.add(record.id); output.append(record)
        return output
    summaries=[item.knowledge for item in partials]
    entities=unique("entities"); concepts=unique("concepts"); methods=unique("methods"); relations=unique("relations")
    hypotheses=unique("hypotheses"); evidence=unique("evidence"); assertions=unique("assertions"); observations=unique("observations"); phenomena=unique("phenomena")
    states=[part.provenance.details.get("model_state","disabled") for part in partials]
    model_state=next((state for state in states if state.startswith("used:")),"disabled" if all(state=="disabled" for state in states) else "fallback:local_model")
    coverage={"characters_processed":sum(len(segment) for segment in segments),"characters_available":available,"segments_total":len(segments),"segments_processed":len(partials),"sentences_processed":sum(p.provenance.details["input_coverage"]["sentences_processed"] for p in partials),"sentences_available":sum(p.provenance.details["input_coverage"]["sentences_available"] for p in partials),"truncated":available>len(bounded) or any(p.provenance.details["input_coverage"].get("truncated") for p in partials)}
    themes=sorted({term for item in summaries for term in item.content.removeprefix("Lexical theme candidates: ").rstrip(".").split(", ") if term and term!="none identified"})
    knowledge=KnowledgeRecord(id=stable_identifier("worldgraph.progressive_summary",source.id),label="Progressive source representation",content="Cross-segment lexical themes: "+(", ".join(themes[:32]) or "none identified"),domain=domain or source.domain,epistemic_status="source_summary_candidate",uncertainty=0.8,provenance_ids=[source.id],context={"segmented":True,"segment_count":len(segments),"input_coverage":coverage,"raw_content_retained":False})
    aggregate_evidence=EvidenceRecord(id=stable_identifier("worldgraph.segmented_evidence",source.content_hash,knowledge.id),claim_id=knowledge.id,source_id=source.id,locator="source:segmented-summary",stance="candidate",epistemic_status="candidate",context={"segment_count":len(segments),"segment_summary_ids":[item.id for item in summaries]})
    evidence.append(aggregate_evidence)
    knowledge.evidence_ids.append(aggregate_evidence.id)
    provenance=ProvenanceRecord(activity="progressive_segment_comprehension",agent="worldgraph" if model_state=="disabled" or model_state.startswith("fallback:") else model_state.removeprefix("used:"),input_ids=[source.id],output_ids=[knowledge.id,aggregate_evidence.id,*[item.id for item in [*summaries,*entities,*concepts,*methods,*relations,*hypotheses,*assertions,*observations,*phenomena]]],source_hash=source.content_hash,details={"model_state":model_state,"model_coverage":{"segments":len(partials),"processed_sentences":coverage["sentences_processed"],"truncated":any(p.provenance.details.get("model_coverage",{}).get("truncated",False) for p in partials)},"input_coverage":coverage,"segment_summary_ids":[item.id for item in summaries],"limitations":["Segments were independently analyzed; cross-segment concept identity remains unresolved unless context-comparison links support a candidate.","All extracted records remain candidates or source assertions."]})
    return ComprehensionResult(knowledge,entities,concepts,methods,relations,hypotheses,evidence,provenance,assertions,observations,phenomena,summaries)
