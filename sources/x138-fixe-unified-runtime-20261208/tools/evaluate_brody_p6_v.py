"""Independent, read-only P6-V evaluation. No producer or corpus writes."""

from __future__ import annotations

import argparse
import csv
import gzip
import hashlib
import heapq
import json
import math
import re
import sys
import unicodedata
from collections import Counter, defaultdict
from copy import deepcopy
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[1]
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))


LEXIK_VERSION = "1.0 (2026-10; LeXiK 1.2.4)"
LEXIK_LICENSE = "CC BY-SA 4.0"
LEXIK_FORM_SHA256 = "43df3316f4efb4b4192bbd04e15a2abf647b92839313132ffac470008f1bdf6d"
LEXIK_PROVENANCE_SHA256 = "ad10e2e69bbec6bea3ce60357354c2199008f104b4f755d1f5b6d2fbd6e959c4"
LEXIK_LICENSE_SHA256 = "28a9529c7d0bb4dc51f4bf5c116a3d16ef247a052f7591466768ddf563fd1cf5"
LEXIK_CHECKSUMS_SHA256 = "b44e183177b91b49cdd03132278a33e0519d5d0cc15968913192d102fb257345"

SOURCE_LABELS = {
    "lexik_forms": {
        "url": "https://lexique.lectura.world/telechargements/lexik/lexik_formes_mots.tsv.gz",
        "sha256": LEXIK_FORM_SHA256,
    },
    "lexik_provenance": {
        "url": "https://lexique.lectura.world/telechargements/lexik/provenance/lexik_provenance.tsv.gz",
        "sha256": LEXIK_PROVENANCE_SHA256,
    },
}

VOWELS = frozenset("a e ɛ i o ɔ u y ø œ ə ɑ̃ ɛ̃ ɔ̃ œ̃".split())
PHONEMES = tuple(sorted(
    VOWELS | frozenset("j w ɥ p b t d k ɡ f v s z ʃ ʒ m n ɲ ŋ l ʁ".split()),
    key=len, reverse=True,
))
CONTENT_UPOS = frozenset({"NOUN", "VERB", "ADJ", "ADV"})
SPECIAL_PHONE_MARKERS = frozenset("[]{}*‿/() ")
DEFAULT_SAMPLE_SIZE = 250
SAMPLE_RULE = "lowest SHA-256 ranks of casefolded surface forms among eligible LeXiK A rows"


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def verify_reference_files(reference_dir: Path) -> dict:
    expected = {
        "lexik_formes_mots.tsv.gz": LEXIK_FORM_SHA256,
        "lexik_provenance.tsv.gz": LEXIK_PROVENANCE_SHA256,
        "LICENSE": LEXIK_LICENSE_SHA256,
        "checksums.sha256": LEXIK_CHECKSUMS_SHA256,
    }
    observed = {}
    for name, wanted in expected.items():
        path = reference_dir / name
        if not path.is_file():
            raise ValueError(f"REFERENCE_FILE_MISSING:{name}")
        actual = sha256_file(path)
        if actual != wanted:
            raise ValueError(f"REFERENCE_SHA256_MISMATCH:{name}")
        observed[name] = actual
    checksums = (reference_dir / "checksums.sha256").read_text(encoding="utf-8")
    for name, wanted in (
        ("lexik_formes_mots.tsv.gz", LEXIK_FORM_SHA256),
        ("provenance/lexik_provenance.tsv.gz", LEXIK_PROVENANCE_SHA256),
        ("LICENSE", LEXIK_LICENSE_SHA256),
    ):
        if not any(line.startswith(wanted + "  ./" + name) for line in checksums.splitlines()):
            raise ValueError(f"OFFICIAL_CHECKSUM_ENTRY_MISSING:{name}")
    return observed


def parse_lexik_phone(value: str) -> dict | None:
    """Parse only plain LeXiK IPA with syllable dots; reject contextual marks."""
    if not isinstance(value, str) or not value or any(c in value for c in SPECIAL_PHONE_MARKERS):
        return None
    phonemes = []
    boundaries = []
    i = 0
    while i < len(value):
        if value[i] == ".":
            if not phonemes or (boundaries and boundaries[-1] == len(phonemes)):
                return None
            boundaries.append(len(phonemes))
            i += 1
            continue
        matched = next((p for p in PHONEMES if value.startswith(p, i)), None)
        if matched is None:
            return None
        phonemes.append(matched)
        i += len(matched)
    if not phonemes or (boundaries and boundaries[-1] == len(phonemes)):
        return None
    if any(not 0 < b < len(phonemes) for b in boundaries):
        return None
    return {"phonemes": phonemes, "boundaries": boundaries}


def decoded_sequence(decoded: dict) -> list[str] | None:
    if not isinstance(decoded, dict) or decoded.get("status") != "DECODED_CANDIDATE":
        return None
    phones = decoded.get("decoded_phonemes")
    if not isinstance(phones, list) or not phones:
        return None
    output = []
    for phone in phones:
        if not isinstance(phone, dict) or not isinstance(phone.get("symbol"), str):
            return None
        symbol = phone.get("raw_symbol") or phone["symbol"]
        if "raw_symbol" not in phone and "nasalized" in phone.get("modifiers", []):
            symbol += "\u0303"
        output.append(symbol)
    return output


def documented_ipa_value_sequence(sequence):
    """Canonicalize only equivalences documented by the pinned P6-F registry.

    The source glyphs remain untouched in the evidence. At present the only
    documented grapheme alias is ASCII ``g`` and IPA ``ɡ``; NFC is used only
    to compare canonically equivalent Unicode encodings.
    """
    if not isinstance(sequence, (list, tuple)) or not sequence:
        return None
    alias = {"g": "ɡ"}
    if any(not isinstance(symbol, str) for symbol in sequence):
        return None
    return tuple(unicodedata.normalize("NFC", alias.get(symbol, symbol))
                 for symbol in sequence)


def _eligible_row(row: dict) -> bool:
    surface = row.get("ortho", "")
    parsed = parse_lexik_phone(row.get("phone", ""))
    return bool(
        row.get("confiance") == "A"
        and row.get("upos") in CONTENT_UPOS
        and surface
        and surface == surface.strip()
        and not any(ch.isspace() or ch in "-'’.,;:!?" for ch in surface)
        and row.get("lemme")
        and parsed
    )


def select_reference_rows(forms_path: Path, provenance_path: Path, sample_size: int,
                          sample_offset: int = 0):
    """Choose a deterministic SHA-ranked window after provenance validation."""
    if (sample_size < 1 or sample_offset < 0 or
            sample_size + sample_offset > 10000):
        raise ValueError("SAMPLE_SIZE_OUT_OF_RANGE")
    target = sample_size + sample_offset
    candidate_limit = target
    while candidate_limit <= 10000:
        heap = []
        selected = {}
        with gzip.open(forms_path, "rt", encoding="utf-8", newline="") as stream:
            for row in csv.DictReader(stream, delimiter="\t"):
                if not _eligible_row(row):
                    continue
                key = row["ortho"].casefold()
                if key in selected:
                    continue
                rank = int.from_bytes(hashlib.sha256(key.encode("utf-8")).digest(), "big")
                if len(heap) < candidate_limit:
                    heapq.heappush(heap, (-rank, key))
                    selected[key] = rank
                elif rank < -heap[0][0]:
                    _, removed = heapq.heapreplace(heap, (-rank, key))
                    selected.pop(removed, None)
                    selected[key] = rank

        rows_by_surface = defaultdict(list)
        lemmas_by_surface = defaultdict(set)
        wanted_rows = set()
        with gzip.open(forms_path, "rt", encoding="utf-8", newline="") as stream:
            for row in csv.DictReader(stream, delimiter="\t"):
                surface_key = row.get("ortho", "").casefold()
                if surface_key in selected and row.get("lemme"):
                    lemmas_by_surface[surface_key].add(row["lemme"])
                    if _eligible_row(row):
                        key = (surface_key, row["lemme"], row["upos"], row["phone"])
                        rows_by_surface[surface_key].append(dict(row))
                        wanted_rows.add(key)

        provenance_by_row = defaultdict(set)
        with gzip.open(provenance_path, "rt", encoding="utf-8", newline="") as stream:
            for row in csv.DictReader(stream, delimiter="\t"):
                key = (row.get("ortho", "").casefold(), row.get("lemme", ""),
                       row.get("upos", ""), row.get("phone", ""))
                if key not in wanted_rows or row.get("confiance") != "A":
                    continue
                sources = [part.strip() for part in row.get("sources", "").split(",") if part.strip()]
                provenance_by_row[key].update(sources)

        supported_by_surface = {}
        for surface_key, rows in rows_by_surface.items():
            supported = []
            for row in rows:
                key = (surface_key, row["lemme"], row["upos"], row["phone"])
                sources = sorted(provenance_by_row.get(key, set()))
                parsed = parse_lexik_phone(row["phone"])
                if len(sources) >= 2 and parsed:
                    supported.append({
                        "surface": row["ortho"], "lemma": row["lemme"], "upos": row["upos"],
                        "phone": row["phone"], "phonemes": parsed["phonemes"],
                        "boundaries": parsed["boundaries"], "reference_sources": sources,
                        "reference_confidence": "A",
                    })
            if supported:
                supported_by_surface[surface_key] = {
                    "surface": supported[0]["surface"], "analyses": supported,
                    "reference_lemmas": sorted(lemmas_by_surface[surface_key]),
                }

        ranked_supported = sorted(supported_by_surface, key=lambda surface: selected[surface])
        if len(ranked_supported) >= target:
            window = ranked_supported[sample_offset:target]
            return [supported_by_surface[surface] for surface in window]
        if len(selected) < candidate_limit:
            break
        candidate_limit = min(10000, max(candidate_limit + 100, candidate_limit * 2))
    raise ValueError("INSUFFICIENT_PROVENANCE_VERIFIED_REFERENCE_SURFACES")


def wilson_interval(successes: int, total: int, z: float = 1.959963984540054):
    if total < 30:
        return None
    p = successes / total
    denom = 1 + z * z / total
    center = (p + z * z / (2 * total)) / denom
    margin = z * math.sqrt(p * (1 - p) / total + z * z / (4 * total * total)) / denom
    return [round(max(0.0, center - margin), 4), round(min(1.0, center + margin), 4)]


def metric_summary(total: int, emitted: int, correct: int, errors: int, abstained: int,
                   *, include_interval: bool = True) -> dict:
    conditional = correct / emitted if emitted else None
    return {
        "examples": total,
        "predictions": emitted,
        "correct": correct,
        "incorrect": errors,
        "abstained": abstained,
        "coverage": round(emitted / total, 4) if total else None,
        "conditional_precision": round(conditional, 4) if conditional is not None else None,
        "conditional_error_rate": round(errors / emitted, 4) if emitted else None,
        "wilson_95_conditional_precision": (
            wilson_interval(correct, emitted) if include_interval else None),
    }


def coverage_summary(total: int, covered: int) -> dict:
    return {
        "examples": total,
        "covered": covered,
        "uncovered_or_abstained": total - covered,
        "coverage": round(covered / total, 4) if total else None,
        "wilson_95_coverage": wilson_interval(covered, total),
    }


def public_summary(result: dict) -> dict:
    """Remove per-word rows so the licensed reference sample is not republished."""
    output = deepcopy(result)
    output.pop("sample_details", None)
    output["publication"] = {
        "reference_rows_embedded": False,
        "details_excluded": "Per-form LeXiK-derived rows remain local; aggregate counts and source hashes are retained.",
    }
    return output


def _extract_manifest_source(manifest_path: Path, source_id: str) -> dict:
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    if isinstance(manifest, dict):
        entries = manifest.get("sources", manifest.get("datasets", []))
    else:
        entries = manifest
    source = next((entry for entry in entries if entry.get("id") == source_id), None)
    if source is None:
        raise ValueError(f"SOURCE_MANIFEST_ENTRY_MISSING:{source_id}")
    return source


def _p6g_boundary_set(syllabification: dict) -> list[int] | None:
    if syllabification.get("status") != "SYLLABIFICATION_SUPPORTED":
        return None
    syllables = syllabification.get("syllables")
    if not isinstance(syllables, list) or not syllables:
        return None
    boundaries = []
    for syllable in syllables[1:]:
        groups = syllable.get("segment_indices", {})
        onset = groups.get("onset", [])
        nucleus = groups.get("nucleus", [])
        start = onset[0] if onset else (nucleus[0] if nucleus else None)
        if not isinstance(start, int):
            return None
        boundaries.append(start)
    return boundaries


def run_evaluation(reference_dir: Path, tei_path: Path, source_manifest_path: Path,
                   sample_size: int = DEFAULT_SAMPLE_SIZE,
                   sample_offset: int = 0) -> dict:
    integrity = verify_reference_files(reference_dir)
    source = _extract_manifest_source(source_manifest_path, "freedict_fra_eng")
    from app.semantic.lattice.freedict_phonetics import (
        decode_freedict_pronunciation, extract_freedict_pronunciations,
    )
    from app.semantic.lattice.french_grammar import parse_utterance
    from app.semantic.lattice.lexical_grounding import (
        analyze_text_with_lexical_grounding, ground_p1_tokens,
    )
    from app.semantic.lattice.phonetic_prosody import (
        analyze_freedict_final_sounds, analyze_freedict_syllabification,
    )

    if not tei_path.is_file():
        raise ValueError("FREEDICT_TEI_MISSING")
    extraction = extract_freedict_pronunciations(tei_path, source)
    examples = select_reference_rows(
        reference_dir / "lexik_formes_mots.tsv.gz",
        reference_dir / "lexik_provenance.tsv.gz", sample_size,
        sample_offset=sample_offset,
    )
    all_rows = sum(len(example["analyses"]) for example in examples)
    if len(examples) < 30:
        raise ValueError("INDEPENDENT_SAMPLE_TOO_SMALL")

    exact_covered = 0
    ambiguous = 0
    unresolved = 0
    p1_morph_predicted = 0
    p1_morph_correct = 0
    p1_morph_wrong = 0
    p1_morph_word_with_match = 0
    pron_records_total = 0
    decoded_total = 0
    decode_abstained = 0
    phonetic_correct = 0
    phonetic_incorrect = 0
    syllable_compared = 0
    syllable_correct = 0
    syllable_incorrect = 0
    documented_value_matches = 0
    syllable_abstained = 0
    final_compared = 0
    final_correct = 0
    final_incorrect = 0
    traceable_tokens = 0
    pipeline_checks = 0
    pipeline_checks_pass = 0
    outcome_counts = Counter()
    sample_details = []

    for index, example in enumerate(examples):
        surface = example["surface"]
        ref_lemmas = {value.casefold() for value in example["reference_lemmas"]}
        ref_sequences = {tuple(row["phonemes"]) for row in example["analyses"]}
        ref_boundaries_by_phone = defaultdict(list)
        for row in example["analyses"]:
            ref_boundaries_by_phone[tuple(row["phonemes"])].append(row["boundaries"])

        frame = parse_utterance(surface)
        token_rows = [row for row in frame.structural_analysis.get("tokens", [])
                      if row.get("raw", "").casefold() == surface.casefold()]
        if not token_rows or any(frame.raw[row["span"][0]:row["span"][1]] != row["raw"]
                                 for row in token_rows):
            outcome_counts["P1_TOKEN_MISSING_OR_BAD_SPAN"] += 1
            continue
        grounded = ground_p1_tokens(frame, extraction)
        ground_token = next((row for row in grounded["tokens"]
                             if row["surface_form"].casefold() == surface.casefold()), None)
        if ground_token is None:
            outcome_counts["GROUNDING_TOKEN_MISSING"] += 1
            continue

        p1_lemmas = {str(value).casefold() for value in ground_token["lemma_candidates"]}
        p1_morph_predicted += len(p1_lemmas)
        p1_morph_correct += len(p1_lemmas & ref_lemmas)
        p1_morph_wrong += len(p1_lemmas - ref_lemmas)
        if p1_lemmas & ref_lemmas:
            p1_morph_word_with_match += 1

        exact_candidates = [candidate for candidate in ground_token["lexical_candidates"]
                            if "EXACT_SURFACE_MATCH" in candidate["match_methods"]]
        if exact_candidates:
            exact_covered += 1
        if ground_token["binding_status"] == "AMBIGUOUS_BINDING":
            ambiguous += 1
        if ground_token["binding_status"] == "UNRESOLVED_BINDING":
            unresolved += 1

        candidates = []
        for candidate in exact_candidates:
            for record in candidate["pronunciation_records"]:
                pron_records_total += 1
                decoded = decode_freedict_pronunciation(record)
                sequence = decoded_sequence(decoded)
                if sequence is None:
                    decode_abstained += 1
                    continue
                decoded_total += 1
                seq_tuple = tuple(sequence)
                if seq_tuple in ref_sequences:
                    phonetic_correct += 1
                else:
                    phonetic_incorrect += 1
                prediction_value = documented_ipa_value_sequence(sequence)
                reference_value_sequences = {
                    documented_ipa_value_sequence(reference_sequence)
                    for reference_sequence in ref_sequences
                }
                value_match = prediction_value in reference_value_sequences
                documented_value_matches += bool(value_match)
                syll = analyze_freedict_syllabification(decoded)
                boundaries = _p6g_boundary_set(syll)
                expected_boundaries = ref_boundaries_by_phone.get(seq_tuple, [])
                if not expected_boundaries:
                    syllable_abstained += 1
                elif boundaries is None:
                    syllable_abstained += 1
                else:
                    syllable_compared += 1
                    if boundaries in expected_boundaries:
                        syllable_correct += 1
                    else:
                        syllable_incorrect += 1
                final = analyze_freedict_final_sounds(decoded)
                pred_tail = []
                for item in final.get("final_vowel_to_end_sequence", []):
                    symbol = item.get("symbol")
                    if not isinstance(symbol, str):
                        pred_tail = []
                        break
                    if "nasalized" in item.get("modifiers", []):
                        symbol += "\u0303"
                    pred_tail.append(symbol)
                if seq_tuple in ref_sequences and pred_tail:
                    ref_phone = next(row["phonemes"] for row in example["analyses"]
                                     if tuple(row["phonemes"]) == seq_tuple)
                    last_vowel = max((i for i, phone in enumerate(ref_phone)
                                      if phone in VOWELS), default=None)
                    if last_vowel is not None:
                        final_compared += 1
                        if pred_tail == ref_phone[last_vowel:]:
                            final_correct += 1
                        else:
                            final_incorrect += 1
                candidates.append({
                    "record": record, "decoded": decoded, "sequence": sequence,
                    "syllabification": syll, "final_sounds": final,
                })

        trace_ok = all(
            candidate.get("source_form", {}).get("source_id") == source.get("id")
            and candidate.get("source_form", {}).get("source_sha256") == source.get("sha256")
            and bool(candidate.get("source_form", {}).get("entry_ref"))
            and bool(candidate.get("source_form", {}).get("form_ref"))
            and all(record.get("source_id") == source.get("id")
                    and record.get("source_sha256") == source.get("sha256")
                    and bool(record.get("entry_ref")) and bool(record.get("variant_ref"))
                    for record in candidate["pronunciation_records"])
            for candidate in exact_candidates
        )
        if exact_candidates and trace_ok:
            traceable_tokens += 1

        if index < min(30, len(examples)):
            pipeline_checks += 1
            try:
                packet = analyze_text_with_lexical_grounding(surface, extraction)
                good = (
                    packet.get("text") == surface
                    and packet.get("lexical_grounding", {}).get("text_sha256") == grounded["text_sha256"]
                    and packet.get("p6e", {}).get("source", {}).get("source_sha256") == source.get("sha256")
                    and packet.get("p6h3", {}).get("status") == "CONSULTATIVE_PROJECTION"
                )
                pipeline_checks_pass += bool(good)
            except (ValueError, TypeError, KeyError):
                pass

        sample_details.append({
            "surface": surface,
            "reference_analyses": len(example["analyses"]),
            "reference_lemmas": sorted(ref_lemmas),
            "reference_source_families": sorted({
                source_name for row in example["analyses"]
                for source_name in row["reference_sources"]
            }),
            "p1_morphology_candidates": sorted(p1_lemmas),
            "p1_morphology_reference_hit": bool(p1_lemmas & ref_lemmas),
            "lexical_binding_status": ground_token["binding_status"],
            "exact_surface_candidate_count": len(exact_candidates),
            "pronunciation_record_count": sum(len(c["pronunciation_records"])
                                                for c in exact_candidates),
            "decoded_candidates": len(candidates),
            "phoneme_exact_match_count": sum(tuple(c["sequence"]) in ref_sequences
                                               for c in candidates),
                    "documented_ipa_value_match_count": sum(
                        documented_ipa_value_sequence(c["sequence"]) in {
                            documented_ipa_value_sequence(row["phonemes"])
                            for row in example["analyses"]}
                        for c in candidates),
            "syllabification_statuses": [c["syllabification"].get("status")
                                         for c in candidates],
        })

    sample_count = len(sample_details)
    morphology_word_predictions = sum(bool(item["p1_morphology_candidates"])
                                      for item in sample_details)
    summary = {
        "schema": "BRODY_P6_V_EVALUATION_V1",
        "protocol": {
            "sample_size_requested": sample_size,
            "sample_offset": sample_offset,
            "sample_rule": SAMPLE_RULE,
            "reference_filter": "LeXiK confidence A only; unique surface; content UPOS; plain IPA plus syllable-dot notation; at least two provenance sources",
            "seed": "SHA-256(surface.casefold()) ranking; lowest ranks selected",
            "no_training_or_tuning": True,
            "reference_contamination_controls": [
                "LeXiK raw sources excluded from repository and publication",
                "LeXiK confidence G model-generated pronunciations excluded",
                "Brody rules and source modules unchanged during evaluation",
                "reference SHA-256 values verified before evaluation",
            ],
        },
        "inputs": {
            "lexik_version": LEXIK_VERSION,
            "lexik_license": LEXIK_LICENSE,
            "lexik_integrity": integrity,
            "lexik_examples": sample_count,
            "lexik_reference_analyses": all_rows,
            "freedict_source_id": source.get("id"),
            "freedict_source_version": "0.4.1",
            "freedict_source_sha256": source.get("sha256"),
            "freedict_input_sha256": sha256_file(tei_path),
        },
        "configurations": {
            "A_structural_only": {
                "same_examples": sample_count,
                "free_dict_lexical_predictions": 0,
                "free_dict_phonetic_predictions": 0,
                "status": "STRUCTURAL_AVAILABILITY_BASELINE_NOT_EXECUTED",
                "interpretation": "zero lexical-resource predictions is the no-resource baseline; a separate paired pipeline execution was not performed",
            },
            "B_plus_freedict": {
                "same_examples": sample_count,
                "free_dict_lexical_coverage": round(exact_covered / sample_count, 4) if sample_count else None,
                "exact_surface_covered": exact_covered,
                "descriptive_delta_examples_vs_baseline": exact_covered,
                "ablation_interpretation": "descriptive availability contrast on this fixed sample; not a controlled causal pipeline ablation",
            },
            "C_other_local_resources": {
                "status": "NOT_AVAILABLE_THROUGH_P6_I_API",
                "reason": "The P6-I grounding entry point accepts the FreeDict extraction and does not expose independent lexical-corpus switches; no additional source is attributed to this configuration.",
            },
            "D_external_resource_ceiling": {
                "reference_rows": all_rows,
                "reference_surface_forms": sample_count,
                "status": "REFERENCE_AVAILABILITY_ONLY_NOT_BRODY_CAPABILITY",
            },
        },
        "metrics": {
            "lexical_exact_surface_coverage": coverage_summary(sample_count, exact_covered),
            "lexical_ambiguity": {"ambiguous_bindings": ambiguous, "unresolved_bindings": unresolved,
                                  "sampled_forms": sample_count},
            "p1_morphological_candidate_precision": metric_summary(
                p1_morph_predicted, p1_morph_predicted, p1_morph_correct,
                p1_morph_wrong, 0, include_interval=False),
            "p1_morphological_word_hit": metric_summary(
                sample_count, morphology_word_predictions, p1_morph_word_with_match,
                morphology_word_predictions - p1_morph_word_with_match,
                sample_count - morphology_word_predictions),
            "pronunciation_source_coverage": coverage_summary(sample_count,
                sum(1 for item in sample_details if item["pronunciation_record_count"])),
            "p6f_phoneme_sequence_exact_match": metric_summary(
                pron_records_total, decoded_total, phonetic_correct, phonetic_incorrect,
                pron_records_total - decoded_total),
            "p6f_documented_ipa_value_sequence_match": metric_summary(
                pron_records_total, decoded_total, documented_value_matches,
                decoded_total - documented_value_matches,
                pron_records_total - decoded_total),
            "p6g_syllabification_boundary_match": metric_summary(
                decoded_total, syllable_compared + syllable_incorrect,
                syllable_correct, syllable_incorrect,
                decoded_total - syllable_compared - syllable_incorrect),
            "p6g_final_sound_tail_match": metric_summary(
                decoded_total, final_compared, final_correct, final_incorrect,
                decoded_total - final_compared),
            "traceability": {
                "exact_bound_tokens_with_source_sha_entry_and_variant_refs": traceable_tokens,
                "sampled_examples": sample_count,
                "end_to_end_pipeline_checks": pipeline_checks,
                "end_to_end_pipeline_checks_pass": pipeline_checks_pass,
            },
        },
        "not_evaluable": {
            "french_metric": "NOT_EVALUABLE: no independent, licensed, reproducible gold set with line-level scansion was verified for this run.",
            "poetic_rhyme": "NOT_EVALUABLE: no independently annotated, redistributable French rhyme reference was verified; terminal phonetic tails are measured separately above.",
            "expressive_semantics": "NOT_IMPLEMENTED_OR_NOT_EVALUABLE: no independent licensed French figurative-interpretation reference set was verified; structural projection is not semantic understanding.",
            "morphological_verified_lemma": "NOT_EVALUABLE_AS_VERIFIED: P1 does not emit a verified-lemma attestation; only candidate intersections are measured.",
        },
        "outcomes": dict(sorted(outcome_counts.items())),
        "sample_details": sample_details,
        "limitations": [
            "LeXiK confidence A is a multi-source consensus, not a human gold standard; its source pool differs from Brody's FreeDict input but is not statistically independent of all linguistic traditions.",
            "Exact phonetic disagreement may reflect edition, dialect, or transcription conventions; FreeDict edition 0.4.1 notation remains historically unverified.",
            "LeXiK syllable dots instantiate its documented syllabification policy; agreement is a method comparison, not universal syllable truth.",
            "The fixed lexical sample is bounded to the declared filter and cannot support claims about all French forms.",
        ],
    }
    return summary


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--reference-dir", required=True, type=Path)
    parser.add_argument("--freedict-tei", required=True, type=Path)
    parser.add_argument("--source-manifest", required=True, type=Path)
    parser.add_argument("--sample-size", type=int, default=DEFAULT_SAMPLE_SIZE)
    parser.add_argument("--sample-offset", type=int, default=0,
                        help="Skip this many lower SHA-256-ranked eligible surfaces")
    parser.add_argument("--output", required=True, type=Path)
    parser.add_argument("--public-summary", type=Path)
    args = parser.parse_args(argv)
    result = run_evaluation(args.reference_dir, args.freedict_tei,
                            args.source_manifest, args.sample_size, args.sample_offset)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n",
                           encoding="utf-8")
    if args.public_summary:
        args.public_summary.parent.mkdir(parents=True, exist_ok=True)
        args.public_summary.write_text(
            json.dumps(public_summary(result), ensure_ascii=False, indent=2) + "\n",
            encoding="utf-8")
    print(json.dumps({"status": "PASS", "examples": result["inputs"]["lexik_examples"],
                      "output": str(args.output)}, ensure_ascii=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
