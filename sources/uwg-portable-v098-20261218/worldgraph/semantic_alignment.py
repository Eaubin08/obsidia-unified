"""Conservative semantic keys and physical-unit normalization for assertions."""
from __future__ import annotations

import re
import unicodedata
from .contracts import AssertionRecord, stable_identifier


def _norm(value: object) -> str:
    text=unicodedata.normalize("NFKD",str(value or "").casefold())
    text="".join(char for char in text if not unicodedata.combining(char))
    return " ".join(re.findall(r"[a-z0-9]+",text))


_SUBJECT_ALIASES={
    "speed of light in vacuum":"speed_of_light_in_vacuum",
    "light in vacuum":"speed_of_light_in_vacuum",
    "vacuum speed of light":"speed_of_light_in_vacuum",
    "c":"speed_of_light_in_vacuum",
    "pure water":"water",
    "liquid water":"water",
    "water":"water",
    "earth":"earth",
    "planet earth":"earth",
}
_PREDICATE_ALIASES={
    "speed":"speed",
    "travels at":"speed",
    "propagation speed":"speed",
    "boiling temperature":"boiling_temperature",
    "boiling point":"boiling_temperature",
    "boils at":"boiling_temperature",
    "temperature":"temperature",
    "reaches":"temperature",
    "has temperature":"temperature",
}
_SPEED_VALUE=re.compile(r"(?P<value>\d(?:[\d\s,]*\d)?(?:\.\d+)?)\s*(?P<unit>m\s*s(?:\s*[-\u2212\u2013^]?\s*1)|m/s|km/s)",re.I)
_SPEED_NAME=re.compile(r"\b(?:speed of light in vacuum|vacuum speed of light|light in vacuum)\b",re.I)
_WATER_BOIL_A=re.compile(r"\b(?P<subject>water|pure water|liquid water)\s+(?:boils at|has a boiling point of|boiling point is)\s+(?P<value>\d+(?:[.,]\d+)?)\s*(?P<unit>\u00b0\s*C|\u00b0\s*F|K|kelvin|celsius|fahrenheit)\b",re.I)
_WATER_BOIL_B=re.compile(r"\b(?:boiling point of\s+)(?P<subject>water|pure water|liquid water)\s+(?:is|reaches)\s+(?P<value>\d+(?:[.,]\d+)?)\s*(?P<unit>\u00b0\s*C|\u00b0\s*F|K|kelvin|celsius|fahrenheit)\b",re.I)
_GENERIC_TEMPERATURE=re.compile(r"\b(?P<subject>[A-Za-z][A-Za-z0-9 -]{1,60}?)\s+(?:temperature reaches|temperature is|has a temperature of|presents a temperature of)\s+(?P<value>\d+(?:[.,]\d+)?)\s*(?P<unit>\u00b0\s*C|\u00b0\s*F|K|kelvin|celsius|fahrenheit)\b",re.I)
_EARTH_RADIUS_TABLE=re.compile(r"\b(?P<definition>volumetric mean|authalic mean|mean|equatorial|polar)\s+radius\s*\(\s*km\s*\)\s*(?P<value>\d+(?:[.,]\d+)?)",re.I)
_EARTH_RADIUS_SENTENCE=re.compile(r"\b(?P<definition>authalic mean|volumetric mean|mean|equatorial|polar)\s+radius(?:\s*\([^)]{1,20}\))?\s+of\s+(?:the\s+)?earth\s*[:=]?\s*(?P<value>\d+(?:[.,]\d+)?)\s*(?P<unit>km|m)\b",re.I)


def canonical_candidate(value: object, aliases: dict[str,str]) -> str:
    key=_norm(value)
    key=re.sub(r"^(?:the|a|an|le|la|les|un|une)\s+","",key)
    if key in aliases: return aliases[key]
    return "_".join(key.split())


def assertion_identity(assertion: dict) -> tuple[str,str]:
    subject=assertion.get("canonical_subject_candidate") or assertion.get("subject","")
    context=assertion.get("context") or {}
    predicate=context.get("canonical_property_candidate") or assertion.get("predicate","")
    return canonical_candidate(subject,_SUBJECT_ALIASES),canonical_candidate(predicate,_PREDICATE_ALIASES)


def align_assertions(left: dict, right: dict) -> dict:
    """Return a justified alignment candidate; never asserts entity identity."""
    left_subject,left_property=assertion_identity(left)
    right_subject,right_property=assertion_identity(right)
    left_domain=_norm(left.get("domain")); right_domain=_norm(right.get("domain"))
    missing=[]
    if not left_subject or not right_subject: missing.append("subject")
    if not left_property or not right_property: missing.append("property")
    domain_missing=left_domain in {"","unknown"} or right_domain in {"","unknown"}
    raw_identity_equal=_norm(left.get("subject"))==_norm(right.get("subject")) and _norm(left.get("predicate"))==_norm(right.get("predicate"))
    if missing or (domain_missing and not raw_identity_equal):
        if domain_missing and not raw_identity_equal: missing.append("domain")
        return {"decision":"INSUFFICIENT_EVIDENCE","left_identity_candidate":[left_subject,left_property],"right_identity_candidate":[right_subject,right_property],"missing":missing,"identity_asserted":False,"automatic_merge":False}
    if left_subject!=right_subject or left_property!=right_property:
        return {"decision":"NOT_COMPARABLE","left_identity_candidate":[left_subject,left_property],"right_identity_candidate":[right_subject,right_property],"differences":[key for key,match in (("subject",left_subject==right_subject),("property",left_property==right_property)) if not match],"identity_asserted":False,"automatic_merge":False}
    left_context=left.get("context") or {}; right_context=right.get("context") or {}
    left_scope=left_context.get("meaning_scope"); right_scope=right_context.get("meaning_scope")
    if left_scope and right_scope and left_scope!=right_scope:
        return {"decision":"PARTIAL_CORRESPONDENCE","left_identity_candidate":[left_subject,left_property],"right_identity_candidate":[right_subject,right_property],"differences":["meaning_scope"],"identity_asserted":False,"automatic_merge":False}
    same_domain=left_domain==right_domain and left_domain not in {"","unknown"}
    return {"decision":"EQUIVALENCE_CANDIDATE" if same_domain else "PARTIAL_CORRESPONDENCE",
            "left_identity_candidate":[left_subject,left_property],"right_identity_candidate":[right_subject,right_property],
            "shared_dimensions":["subject","property",*( ["domain"] if same_domain else [])],
            "differences":[] if same_domain else ["domain_unverified" if domain_missing else "domain"],"identity_asserted":False,"automatic_merge":False,
            "evidence_ids":list(dict.fromkeys([*left.get("evidence_ids",[]),*right.get("evidence_ids",[])])),
            "source_ids":list(dict.fromkeys([*left.get("provenance_ids",[]),*right.get("provenance_ids",[])]))}


# Canonical SI conversion: canonical value = original * factor + offset.
_UNIT_MAP={
    "m":("length",1.0,0.0,"m"),"km":("length",1000.0,0.0,"m"),"cm":("length",0.01,0.0,"m"),"mm":("length",0.001,0.0,"m"),
    "kg":("mass",1.0,0.0,"kg"),"g":("mass",0.001,0.0,"kg"),"mg":("mass",0.000001,0.0,"kg"),
    "s":("time",1.0,0.0,"s"),"sec":("time",1.0,0.0,"s"),"ms":("time",0.001,0.0,"s"),"min":("time",60.0,0.0,"s"),"h":("time",3600.0,0.0,"s"),
    "m/s":("speed",1.0,0.0,"m/s"),"m s-1":("speed",1.0,0.0,"m/s"),"m s -1":("speed",1.0,0.0,"m/s"),"m s \u22121":("speed",1.0,0.0,"m/s"),"m s\u22121":("speed",1.0,0.0,"m/s"),"m s\u20131":("speed",1.0,0.0,"m/s"),"m s^-1":("speed",1.0,0.0,"m/s"),"km/s":("speed",1000.0,0.0,"m/s"),"km/h":("speed",1/3.6,0.0,"m/s"),
    "k":("temperature",1.0,0.0,"K"),"kelvin":("temperature",1.0,0.0,"K"),"\u00b0c":("temperature",1.0,273.15,"K"),"celsius":("temperature",1.0,273.15,"K"),"degc":("temperature",1.0,273.15,"K"),"\u00b0f":("temperature",5/9,255.3722222222222,"K"),"fahrenheit":("temperature",5/9,255.3722222222222,"K"),
}


def normalize_quantity(value: object, unit: str) -> dict:
    """Convert a numeric quantity if its unit is recognized and dimensioned."""
    try: number=float(str(value).replace(",","."))
    except (TypeError,ValueError): return {"status":"unparsed","original_value":value,"original_unit":unit,"normalized_value":None,"normalized_unit":None,"dimension":None}
    key=" ".join(str(unit or "").strip().casefold().replace("\u207b","\u2212").replace("\u2013","\u2212").split())
    key=key.replace("\u00b0 c","\u00b0c").replace("\u00b0 f","\u00b0f").replace("meters per second","m/s").replace("metres per second","m/s")
    item=_UNIT_MAP.get(key)
    if not item: return {"status":"unknown_unit","original_value":number,"original_unit":unit,"normalized_value":None,"normalized_unit":None,"dimension":None}
    dimension,factor,offset,canonical=item
    return {"status":"normalized","original_value":number,"original_unit":unit,"normalized_value":number*factor+offset,"normalized_unit":canonical,"dimension":dimension,"conversion":{"factor":factor,"offset":offset,"basis":"SI affine conversion"}}


def extract_measurement_assertions(sentence: str, source, domain: str, locator: str) -> list[AssertionRecord]:
    """Extract a small allowlisted set of explicit measured relations from one passage."""
    matches=[]
    speed_name=_SPEED_NAME.search(sentence)
    if speed_name:
        value=_SPEED_VALUE.search(sentence,speed_name.end())
        value_is_table_row=bool(value and value.start()-speed_name.end()<160)
        if not value_is_table_row:
            value=re.search(r"\bc\s+(?P<value>299[\d\s,]{5,20})\s*(?P<unit>m\s*s\s*[-\u2212\u2013]\s*1)",sentence,re.I)
            value_is_table_row=bool(value)
        if value and (value_is_table_row or value.start()-speed_name.end()<160):
            excerpt=sentence[max(0,value.start()-60):min(len(sentence),value.end()+80)][:500]
            matches.append(("speed of light in vacuum","speed",re.sub(r"[^0-9.]","",value.group("value")),value.group("unit"),"speed_of_light_in_vacuum","speed",excerpt))
    for pattern in (_WATER_BOIL_A,_WATER_BOIL_B):
        match=pattern.search(sentence)
        if match:
            matches.append((match.group("subject"),"boiling_temperature",match.group("value"),match.group("unit"),"water","boiling_temperature",sentence[:500])); break
    match=_GENERIC_TEMPERATURE.search(sentence)
    if match:
        subject=match.group("subject").strip()
        # A bare phenomenon word is not enough to assert that two described systems are identical.
        canonical=canonical_candidate(subject,{})
        matches.append((subject,"temperature",match.group("value"),match.group("unit"),canonical,"temperature",sentence[:500]))
    match=_EARTH_RADIUS_TABLE.search(sentence)
    if match:
        matches.append(("Earth","radius",match.group("value"),"km","earth","radius",sentence[max(0,match.start()-80):match.end()+80][:500],{"radius_definition":match.group("definition").casefold()}))
    match=_EARTH_RADIUS_SENTENCE.search(sentence)
    if match:
        matches.append(("Earth","radius",match.group("value"),match.group("unit"),"earth","radius",sentence[max(0,match.start()-80):match.end()+80][:500],{"radius_definition":match.group("definition").casefold()}))
    output=[]; seen=set()
    for measurement in matches:
        subject,predicate,value,unit,canonical_subject,canonical_property,excerpt=measurement[:7]
        extra_context=measurement[7] if len(measurement)>7 else {}
        normalized=normalize_quantity(value,unit)
        if normalized["status"]!="normalized": continue
        key=(canonical_subject,canonical_property,str(value),str(unit).casefold(),tuple(sorted(extra_context.items())))
        if key in seen: continue
        seen.add(key)
        conditions=[]; context={"source_locator":locator,"extraction":"explicit_measurement_phrase","canonical_property_candidate":canonical_property,"quantity_normalization":normalized,"raw_content_retained":False,**extra_context}
        if re.search(r"\b(?:standard pressure|1\s*atm|101[.,]325\s*kpa)\b",sentence,re.I): conditions.append("standard_atmosphere")
        if re.search(r"\b(?:in vacuum|vacuum)\b",sentence,re.I): context["reference_frame"]="vacuum"
        if conditions: context["measurement_scope"]="standard_atmosphere"
        output.append(AssertionRecord(id=stable_identifier("worldgraph.measurement_assertion",source.content_hash,locator,canonical_subject,canonical_property,value,unit),subject=subject,predicate=predicate,object_value=float(value.replace(",",".")),unit=unit,domain=domain,uncertainty=0.45,epistemic_status="asserted_in_source",canonical_subject_candidate=canonical_subject,source_excerpt=excerpt,location={"source_id":source.id,"locator":locator},context=context,conditions=conditions,provenance_ids=[source.id]))
    return output


def align_concepts(left: dict, right: dict) -> dict:
    left_definition=_norm(left.get("definition")); right_definition=_norm(right.get("definition"))
    left_label=canonical_candidate(left.get("label"),_SUBJECT_ALIASES)
    right_label=canonical_candidate(right.get("label"),_SUBJECT_ALIASES)
    left_context=left.get("context") or {}; right_context=right.get("context") or {}
    left_properties=set(map(_norm,left.get("properties",left_context.get("properties",[])) or [])); right_properties=set(map(_norm,right.get("properties",right_context.get("properties",[])) or []))
    left_relations=set(map(_norm,left.get("relations",left_context.get("relations",[])) or [])); right_relations=set(map(_norm,right.get("relations",right_context.get("relations",[])) or []))
    left_conditions=set(map(_norm,left.get("conditions",left_context.get("conditions",[])) or [])); right_conditions=set(map(_norm,right.get("conditions",right_context.get("conditions",[])) or []))
    provenance=list(dict.fromkeys([*left.get("provenance_ids",[]),*right.get("provenance_ids",[])]))
    shared_structure=sorted((left_properties&right_properties)|(left_relations&right_relations))
    left_terms=set(left_definition.split()); right_terms=set(right_definition.split()); definition_score=len(left_terms&right_terms)/len(left_terms|right_terms) if left_terms and right_terms else 0.0
    explicit_parent=(right.get("id") in left_context.get("broader_concept_ids",[]) or left.get("id") in right_context.get("broader_concept_ids",[]))
    enough=bool(left.get("domain") not in {None,"","unknown"} and right.get("domain") not in {None,"","unknown"} and left_definition and right_definition and provenance)
    if not enough:
        decision="INSUFFICIENT_EVIDENCE"
    elif explicit_parent:
        decision="HIERARCHICAL_RELATION_CANDIDATE"
    elif left.get("domain")==right.get("domain") and left_label==right_label and left_definition==right_definition and left_properties==right_properties and left_relations==right_relations and left_conditions==right_conditions and bool(shared_structure):
        decision="EQUIVALENCE_CANDIDATE"
    elif left.get("domain")==right.get("domain") and definition_score>=0.3 and bool(shared_structure):
        decision="PARTIAL_CORRESPONDENCE"
    elif left.get("domain")!=right.get("domain") and definition_score>=0.3 and bool(shared_structure):
        decision="ANALOGY_CANDIDATE"
    else:
        decision="NOT_COMPARABLE"
    return {"decision":decision,"left_id":left.get("id"),"right_id":right.get("id"),"left_domain":left.get("domain"),"right_domain":right.get("domain"),"definition_overlap":round(definition_score,4),"shared_properties":sorted(left_properties&right_properties),"shared_relations":sorted(left_relations&right_relations),"shared_conditions":sorted(left_conditions&right_conditions),"shared_structure":shared_structure,"context_compatibility":left_context.get("meaning_scope")==right_context.get("meaning_scope") if left_context.get("meaning_scope") and right_context.get("meaning_scope") else "unassessed","identity_asserted":False,"automatic_merge":False,"provenance_ids":provenance,"evidence_ids":list(dict.fromkeys([*left.get("evidence_ids",[]),*right.get("evidence_ids",[])])),"limitations":["Alignment requires contextual definitions, domain, structured properties or relations, and provenance; lexical similarity alone cannot establish identity."]}
