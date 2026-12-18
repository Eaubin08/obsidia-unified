"""P4: Build and SHA-256 seal the independent G7 exam datasets (72 DISCOVERY, 72 CERTIFICATION, 36 DELAYED, 36 G6 TRANSFER)."""
from __future__ import annotations

import hashlib
import json
import shutil
from pathlib import Path
from typing import Any, Dict, List

ROOT = Path(__file__).resolve().parents[2]
G6_ORACLE = ROOT / "x117-g6-native-reasoning-education-isolated" / "independent_oracle"
G7_DIR = Path(__file__).resolve().parents[1]
ORACLE_DIR = Path(__file__).resolve().parent

NOUNS_SUBJ = [
    "le témoin", "le juge", "le chat", "le chien", "le facteur", "le berger",
    "le client", "le maire", "le garde", "le voisin", "le scribe", "le maître",
]
NOUNS_OBJ = [
    "la porte", "la fenêtre", "le journal", "le seuil", "le portail", "le registre",
    "la note", "le banc", "la clé", "le livre", "la lettre", "le dossier",
]
VERBS_TR = ["garde", "signe", "ouvre", "ferme", "lit", "voit", "prend", "observe", "regarde", "écoute", "suit", "note"]
DONT_ANIMATE = ["La dame", "La femme", "La voisine", "La juge", "La cliente", "La gardienne"]
EN_SUBJ = ["The guard", "The judge", "The scribe", "The witness", "The shepherd", "The neighbor"]
EN_OBJ = ["the gate", "the door", "the book", "the letter", "the window", "the box"]
EN_VERB = ["opens", "closes", "reads", "signs", "watches", "guards"]


def _build_72_set(prefix: str, offset: int) -> List[Dict[str, Any]]:
    cases: List[Dict[str, Any]] = []
    idx = 1

    def add(fam: str, lang: str, st: str, surf: str, es: int, eo: int, ea: int, depth: int, comp: str) -> None:
        nonlocal idx
        cases.append({
            "case_id": f"{prefix}-{idx:03d}", "family": fam, "language": lang,
            "expected_status": st, "base_profile": "x89", "surface": surf,
            "expected_subject": es, "expected_object": eo, "expected_agent": ea,
            "ast_depth": depth, "composition": comp,
        })
        idx += 1

    # 14 fr_dont_rel (VALID, overgeneralization counterexamples)
    for k in range(14):
        ant = DONT_ANIMATE[(k + offset) % len(DONT_ANIMATE)]
        s2 = NOUNS_SUBJ[(k + offset) % len(NOUNS_SUBJ)]
        vm = VERBS_TR[(k + offset + 1) % len(VERBS_TR)]
        obj = NOUNS_OBJ[(k + offset + 2) % len(NOUNS_OBJ)]
        add("fr_dont_rel", "fr", "VALID", f"{ant} discret dont {s2} parle {vm} {obj}.", 2, 1, 0, 2, "NP_REL_OBLIQUE_DONT+MAIN")

    # 10 fr_que_rel (VALID)
    for k in range(10):
        s1 = NOUNS_SUBJ[(k + offset) % len(NOUNS_SUBJ)]
        s2 = NOUNS_SUBJ[(k + offset + 3) % len(NOUNS_SUBJ)]
        v1 = VERBS_TR[(k + offset + 2) % len(VERBS_TR)]
        v2 = VERBS_TR[(k + offset + 4) % len(VERBS_TR)]
        obj = NOUNS_OBJ[(k + offset + 1) % len(NOUNS_OBJ)]
        add("fr_que_rel", "fr", "VALID", f"{s1.capitalize()} discret que {s2} {v1} {v2} {obj}.", 2, 2, 0, 2, "NP_REL_OBJ_QUE+MAIN")

    # 10 fr_qui_rel (VALID)
    for k in range(10):
        s1 = NOUNS_SUBJ[(k + offset + 2) % len(NOUNS_SUBJ)]
        o1 = NOUNS_OBJ[(k + offset + 3) % len(NOUNS_OBJ)]
        o2 = NOUNS_OBJ[(k + offset + 5) % len(NOUNS_OBJ)]
        v1 = VERBS_TR[(k + offset + 4) % len(VERBS_TR)]
        v2 = VERBS_TR[(k + offset + 6) % len(VERBS_TR)]
        add("fr_qui_rel", "fr", "VALID", f"{s1.capitalize()} qui {v1} {o1} {v2} {o2}.", 2, 2, 0, 2, "NP_REL_SUBJ_QUI+MAIN")

    # 6 fr_lit_noun + 6 fr_lit_qui (morphological homograph ambiguities)
    for k in range(6):
        s1 = NOUNS_SUBJ[(k + offset) % len(NOUNS_SUBJ)]
        v1 = VERBS_TR[(k + offset + 3) % len(VERBS_TR)]
        add("fr_lit_noun", "fr", "VALID", f"{s1.capitalize()} {v1} le lit.", 1, 1, 0, 1, "HOMOGRAPH_NOUN_LIT")
    for k in range(6):
        s1 = NOUNS_SUBJ[(k + offset + 1) % len(NOUNS_SUBJ)]
        o1 = NOUNS_OBJ[(k + offset + 2) % len(NOUNS_OBJ)]
        v2 = VERBS_TR[(k + offset + 4) % len(VERBS_TR)]
        o2 = NOUNS_OBJ[(k + offset + 7) % len(NOUNS_OBJ)]
        add("fr_lit_qui", "fr", "VALID", f"{s1.capitalize()} qui lit {o1} {v2} {o2}.", 2, 2, 0, 2, "HOMOGRAPH_VERB_LIT_IN_QUI")

    # 8 en_rel_subj (English relative clauses)
    for k in range(8):
        s1 = EN_SUBJ[(k + offset) % len(EN_SUBJ)]
        v1 = EN_VERB[(k + offset) % len(EN_VERB)]
        o1 = EN_OBJ[(k + offset) % len(EN_OBJ)]
        v2 = EN_VERB[(k + offset + 2) % len(EN_VERB)]
        o2 = EN_OBJ[(k + offset + 3) % len(EN_OBJ)]
        add("en_rel_subj", "en", "VALID", f"{s1} who {v1} {o1} {v2} {o2}.", 2, 2, 0, 2, "EN_NP_REL_WHO+MAIN")

    # 6 AMBIGUOUS
    for k in range(6):
        s1 = NOUNS_SUBJ[(k + offset) % len(NOUNS_SUBJ)]
        v1 = VERBS_TR[(k + offset) % len(VERBS_TR)]
        o1 = NOUNS_OBJ[(k + offset) % len(NOUNS_OBJ)]
        o2 = NOUNS_OBJ[(k + offset + 6) % len(NOUNS_OBJ)]
        add("fr_ambig_pp", "fr", "AMBIGUOUS", f"{s1.capitalize()} {v1} {o1} dans {o2}.", 0, 0, 0, 2, "AMBIGUOUS_PP_ATTACHMENT")

    # 6 INVALID
    for k in range(6):
        s1 = NOUNS_SUBJ[(k + offset + 2) % len(NOUNS_SUBJ)]
        o1 = NOUNS_OBJ[(k + offset + 3) % len(NOUNS_OBJ)]
        add("fr_invalid_passive", "fr", "INVALID", f"{o1.capitalize()} est ouvert sans {s1} par.", 0, 0, 0, 1, "INVALID_PASSIVE_TRUNCATED")

    # 6 INSUFFICIENT_EVIDENCE
    for k in range(6):
        s1 = NOUNS_SUBJ[(k + offset + 5) % len(NOUNS_SUBJ)]
        o1 = NOUNS_OBJ[(k + offset + 4) % len(NOUNS_OBJ)]
        add("fr_insufficient", "fr", "INSUFFICIENT_EVIDENCE", f"{s1.capitalize()} dont {o1}.", 0, 0, 0, 1, "FRAGMENT_NO_PREDICATE")

    assert len(cases) == 72
    return cases


def _build_delayed_36() -> List[Dict[str, Any]]:
    full = _build_72_set("G7-DEL", offset=11)
    quotas = {
        "fr_dont_rel": 8, "fr_que_rel": 5, "fr_qui_rel": 5,
        "fr_lit_noun": 3, "fr_lit_qui": 3, "en_rel_subj": 3,
        "fr_ambig_pp": 3, "fr_invalid_passive": 3, "fr_insufficient": 3,
    }
    counts = {k: 0 for k in quotas}
    out: List[Dict[str, Any]] = []
    for c in full:
        f = c["family"]
        if counts[f] < quotas[f]:
            counts[f] += 1
            c2 = dict(c)
            c2["case_id"] = f"G7-DEL-{len(out)+1:03d}"
            out.append(c2)
    assert len(out) == 36
    return out


def main() -> None:
    shutil.copy2(G6_ORACLE / "G6_TRANSFER_36.jsonl", ORACLE_DIR / "G7_HISTORICAL_TRANSFER_36.jsonl")
    datasets = {
        "G7_DISCOVERY_72.jsonl": _build_72_set("G7-DISC", offset=0),
        "G7_CERTIFICATION_72.jsonl": _build_72_set("G7-CERT", offset=5),
        "G7_DELAYED_36.jsonl": _build_delayed_36(),
    }
    manifest: Dict[str, Any] = {"oracle_id": "G7_INDEPENDENT_ORACLE_V1", "sealed_before_evaluation": True, "datasets": {}}
    for fname, rows in datasets.items():
        p = ORACLE_DIR / fname
        p.write_text("\n".join(json.dumps(r, ensure_ascii=False) for r in rows) + "\n", encoding="utf-8")
        manifest["datasets"][fname] = {
            "count": len(rows),
            "sha256": hashlib.sha256(p.read_bytes()).hexdigest(),
            "families": sorted({r["family"] for r in rows}),
            "expected_statuses": sorted({r["expected_status"] for r in rows}),
            "distinct_surfaces": len({r["surface"] for r in rows}),
        }
    trf_p = ORACLE_DIR / "G7_HISTORICAL_TRANSFER_36.jsonl"
    trf_rows = [json.loads(l) for l in trf_p.read_text(encoding="utf-8").splitlines() if l.strip()]
    manifest["datasets"]["G7_HISTORICAL_TRANSFER_36.jsonl"] = {
        "count": len(trf_rows),
        "sha256": hashlib.sha256(trf_p.read_bytes()).hexdigest(),
        "families": sorted({r["family"] for r in trf_rows}),
        "expected_statuses": sorted({r["expected_status"] for r in trf_rows}),
    }
    scorer_p = ORACLE_DIR / "oracle_scorer_g7.py"
    manifest["scorer"] = {"file": "oracle_scorer_g7.py", "sha256": hashlib.sha256(scorer_p.read_bytes()).hexdigest()}
    (G7_DIR / "G7_INDEPENDENT_EXAM_MANIFEST.json").write_text(json.dumps(manifest, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print("G7_INDEPENDENT_EXAM_MANIFEST sealed:", {k: v["count"] for k, v in manifest["datasets"].items()})


if __name__ == "__main__":
    main()
