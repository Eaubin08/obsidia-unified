"""Local forensic traces for the fixed P6-V diagnostic sample.

The output contains per-form licensed reference material. Keep it in the
P6-V2 local evidence directory and never stage or publish it.
"""

from __future__ import annotations

import argparse
import json
import sys
import unicodedata
from collections import Counter, defaultdict
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[1]
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from tools.evaluate_brody_p6_v import (
    _extract_manifest_source,
    decoded_sequence,
    select_reference_rows,
    verify_reference_files,
)
from app.semantic.lattice.freedict_phonetics import (
    decode_freedict_pronunciation,
    extract_freedict_pronunciations,
)
from app.semantic.lattice.french_grammar import parse_utterance
from app.semantic.lattice.lexical_grounding import (
    analyze_text_with_lexical_grounding,
    ground_p1_tokens,
)
from app.semantic.lattice.phonetic_prosody import (
    analyze_freedict_final_sounds,
    analyze_freedict_syllabification,
)


def _nfc_sequence(sequence):
    return tuple(unicodedata.normalize("NFC", part) for part in sequence)


def _lexical_cause(token, exact_candidates, all_candidates, known_lemmas):
    if exact_candidates:
        if not any(candidate["pronunciation_records"] for candidate in exact_candidates):
            return "PRONUNCIATION_ABSENT"
        return "EXACT_SURFACE_COVERED"

    if all_candidates:
        methods = {method for candidate in all_candidates
                   for method in candidate.get("match_methods", [])}
        if "NORMALIZED_FORM_CANDIDATE" in methods:
            return "NORMALIZATION_MISMATCH"
        if "MORPHOLOGICAL_ALTERNATIVE" in methods:
            if token.get("binding_status") == "AMBIGUOUS_BINDING":
                return "MORPHOLOGICAL_AMBIGUITY"
            return "MORPHOLOGICAL_ALTERNATIVE"

    surface = token["surface_form"].casefold()
    normalized = token["normalized_form"].casefold()
    p1 = {lemma.casefold() for lemma in token["lemma_candidates"]}
    if surface in known_lemmas:
        return "LOOKUP_IMPLEMENTATION_DEFECT"
    if normalized != surface and normalized in known_lemmas:
        return "NORMALIZATION_MISMATCH"
    if p1.intersection(known_lemmas):
        return "LOOKUP_IMPLEMENTATION_DEFECT"
    if p1:
        return "LEMMA_NOT_AVAILABLE"
    return "SOURCE_ENTRY_ABSENT"


def _diagnostic_rule(rule_id, input_ref, preconditions, satisfied, executed,
                     branch, output, uncertainty=None, source=None,
                     failure_reason=None):
    return {
        "rule_id": rule_id,
        "id_namespace": "P6_V2_DIAGNOSTIC_ONLY_NOT_HISTORICAL_RULE_ID",
        "input_ref": input_ref,
        "preconditions": preconditions,
        "preconditions_satisfied": satisfied,
        "executed": executed,
        "branch_selected": branch,
        "output": output,
        "uncertainty": uncertainty or [],
        "source": source,
        "failure_reason": failure_reason,
    }


def build_diagnostics(reference_dir: Path, tei_path: Path,
                      source_manifest: Path, sample_size: int) -> dict:
    integrity = verify_reference_files(reference_dir)
    source = _extract_manifest_source(source_manifest, "freedict_fra_eng")
    extraction = extract_freedict_pronunciations(tei_path, source)
    examples = select_reference_rows(
        reference_dir / "lexik_formes_mots.tsv.gz",
        reference_dir / "lexik_provenance.tsv.gz",
        sample_size,
    )
    lexical_counts = Counter()
    phonetic_counts = Counter()
    syllable_counts = Counter()
    records = []

    known_lemmas = {
        lemma.casefold()
        for form in extraction["lexical_forms"]
        for lemma in form.get("lemma_candidates", [])
    }

    for example in examples:
        surface = example["surface"]
        ref_rows = example["analyses"]
        ref_phones = [tuple(row["phonemes"]) for row in ref_rows]
        ref_phone_set = set(ref_phones)
        ref_boundaries = defaultdict(list)
        for row in ref_rows:
            ref_boundaries[tuple(row["phonemes"])].append(row["boundaries"])

        frame = parse_utterance(surface)
        grounded = ground_p1_tokens(frame, extraction)
        token = next((row for row in grounded["tokens"]
                      if row["surface_form"].casefold() == surface.casefold()), None)
        if token is None:
            lexical_cause = "P1_TOKEN_NOT_FOUND"
            exact_candidates = []
            all_candidates = []
        else:
            all_candidates = token["lexical_candidates"]
            exact_candidates = [candidate for candidate in all_candidates
                                if "EXACT_SURFACE_MATCH" in candidate["match_methods"]]
            lexical_cause = _lexical_cause(token, exact_candidates, all_candidates,
                                           known_lemmas)
        lexical_counts[lexical_cause] += 1

        pron_traces = []
        for candidate in exact_candidates:
            for record in candidate["pronunciation_records"]:
                decoded = decode_freedict_pronunciation(record)
                sequence = decoded_sequence(decoded)
                exact = tuple(sequence) in ref_phone_set if sequence is not None else None
                normalized = (_nfc_sequence(sequence) if sequence is not None else None)
                normalized_match = (any(normalized == _nfc_sequence(expected)
                                        for expected in ref_phones)
                                    if normalized is not None else False)
                if sequence is None:
                    phonetic_cause = "UNDECODABLE_SOURCE_SYMBOLS"
                elif exact:
                    phonetic_cause = "EXACT_SEQUENCE_MATCH"
                elif normalized_match:
                    phonetic_cause = "UNICODE_NORMALIZATION_ERROR_IN_COMPARATOR"
                else:
                    phonetic_cause = "SOURCE_OR_REFERENCE_CONVENTION_DIFFERENCE_UNRESOLVED"
                phonetic_counts[phonetic_cause] += 1

                syllabification = analyze_freedict_syllabification(decoded)
                final_sounds = analyze_freedict_final_sounds(decoded)
                if sequence is None:
                    syllable_cause = "SOURCE_INSUFFICIENT_UNDECODABLE"
                elif not any(tuple(expected) == tuple(sequence) for expected in ref_phones):
                    syllable_cause = "REFERENCE_NOT_COMPARABLE_PHONETIC_DIVERGENCE"
                elif syllabification.get("status") == "SYLLABIFICATION_SUPPORTED":
                    syllable_cause = "SUPPORTED_AND_COMPARABLE"
                elif syllabification.get("status") == "SYLLABIFICATION_ALTERNATIVES":
                    syllable_cause = "AMBIGUITY_NOT_RESOLVABLE_BY_CURRENT_RULES"
                else:
                    syllable_cause = syllabification.get("reason", "OTHER_DEFECT")
                syllable_counts[syllable_cause] += 1

                differing_positions = []
                if sequence is not None and not exact:
                    for index in range(max(len(sequence), max(map(len, ref_phones), default=0))):
                        predicted = sequence[index] if index < len(sequence) else None
                        expected_values = sorted({phones[index] if index < len(phones) else None
                                                  for phones in ref_phones})
                        if predicted not in expected_values:
                            differing_positions.append({
                                "index": index,
                                "decoded_symbol": predicted,
                                "reference_symbols": expected_values,
                            })

                decoded_symbols = [segment.get("symbol")
                                   for segment in decoded.get("decoded_phonemes", [])]
                g_rule_trace = [
                    _diagnostic_rule(
                        "P6G-DIAG-COMPLETE-P6F-INPUT-GATE",
                        record.get("variant_ref"),
                        ["P6-F status is DECODED_CANDIDATE", "all symbols belong to classified inventory"],
                        decoded.get("status") == "DECODED_CANDIDATE" and not decoded.get("unresolved_symbols"),
                        True,
                        "CONTINUE" if syllabification.get("status") != "SYLLABIFICATION_UNRESOLVED" else "REFUSE",
                        {"status": syllabification.get("status"), "reason": syllabification.get("reason")},
                        uncertainty=syllabification.get("uncertainty", []),
                        source="app/semantic/lattice/phonetic_prosody.py:101-119",
                        failure_reason=syllabification.get("reason")),
                    _diagnostic_rule(
                        "P6G-DIAG-VOWEL-NUCLEUS-AND-BOUNDARY-CANDIDATES",
                        record.get("variant_ref"),
                        ["at least one classified vowel segment", "intervocalic cluster/glide policy checked"],
                        bool(syllabification.get("vowel_nucleus_candidates")),
                        bool(syllabification.get("vowel_nucleus_candidates")),
                        syllabification.get("status"),
                        {"vowel_segment_count": syllabification.get("vowel_segment_count"),
                         "nucleus_grouping_count_range": syllabification.get("nucleus_grouping_count_range"),
                         "phonetic_syllable_count_candidates": syllabification.get("phonetic_syllable_count_candidates"),
                         "boundary_alternative_count": len(syllabification.get("syllabification_alternatives", [])),
                         "edge_uncertainty_count": len(syllabification.get("edge_cluster_uncertainties", []))},
                        uncertainty=syllabification.get("uncertainty", []),
                        source="app/semantic/lattice/phonetic_prosody.py:120-229",
                        failure_reason=("AMBIGUITY_RETAINED" if syllabification.get("status") == "SYLLABIFICATION_ALTERNATIVES" else syllabification.get("reason"))),
                ]
                # A value-level comparison is descriptive only; it never rewrites
                # raw symbols or changes the P6-F decision.
                if sequence is not None:
                    from app.semantic.lattice.freedict_phonetics import IPA_SYMBOL_DESCRIPTIONS
                    decoded_values = tuple(IPA_SYMBOL_DESCRIPTIONS.get(symbol, symbol)
                                           for symbol in sequence)
                    ref_values = {
                        tuple(IPA_SYMBOL_DESCRIPTIONS.get(symbol, symbol) for symbol in expected)
                        for expected in ref_phones
                    }
                    phonetic_value_equivalent = decoded_values in ref_values
                else:
                    phonetic_value_equivalent = False
                pron_traces.append({
                    "source": {
                        "source_id": record.get("source_id"),
                        "source_version": record.get("source_version"),
                        "source_sha256": record.get("source_sha256"),
                        "entry_ref": record.get("entry_ref"),
                        "form_ref": record.get("form_ref"),
                        "variant_ref": record.get("variant_ref"),
                        "raw_pronunciation": record.get("raw_pronunciation"),
                        "notation": record.get("notation"),
                    },
                    "decoded": {
                        "status": decoded.get("status"),
                        "sequence": sequence,
                        "unresolved_symbols": decoded.get("unresolved_symbols"),
                    },
                    "reference_analyses": [
                        {"phonemes": list(row["phonemes"]),
                         "boundaries": row["boundaries"],
                         "reference_sources": row["reference_sources"]}
                        for row in ref_rows
                    ],
                    "phonetic_cause": phonetic_cause,
                    "phonetic_value_equivalent_by_documented_description": phonetic_value_equivalent,
                    "differing_positions": differing_positions,
                    "syllabification": syllabification,
                    "syllable_cause": syllable_cause,
                    "final_sounds": final_sounds,
                    "rule_trace": [
                        _diagnostic_rule(
                            "P6E-DIAG-SOURCED-PRONUNCIATION-RECORD",
                            record.get("variant_ref"),
                            ["record source SHA matches pinned TEI", "record retains entry/form/variant refs"],
                            record.get("source_sha256") == source.get("sha256") and bool(record.get("entry_ref")) and bool(record.get("variant_ref")),
                            True, "SOURCE_RECORD_PASSED_TO_P6F",
                            {"raw_pronunciation": record.get("raw_pronunciation"), "notation": record.get("notation"), "decoded_status": decoded.get("status")},
                            uncertainty=["SOURCE_NOTATION_CONFORMANCE_UNVERIFIED"],
                            source="app/semantic/lattice/freedict_phonetics.py:134-254",
                            failure_reason=None),
                        _diagnostic_rule(
                            "P6F-DIAG-IPA-SYMBOL-REGISTRY-LOOKUP",
                            record.get("variant_ref"),
                            ["raw pronunciation is non-empty", "source identity/version/SHA verification fields match"],
                            bool(record.get("raw_pronunciation")) and decoded.get("provenance", {}).get("source_sha256") == source.get("sha256"),
                            True,
                            decoded.get("status"),
                            {"raw_codepoints": [f"U+{ord(ch):04X}" for ch in record.get("raw_pronunciation", "")],
                             "decoded_symbols": decoded_symbols,
                             "unresolved_symbols": decoded.get("unresolved_symbols")},
                            uncertainty=decoded.get("uncertainty", []),
                            source="app/semantic/lattice/freedict_phonetics.py:387-460",
                            failure_reason=("UNRESOLVED_SOURCE_SYMBOLS" if decoded.get("unresolved_symbols") else None)),
                        *g_rule_trace,
                    ],
                })

        source_lemma_present = surface.casefold() in known_lemmas
        token_trace = []
        pipeline_trace = None
        if token is not None:
            token_trace = [
                _diagnostic_rule(
                    "P1-DIAG-ISOLATED-FORM-TOKENIZATION",
                    token.get("token_ref"),
                    ["input is a string accepted by parse_utterance"],
                    True, True, "TOKEN_SPAN_AND_MORPHOLOGY_EMITTED",
                    {"surface": token.get("surface_form"), "span": token.get("text_span"),
                     "normalized": token.get("normalized_form"), "lemma_candidates": token.get("lemma_candidates"),
                     "morphology_status": token.get("binding_status")},
                    uncertainty=token.get("uncertainties", []),
                    source="app/semantic/lattice/french_grammar.py (parse_utterance); P1 output captured from runtime"),
                _diagnostic_rule(
                    "P6I-DIAG-CASEFOLD-SURFACE-NORMALIZED-LEMMA-LOOKUP",
                    token.get("token_ref"),
                    ["surface/normalized/lemma candidates are available", "FreeDict extraction validates pinned source"],
                    bool(token.get("surface_form")) and extraction.get("integrity_status") == "SOURCE_SHA256_VERIFIED",
                    True, token.get("binding_status"),
                    {"all_candidates": [{"candidate_ref": candidate.get("candidate_ref"),
                                         "lemma": candidate.get("lemma_candidate"),
                                         "match_methods": candidate.get("match_methods"),
                                         "binding_status": candidate.get("binding_status"),
                                         "pronunciation_status": candidate.get("pronunciation_status")}
                                        for candidate in all_candidates]},
                    uncertainty=token.get("uncertainties", []),
                    source="app/semantic/lattice/lexical_grounding.py:155-280",
                    failure_reason=("NO_CANDIDATE_IN_PINNED_FREEDICT" if not all_candidates else None)),
            ]
            try:
                pipeline = analyze_text_with_lexical_grounding(surface, extraction)
                pipeline_trace = {
                    "input_text_matches_surface": pipeline.get("text") == surface,
                    "source_sha256": pipeline.get("p6e", {}).get("source", {}).get("source_sha256"),
                    "p6f_status": pipeline.get("p6f", {}).get("status"),
                    "p6f_count": pipeline.get("p6f", {}).get("decoded_pronunciations"),
                    "p6g_candidates": len(pipeline.get("p6g", {}).get("candidates", [])),
                    "p6h1_statuses": [line.get("status") for line in pipeline.get("p6h", {}).get("h1", {}).get("lines", [])],
                    "p6h2_status": pipeline.get("p6h", {}).get("h2", {}).get("status"),
                    "p6h3_status": pipeline.get("p6h3", {}).get("status"),
                    "uncertainty": pipeline.get("uncertainty", []),
                }
                token_trace.append(_diagnostic_rule(
                    "P6H-DIAG-CONSULTATIVE-PROJECTION-PATH",
                    token.get("token_ref"),
                    ["P1/P6-I packet passes source and span checks"],
                    pipeline_trace["input_text_matches_surface"] and pipeline_trace["source_sha256"] == source.get("sha256"),
                    True, "P6H_AND_H3_STATUS_CAPTURED",
                    pipeline_trace,
                    uncertainty=pipeline_trace["uncertainty"],
                    source="app/semantic/lattice/lexical_grounding.py:282-374",
                    failure_reason=None if pipeline_trace["p6h3_status"] == "CONSULTATIVE_PROJECTION" else "PIPELINE_PROJECTION_STATUS_UNEXPECTED"))
            except (ValueError, TypeError, KeyError) as exc:
                pipeline_trace = {"status": "PIPELINE_ERROR", "error_type": type(exc).__name__}
                token_trace.append(_diagnostic_rule(
                    "P6H-DIAG-CONSULTATIVE-PROJECTION-PATH", token.get("token_ref"),
                    ["P1/P6-I packet passes source and span checks"], False, True,
                    "ERROR", pipeline_trace, source="app/semantic/lattice/lexical_grounding.py:282-374",
                    failure_reason=type(exc).__name__))

        records.append({
            "surface": surface,
            "text_sha256": grounded.get("text_sha256"),
            "p1_tokens": [{
                "token_ref": token_row["token_ref"],
                "text_span": token_row["text_span"],
                "surface_form": token_row["surface_form"],
                "normalized_form": token_row["normalized_form"],
                "lemma_candidates": token_row["lemma_candidates"],
                "binding_status": token_row["binding_status"],
                "uncertainties": token_row["uncertainties"],
            } for token_row in grounded.get("tokens", [])],
            "source_lemma_present_for_surface_query": source_lemma_present,
            "lexical_cause": lexical_cause,
            "lexical_candidates": [{
                "candidate_ref": candidate["candidate_ref"],
                "lemma_candidate": candidate["lemma_candidate"],
                "match_methods": candidate["match_methods"],
                "binding_status": candidate["binding_status"],
                "pronunciation_status": candidate["pronunciation_status"],
                "source_form": candidate["source_form"],
                "pronunciation_variant_refs": candidate["pronunciation_variant_refs"],
            } for candidate in all_candidates],
            "candidate_binding_statuses": sorted({candidate["binding_status"] for candidate in all_candidates}),
            "pronunciation_traces": pron_traces,
            "pipeline_trace": pipeline_trace,
            "rule_trace": token_trace,
        })

    return {
        "schema": "BRODY_P6_V2_LOCAL_DIAGNOSTICS_V1",
        "sample_size": len(examples),
        "reference_sha256": integrity,
        "freedict_source_sha256": source.get("sha256"),
        "classifications": {
            "lexical": dict(sorted(lexical_counts.items())),
            "phonetic": dict(sorted(phonetic_counts.items())),
            "syllabification": dict(sorted(syllable_counts.items())),
        },
        "interpretation": {
            "exact_surface_coverage_is_not_total_candidate_coverage": True,
            "phonetic_value_equivalence_is_diagnostic_only": True,
            "per_form_data_is_licensed_and_local_only": True,
        },
        "case_traces": records,
        "publication_status": "LOCAL_ONLY_CONTAINS_REFERENCE_ROWS_AND_SOURCE_PRONUNCIATIONS",
    }


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--reference-dir", required=True, type=Path)
    parser.add_argument("--freedict-tei", required=True, type=Path)
    parser.add_argument("--source-manifest", required=True, type=Path)
    parser.add_argument("--sample-size", type=int, default=250)
    parser.add_argument("--output", required=True, type=Path)
    args = parser.parse_args(argv)
    if args.sample_size < 1 or args.sample_size > 10000:
        parser.error("sample-size must be between 1 and 10000")
    result = build_diagnostics(args.reference_dir, args.freedict_tei,
                               args.source_manifest, args.sample_size)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n",
                           encoding="utf-8")
    print(json.dumps({"status": "PASS", "sample_size": result["sample_size"],
                      "output": str(args.output),
                      "publication_status": result["publication_status"]}))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
