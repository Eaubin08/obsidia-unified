"""P0-P1: Historical Method Inventory (X92-X114) and Generalized Method Memory."""
from __future__ import annotations

import csv
import json
from pathlib import Path
from typing import Any, Dict, List

ROOT = Path(__file__).resolve().parents[1]
X115_DIR = ROOT / "x115-native-method-generalization-isolated"


def main() -> None:
    sources = [
        ("X92", "x92-source-audit-isolated/X92_SOURCE_AUDIT_REGISTRY_V2.jsonl"),
        ("X101", "x101-native-education-isolated/X101_HISTORICAL_LESSON_REGISTRY.jsonl"),
        ("X102_NEG", "x102-negative-experience-isolated/X102_NEGATIVE_EXPERIENCES.jsonl"),
        ("X102_REV", "x102-negative-experience-isolated/X102_METHOD_REVISION_HISTORY.jsonl"),
        ("X103", "x103-stabilization-and-hard-isolated/X103_EXPERIENCE_LEDGER.jsonl"),
        ("X104", "x104-continuous-native-autonomy-isolated/X104_EXPERIENCE_LEDGER.jsonl"),
        ("X106", "x106-native-learning-loop-isolated/X106_EXPERIENCE_LEDGER.jsonl"),
        ("X107", "x107-native-method-discovery-isolated/X107_EXPERIENCE_LEDGER.jsonl"),
        ("X108", "x108-relative-method-transfer-isolated/X108_EXPERIENCE_LEDGER.jsonl"),
        ("X109", "x109-native-method-robustness-isolated/X109_EXPERIENCE_LEDGER.jsonl"),
        ("X110", "x110-autonomous-repair-proof-isolated/X110_EXPERIENCE_LEDGER.jsonl"),
        ("X113", "x113-qwen-real-connection-isolated/X113_EXPERIENCE_LEDGER.jsonl"),
        ("X114", "x114-qwen-teaching-causality-isolated/X114_PROVENANCE_CHAIN.jsonl"),
    ]

    inv_rows = []
    for tag, rel in sources:
        p = ROOT / rel
        if not p.exists():
            continue
        rows = [json.loads(l) for l in p.read_text(encoding="utf-8").splitlines() if l.strip()]
        inv_rows.append({
            "source_pass": tag,
            "file": rel,
            "record_count": len(rows),
            "sample_keys": ";".join(sorted(rows[0].keys())[:8]) if rows else "",
        })

    with (X115_DIR / "X115_HISTORICAL_INVENTORY.csv").open("w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=list(inv_rows[0].keys()))
        w.writeheader()
        w.writerows(inv_rows)

    generalized_methods: List[Dict[str, Any]] = [
        {
            "method_id": "GM-01-KWARG-PROPAGATION",
            "origin_problem": "Number-ambiguous NP ('sheep') rejected in passive/subject slot (X82/X91/X106)",
            "demonstrated_cause": "Callee nominal_extent lacked contextual permission flag from caller",
            "cognitive_principle": "Propagate contextual permission flag from caller to callee without weakening negative guards",
            "python_implementation": "PROPAGATE_KWARG_TO_CALLEE (allow_ambiguous_number=True, in_subject=True)",
            "preconditions": ["language=en", "caller->callee relationship", "negative agreement guard active"],
            "transformation": "Pass contextual kwarg to callee",
            "invariants_preserved": ["KX108_ONLY", "readonly=True", "no INVALID pass"],
            "counterexamples": ["The old neighbors in the garden opens the letter."],
            "restrictions": ["Never bypass finite SUBJECT_VERB agreement"],
            "red_green_proof": "X106 W02/W06 (+16 PASS)",
            "non_regression_proof": "X102 V2 (0 regressions)",
            "provenance": "HISTORICAL / NATIVE_REUSED",
            "composable_with": ["GM-04-NEGATIVE-AGREEMENT-GUARD"],
        },
        {
            "method_id": "GM-02-DISJUNCTIVE-GUARD-EXTENSION",
            "origin_problem": "Trailing numeric token or relative verb pair rejected/collapsed prematurely (X89/X109)",
            "demonstrated_cause": "Closed whitelist/blacklist predicate omitted a valid structural case",
            "cognitive_principle": "Extend local predicate or negative guard with a strictly scoped, counterexample-checked condition",
            "python_implementation": "EXTEND_DISJUNCTIVE_GUARD / H2_GUARD_REPETITION_AFTER_RELATIVE_VERB",
            "preconditions": ["local token/slot guard", "disfluency/invalid counterexamples verified"],
            "transformation": "Add disjunctive condition or negative exception to guard",
            "invariants_preserved": ["Oral disfluencies preserved", "KX108_ONLY"],
            "counterexamples": ["Le le chat regarde le livre."],
            "restrictions": ["Must not disable global disfluency or invalid rejection"],
            "red_green_proof": "X109 H2 (9/9 PARTIAL -> PASS)",
            "non_regression_proof": "X109 (120/120), X107 (240/240)",
            "provenance": "NATIVE_ADAPTED (X109) / AGY (X89)",
            "composable_with": ["GM-04-NEGATIVE-AGREEMENT-GUARD", "GM-05-STACK-RELATIVE-BRACKETING"],
        },
        {
            "method_id": "GM-03-MOOD-SET-RELAXATION",
            "origin_problem": "Plural base verb tagged 'infinitive' rejected in EN subject relative (X95/X106)",
            "demonstrated_cause": "Singleton mood equality filter ('indicative') too narrow",
            "cognitive_principle": "Relax singleton morphological filter to attested compatible feature set",
            "python_implementation": "EXTEND_MOOD_FILTER_IN_FUNCTION ({'indicative','infinitive'})",
            "preconditions": ["language=en", "subject relative clause"],
            "transformation": "Replace equality check with set membership",
            "invariants_preserved": ["Invalid agreement still rejected"],
            "counterexamples": ["The calm guards in the garden opens the door."],
            "restrictions": ["Bounded subject relatives only"],
            "red_green_proof": "X106 W04 (+8 PASS)",
            "non_regression_proof": "X106 (0 regressions)",
            "provenance": "HISTORICAL / NATIVE_REUSED",
            "composable_with": ["GM-01-KWARG-PROPAGATION"],
        },
        {
            "method_id": "GM-04-NEGATIVE-AGREEMENT-GUARD",
            "origin_problem": "Overgeneralization of positive rules on plural-head+PP+singular-verb or subjectless 'Par+NP+est+PP' (X102/X113/X114)",
            "demonstrated_cause": "Missing fail-closed morphological/structural incompatibility check",
            "cognitive_principle": "Enforce fail-closed negative guard when subject/opener features contradict predicate form",
            "python_implementation": "GUARD_INCOMPATIBLE_SUBJECT_VERB_AGREEMENT / REJECT_PAR_PASSIVE_WITHOUT_SUBJECT",
            "preconditions": ["plural head or subjectless passive opener", "finite/participial predicate"],
            "transformation": "Mark SUBJECT_VERB INCOMPATIBLE or INVALID_PASSIVE_PAR_WITHOUT_SUBJECT",
            "invariants_preserved": ["Valid plural/singular agreements untouched"],
            "counterexamples": ["The old neighbors by the table open the door."],
            "restrictions": ["Must not reject valid plural+plural or active sentences"],
            "red_green_proof": "X102 V2 (4/4), X113 (5/5 fr_invalid_passive), X114 (C1>C2)",
            "non_regression_proof": "X113 (0 regressions)",
            "provenance": "AGY (X102) / QWEN_LESSON_COMPILED (X113/X114)",
            "composable_with": ["GM-02-DISJUNCTIVE-GUARD-EXTENSION"],
        },
        {
            "method_id": "GM-05-STACK-RELATIVE-BRACKETING",
            "origin_problem": "Nested que...qui... and right-branching qui...que... relatives lose outer/main predicates (X107/X110)",
            "demonstrated_cause": "Single-level clause merger collapses verbless relative or stops at inner chain",
            "cognitive_principle": "Bracket nested/chained relative spans with stack discipline and bind preposed object-gap antecedent",
            "python_implementation": "NESTED_RELATIVE_STACK_AND_OBJECT_GAP_BINDER + RIGHT_BRANCHING_OBJECT_RELATIVE_CHAIN_BINDER",
            "preconditions": ["bare NP antecedent", "explicit 'qui'/'que'/'qu\\'' pronouns"],
            "transformation": "Split relative chains, bind preposed_obj_np, emit main_after_relative",
            "invariants_preserved": ["AMBIGUOUS PP untouched", "INVALID passive untouched"],
            "counterexamples": ["Le garde observe le voisin avec la clé."],
            "restrictions": ["Requires finite verb recognition in each relative slot"],
            "red_green_proof": "X107 (48/48), X110 (450/450)",
            "non_regression_proof": "X111 (600/600 X110 replay)",
            "provenance": "TEACHER_SUPPLIED (E4 X107/X110)",
            "composable_with": ["GM-02-DISJUNCTIVE-GUARD-EXTENSION"],
        },
        {
            "method_id": "GM-06-AMBIGUITY-KX108-PRESERVATION",
            "origin_problem": "Forcing single attachment on PP ambiguity or insufficient evidence (X88)",
            "demonstrated_cause": "Premature disambiguation without semantic/corpus proof",
            "cognitive_principle": "Preserve unselected alternatives and hold under KX108_ONLY when evidence is insufficient",
            "python_implementation": "unselected_alts + KX108_ONLY boundary",
            "preconditions": ["AMBIGUOUS or INSUFFICIENT_EVIDENCE"],
            "transformation": "Emit unselected alternatives / PARTIAL hold",
            "invariants_preserved": ["0 false attachments", "readonly=True"],
            "counterexamples": ["Le garde observe le voisin avec la clé."],
            "restrictions": ["Never force PASS by relaxing oracle"],
            "red_green_proof": "X88-HARD (10K/10K)",
            "non_regression_proof": "X106-X114 (0 false attachments)",
            "provenance": "OBSIDURE_NATIVE",
            "composable_with": ["GM-01", "GM-02", "GM-04", "GM-05"],
        },
    ]

    (X115_DIR / "X115_GENERALIZED_METHOD_MEMORY.jsonl").write_text(
        "\n".join(json.dumps(m) for m in generalized_methods) + "\n", encoding="utf-8"
    )
    print("P0_INVENTORY_FILES:", len(inv_rows), "P1_GENERALIZED_METHODS:", len(generalized_methods))


if __name__ == "__main__":
    main()
