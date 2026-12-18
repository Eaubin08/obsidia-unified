from tools.diagnose_brody_p6_v2 import _lexical_cause, _nfc_sequence


def _token(binding_status="MORPHOLOGICAL_ALTERNATIVE"):
    return {
        "surface_form": "formes",
        "normalized_form": "formes",
        "lemma_candidates": ["forme"],
        "binding_status": binding_status,
    }


def test_morphological_candidate_is_not_mislabeled_as_missing_lexicon():
    token = _token()
    candidates = [{"match_methods": ["MORPHOLOGICAL_ALTERNATIVE"]}]
    assert _lexical_cause(token, [], candidates, {"forme"}) == "MORPHOLOGICAL_ALTERNATIVE"


def test_ambiguous_morphological_binding_remains_ambiguous():
    token = _token("AMBIGUOUS_BINDING")
    candidates = [{"match_methods": ["MORPHOLOGICAL_ALTERNATIVE"]}]
    assert _lexical_cause(token, [], candidates, {"forme"}) == "MORPHOLOGICAL_AMBIGUITY"


def test_pronunciation_absence_is_separate_from_lexical_match():
    token = _token("EXACT_SURFACE_MATCH")
    exact = [{"pronunciation_records": []}]
    assert _lexical_cause(token, exact, exact, {"formes"}) == "PRONUNCIATION_ABSENT"


def test_unknown_lemma_is_not_reported_as_lookup_bug():
    token = _token("UNRESOLVED_BINDING")
    assert _lexical_cause(token, [], [], set()) == "LEMMA_NOT_AVAILABLE"


def test_empty_p1_lemma_and_absent_source_are_distinguished():
    token = dict(_token("UNRESOLVED_BINDING"), lemma_candidates=[])
    assert _lexical_cause(token, [], [], set()) == "SOURCE_ENTRY_ABSENT"


def test_unicode_canonical_equivalence_is_diagnostic_only():
    assert _nfc_sequence(("e\u0303",)) == ("\u1ebd",)
