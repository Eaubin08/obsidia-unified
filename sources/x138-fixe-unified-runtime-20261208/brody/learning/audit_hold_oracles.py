from __future__ import annotations

import csv
import json
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "evals" / "x25"
HOLD = {
    "vocabulary": ("lexical_corpus.lookup_surface_form", "test_x21_vocabulary_oracle_uses_pinned_lexical_rows", "Token/source_id/surface/language; not full lexical competence."),
    "morphology": ("lexical_corpus.lookup_surface_form", "test_x21_morphology_oracle_preserves_attested_analyses_in_parser_token", "Attested alternatives preservation; not full paradigm accuracy."),
    "noun_groups": ("parse_utterance / parse_english_utterance", "test_x21_noun_group_oracle_checks_exact_np_extent_and_lexical_head", "X24 has subject span/text and NP shape; complete head/modifier annotations are not available for every phrase."),
    "objects_recipients": ("english_grammar ditransitive allowlist", "test_x21_recipient_oracle_checks_separate_source_bound_theme_and_recipient", "X24 annotates complement class but not recipient/theme role spans in all cases."),
    "grammatical_ambiguity": ("native parser alternatives", "test_x21_ambiguity_oracle_retains_passive_or_state_alternatives", "One scoped ambiguity contract; no complete ambiguity inventory/oracle for all X24 phrases."),
    "pronouns_coreference": ("communication.project_communication", "test_x21_pronoun_reference_oracle_keeps_candidates_unselected", "Candidate-preservation invariant; X24 has no independent antecedent gold for all references."),
    "grammar_correction": ("native_grammar_correction.build_grammar_correction_advisory", "test_x21_grammar_correction_oracle_is_source_bound_and_never_applied", "Consultative/source-bound invariant; X24 lacks comprehensive erroneous-input correction labels."),
    "idioms": ("expressive_structures.project_expressive_structures", "test_x21_idiom_oracle_refuses_incompatible_p1_schema_without_promotion", "INPUT_SCHEMA_BLOCKED: producer requires BRODY_STRUCTURAL_LANGUAGE_V0; X24 P1 output is V1."),
    "discourse_context": ("communication.project_communication", "test_x21_discourse_context_oracle_preserves_explicit_context_provenance", "Explicit-context boundary contract; no independent discourse-context labels in X24."),
    "native_generation": ("native_realization.realize_semantic_relation", "test_x21_native_generation_oracle_uses_structured_native_realizer", "Structured-input-to-text contract; X24 supplies text-to-analysis inputs, so generation is not evaluated."),
}


def main() -> None:
    family_stats = {name: Counter() for name in HOLD}
    for path in sorted((ROOT / "evals" / "x24").glob("*.jsonl")):
        with path.open(encoding="utf-8") as stream:
            for line in stream:
                row = json.loads(line)
                family = row["family"]
                if family not in HOLD:
                    continue
                s = family_stats[family]
                s["cases"] += 1
                fs = row.get("oracle", {}).get("features", [])
                s["features"] += len(fs)
                s["head_lemma_features"] += sum(bool(f.get("head_text") and f.get("lemma")) for f in fs)
                s["morph_feature_rows"] += sum(bool(f.get("head_text") and f.get("lemma") and f.get("aspect") and f.get("number")) for f in fs)
                s["subject_span_text_features"] += sum(bool(f.get("subject_span") and f.get("subject_text")) for f in fs)
                s["known_complement_features"] += sum(f.get("complement") in {"OBJECT", "PP", "PREDICATIVE"} for f in fs)
                tree = row.get("tree", {})
                s["pronoun_subject_cases"] += sum(c.get("subject", {}).get("shape") == "PRONOUN" for c in tree.get("clauses", []))
                s["explicit_ambiguity_cases"] += tree.get("predicate_form") == "PARTICIPIAL_AMBIGUOUS"
                s["explicit_context_cases"] += bool(row.get("context") or row.get("dialogue_context"))
                s["structured_generation_cases"] += bool(row.get("semantic_input") or row.get("realization_request"))
                s["explicit_correction_gold_cases"] += bool(row.get("correction_oracle") or row.get("expected_proposals"))
                s["idiom_input_contract_cases"] += bool(row.get("idiom_contract"))
    rows = []
    for family, (producer, test, limit) in HOLD.items():
        stats = family_stats[family]
        rows.append({
            "family": family, "x24_cases": stats["cases"], "scoped_producer": producer,
            "existing_contract_test": test, "scoped_contract_status": "TESTED_IN_X25_TARGETED_SUITE",
            "x24_independent_oracle_fields": ";".join(sorted({
                "head_text+lemma" if stats["head_lemma_features"] else "",
                "aspect+number" if stats["morph_feature_rows"] else "",
                "subject_span+subject_text" if stats["subject_span_text_features"] else "",
                "complement_kind" if stats["known_complement_features"] else "",
                "pronoun_shape" if stats["pronoun_subject_cases"] else "",
                "predicate_form_ambiguity" if stats["explicit_ambiguity_cases"] else "",
                "explicit_context" if stats["explicit_context_cases"] else "",
                "structured_generation_input" if stats["structured_generation_cases"] else "",
                "explicit_correction_gold" if stats["explicit_correction_gold_cases"] else "",
                "idiom_contract_input" if stats["idiom_input_contract_cases"] else "",
            } - {""})),
            "scoped_counts": json.dumps({k: v for k, v in stats.items() if v}, sort_keys=True),
            "broad_family_status": "HOLD", "limitation": limit,
        })
    out = OUT / "x25_hold_oracle_coverage.csv"
    with out.open("w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)
    print(json.dumps({"rows": len(rows), "all_600_per_family": all(r["x24_cases"] == 600 for r in rows),
                      "broad_hold_retained": all(r["broad_family_status"] == "HOLD" for r in rows),
                      "path": str(out)}, indent=2))


if __name__ == "__main__":
    main()
