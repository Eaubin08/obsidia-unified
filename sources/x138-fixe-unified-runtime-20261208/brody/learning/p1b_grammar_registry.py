"""P1-B: Classify all 534 PARTIAL and 266 HOLD cases from C1_CERTIFICATION and build X98_GRAMMAR_FAILURE_REGISTRY.csv."""
from __future__ import annotations

import csv
import json
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CKPT_C1 = ROOT / "x97-isolated" / "_checkpoints" / "c1_cert.json"
CASES_JSONL = ROOT / "x97-isolated" / "independent_examiner" / "X97_CERTIFICATION_CASES.jsonl"
OUT_CSV = ROOT / "x98-convergence-isolated" / "X98_GRAMMAR_FAILURE_REGISTRY.csv"

CAUSE_MAP = {
    "passive_ambig_agent": {
        "first_cause_category": "Voix active/passive",
        "secondary_category": "Groupe nominal / Limitation d'un mécanisme du parseur",
        "first_faulty_transition": "noun_phrase_after -> nominal_extent(start) without allow_ambiguous_number=True (and trailing digit token drops AGENT)",
        "minimal_counterexample": "This kind neighbor was seen by the sheep (200001).",
        "expected_relations": "SUBJECT=1, DIRECT_OBJECT=0, AGENT=1",
        "upstream_info_present": "determiner+noun+passive_aux+past_participle+by+the+sheep",
        "lost_in_projection": "AGENT(g3, 'the sheep') dropped under x89_no_obj_ambig or trailing parenthetical digit",
        "repair_owner": "OBSIDURE_NATIVE_PROPOSAL (DISC-METH-3847E760 for allow_ambiguous_number; trailing digit in AGENT remains parser limit)",
    },
    "composed_subj_digit": {
        "first_cause_category": "Groupe verbal",
        "secondary_category": "Limitation d'un mécanisme du parseur / Homographes",
        "first_faulty_transition": "_parse_english_single trailing-token guard omits words[cursor].isdigit() in x89_no_digit profile",
        "minimal_counterexample": "This tall sheep read the letter (200003).",
        "expected_relations": "SUBJECT=1, DIRECT_OBJECT=1, AGENT=0",
        "upstream_info_present": "determiner+adj+noun('sheep')+verb('read')+det+noun('letter')+digit",
        "lost_in_projection": "VERBAL_CHAIN_UNRESOLVED -> 0 SUBJECT, 0 DIRECT_OBJECT",
        "repair_owner": "HOLD_MISSING_PRIMITIVE (DISC-METH-AF9797A3; no generic AST op to extend trailing-token guard)",
    },
    "fr_nested_obj_rel_limit": {
        "first_cause_category": "Proposition relative",
        "secondary_category": "Coréférence / Limitation d'un mécanisme du parseur",
        "first_faulty_transition": "french_grammar nested object relative ('que') containing subject relative ('qui') fails attachment to matrix verb",
        "minimal_counterexample": "Le juge que le voisin qui regarde le livre observe ferme la porte (200006).",
        "expected_relations": "SUBJECT=3, DIRECT_OBJECT=3, AGENT=0",
        "upstream_info_present": "3 clauses ('Le juge ... ferme la porte', 'que le voisin ... observe', 'qui regarde le livre')",
        "lost_in_projection": "RELATIVE_ATTACHMENT_UNRESOLVED + IMPLICIT_SUBJECT on matrix predicate u1",
        "repair_owner": "HOLD_MISSING_PRIMITIVE (DISC-METH-47A0C22E; requires structural relative coreference primitive)",
    },
}


def main() -> None:
    c1 = json.loads(CKPT_C1.read_text(encoding="utf-8"))
    cases_by_id = {}
    for line in CASES_JSONL.read_text(encoding="utf-8").splitlines():
        if line.strip():
            obj = json.loads(line)
            cases_by_id[obj["challenge_id"]] = obj

    rows = []
    counts = Counter()
    for r in c1["detailed"]:
        verdict = r["verdict"]
        if verdict == "PASS":
            continue
        subcat = r["subcategory"]
        meta = CAUSE_MAP[subcat]
        case = cases_by_id.get(r["challenge_id"], {})
        counts[(verdict, subcat, meta["first_cause_category"])] += 1
        rows.append({
            "challenge_id": r["challenge_id"],
            "verdict_c1": verdict,
            "category": r["category"],
            "subcategory": subcat,
            "language": r["language"],
            "depth": r["depth"],
            "base_profile": case.get("base_profile", ""),
            "first_cause_category": meta["first_cause_category"],
            "secondary_category": meta["secondary_category"],
            "first_faulty_transition": meta["first_faulty_transition"],
            "minimal_counterexample": meta["minimal_counterexample"],
            "expected_relations": meta["expected_relations"],
            "observed_subject": r["subject"],
            "observed_direct_object": r["direct_object"],
            "observed_agent": r["agent"],
            "upstream_info_present": meta["upstream_info_present"],
            "lost_in_projection": meta["lost_in_projection"],
            "repair_owner": meta["repair_owner"],
        })

    with OUT_CSV.open("w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        w.writeheader()
        w.writerows(rows)

    print(f"Wrote {len(rows)} rows to {OUT_CSV}")
    for k, v in sorted(counts.items()):
        print(f"  {k}: {v}")


if __name__ == "__main__":
    main()
