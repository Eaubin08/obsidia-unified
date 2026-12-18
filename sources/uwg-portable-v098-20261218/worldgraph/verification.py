"""Deterministic, conservative comparison of structured assertions."""
from __future__ import annotations
import math
import re
from .semantic_alignment import align_assertions, normalize_quantity

_UNITS={
    "m":("length",1.0),"km":("length",1000.0),"cm":("length",0.01),"mm":("length",0.001),
    "kg":("mass",1.0),"g":("mass",0.001),"mg":("mass",0.000001),
    "s":("time",1.0),"sec":("time",1.0),"ms":("time",0.001),"min":("time",60.0),"h":("time",3600.0),
    "m/s":("speed",1.0),"km/s":("speed",1000.0),"km/h":("speed",1.0/3.6),
}

def _norm(value):
    return re.sub(r"\s+"," ",str(value or "").casefold()).strip()

def _interval(record):
    period=record.get("period") or record.get("valid_time") or {}
    start=period.get("start") or period.get("from")
    end=period.get("end") or period.get("to") or start
    return (str(start),str(end)) if start is not None and end is not None else None

def _number(value):
    if isinstance(value,(int,float)): return float(value)
    if isinstance(value,str) and re.fullmatch(r"\s*-?\d+(?:[.,]\d+)?\s*",value): return float(value.strip().replace(",","."))
    return None

def compare_assertions(left: dict, right: dict, *, tolerance: dict | None = None) -> dict:
    """Return a typed comparison; never deletes/promotes either assertion."""
    ids=[left.get("id"),right.get("id")]
    base={"assertion_ids":ids,"automatic_resolution":False,"status":"insufficient_information","reason":""}
    alignment=align_assertions(left,right)
    if alignment["decision"] not in {"EQUIVALENCE_CANDIDATE","PARTIAL_CORRESPONDENCE"}:
        status="not_comparable" if alignment["decision"]=="NOT_COMPARABLE" else "insufficient_information"
        return {**base,"status":status,"reason":"Assertion identities do not align sufficiently for factual comparison.","alignment":alignment}
    left={**left,"subject":alignment["left_identity_candidate"][0],"predicate":alignment["left_identity_candidate"][1]}
    right={**right,"subject":alignment["right_identity_candidate"][0],"predicate":alignment["right_identity_candidate"][1]}
    base["alignment"]=alignment
    if left.get("epistemic_status") not in {"asserted_in_source","candidate","model_candidate"} or right.get("epistemic_status") not in {"asserted_in_source","candidate","model_candidate"}:
        return {**base,"reason":"One or both statuses are not comparable source assertions."}
    left_period,right_period=_interval(left),_interval(right)
    if bool(left_period)!=bool(right_period): return {**base,"reason":"One assertion lacks a period; temporal compatibility is unknown.","status":"insufficient_information"}
    if left_period and right_period and (left_period[1]<right_period[0] or right_period[1]<left_period[0]):
        return {**base,"reason":"Assertion periods do not overlap.","status":"temporal_difference"}
    left_context=left.get("context") or {}; right_context=right.get("context") or {}
    relevant_keys=set(left_context)|set(right_context); ignored={"source_locator","extractor","candidate_only","representation","formal_proof","verification_method","reference_frame","extraction","canonical_property_candidate","quantity_normalization","raw_content_retained"}
    missing_context=[key for key in relevant_keys-ignored if key not in left_context or key not in right_context]
    if missing_context: return {**base,"reason":"Context is not described comparably for: "+", ".join(sorted(missing_context)),"status":"insufficient_information"}
    differing_context=[key for key in set(left_context)&set(right_context) if _norm(left_context[key])!=_norm(right_context[key]) and key not in ignored]
    if differing_context: return {**base,"reason":"Context values differ for: "+", ".join(sorted(differing_context)),"status":"context_difference","differing_fields":sorted(differing_context)}
    for field in ("verification_method","reference_frame"):
        left_value=left_context.get(field); right_value=right_context.get(field)
        if left_value or right_value:
            if not left_value or not right_value: return {**base,"reason":f"Only one assertion records {field}; comparability is unknown.","status":"insufficient_information","missing_comparison_field":field}
            if _norm(left_value)!=_norm(right_value): return {**base,"reason":f"Assertions use different {field} values.","status":"verification_method_difference" if field=="verification_method" else "reference_frame_difference","differing_fields":[field]}
    left_conditions=set(map(_norm,left.get("conditions") or [])); right_conditions=set(map(_norm,right.get("conditions") or []))
    if left_conditions!=right_conditions: return {**base,"reason":"Application conditions differ or are missing.","status":"conditions_difference"}
    lv,rv=left.get("object_value"),right.get("object_value")
    if (left_context.get("representation")=="mathematical_notation" or right_context.get("representation")=="mathematical_notation") and _norm(lv)!=_norm(rv):
        return {**base,"reason":"Symbolic expressions were not normalized or proven equivalent; a value difference is not enough to establish contradiction.","status":"insufficient_information"}
    lu_raw,ru_raw=str(left.get("unit") or "").strip(),str(right.get("unit") or "").strip()
    lu,ru=_norm(lu_raw),_norm(ru_raw)
    lnum,rnum=_number(lv),_number(rv)
    if lnum is not None and rnum is not None:
        left_norm=normalize_quantity(lnum,lu_raw); right_norm=normalize_quantity(rnum,ru_raw)
        if lu!=ru:
            if left_norm["status"]!="normalized" or right_norm["status"]!="normalized" or left_norm["dimension"]!=right_norm["dimension"]:
                return {**base,"reason":f"Units are missing or dimensionally incompatible ({lu or 'unspecified'} vs {ru or 'unspecified'}).","status":"unit_difference","normalization":{"left":left_norm,"right":right_norm}}
            lnum=left_norm["normalized_value"]; rnum=right_norm["normalized_value"]
        elif left_norm["status"]=="normalized" and right_norm["status"]=="normalized":
            lnum=left_norm["normalized_value"]; rnum=right_norm["normalized_value"]
        declared_left=left_context.get("comparison_tolerance"); declared_right=right_context.get("comparison_tolerance")
        if tolerance is None and (declared_left is not None or declared_right is not None):
            if not isinstance(declared_left,dict) or not isinstance(declared_right,dict) or declared_left!=declared_right:
                return {**base,"reason":"Comparison tolerances are missing on one side or disagree.","status":"insufficient_information"}
            tolerance=declared_left
        tolerance=tolerance or {"absolute":1e-12,"relative":0.0,"basis":"floating-point conversion epsilon only"}
        try:
            abs_tol=float(tolerance.get("absolute",1e-12)); rel_tol=float(tolerance.get("relative",0.0))
            if abs_tol<0 or rel_tol<0: raise ValueError
        except (TypeError,ValueError,AttributeError):
            return {**base,"reason":"Comparison tolerance must contain non-negative numeric absolute and relative bounds.","status":"insufficient_information"}
        equal=math.isclose(lnum,rnum,rel_tol=rel_tol,abs_tol=abs_tol)
        normalization={"left":normalize_quantity(_number(lv),lu_raw),"right":normalize_quantity(_number(rv),ru_raw),"tolerance":{"absolute":abs_tol,"relative":rel_tol,"basis":tolerance.get("basis","explicit comparison policy")}}
    else: equal=_norm(lv)==_norm(rv)
    if lnum is None and rnum is None and lu!=ru and (lu or ru):
        return {**base,"reason":f"Units differ ({lu or 'unspecified'} vs {ru or 'unspecified'}); values were not parsed as numeric.","status":"unit_difference"}
    if equal: return {**base,"reason":"Values agree under the compared context and normalized units; this is not proof of truth.","status":"agreement_candidate","normalization":normalization if lnum is not None and rnum is not None else {}}
    return {**base,"reason":"Comparable source assertions state different values after compatible unit normalization; review is required.","status":"contradiction_candidate","review_required":True,"normalization":normalization if lnum is not None and rnum is not None else {}}

