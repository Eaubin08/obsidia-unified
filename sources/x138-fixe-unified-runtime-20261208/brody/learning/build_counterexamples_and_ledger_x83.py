"""Build X83_MINIMIZED_COUNTEREXAMPLES.jsonl, X83_EXPERIENCE_LEDGER.jsonl, and X83_INFORMATION_INTEGRITY.csv."""
import csv
import hashlib
import json
from pathlib import Path
import bootstrap  # noqa: F401
from brody.linguistic.french_grammar import parse_utterance

HERE = Path(__file__).resolve().parent


def main():
    counterexamples = [
        {
            "id": "CE-X83-01",
            "original": "That young guard closes the young old door because that guard of the dog opens the books.",
            "minimized": "That guard of the dog opens the books.",
            "language": "en",
            "axis": "B4_AMBIG",
            "classification": "PRODUCER_DEFECT",
            "first_faulty_layer": "nominal_extent / extend_nominal (english_grammar.py)",
            "root_cause": "extend_nominal passed allow_ambiguous_number=True on of-PP child, disabling verb-break on homograph verb 'opens' followed by determiner 'the'.",
            "repaired": True,
            "red_green_test": "tests/test_x83_adversarial_repairs.py::test_x83_subject_with_of_pp_before_homograph_verb",
        },
        {
            "id": "CE-X83-02",
            "original": "Those neighbors do not open the quiet books.",
            "minimized": "Those neighbors open the books.",
            "language": "en",
            "axis": "B5_METAMORPHIC",
            "classification": "PRODUCER_DEFECT",
            "first_faulty_layer": "nominal_extent (english_grammar.py)",
            "root_cause": "'books' only has V;PRS;3;SG in unimorph_eng; regular -s plural of attested SG noun 'book' was blocked under 'the' even in object position (allow_ambiguous_number=True).",
            "repaired": True,
            "red_green_test": "tests/test_x83_adversarial_repairs.py::test_x83_regular_plural_books_in_object_position",
        },
        {
            "id": "CE-X83-03",
            "original": "Running fast.",
            "minimized": "Running fast.",
            "language": "en",
            "axis": "B1_MORPH",
            "classification": "PRODUCER_DEFECT",
            "first_faulty_layer": "_parse_english_single early PARTIAL return (english_grammar.py)",
            "root_cause": "Early PARTIAL return when subj_i is None omitted the 'boundary' dict (readonly=True, decision_authority=KX108_ONLY).",
            "repaired": True,
            "red_green_test": "tests/test_x83_adversarial_repairs.py::test_x83_partial_subject_unresolved_preserves_boundary",
        },
        {
            "id": "CE-X83-04",
            "original": "Le bon juge ne ferme pas cette brave sage porte du chien.",
            "minimized": "Le bon juge ne ferme pas cette porte.",
            "language": "fr",
            "axis": "B5_METAMORPHIC",
            "classification": "INCOMPLETE_CONTRACT",
            "first_faulty_layer": "morphalou_3_1 corpus gender entry for epicene 'juge'",
            "root_cause": "morphalou_3_1 lists 'juge' as fem only, causing masc/fem agreement rejection with 'Le bon'; ne+verb guard added for general prenominal slots.",
            "repaired": False,
            "red_green_test": "documented_open_corpus_limit",
        },
        {
            "id": "CE-X83-05",
            "original": "Ce bon brave facteur du facteur ne regarde pas la bone porte du chat.",
            "minimized": "la bone porte",
            "language": "fr",
            "axis": "B1_MORPH",
            "classification": "ORACLE_DEFECT",
            "first_faulty_layer": "fuzz_engine_x83._fr_np",
            "root_cause": "Fuzzer adjective feminization produced unattested 'bone' instead of 'bonne'.",
            "repaired": False,
            "red_green_test": "fuzzer_generator_artifact",
        },
        {
            "id": "CE-X83-06",
            "original": "These tall calm dogs of the guard close the brave kind doors and those young neighbors of this doctor do not open those young letters.",
            "minimized": "those young neighbors of this doctor do not open those young letters.",
            "language": "en",
            "axis": "B2_SYNTAX",
            "classification": "PRODUCER_DEFECT",
            "first_faulty_layer": "nominal_subject_extent / extend_nominal + do-negation",
            "root_cause": "Plural head 'neighbors' + singular of-PP 'this doctor' before 'do not open' remains an open structural limit.",
            "repaired": False,
            "red_green_test": "open_limit_for_x84",
        },
    ]

    with (HERE / "X83_MINIMIZED_COUNTEREXAMPLES.jsonl").open("w", encoding="utf8", newline="\n") as f:
        for ce in counterexamples:
            sa = parse_utterance(ce["minimized"], language=ce["language"]).structural_analysis
            ce["current_observed_relations"] = [d["relation"] for d in sa["dependencies"]]
            ce["sha256"] = hashlib.sha256(json.dumps(ce, sort_keys=True).encode("utf8")).hexdigest()[:16]
            f.write(json.dumps(ce, ensure_ascii=False) + "\n")

    # Experience ledger (isolated, zero writes to Native Memory)
    ledger = []
    for ce in counterexamples:
        ledger.append({
            "experience_id": f"EXP-{ce['id']}",
            "native_memory_write": False,
            "initial_text": ce["original"],
            "minimized_counterexample": ce["minimized"],
            "language": ce["language"],
            "mutation_axis": ce["axis"],
            "classification": ce["classification"],
            "first_faulty_layer": ce["first_faulty_layer"],
            "rule_repaired": ce["root_cause"],
            "repaired": ce["repaired"],
            "red_green_test": ce["red_green_test"],
            "provenance": "F10-X83 isolated adversarial fuzzing",
            "entry_sha256": ce["sha256"],
        })
    with (HERE / "X83_EXPERIENCE_LEDGER.jsonl").open("w", encoding="utf8", newline="\n") as f:
        for entry in ledger:
            f.write(json.dumps(entry, ensure_ascii=False) + "\n")

    # Information integrity CSV
    info_cases = [
        ("II-X83-01", "en", "That guard of the dog opens the books."),
        ("II-X83-02", "en", "Those neighbors do not open the quiet books."),
        ("II-X83-03", "en", "Running fast."),
        ("II-X83-04", "fr", "Ce petit joli brave gardien lit la jeune grande sage lettre."),
        ("II-X83-05", "en", "The dog reads the letter and the cat watches the door."),
    ]
    info_rows = []
    for cid, lang, sent in info_cases:
        sa = parse_utterance(sent, language=lang).structural_analysis
        b = sa.get("boundary", {})
        unattested = [
            t["raw"] for t in sa["tokens"]
            if t.get("selected_nature") in {"NOUN", "VERB", "ADJECTIVE"} and t.get("lexical_status") != "ATTESTED"
        ]
        ok = bool(b.get("readonly")) and b.get("decision_authority") == "KX108_ONLY" and not unattested
        info_rows.append({
            "case_id": cid, "language": lang, "sentence": sent,
            "tokens": len(sa["tokens"]), "groups": len(sa["groups"]),
            "dependencies": len(sa["dependencies"]), "unattested_content_tokens": len(unattested),
            "readonly": b.get("readonly"), "decision_authority": b.get("decision_authority"),
            "status": "PASS" if ok else "FAIL",
        })
    with (HERE / "X83_INFORMATION_INTEGRITY.csv").open("w", newline="", encoding="utf8") as f:
        w = csv.DictWriter(f, fieldnames=list(info_rows[0].keys()))
        w.writeheader()
        w.writerows(info_rows)

    print("Wrote X83_MINIMIZED_COUNTEREXAMPLES.jsonl, X83_EXPERIENCE_LEDGER.jsonl, X83_INFORMATION_INTEGRITY.csv")


if __name__ == "__main__":
    main()
