"""Independent X30 subcontracts and explicit whole-contract HOLD reasons."""
from collections import Counter

HOLD_REASONS = (
    "HOLD_ORACLE_INCOMPLETE",
    "HOLD_STRUCTURE_AMBIGUOUS",
    "HOLD_PROVENANCE_MISSING",
    "HOLD_CAPABILITY_NOT_IMPLEMENTED",
    "HOLD_CONTRACT_UNSPECIFIED",
    "HOLD_OTHER",
)

FAMILY_HOLD_REASONS = {
    "vocabulary": "HOLD_CONTRACT_UNSPECIFIED",
    "morphology": "HOLD_ORACLE_INCOMPLETE",
    "noun_groups": "HOLD_ORACLE_INCOMPLETE",
    "objects_recipients": "HOLD_ORACLE_INCOMPLETE",
    "grammatical_ambiguity": "HOLD_ORACLE_INCOMPLETE",
    "pronouns_coreference": "HOLD_ORACLE_INCOMPLETE",
    "grammar_correction": "HOLD_CONTRACT_UNSPECIFIED",
    "idioms": "HOLD_CONTRACT_UNSPECIFIED",
    "discourse_context": "HOLD_CONTRACT_UNSPECIFIED",
    "native_generation": "HOLD_CONTRACT_UNSPECIFIED",
}


def question_in_composition(row):
    tree = row["tree"]
    return row["family"] == "negation_interrogation" and tree.get("question") and tree.get("type") != "SIMPLE"


def hold_reason(row, diagnostic, *, independent):
    family = row["family"]
    if family in FAMILY_HOLD_REASONS:
        return FAMILY_HOLD_REASONS[family]
    if independent and family.startswith("cross_depth_"):
        return "HOLD_ORACLE_INCOMPLETE"
    if independent and question_in_composition(row):
        return "HOLD_STRUCTURE_AMBIGUOUS"
    if diagnostic["status"] == "HOLD":
        if diagnostic["anchoring"] != "X21_DIRECT_AST_SPAN_VERIFIED":
            return "HOLD_PROVENANCE_MISSING"
        return "HOLD_ORACLE_INCOMPLETE"
    return None


def scoped_results(row, diagnosis, complement_span):
    """Use an AST feature only when every relevant span is available."""
    family = row["family"]
    features = row["oracle"].get("features", [])
    if not features or diagnosis["anchoring"] != "X21_DIRECT_AST_SPAN_VERIFIED":
        return {}
    counts = Counter()
    dimensions = diagnosis["dimensions"]

    def matches(name, count):
        actual = dimensions.get(name, {})
        return actual.get("evaluated") == count and actual.get("correct") == count

    if family == "noun_groups":
        if not all(feature.get("noun_kind") == "NP" for feature in features):
            return {"subject_np_outer_edge": "HOLD"}
        ok = matches("subject_span", len(features)) and matches("predicate_head_span", len(features))
        counts["subject_np_outer_edge"] = "PASS" if ok else "FAIL"
    elif family == "objects_recipients":
        if not all(feature.get("complement") == "OBJECT"
                   and complement_span(row, i, feature) for i, feature in enumerate(features)):
            return {"direct_object_governor_extent": "HOLD"}
        counts["direct_object_governor_extent"] = "PASS" if matches("complement_span", len(features)) else "FAIL"
    elif family.startswith("cross_depth_") or family == "coordination_subordination":
        counts["clause_topology_between_head_anchors"] = "PASS" if matches("composition", 1) else "FAIL"
    return dict(counts)
