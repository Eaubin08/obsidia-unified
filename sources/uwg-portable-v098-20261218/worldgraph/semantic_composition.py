"""Bounded deterministic language-to-proposition composition for UWG.

This is a finite-coverage parser. It emits source-attributed candidates only,
keeps unresolved sentences unresolved, and never claims general understanding.
It uses Python's AST parser only to build safe mathematical syntax trees; it
never evaluates expressions.
"""
from __future__ import annotations

import ast
import hashlib
import re
import unicodedata
from collections import Counter
from typing import Any

from .contracts import (
    AssertionRecord, CapabilityDescriptor, ConceptRecord, EtymologicalKnowledge,
    EvidenceRecord, KnowledgeSummary, LinguisticAnalysis, MathematicalExpression,
    ProceduralKnowledge, RelationRecord, SemanticProposition, stable_identifier, utc_now,
)

_RELATIONS = [
    ("is defined as", "is_defined_as", "definition"), ("are defined as", "is_defined_as", "definition"),
    ("is defined by", "is_defined_by", "definition"), ("are defined by", "is_defined_by", "definition"),
    ("est définie comme", "is_defined_as", "definition"), ("est défini comme", "is_defined_as", "definition"),
    ("sont définis comme", "is_defined_as", "definition"), ("sont définies comme", "is_defined_as", "definition"),
    ("is characterized by", "is_characterized_by", "property"), ("are characterized by", "is_characterized_by", "property"),
    ("is characterised by", "is_characterized_by", "property"), ("are characterised by", "is_characterized_by", "property"),
    ("est caractérisé par", "is_characterized_by", "property"), ("est caractérisée par", "is_characterized_by", "property"),
    ("is measured in", "measured_in", "unit"), ("are measured in", "measured_in", "unit"),
    ("is expressed in", "expressed_in", "unit"), ("are expressed in", "expressed_in", "unit"),
    ("has units of", "has_unit", "unit"), ("have units of", "has_unit", "unit"),
    ("is proportional to", "proportional_to", "quantitative"), ("are proportional to", "proportional_to", "quantitative"),
    ("is inversely proportional to", "inversely_proportional_to", "quantitative"),
    ("directly proportional to", "proportional_to", "quantitative"),
    ("increases with", "increases_with", "quantitative"), ("increased with", "increases_with", "quantitative"),
    ("decreases with", "decreases_with", "quantitative"), ("varies with", "varies_with", "quantitative"),
    ("depends on", "depends_on", "dependence"), ("depend on", "depends_on", "dependence"),
    ("dépend de", "depends_on", "dependence"), ("dépendent de", "depends_on", "dependence"),
    ("is caused by", "caused_by", "causal_candidate"), ("are caused by", "caused_by", "causal_candidate"),
    ("causes", "causes", "causal_candidate"), ("cause", "causes", "causal_candidate"),
    ("produces", "produces", "causal_candidate"), ("produit", "produces", "causal_candidate"),
    ("leads to", "leads_to", "causal_candidate"), ("results in", "results_in", "causal_candidate"),
    ("characterizes", "characterizes", "property"), ("characterise", "characterizes", "property"),
    ("characterize", "characterizes", "property"), ("caractérise", "characterizes", "property"),
    ("caractérisent", "characterizes", "property"),
    ("consists of", "consists_of", "composition"), ("is composed of", "composed_of", "composition"),
    ("consiste en", "consists_of", "composition"), ("contains", "contains", "composition"),
    ("contain", "contains", "composition"), ("contient", "contains", "composition"),
    ("comprises", "comprises", "composition"), ("comprend", "comprises", "composition"),
    ("is a type of", "is_a_type_of", "hierarchical"), ("is a kind of", "is_a_type_of", "hierarchical"),
    ("is a", "is_a", "definition"), ("is an", "is_a", "definition"), ("are a", "is_a", "definition"),
    ("est une", "is_a", "definition"), ("est un", "is_a", "definition"), ("sont des", "is_a", "definition"),
    ("means", "means", "definition"), ("denotes", "denotes", "definition"), ("refers to", "refers_to", "definition"),
    ("signifie", "means", "definition"), ("désigne", "denotes", "definition"), ("correspond à", "corresponds_to", "descriptive"),
    ("flows through", "flows_through", "functional"), ("flows through", "flows_through", "functional"),
    ("acts on", "acts_on", "functional"), ("acts upon", "acts_on", "functional"),
    ("exhibits", "exhibits", "descriptive"), ("exhibit", "exhibits", "descriptive"),
    ("présente", "exhibits", "descriptive"), ("présentent", "exhibits", "descriptive"),
]
_RELATIONS.sort(key=lambda item: len(item[0]), reverse=True)
_MATH = re.compile(r"(?<![\w=])([A-Za-zα-ωΑ-Ω][A-Za-z0-9_{}^]*\s*=\s*[^;\n.!?]{1,120})")
_STEP = re.compile(r"^\s*(\d{1,2})[.)]\s+(.{5,500})$")
_ETYMOLOGY = re.compile(r"\b(?:the\s+)?(?:word|term|name)\s+(?P<term>[\w-]{2,70})\s+(?:derives from|is derived from|comes from)\s+(?P<origin>[^.;\n]{2,120})", re.I)
_ARTICLES = {"a", "an", "the", "le", "la", "les", "un", "une", "des", "du", "de l'", "de la", "de"}
_QUANTIFIERS = {
    "all": "all", "every": "all", "each": "all", "tous": "all", "toutes": "all", "chaque": "all",
    "some": "some", "certaines": "some", "certains": "some", "many": "many", "most": "most",
    "no": "none", "none": "none", "aucun": "none", "aucune": "none",
}
_MODALS = {"may": "possible", "might": "possible", "could": "possible", "can": "possible", "must": "necessary", "shall": "necessary", "doit": "necessary", "peut": "possible", "peuvent": "possible"}
_SIMPLE_PRONOUNS = {"it", "this", "that", "they", "them", "il", "elle", "ils", "elles", "cela", "ceci", "ça", "cette propriété", "ce phénomène"}
_CONDITION = re.compile(r"^\s*(?:if|when|whenever|si|lorsque|quand)\s+(.+?)(?:,\s*|\s+then\s+|\s+alors\s+)(.+)$", re.I)
_PREFIX_CONDITION = re.compile(r"^\s*(?:under|at|in|dans|sous|à|lors de)\s+(.{3,140})$", re.I)


def _fold_map(text: str) -> tuple[str, list[int]]:
    folded=[]; mapping=[]
    for index, char in enumerate(text):
        value=unicodedata.normalize("NFKD", char.casefold())
        for item in value:
            if not unicodedata.combining(item):
                folded.append(item); mapping.append(index)
    return "".join(folded), mapping


def _split_sentences(text: str) -> list[dict[str, Any]]:
    result=[]
    for line_number, raw_line in enumerate(text.splitlines(),1):
        line=raw_line.strip()
        if not line or line.startswith(("#", "```", "|---", "<", "![")):
            continue
        if line.startswith("|") and line.count("|")>1:
            continue
        offset=0
        for match in re.finditer(r"[^.!?\n]+(?:[.!?]+|$)",line):
            value=match.group(0).strip(" \t-*")
            if len(value)<4 or len(value)>1200:
                continue
            folded=_fold_map(value)[0]
            if "\ufffd" in value or value.count("(")!=value.count(")") or value.count("[")!=value.count("]"):
                continue
            if re.search(r"\b([A-Za-z])\s+\1\b",value) or "https://" in value.casefold() or "http://" in value.casefold() or "safely connected to the" in folded or "this page uses cookies" in folded:
                continue
            if any(marker in folded for marker in ("creative commons", "copyright", "this book uses", "license agreement")):
                continue
            result.append({"text":value,"line":line_number,"ordinal":len(result)+1})
    return result


def _clean_phrase(value: str) -> str:
    value=re.sub(r"\s+"," ",value.strip(" \t,;:.!?()[]{}"))
    value=re.sub(r"^(?:and|or|et|ou)\s+", "", value, flags=re.I)
    value=re.sub(r"\s+(?:also|too|likewise)$", "", value, flags=re.I)
    value=re.sub(r"^(?:first|second|third|finally),\s+", "", value, flags=re.I)
    value=re.sub(r"^(?:notice that|note:|thus,?|it follows from these definitions that)\s+", "", value, flags=re.I)
    return value


def _find_relation(sentence: str) -> tuple[int,int,str,str,str] | None:
    folded,mapping=_fold_map(sentence)
    for surface, canonical, relation_type in _RELATIONS:
        needle=_fold_map(surface)[0]
        match=re.search(r"(?<!\w)"+re.escape(needle)+r"(?!\w)",folded)
        if not match or not mapping:
            continue
        start=mapping[match.start()]
        end=mapping[match.end()-1]+1
        left=_clean_phrase(sentence[:start]); right=_clean_phrase(sentence[end:])
        if left and right and len(left)<=280 and len(right)<=500:
            return start,end,canonical,relation_type,surface
    return None


def _strip_subject_operators(left: str, right: str, surface: str, language: str) -> tuple[str,str,dict[str,Any]]:
    metadata={"modality":"asserted","polarity":"positive","quantifier":"unspecified","scope_status":"resolved_for_pattern"}
    left=_clean_phrase(left); right=_clean_phrase(right)
    # Quantifier scope is retained; universal-negative wording is deliberately unresolved.
    words=left.split()
    if words and words[0].casefold() in _QUANTIFIERS:
        metadata["quantifier"]=_QUANTIFIERS[words[0].casefold()]
        left=" ".join(words[1:])
    folded_left,_=_fold_map(left)
    for aux, modality in sorted(_MODALS.items(),key=lambda x:len(x[0]),reverse=True):
        folded_aux=_fold_map(aux)[0]
        if folded_left.endswith(" "+folded_aux):
            left=left[:-(len(aux)+1)].strip(); metadata["modality"]=modality; break
    negated=False
    neg_words=("does not ","do not ","did not ","doesn't ","don't ","didn't ","ne ","n' ")
    folded_left,_=_fold_map(left)
    for neg in neg_words:
        folded_neg=_fold_map(neg.strip())[0]
        match=re.search(r"\s+"+re.escape(folded_neg)+r"$",folded_left)
        if match:
            left=left[:match.start()].strip(); negated=True; break
    folded_right,_=_fold_map(right)
    folded_left,_=_fold_map(left)
    if folded_right.startswith("not "):
        auxiliary=re.search(r"\s+(do|does|did)$",folded_left)
        if auxiliary:
            left=left[:auxiliary.start()].strip(); negated=True
    for neg in ("not ","never ","pas ","jamais "):
        folded_neg=_fold_map(neg.strip())[0]
        if folded_right.startswith(folded_neg+" "):
            right=right[len(neg):].strip(); negated=True; break
    if negated:
        if metadata["quantifier"]=="all":
            metadata["polarity"]="unknown"; metadata["scope_status"]="unresolved_universal_negation"
        else:
            metadata["polarity"]="negative"
    if re.match(r"^(?:not all|not every|pas tous|pas toutes)\b",folded_left):
        metadata["quantifier"]="not_all"; metadata["polarity"]="unknown"; metadata["scope_status"]="unresolved_quantifier_scope"
        left=re.sub(r"^(?:not all|not every|pas tous|pas toutes)\s+","",left,flags=re.I)
    if metadata["quantifier"]=="none": metadata["polarity"]="negative"
    if left.casefold() in _SIMPLE_PRONOUNS or _fold_map(left)[0] in {_fold_map(x)[0] for x in _SIMPLE_PRONOUNS} or re.match(r"^(?:this|that|these|those|it|they|he|she|ceci|cela|cette|ces|il|elle|ils|elles)\b",left,re.I):
        metadata["reference_status"]="unresolved_pronoun"
        metadata["scope_status"]="unresolved_reference"
    return _clean_phrase(left),_clean_phrase(right),metadata


def _parse_sentence(record: dict[str,Any], domain: str, source_id: str) -> dict[str,Any] | None:
    original=record["text"]
    if original.rstrip().endswith("?"):
        return None
    conditions=[]; sentence=original
    conditional=_CONDITION.match(sentence)
    if conditional:
        conditions.append({"text":_clean_phrase(conditional.group(1)),"kind":"condition_candidate","scope":"whole_main_clause"})
        sentence=_clean_phrase(conditional.group(2))
    # Context-leading experimental phrases are attached as conditions, not absorbed into the subject.
    context_match=_PREFIX_CONDITION.match(sentence)
    if context_match and len(sentence.split())<18:
        return None
    # Split an initial condition or measurement frame only at the first comma.
    initial=re.match(r"^(?:at|under|in|dans|sous|à)\s+([^,]{3,120}),\s*(.+)$",sentence,re.I)
    if initial:
        conditions.append({"text":_clean_phrase(initial.group(1)),"kind":"measurement_context_candidate","scope":"whole_clause"})
        sentence=_clean_phrase(initial.group(2))
    relation=_find_relation(sentence)
    if not relation:
        return None
    start,end,predicate,relation_type,surface=relation
    left,right,operators=_strip_subject_operators(sentence[:start],sentence[end:],surface,"und")
    if not left or not right:
        return None
    if re.match(r"^(?:[a-z]\)\s*|what\b|which\b|who\b|why\b|how\b|where\b|qu\u2019?est-ce\b|comment\b)",left,re.I):
        return None
    if left.count("(")!=left.count(")") or left.count("[")!=left.count("]") or right.count("(")!=right.count(")") or right.count("[")!=right.count("]"):
        return None
    if re.fullmatch(r"\d+",left) or re.match(r"^\d+\s+",left) or re.search(r"\b([A-Za-z])\s+(\d+)\s+\1\s+\2\b",left+" "+right):
        return None
    # A relationship noun phrase that contains an unresolved clause is not silently flattened.
    unresolved_reference=operators.get("reference_status")=="unresolved_pronoun"
    if operators["scope_status"]=="unresolved_universal_negation" and operators["polarity"]=="unknown":
        parse_status="unresolved_scope"
    elif unresolved_reference:
        parse_status="partially_resolved"
    elif predicate=="is_a" and re.search(r"\b(?:and|et)\s+(?:is|are|has|have|est|sont|a|ont)\b",right,re.I):
        # A finite pattern must not absorb a second coordinated clause into a
        # definition ("X is a gas and is stored ..."). Keep the candidate for
        # inspection but exclude it from fluent summary realization.
        parse_status="partially_resolved"
    else:
        parse_status="candidate"
    language="fr" if any(ch in "àâçéèêëîïôùûüÿœ" for ch in unicodedata.normalize("NFC",original.casefold())) or re.search(r"\b(?:est|sont|dans|avec|pour|une|des|qui|que|par|fluide|viscosité)\b",original.casefold()) else "en"
    # Retain exact surface scope and identifiers, but never persist the full source sentence.
    digest=hashlib.sha256(original.encode("utf-8")).hexdigest()
    qualifiers={"surface_relation":surface,"source_clause_length":len(original),"scope_status":operators["scope_status"],"reference_status":operators.get("reference_status","not_applicable")}
    modal_match=re.search(r"\b(may|might|could|can|must|should|peut|peuvent|doit)\b",original,re.I)
    if modal_match: qualifiers["modal_surface"]=modal_match.group(0)
    quantifier=operators["quantifier"]
    if quantifier=="unspecified":
        first=_fold_map(left)[0].split(" ",1)[0]
        quantifier=_QUANTIFIERS.get(first,"unspecified")
    # Currency/unit/range terms are carried as qualifiers; no conversion is implied.
    units=re.findall(r"\b(?:Pa\s*[·.]?\s*s|pascal[- ]seconds?|m\s*/\s*s|m²\s*/\s*s|kg\s*/\s*m³|kelvin|°C|K)\b",original,re.I)
    if units: qualifiers["unit_mentions"]=list(dict.fromkeys(units))
    year=re.search(r"\b(?:1[0-9]{3}|20[0-9]{2})\b",original)
    temporal={"surface_year":year.group(0)} if year else {}
    return {"subject":left,"predicate":predicate,"object":right,"relation_type":relation_type,"polarity":operators["polarity"],"modality":operators["modality"],"quantifier":quantifier,"conditions":conditions,"qualifiers":qualifiers,"temporal":temporal,"domain":domain,"language":language,"source_id":source_id,"source_locator":f"line:{record['line']}:sentence:{record['ordinal']}","source_sentence_sha256":digest,"parse_status":parse_status,"surface_relation":surface,"source_sentence":original}


def _realize(prop: dict[str,Any]) -> str:
    subject=prop["subject"].strip(); obj=str(prop.get("object_value",prop.get("object",""))).strip(); pred=prop["predicate"]
    if prop.get("language")=="fr":
        french={"is_defined_as":f"{subject} est défini comme {obj}.","is_a":f"{subject} est {obj}.","characterizes":f"{subject} caractérise {obj}.","is_characterized_by":f"{subject} est caractérisé par {obj}.","depends_on":f"{subject} dépend de {obj}.","measured_in":f"{subject} est mesuré en {obj}.","expressed_in":f"{subject} s'exprime en {obj}.","has_unit":f"La source donne {obj} comme unité de {subject}.","increases_with":f"La source relie l'augmentation de {subject} à {obj}.","decreases_with":f"La source relie la diminution de {subject} à {obj}.","consists_of":f"{subject} consiste en {obj}.","contains":f"{subject} contient {obj}.","comprises":f"{subject} comprend {obj}.","is_a_type_of":f"{subject} est un type de {obj}.","means":f"Dans cette source, {subject} signifie {obj}.","denotes":f"Dans cette source, {subject} désigne {obj}.","corresponds_to":f"La source établit une correspondance entre {subject} et {obj}.","exhibits":f"{subject} présente {obj}.","is":f"La source décrit {subject} comme {obj}."}
        if pred in french:
            text=french[pred]
        else:
            text=f"La source rapporte la relation {subject} — {pred.replace('_',' ')} — {obj}."
        if prop.get("parse_status")=="unresolved_scope":
            text=f"La portée de la négation concernant {subject} reste indéterminée dans la source."
        elif prop.get("polarity")=="negative":
            text=f"La source nie la relation entre {subject} et {obj} ({pred.replace('_',' ')})."
        if prop.get("modality") in {"possible","permitted","necessary"}:
            modal={"possible":"possible","permitted":"possible","necessary":"nécessaire"}[prop["modality"]]
            text=f"La source présente comme {modal} la relation entre {subject} et {obj} ({pred.replace('_',' ')})."
        conditions=[item.get("text","") if isinstance(item,dict) else str(item) for item in prop.get("conditions",[]) if (item.get("text") if isinstance(item,dict) else item)]
        if conditions: text=f"Sous la condition {', '.join(conditions)}, {text[0].lower()+text[1:]}"
        if prop.get("quantifier") not in {"unspecified","some"} and prop.get("parse_status")!="unresolved_scope":
            text=f"Quantificateur ({prop['quantifier']}) : {text}"
        return text
    if prop.get("parse_status")=="unresolved_scope":
        text=f"The source uses a negative quantifier for {subject}, but its scope does not establish whether the statement applies to every member."
    elif pred=="is_defined_as":
        text=f"{subject} is defined as {obj}."
    elif pred=="is_a":
        if obj.casefold().startswith("one of "):
            text=f"{subject} is {obj}."
        elif re.match(r"^\d", obj):
            text=f"The source reports {subject} at {obj}."
        else:
            text=f"{subject} is {obj if obj.casefold().startswith(('a ','an ','the ','un ','une ','des ')) else 'a '+obj}."
    elif pred=="characterizes":
        text=f"{subject} characterizes {obj}."
    elif pred=="is_characterized_by":
        text=f"{subject} is characterized by {obj}."
    elif pred=="depends_on":
        obj=re.sub(r"\s+(water (?:quality|quantity|timing))$",r" (\1)",obj,flags=re.I)
        text=f"{subject} depends on {obj}."
    elif pred=="measured_in":
        text=f"{subject} is measured in {obj}."
    elif pred=="expressed_in":
        text=f"{subject} is expressed in {obj}."
    elif pred=="has_unit":
        text=f"The source gives {obj} as a unit for {subject}."
    elif pred=="increases_with":
        text=f"The source relates an increase in {subject} to {obj}."
    elif pred=="decreases_with":
        text=f"The source relates a decrease in {subject} to {obj}."
    elif pred=="proportional_to":
        text=f"The source states that {subject} is proportional to {obj}."
    elif pred=="inversely_proportional_to":
        text=f"The source states that {subject} is inversely proportional to {obj}."
    elif pred in {"causes","caused_by","produces","leads_to","results_in"}:
        source_subject=subject[:1].lower()+subject[1:]
        if pred=="caused_by":
            text=f"The source states that {obj} causes {source_subject}."
        else:
            text=f"The source states that {source_subject} {pred.replace('_',' ')} {obj}."
    elif pred=="consists_of": text=f"{subject} consists of {obj}."
    elif pred=="contains": text=f"{subject} contains {obj}."
    elif pred=="comprises": text=f"{subject} comprises {obj}."
    elif pred=="is_a_type_of": text=f"{subject} is a type of {obj}."
    elif pred in {"means","denotes","refers_to"}: text=f"In this source, {subject} {pred.replace('_',' ')} {obj}."
    elif pred=="corresponds_to": text=f"The source relates {subject} to {obj} as a correspondence."
    elif pred=="exhibits": text=f"{subject} exhibits {obj}."
    elif pred=="flows_through": text=f"The source describes {subject} flowing through {obj}."
    elif pred=="acts_on": text=f"The source describes {subject} acting on {obj}."
    elif pred=="start_as": text=f"{subject} starts as {obj}."
    elif pred=="exist_in": text=f"{subject} exists in {obj}."
    elif pred=="play":
        complement=next((str(a.get("text", "")) for a in prop.get("qualifiers", {}).get("arguments", []) if isinstance(a,dict) and a.get("dependency")=="prep"), "")
        plural=subject.casefold().split()[-1].endswith("s") and not subject.casefold().split()[-1].endswith(("ss","us","is"))
        text=f"{subject} {'play' if plural else 'plays'} {obj}" + (f" in {complement.removeprefix('in ')}" if complement else "") + "."
    elif pred=="provide":
        plural=subject.casefold().split()[-1].endswith("s") and not subject.casefold().split()[-1].endswith(("ss","us","is"))
        text=f"{subject} {'provide' if plural else 'provides'} {obj}."
    elif pred=="show": text=f"{subject} shows {obj}."
    elif pred=="has": text=f"{subject} has {obj}."
    elif pred=="includes": text=f"{subject} includes {obj}."
    elif pred=="be_than":
        comparison=next((str(a.get("text", "")) for a in prop.get("qualifiers", {}).get("arguments", []) if isinstance(a,dict) and a.get("dependency")=="acomp"), "")
        if not comparison:
            comparison=next((str(x.get("text", "")) for x in prop.get("qualifiers", {}).get("parser_qualifiers", []) if isinstance(x,dict) and str(x.get("text", "")).casefold().startswith(("greater", "less", "higher", "lower"))), "")
        if comparison and obj.casefold().startswith("than"):
            text=f"The source compares {subject.casefold()}: {comparison} {obj}."
        else:
            text=f"The source gives an incomplete comparison for {subject}: {obj}."
    elif pred=="is": text=f"The source identifies {subject} with the description {obj}."
    elif pred in {"affect", "impact", "store", "store_in", "move", "mix", "drive", "carry", "rely_on", "redirect", "build", "drain", "use", "form_by"}:
        last=subject.casefold().split()[-1]
        plural=last.endswith("s") and not last.endswith(("ss","us","is"))
        forms={"affect":("affect","affects"),"impact":("impact","impacts"),"store":("store","stores"),"store_in":("are stored in","is stored in"),
               "move":("move","moves"),"mix":("mix","mixes"),"drive":("drive","drives"),"carry":("carry","carries"),
               "rely_on":("rely on","relies on"),"redirect":("redirect","redirects"),"build":("build","builds"),"drain":("drain","drains"),
               "use":("use","uses"),"form_by":("form by","forms by")}
        text=f"{subject} {forms[pred][0 if plural else 1]} {obj}."
    elif pred=="change":
        last=subject.casefold().split()[-1]
        plural=last.endswith("s") and not last.endswith(("ss","us","is"))
        text=f"{subject} {'change' if plural else 'changes'} {obj}."
    elif pred in {"store_as", "evaporate_into", "contaminate", "flow_on", "be_on", "be_from", "end_in"}:
        last=subject.casefold().split()[-1]
        plural=last.endswith("s") and not last.endswith(("ss","us","is"))
        if pred=="store_as": verb="are stored as" if plural else "is stored as"
        elif pred=="evaporate_into": verb="evaporate into" if plural else "evaporates into"
        elif pred=="contaminate": verb="contaminate" if plural else "contaminates"
        elif pred=="flow_on": verb="flow on" if plural else "flows on"
        elif pred=="be_on": verb="are on" if plural else "is on"
        elif pred=="end_in": verb="end up in" if plural else "ends up in"
        else: verb="are from" if plural else "is from"
        text=f"{subject} {verb} {obj}."
    elif pred in {"is_a", "be"}:
        text=f"{subject} is {obj}."
    else:
        surface=str(prop.get("context",{}).get("surface_predicate") or prop.get("qualifiers",{}).get("predicate_surface") or pred.replace("_"," ")).strip()
        source_subject=subject[:1].lower()+subject[1:]
        text=f"The source states that {source_subject} {surface} {obj}."
    if prop.get("polarity")=="negative" and prop.get("parse_status")!="unresolved_scope":
        text=f"The source negates the relation between {subject} and {obj} ({pred.replace('_',' ')})."
    if prop.get("modality") in {"possible","permitted","necessary"}:
        modal={"possible":"may","permitted":"can","necessary":"must"}[prop["modality"]]
        if prop.get("modality")=="possible" and pred in {"causes","cause"}:
            text=f"The source says that {subject[:1].lower()+subject[1:]} may cause {obj}."
        elif prop.get("modality")=="possible" and pred=="change":
            text=f"The source says that {subject[:1].lower()+subject[1:]} may change {obj}."
        elif prop.get("modality")=="possible" and pred=="contains":
            text=f"The source reports that {subject} may contain {obj}."
        elif prop.get("modality")=="possible" and pred=="end_in":
            text=f"According to the source, {subject[:1].lower()+subject[1:]} may end up in {obj}."
        elif prop.get("modality")=="possible" and pred in {"affect", "enter", "contaminate", "introduce", "end_in", "place_in"}:
            surface=str(prop.get("context",{}).get("surface_predicate") or prop.get("qualifiers",{}).get("predicate_surface") or pred.replace("_"," ")).strip()
            text=f"According to the source, {subject[:1].lower()+subject[1:]} may {surface} {obj}."
        else:
            text=f"The source marks this relation as modal ({modal}): {subject} — {pred.replace('_',' ')} → {obj}."
    conditions=[item.get("text","") if isinstance(item,dict) else str(item) for item in prop.get("conditions",[]) if (item.get("text") if isinstance(item,dict) else item)]
    if conditions: text=f"Under {', '.join(conditions)}, {text[0].lower()+text[1:]}"
    if prop.get("quantifier") not in {"unspecified","some"} and prop.get("parse_status")!="unresolved_scope":
        text=f"Quantifier scope ({prop['quantifier']}): {text}"
    if text:
        text=text[0].upper()+text[1:]
    return text


def _math_tree(node: ast.AST) -> dict[str,Any]:
    if isinstance(node,ast.Name): return {"type":"variable","name":node.id}
    if isinstance(node,ast.Constant) and isinstance(node.value,(int,float)): return {"type":"number","value":node.value}
    if isinstance(node,ast.UnaryOp) and isinstance(node.op,(ast.USub,ast.UAdd)):
        return {"type":"unary","operator":"-" if isinstance(node.op,ast.USub) else "+","operand":_math_tree(node.operand)}
    if isinstance(node,ast.BinOp) and isinstance(node.op,(ast.Add,ast.Sub,ast.Mult,ast.Div,ast.Pow)):
        operators={ast.Add:"+",ast.Sub:"-",ast.Mult:"*",ast.Div:"/",ast.Pow:"^"}
        return {"type":"binary","operator":operators[type(node.op)],"left":_math_tree(node.left),"right":_math_tree(node.right)}
    if isinstance(node,ast.Expression): return _math_tree(node.body)
    raise ValueError("unsupported mathematical syntax")


def _parse_equation(value: str) -> tuple[list[str],dict[str,Any]]:
    if "=" not in value: return [],{}
    lhs,rhs=(part.strip() for part in value.split("=",1))
    expression=rhs.replace("^","**")
    try:
        tree=ast.parse(expression,mode="eval")
        parsed=_math_tree(tree)
        variables=sorted(set(re.findall(r"\b[A-Za-z][A-Za-z0-9_]*\b",value)))
        return variables,{"type":"equation","left":{"type":"variable","name":lhs},"right":parsed,"parser":"restricted_python_ast_no_evaluation"}
    except (SyntaxError,ValueError):
        return sorted(set(re.findall(r"\b[A-Za-z][A-Za-z0-9_]*\b",value))),{"type":"unparsed_expression","reason":"outside restricted arithmetic grammar"}


def _concept(ctx, source_id: str, label: str, domain: str, definition: str="") -> ConceptRecord:
    cleaned=_clean_phrase(label)
    cid=stable_identifier("worldgraph.v015.source_context_concept",source_id,domain,cleaned.casefold())
    old=ctx.store.get_node(cid)
    if old:
        return ConceptRecord(**old)
    record=ConceptRecord(id=cid,label=cleaned,definition=definition[:700],domain=domain,uncertainty=0.45,epistemic_status="asserted_in_source",meaning_scope=f"source_context:{source_id}",context={"identity_resolution":"source_scoped_candidate","automatic_cross_source_merge":False},provenance_ids=[source_id])
    ctx.store.put_node(record,"concept")
    return record


def analyze_text(text: str, domain: str="unknown", source_id: str="") -> dict[str,Any]:
    records=_split_sentences(text)
    parsed=[]
    for row in records:
        candidate=_parse_sentence(row,domain,source_id)
        if candidate:
            parsed.append(candidate)
    return {"status":"complete_for_supported_patterns" if records and len(parsed)==len(records) else "partial" if parsed else "unresolved","sentence_count":len(records),"proposition_candidates":parsed,"unresolved_sentences":[{"text":row["text"],"locator":f"line:{row['line']}:sentence:{row['ordinal']}","reason":"no supported subject-relation-object pattern resolved"} for row in records if not any(item["source_locator"]==f"line:{row['line']}:sentence:{row['ordinal']}" for item in parsed)],"language":"fr" if any(item["language"]=="fr" for item in parsed) else "en" if parsed else "und","limitations":["Finite deterministic pattern coverage; not a general grammar or semantic parser.","Causal predicates remain source-attributed candidates, not verified causes.","Pronoun/reference ambiguity and unsupported clause structures remain unresolved."]}


def install_semantic_composition(engine,registry):
    def language_analyze(ctx,payload):
        text=str(payload.get("text","")); domain=str(payload.get("domain","unknown")); source_id=str(payload.get("source_id",""))
        legacy=analyze_text(text,domain,source_id)
        from .linguistic_engine import parse_document
        deep=parse_document(text,domain,source_id,str(payload.get("language","")))
        from .donor_linguistic_adapter import analyze_with_donor
        native=analyze_with_donor(text,deep,source_id=source_id,domain=domain,language=deep.get("language",legacy.get("language","und")))
        deep["donor_analysis"]=native
        from .donor_linguistic_adapter import merge_proposition_candidates
        legacy_candidates=merge_proposition_candidates(list(legacy.get("proposition_candidates",[])),native.get("proposition_candidates",[]))
        legacy["proposition_candidates"]=legacy_candidates
        legacy["linguistic_parse"]=deep
        legacy["status"]="partial" if deep.get("status") in {"fallback","partial"} or native.get("limitations") else "complete_for_supported_patterns" if legacy_candidates else "unresolved"
        legacy["limitations"]=[*legacy.get("limitations",[]),*deep.get("limitations",[]),*native.get("limitations",[])]
        legacy["parser_comparison"]={"spacy_clause_count":len(deep.get("clauses",[])),"donor_frame_count":len(native.get("frames",[])),"candidate_count":len(legacy_candidates),"disagreements":native.get("parse_disagreements",[])}
        return legacy

    def realize(ctx,payload):
        proposition=payload.get("proposition")
        if not isinstance(proposition,dict):
            pid=str(payload.get("proposition_id","")); proposition=ctx.store.get_node(pid)
        if not proposition or (payload.get("proposition_id") and ctx.store.node_kind(payload.get("proposition_id"))!="semantic_proposition"):
            raise ValueError("realization requires a semantic proposition or persisted proposition id")
        return {"text":_realize(proposition),"proposition_id":proposition.get("id",""),"source_ids":[proposition.get("source_id")] if proposition.get("source_id") else [],"epistemic_status":proposition.get("epistemic_status","candidate"),"reconstructed_from_fields":True}

    def compose_summary(ctx,payload):
        source_id=str(payload.get("source_id","")); input_ids=list(dict.fromkeys(payload.get("proposition_ids",[])))
        if not source_id or ctx.store.node_kind(source_id)!="source":
            raise ValueError("semantic summary composition requires a persisted source record")
        if not input_ids: return {"status":"partial","summary_id":"","proposition_ids":[],"content":"","limitations":["No semantic propositions were resolved; lexical terms are not substituted for a meaning summary."]}
        propositions=[]
        for pid in input_ids:
            if ctx.store.node_kind(pid)!="semantic_proposition": raise ValueError(f"Not a semantic proposition: {pid}")
            prop=ctx.store.get_node(pid)
            if prop.get("source_id")!=source_id: raise ValueError("summary propositions must share the selected source context")
            if prop.get("parse_status") in {"candidate","unresolved_scope"}:
                propositions.append(prop)
        if not propositions:
            return {"status":"partial","summary_id":"","proposition_ids":input_ids,"content":"","limitations":["Persisted propositions are unresolved or context-dependent; no fluent summary is emitted for them."]}
        ids=[item["id"] for item in propositions]
        prose=list(dict.fromkeys(_realize(item) for item in propositions))
        content=" ".join(prose)
        summary_id=stable_identifier("worldgraph.v015.semantic_summary",source_id,*sorted(ids))
        evidence_ids=list(dict.fromkeys(eid for item in propositions for eid in item.get("context",{}).get("evidence_ids",[])))
        claims=[]
        for text in prose:
            matched=[p for p in propositions if _realize(p)==text]
            claims.append({"text":text,"proposition_ids":[p["id"] for p in matched],"evidence_ids":list(dict.fromkeys(eid for p in matched for eid in p.get("context",{}).get("evidence_ids",[]))),"source_ids":[source_id],"epistemic_status":"asserted_in_source"})
        coverage=payload.get("coverage",{})
        summary=KnowledgeSummary(id=summary_id,label=f"Semantic source summary: {payload.get('title','') or source_id}",content=content,domain=str(payload.get("domain","unknown")),epistemic_status="derived_from_source",uncertainty=max((float(item.get("uncertainty",0.45)) for item in propositions),default=0.45),provenance_ids=[source_id],record_type="native_semantic_summary",context={"summary_type":"UWG_semantic_composition","source_id":source_id,"proposition_ids":ids,"input_proposition_ids":input_ids,"claims":claims,"coverage":coverage,"production_method":"deterministic_semantic_realization","not_deep_understanding":True,"finite_grammar_coverage":True,"unsupported_sentences_not_guessed":True,"source_text_persisted":False})
        ctx.store.put_node(summary,"knowledge_summary")
        for proposition in propositions:
            edge=RelationRecord(subject_id=summary_id,object_id=proposition["id"],participants=[summary_id,proposition["id"]],predicate="SUMMARY_COMPOSED_FROM_PROPOSITION",semantic={"content_reconstructed":True},epistemic_status="candidate",uncertainty=proposition.get("uncertainty",0.45),provenance_ids=[source_id],evidence_ids=list(proposition.get("context",{}).get("evidence_ids",[])),context={"version_preserved":True})
            ctx.store.put_edge(edge)
        rep=registry.invoke("native_memory.record",ctx,{"id":stable_identifier("worldgraph.v015.semantic_summary.representation",summary_id),"category":"representation","label":"Composed semantic summary","referenced_ids":[summary_id,*ids],"provenance_ids":[source_id],"epistemic_status":"candidate","context":{"summary_type":"semantic_composition","source_id":source_id},"payload":{"rendered_from_propositions":ids,"source_body_retained":False}})
        fractal=registry.invoke("native_memory.record",ctx,{"id":stable_identifier("worldgraph.v015.semantic_summary.fractal",summary_id),"category":"fractal","label":"Semantic summary granularities","referenced_ids":[summary_id,*ids],"provenance_ids":[source_id],"epistemic_status":"candidate","context":{"source_id":source_id},"payload":{"levels":[{"level":"overview","content":content,"proposition_ids":ids},{"level":"propositions","items":[{"id":x["id"],"subject":x["subject"],"predicate":x["predicate"],"object":x["object_value"],"conditions":x["conditions"]} for x in propositions]}],"mathematical_fractality_claimed":False,"losses":[]}})
        return {"status":"composed","summary":summary.model_dump(),"summary_id":summary_id,"proposition_ids":ids,"evidence_ids":evidence_ids,"native_representation_ids":[rep["id"],fractal["id"]],"content":content,"structured_propositions":propositions,"limitations":["Summary includes only propositions parsed by the documented finite grammar.","All source relations remain attributed assertions; composition does not verify their truth."]}

    def compose(ctx,payload):
        source_id=str(payload.get("source_id","")); source=ctx.store.get_node(source_id)
        if not source or ctx.store.node_kind(source_id)!="source": raise ValueError("semantic composition requires an existing source record in the shared graph")
        text=payload.get("text","")
        if not isinstance(text,str) or not text.strip(): return {"status":"partial","source_id":source_id,"summary_id":"","proposition_ids":[],"limitations":["No content available; metadata is not interpreted as semantic knowledge."]}
        domain=str(payload.get("domain") or source.get("domain") or "unknown")
        # Memory is consulted before interpretation; retrieved meanings remain candidates.
        analysis=registry.invoke("semantics.interpret_with_memory",ctx,{"text":text,"domain":domain,"source_id":source_id})["analysis"]
        deep=analysis.get("linguistic_parse",{})
        learned=registry.invoke("language.learn_compositional_structure",ctx,{"source_id":source_id,"domain":domain,"parse_result":deep}) if deep.get("structures") else {"structures":[]}
        frame_ids=[]
        for frame in deep.get("clauses",[])[:1000]:
            fid=frame["frame_id"]
            ctx.store.put_node({"id":fid,"label":f"Parsed clause: {frame.get('predicate','')}","payload":frame,"context":{"domain":domain,"source_id":source_id,"epistemic_status":"asserted_in_source_candidate","source_body_retained":False}},"linguistic_frame")
            ctx.store.put_edge(RelationRecord(subject_id=source_id,object_id=fid,participants=[source_id,fid],predicate="SOURCE_HAS_PARSED_CLAUSE",semantic={"structure_signature":frame.get("structure_signature"),"parse_model":deep.get("model")},epistemic_status="asserted_in_source",uncertainty=frame.get("uncertainty",0.3),provenance_ids=[source_id],context={"source_locator":frame.get("source_locator"),"statistical_parse_is_candidate":True}))
            frame_ids.append(fid)
        donor_frames=(deep.get("donor_analysis") or {}).get("frames",[])
        for frame in donor_frames[:1000]:
            fid=frame["frame_id"]
            ctx.store.put_node({"id":fid,"label":f"Recovered grammar frame: {frame.get('language','und')}","payload":frame,"context":{"domain":domain,"source_id":source_id,"epistemic_status":"candidate_analysis","donor_origin":"Brody historical grammar","source_body_retained":False,"historical_authority_not_imported":True}},"linguistic_frame")
            ctx.store.put_edge(RelationRecord(subject_id=source_id,object_id=fid,participants=[source_id,fid],predicate="SOURCE_HAS_DONOR_ANALYSIS_FRAME",semantic={"parser":"recovered_native_grammar","unit_count":frame.get("unit_count",0),"status":frame.get("status")},epistemic_status="candidate",uncertainty=0.45,provenance_ids=[source_id],context={"source_locator":frame.get("source_locator"),"truth_effect":False}))
            frame_ids.append(fid)
        proposition_ids=[]; assertion_ids=[]; evidence_ids=[]; equation_ids=[]; method_ids=[]; etymology_ids=[]; reused=[]; unresolved_modalities=[]; unresolved_modal_proposition_ids=[]
        for candidate in analysis["proposition_candidates"][:400]:
            subj=_concept(ctx,source_id,candidate["subject"],domain,candidate["object"] if candidate["relation_type"]=="definition" else "")
            obj=_concept(ctx,source_id,candidate["object"],domain)
            candidate.setdefault("context",{})
            candidate["context"]["activated_concept_ids"]=list(dict.fromkeys([*candidate.get("context",{}).get("activated_concept_ids",[]),subj.id,obj.id]))
            pid=stable_identifier("worldgraph.v015.semantic_proposition",source_id,candidate["source_sentence_sha256"],candidate["subject"].casefold(),candidate["predicate"],candidate["object"].casefold())
            existing=ctx.store.get_node(pid)
            if existing:
                registry.invoke("language.observe_structure",ctx,{"source_id":source_id,"domain":domain,"proposition_id":pid,"candidate":candidate})
                reused.append(pid); proposition_ids.append(pid); continue
            aid=stable_identifier("worldgraph.v015.semantic_assertion",pid)
            eid=stable_identifier("worldgraph.v015.semantic_evidence",pid)
            raw_modality=candidate.get("modality", "unknown")
            allowed_modalities={"asserted", "possible", "necessary", "permitted", "conditional", "unknown"}
            modality_unresolved=not isinstance(raw_modality, str) or raw_modality not in allowed_modalities
            proposition_modality=raw_modality if not modality_unresolved else "unknown"
            proposition_parse_status="partially_resolved" if modality_unresolved else candidate["parse_status"]
            proposition_epistemic_status="candidate" if modality_unresolved else "asserted_in_source"
            uncertainty=max(0.8, float(candidate.get("uncertainty", 0.45))) if modality_unresolved else (0.8 if candidate["parse_status"]!="candidate" else 0.48)
            condition_texts=[item.get("text",str(item)) if isinstance(item,dict) else str(item) for item in candidate["conditions"]]
            parser_origin=candidate.get("context",{}).get("origin_parser","uwg_v015_finite_pattern")
            proposition_context={"surface_predicate":candidate.get("surface_relation") or candidate.get("qualifiers",{}).get("predicate_surface") or candidate["predicate"],"evidence_ids":[eid],"definition_category_candidate":candidate["object"].split(" that ",1)[0] if candidate["relation_type"]=="definition" else "","source_body_retained":False,"active_memory_concept_ids":candidate.get("context",{}).get("activated_concept_ids",[]),"parser_provenance":parser_origin,"reference_status":candidate.get("context",{}).get("reference_status","not_applicable"),"clause_dependency":candidate.get("context",{}).get("clause_dependency","unknown"),"governor_frame_key":candidate.get("context",{}).get("governor_frame_key","")}
            if modality_unresolved:
                proposition_context.update({"unresolved_fields":["modality"],"source_modality_value":raw_modality,"modality_normalization":"preserved_raw_value; canonical modality unknown; no entailment inferred"})
            assertion=AssertionRecord(id=aid,subject=candidate["subject"],predicate=candidate["predicate"],object_value=candidate["object"],context={"domain":domain,"extractor":parser_origin,"semantic_proposition_id":pid,"parse_status":proposition_parse_status,"source_sentence_sha256":candidate["source_sentence_sha256"],"source_modality_value":raw_modality},conditions=condition_texts,domain=domain,uncertainty=uncertainty,epistemic_status="asserted_in_source",provenance_ids=[source_id],evidence_ids=[eid],canonical_subject_candidate=subj.id,source_excerpt="",location={"source_id":source_id,"locator":candidate["source_locator"]})
            evidence=EvidenceRecord(id=eid,claim_id=aid,source_id=source_id,excerpt="",stance="asserted_in_source",locator=candidate["source_locator"],subject=candidate["subject"],predicate=candidate["predicate"],object_value=candidate["object"],context={"source_sentence_sha256":candidate["source_sentence_sha256"],"excerpt_retained":False,"extraction":parser_origin,"source_modality_value":raw_modality})
            proposition=SemanticProposition(id=pid,source_id=source_id,assertion_id=aid,subject=candidate["subject"],predicate=candidate["predicate"],object_value=candidate["object"],relation_type=candidate["relation_type"],polarity=candidate["polarity"],modality=proposition_modality,quantifier=candidate["quantifier"],conditions=condition_texts,qualifiers=candidate["qualifiers"],temporal=candidate["temporal"],domain=domain,language=candidate["language"],source_locator=candidate["source_locator"],source_sentence_sha256=candidate["source_sentence_sha256"],subject_concept_id=subj.id,object_concept_id=obj.id,epistemic_status=proposition_epistemic_status,uncertainty=uncertainty,parse_status=proposition_parse_status,context=proposition_context)
            ctx.store.put_node(assertion,"assertion"); ctx.store.put_node(evidence,"evidence"); ctx.store.put_node(proposition,"semantic_proposition")
            if modality_unresolved:
                unresolved_id=stable_identifier("worldgraph.unresolved_semantic_scope",pid,"modality",str(raw_modality))
                unresolved={"id":unresolved_id,"record_type":"unresolved_semantic_scope_detail","source_id":source_id,"semantic_proposition_id":pid,"unresolved_fields":["modality"],"source_modality_value":raw_modality,"subject":candidate["subject"],"predicate":candidate["predicate"],"object_value":candidate["object"],"polarity":candidate["polarity"],"quantifier":candidate["quantifier"],"conditions":candidate["conditions"],"qualifiers":candidate["qualifiers"],"temporal":candidate["temporal"],"source_locator":candidate["source_locator"],"source_sentence_sha256":candidate["source_sentence_sha256"],"parser_provenance":parser_origin,"epistemic_status":"unresolved_candidate","raw_source_sentence_retained":False,"created_at":utc_now()}
                ctx.store.put_node(unresolved,"unresolved_semantic_candidate")
                ctx.store.put_edge(RelationRecord(subject_id=pid,object_id=unresolved_id,participants=[pid,unresolved_id],predicate="HAS_UNRESOLVED_SCOPE_DETAIL",semantic={"field":"modality","source_value":raw_modality,"canonical_value":"unknown"},epistemic_status="candidate",uncertainty=uncertainty,provenance_ids=[source_id],evidence_ids=[eid],context={"non_entailment_preserved":True,"source_locator":candidate["source_locator"]}))
                unresolved_modalities.append(unresolved_id)
                unresolved_modal_proposition_ids.append(pid)
            assertion_edge=RelationRecord(subject_id=subj.id,object_id=aid,participants=[subj.id,aid],predicate="HAS_SOURCE_ASSERTION",semantic={"proposition_id":pid},epistemic_status="asserted_in_source",uncertainty=uncertainty,provenance_ids=[source_id],evidence_ids=[eid],context={"source_locator":candidate["source_locator"]})
            ctx.store.put_edge(assertion_edge)
            # A source may state a reflexive proposition (or two phrases may
            # resolve to the same source-scoped concept).  Keep that proposition
            # and its evidence, but do not encode a two-participant graph edge
            # with duplicate participant identities: RelationRecord forbids it.
            if subj.id != obj.id:
                proposition_edge=RelationRecord(subject_id=subj.id,object_id=obj.id,participants=[subj.id,obj.id],predicate=candidate["predicate"].upper(),semantic={"semantic_proposition_id":pid,"assertion_id":aid,"relation_type":candidate["relation_type"],"polarity":candidate["polarity"],"modality":proposition_modality,"source_modality_value":raw_modality,"quantifier":candidate["quantifier"],"conditions":candidate["conditions"],"temporal":candidate["temporal"]},epistemic_status=proposition_epistemic_status,uncertainty=uncertainty,provenance_ids=[source_id],evidence_ids=[eid],context={"parse_status":proposition_parse_status,"identity_merge":False,"source_locator":candidate["source_locator"],"unresolved_modality":modality_unresolved})
                ctx.store.put_edge(proposition_edge)
            else:
                ctx.store.save_event("semantics.reflexive_relation_edge_omitted",{"proposition_id":pid,"concept_id":subj.id,"predicate":candidate["predicate"],"source_id":source_id,"reason":"shared participant identity; proposition and evidence retained"})
            ctx.store.put_edge(RelationRecord(subject_id=source_id,object_id=pid,participants=[source_id,pid],predicate="SOURCE_SUPPORTS_PROPOSITION_CANDIDATE",semantic={"source_sentence_sha256":candidate["source_sentence_sha256"]},epistemic_status="asserted_in_source",uncertainty=uncertainty,provenance_ids=[source_id],evidence_ids=[eid],context={"source_locator":candidate["source_locator"]}))
            proposition_ids.append(pid); assertion_ids.append(aid); evidence_ids.append(eid)
            registry.invoke("language.observe_structure",ctx,{"source_id":source_id,"domain":domain,"proposition_id":pid,"candidate":candidate})
        math_variables=[]
        for row in _split_sentences(text):
            match=_MATH.search(row["text"])
            if not match: continue
            expr=re.sub(r"\s+"," ",match.group(1)).strip(); variables,tree=_parse_equation(expr)
            mid=stable_identifier("worldgraph.v015.math_expression",source_id,hashlib.sha256(expr.encode()).hexdigest(),row["line"])
            mathematical=MathematicalExpression(id=mid,source_id=source_id,expression=expr,variables=variables,syntax_tree=tree,assumptions=[],domain=domain,source_locator=f"line:{row['line']}:equation",epistemic_status="asserted_in_source",formal_validation=False,context={"symbolic_execution":False,"units_extracted":False})
            ctx.store.put_node(mathematical,"mathematical_expression"); equation_ids.append(mid); math_variables.extend(variables)
        # Documented numbered operations are structured as non-executable procedures.
        lines=text.splitlines(); active=[]
        for number,line in enumerate(lines,1):
            step=_STEP.match(line)
            if step: active.append({"index":int(step.group(1)),"description":step.group(2).strip(),"source_locator":f"line:{number}"})
            elif active:
                if len(active)>=2:
                    method=ProceduralKnowledge(id=stable_identifier("worldgraph.v015.procedure",source_id,active),source_id=source_id,label=f"Documented procedure at line {number-len(active)}",objective="Not inferred from step numbering alone.",operations=active,preconditions=["Conditions must be recovered and checked in source context."],method_status="METHOD_STRUCTURED",domain=domain,source_locator=active[0]["source_locator"],executable=False,context={"execution_verified":False,"extraction":"consecutive_numbered_steps"})
                    ctx.store.put_node(method,"procedural_knowledge"); method_ids.append(method.id)
                active=[]
        if len(active)>=2:
            method=ProceduralKnowledge(id=stable_identifier("worldgraph.v015.procedure",source_id,active),source_id=source_id,label=f"Documented procedure at line {lines.index(next(x for x in lines if _STEP.match(x)))+1}",objective="Not inferred from step numbering alone.",operations=active,preconditions=["Conditions must be recovered and checked in source context."],method_status="METHOD_STRUCTURED",domain=domain,source_locator=active[0]["source_locator"],executable=False,context={"execution_verified":False,"extraction":"consecutive_numbered_steps"})
            ctx.store.put_node(method,"procedural_knowledge"); method_ids.append(method.id)
        for row in _split_sentences(text):
            if domain.casefold() not in {"linguistics","linguistic","etymology","language"}:
                break
            match=_ETYMOLOGY.search(row["text"])
            if match:
                record=EtymologicalKnowledge(id=stable_identifier("worldgraph.v015.etymology",source_id,match.group("term"),match.group("origin")),source_id=source_id,term=match.group("term"),origin_form=_clean_phrase(match.group("origin")),language=analysis["language"],origin_language="und",etymology_status="proposed",source_locator=f"line:{row['line']}:etymology",epistemic_status="asserted_in_source",context={"source_sentence_sha256":hashlib.sha256(row["text"].encode()).hexdigest(),"linguistic_parentage_verified":False})
                ctx.store.put_node(record,"etymological_knowledge"); etymology_ids.append(record.id)
        summary_ready_ids=[pid for pid in proposition_ids if pid not in set(unresolved_modal_proposition_ids)]
        summary=registry.invoke("summary.compose",ctx,{"source_id":source_id,"proposition_ids":summary_ready_ids,"domain":domain,"title":payload.get("title",""),"coverage":payload.get("coverage",{})}) if summary_ready_ids else {"status":"partial","summary_id":"","content":"","proposition_ids":proposition_ids,"limitations":["No fully resolved semantic propositions were available for summary composition; modal candidates remain structured and unresolved."]}
        repetition=registry.invoke("anti_ouroboros.semantic_repetition",ctx,{"limit":500}) if proposition_ids else None
        sentence_count=max(int(analysis.get("sentence_count",0)),len(deep.get("sentences",[])))
        # A sentence may yield several proposition candidates (for example one
        # main clause plus a conditional clause). Count source sentences, not
        # proposition records, and keep the metric bounded by observed input.
        analyzed_hashes={
            x.get("source_sentence_sha256")
            for x in analysis.get("proposition_candidates",[])
            if x.get("source_sentence_sha256")
        }
        analyzed_count=min(sentence_count,len(analyzed_hashes))
        unresolved_count=max(0,sentence_count-analyzed_count)
        analysis_record=LinguisticAnalysis(id=stable_identifier("worldgraph.v018.linguistic_analysis",source_id,hashlib.sha256(text.encode()).hexdigest()),source_id=source_id,language=analysis["language"],sentence_count=sentence_count,analyzed_sentence_count=analyzed_count,unresolved_sentence_count=unresolved_count,proposition_ids=proposition_ids,status=analysis["status"],limitations=analysis["limitations"]+deep.get("limitations",[]),context={"domain":domain,"parser":"spacy_plus_recovered_native_plus_v015_fallback","model":deep.get("model"),"model_version":deep.get("model_version"),"frame_ids":frame_ids,"learned_structures":learned.get("structures",[]),"active_memory":analysis.get("memory_activation",{}),"donor_parse_disagreements":(deep.get("donor_analysis") or {}).get("parse_disagreements",[]),"source_body_retained":False})
        ctx.store.put_node(analysis_record,"linguistic_analysis")
        # Preserve the source-free re-entry path through one exploration trace in the shared runtime.
        path=registry.invoke("exploration.record",ctx,{"question":f"Compose semantic knowledge from {source.get('title','source')}","domain":domain,"source_ids":[source_id],"strategies":["bounded clause analysis","typed proposition composition","natural-language realization from fields"],"results":[*proposition_ids,*assertion_ids,*equation_ids,*method_ids,*etymology_ids,*([summary.get('summary_id')] if summary.get('summary_id') else [])],"open_questions":analysis["limitations"],"relevant_sources":[source_id]}) if proposition_ids else {"id":""}
        if summary.get("summary_id"):
            registry.invoke("native_memory.record",ctx,{"id":stable_identifier("worldgraph.v015.semantic_path_memory",summary["summary_id"]),"category":"path_memory","label":"Path for source semantic composition","referenced_ids":[path["id"],summary["summary_id"],*proposition_ids],"provenance_ids":[source_id],"epistemic_status":"observed","context":{"source_id":source_id,"path_id":path["id"]},"payload":{"steps":["acquire transient text","analyze supported clause pattern","persist attributed proposition","realize summary from proposition fields"],"source_body_retained":False}})
        ctx.store.save_event("semantic.content_composed",{"source_id":source_id,"analysis_id":analysis_record.id,"proposition_ids":proposition_ids,"assertion_ids":assertion_ids,"summary_id":summary.get("summary_id"),"equation_ids":equation_ids,"method_ids":method_ids,"etymology_ids":etymology_ids,"unresolved_sentences":len(analysis["unresolved_sentences"]),"anti_ouroboros_audit_id":repetition.get("id") if repetition else None})
        return {"status":"partial" if unresolved_modalities or not proposition_ids else "composed","source_id":source_id,"analysis":analysis_record.model_dump(),"analysis_detail":analysis,"proposition_ids":proposition_ids,"assertion_ids":assertion_ids,"evidence_ids":evidence_ids,"unresolved_semantic_candidate_ids":unresolved_modalities,"summary_id":summary.get("summary_id",""),"summary":summary.get("summary"),"summary_content":summary.get("content",""),"summary_claims":summary.get("summary",{}).get("context",{}).get("claims",[]),"equation_ids":equation_ids,"variables":sorted(set(math_variables)),"method_ids":method_ids,"etymology_ids":etymology_ids,"anti_ouroboros_audit_id":repetition.get("id") if repetition else None,"exploration_path_id":path.get("id"),"limitations":analysis["limitations"]+summary.get("limitations",[])+([f"{len(unresolved_modalities)} propositions retain unsupported raw modality values in unresolved records; their canonical modality is unknown and they were excluded from summary composition."] if unresolved_modalities else [])}

    registry.register(CapabilityDescriptor(name="language.analyze",version="0.15",description="Analyze supported English and French clause patterns with explicit unresolved cases",inputs=["text","domain","source_id"],outputs=["LinguisticAnalysis candidate","unresolved sentences"]),language_analyze)
    registry.register(CapabilityDescriptor(name="semantics.realize",version="0.15",description="Generate a source-linked proposition wording deterministically from persisted structured fields",inputs=["proposition or proposition_id"],outputs=["rendered proposition"]),realize)
    registry.register(CapabilityDescriptor(name="summary.compose",version="0.15",description="Compose and persist a native natural-language summary from same-source semantic propositions",inputs=["source_id","proposition_ids"],outputs=["KnowledgeSummary","proposition links","native representations"]),compose_summary)
    registry.register(CapabilityDescriptor(name="semantics.compose",version="0.15",description="Compose supported source clauses into contextual propositions, assertions, mathematical and procedural records, then a summary in the shared graph",inputs=["source_id","transient text","domain"],outputs=["LinguisticAnalysis","SemanticProposition","AssertionRecord","KnowledgeSummary","native memory records"]),compose)
