"""Deterministic, context-aware candidate matching shared by synthesis/navigation."""
from __future__ import annotations

import re
import unicodedata


_STOP = {"a", "an", "the", "of", "to", "and", "or", "in", "on", "for", "as", "is", "are", "de", "des", "du", "la", "le", "les", "et", "un", "une", "dans", "pour", "par", "avec"}


def _tokens(value):
    normalized = unicodedata.normalize("NFKD", str(value or "").casefold())
    normalized = "".join(char for char in normalized if not unicodedata.combining(char))
    return {token for token in re.findall(r"[a-z0-9]+", normalized) if len(token) > 1 and token not in _STOP}


def _jaccard(left, right):
    return len(left & right) / len(left | right) if left and right else 0.0


def compare_representations(left: dict, right: dict, *, left_structure=(), right_structure=()) -> dict:
    """Score conceptual/method correspondence; exact names alone cannot pass."""
    left_domain = str(left.get("domain", "unknown"))
    right_domain = str(right.get("domain", "unknown"))
    if left_domain == right_domain or left_domain == "unknown" or right_domain == "unknown":
        return {"decision": "refused_unjustified", "score": 0.0,
                "reason": "Cross-domain comparison requires two distinct identified domains.",
                "differences": [], "missing": ["identified domains"]}
    is_method = "steps" in left or "steps" in right or "preconditions" in left or "preconditions" in right
    left_definition = " ".join(left.get("steps", [])) + " " + " ".join(left.get("preconditions", [])) if is_method else left.get("definition", "")
    right_definition = " ".join(right.get("steps", [])) + " " + " ".join(right.get("preconditions", [])) if is_method else right.get("definition", "")
    left_terms, right_terms = _tokens(left_definition), _tokens(right_definition)
    label_score = _jaccard(_tokens(left.get("label")), _tokens(right.get("label")))
    definition_score = _jaccard(left_terms, right_terms)
    structure_score = _jaccard(set(left_structure), set(right_structure))
    has_context = bool(left_terms) and bool(right_terms)
    score = round(0.2 * label_score + 0.6 * definition_score + 0.2 * structure_score, 4)
    left_conditions = {" ".join(_tokens(item)) for item in (left.get("preconditions", []) if is_method else left.get("conditions", []))}
    right_conditions = {" ".join(_tokens(item)) for item in (right.get("preconditions", []) if is_method else right.get("conditions", []))}
    shared = sorted(left_conditions & right_conditions)
    differences = []
    if not has_context:
        differences.append("one or both representations lack a contextual definition/steps")
    if left.get("meaning_scope") != right.get("meaning_scope") and not is_method:
        differences.append("meaning scopes differ or are unspecified")
    if left_conditions != right_conditions:
        differences.append("application conditions differ or are incomplete")
    if not left.get("provenance_ids") or not right.get("provenance_ids"):
        differences.append("one or both records lack source provenance")
    adequate = has_context and bool(left.get("provenance_ids")) and bool(right.get("provenance_ids"))
    comparable = adequate and (definition_score >= 0.25 or structure_score >= 0.35)
    candidate = comparable and score >= 0.32
    return {
        "decision": "candidate_transfer" if candidate else "refused_unjustified",
        "score": score,
        "components": {"label_overlap": round(label_score, 4), "context_overlap": round(definition_score, 4), "relation_structure_overlap": round(structure_score, 4)},
        "reason": "Contextual definition/steps and graph structure support a comparison candidate." if candidate else "Name overlap or available context is insufficient to justify a transfer candidate.",
        "differences": differences,
        "missing": [key for key, present in (("contextual definitions or method steps", has_context), ("source provenance", bool(left.get("provenance_ids") and right.get("provenance_ids")))) if not present],
        "shared_conditions": shared,
        "conditions_compatible": bool(left_conditions == right_conditions and left_conditions),
        "identity_asserted": False,
        "analogy_is_proof": False,
    }
