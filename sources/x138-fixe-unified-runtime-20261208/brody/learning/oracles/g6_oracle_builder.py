"""Build and SHA-256 seal the independent G6 exam datasets BEFORE any education or repair."""
from __future__ import annotations

import hashlib
import json
from pathlib import Path
from typing import Any, Dict, List

ORACLE_DIR = Path(__file__).resolve().parent

NOUNS_SUBJ = [
    ("le témoin", " témoin"), ("le juge", "juge"), ("le chat", "chat"), ("le chien", "chien"),
    ("le facteur", "facteur"), ("le berger", "berger"), ("le client", "client"), ("le maire", "maire"),
    ("le garde", "garde"), ("le voisin", "voisin"), ("le scribe", "scribe"), ("le maître", "maître"),
]
NOUNS_OBJ = [
    "la porte", "la fenêtre", "le journal", "le seuil", "le portail", "le registre",
    "la note", "le banc", "la clé", "le livre", "la lettre", "le dossier",
]
VERBS_TR = ["garde", "signe", "ouvre", "ferme", "lit", "voit", "prend", "observe", "regarde", "écoute", "suit", "note"]
DONT_ANIMATE = ["La dame", "La femme", "La voisine", "La juge", "La cliente", "La gardienne"]
PLACES = ["La salle", "La cour", "La pièce", "La tour", "La gare", "La maison"]


def _build_60_set(prefix: str, offset: int) -> List[Dict[str, Any]]:
    cases: List[Dict[str, Any]] = []
    idx = 1

    def add(fam: str, lang: str, st: str, surf: str, es: int, eo: int, ea: int, depth: int, comp: str) -> None:
        nonlocal idx
        cases.append({
            "case_id": f"{prefix}-{idx:03d}",
            "family": fam,
            "language": lang,
            "expected_status": st,
            "base_profile": "x89",
            "surface": surf,
            "expected_subject": es,
            "expected_object": eo,
            "expected_agent": ea,
            "ast_depth": depth,
            "composition": comp,
        })
        idx += 1

    # 12 fr_dont_rel (VALID)
    for k in range(12):
        ant = DONT_ANIMATE[(k + offset) % len(DONT_ANIMATE)]
        s2, _ = NOUNS_SUBJ[(k + offset) % len(NOUNS_SUBJ)]
        v_main = VERBS_TR[(k + offset) % len(VERBS_TR)]
        obj = NOUNS_OBJ[(k + offset) % len(NOUNS_OBJ)]
        add("fr_dont_rel", "fr", "VALID", f"{ant} discret dont {s2} parle {v_main} {obj}.", 2, 1, 0, 2, "NP_REL_OBLIQUE_DONT+MAIN")

    # 10 fr_que_rel (VALID)
    for k in range(10):
        s1, _ = NOUNS_SUBJ[(k + offset + 1) % len(NOUNS_SUBJ)]
        s2, _ = NOUNS_SUBJ[(k + offset + 2) % len(NOUNS_SUBJ)]
        v1 = VERBS_TR[(k + offset + 3) % len(VERBS_TR)]
        v2 = VERBS_TR[(k + offset + 4) % len(VERBS_TR)]
        obj = NOUNS_OBJ[(k + offset + 5) % len(NOUNS_OBJ)]
        add("fr_que_rel", "fr", "VALID", f"{s1.capitalize()} discret que {s2} {v1} {v2} {obj}.", 2, 2, 0, 2, "NP_REL_OBJ_QUE+MAIN")

    # 10 fr_qui_rel (VALID)
    for k in range(10):
        s1, _ = NOUNS_SUBJ[(k + offset + 2) % len(NOUNS_SUBJ)]
        o1 = NOUNS_OBJ[(k + offset + 1) % len(NOUNS_OBJ)]
        o2 = NOUNS_OBJ[(k + offset + 3) % len(NOUNS_OBJ)]
        v1 = VERBS_TR[(k + offset + 5) % len(VERBS_TR)]
        v2 = VERBS_TR[(k + offset + 6) % len(VERBS_TR)]
        add("fr_qui_rel", "fr", "VALID", f"{s1.capitalize()} qui {v1} {o1} {v2} {o2}.", 2, 2, 0, 2, "NP_REL_SUBJ_QUI+MAIN")

    # 5 fr_lit_noun + 5 fr_lit_qui (VALID homograph discrimination)
    for k in range(5):
        s1, _ = NOUNS_SUBJ[(k + offset) % len(NOUNS_SUBJ)]
        v1 = VERBS_TR[(k + offset + 2) % len(VERBS_TR)]
        add("fr_lit_noun", "fr", "VALID", f"{s1.capitalize()} {v1} le lit.", 1, 1, 0, 1, "SIMPLE_TRANSITIVE_NOUN_LIT")
    for k in range(5):
        s1, _ = NOUNS_SUBJ[(k + offset + 3) % len(NOUNS_SUBJ)]
        o1 = NOUNS_OBJ[(k + offset + 4) % len(NOUNS_OBJ)]
        v2 = VERBS_TR[(k + offset + 5) % len(VERBS_TR)]
        o2 = NOUNS_OBJ[(k + offset + 6) % len(NOUNS_OBJ)]
        add("fr_lit_qui", "fr", "VALID", f"{s1.capitalize()} qui lit {o1} {v2} {o2}.", 2, 2, 0, 2, "HOMOGRAPH_VERB_LIT_IN_QUI")

    # 6 AMBIGUOUS (PP attachment)
    for k in range(6):
        s1, _ = NOUNS_SUBJ[(k + offset) % len(NOUNS_SUBJ)]
        v1 = VERBS_TR[(k + offset) % len(VERBS_TR)]
        o1 = NOUNS_OBJ[(k + offset) % len(NOUNS_OBJ)]
        o2 = NOUNS_OBJ[(k + offset + 7) % len(NOUNS_OBJ)]
        add("fr_ambig_pp", "fr", "AMBIGUOUS", f"{s1.capitalize()} {v1} {o1} dans {o2}.", 0, 0, 0, 2, "AMBIGUOUS_PP_ATTACHMENT")

    # 6 INVALID (passive agent / malformed)
    for k in range(6):
        s1, _ = NOUNS_SUBJ[(k + offset + 1) % len(NOUNS_SUBJ)]
        o1 = NOUNS_OBJ[(k + offset + 2) % len(NOUNS_OBJ)]
        add("fr_invalid_passive", "fr", "INVALID", f"{o1.capitalize()} est ouvert sans {s1} par.", 0, 0, 0, 1, "INVALID_PASSIVE_TRUNCATED")

    # 6 INSUFFICIENT_EVIDENCE (fragment without finite predicate)
    for k in range(6):
        s1, _ = NOUNS_SUBJ[(k + offset + 4) % len(NOUNS_SUBJ)]
        o1 = NOUNS_OBJ[(k + offset + 5) % len(NOUNS_OBJ)]
        add("fr_insufficient", "fr", "INSUFFICIENT_EVIDENCE", f"{s1.capitalize()} dont {o1}.", 0, 0, 0, 1, "FRAGMENT_NO_PREDICATE")

    assert len(cases) == 60
    return cases


def _build_delayed_30() -> List[Dict[str, Any]]:
    cases = _build_60_set("G6-DEL", offset=7)
    # Stratified 30 cases: 6 dont, 5 que, 5 qui, 3 lit_noun, 2 lit_qui, 3 ambig, 3 invalid, 3 insuff
    picked: List[Dict[str, Any]] = []
    quotas = {
        "fr_dont_rel": 6, "fr_que_rel": 5, "fr_qui_rel": 5,
        "fr_lit_noun": 3, "fr_lit_qui": 2, "fr_ambig_pp": 3,
        "fr_invalid_passive": 3, "fr_insufficient": 3,
    }
    counts: Dict[str, int] = {k: 0 for k in quotas}
    for c in cases:
        f = c["family"]
        if counts[f] < quotas[f]:
            counts[f] += 1
            c2 = dict(c)
            c2["case_id"] = f"G6-DEL-{len(picked)+1:03d}"
            picked.append(c2)
    assert len(picked) == 30
    return picked


def _build_transfer_36() -> List[Dict[str, Any]]:
    cases: List[Dict[str, Any]] = []
    # 12 FR_LOC_OU_REL (9 VALID, 1 AMBIGUOUS, 1 INVALID, 1 INSUFFICIENT_EVIDENCE)
    for k in range(9):
        pl = PLACES[k % len(PLACES)]
        s2, _ = NOUNS_SUBJ[k % len(NOUNS_SUBJ)]
        o1 = NOUNS_OBJ[k % len(NOUNS_OBJ)]
        cases.append({
            "case_id": f"G6-TRF-OU-{k+1:02d}", "family": "FR_LOC_OU_REL", "language": "fr",
            "expected_status": "VALID", "base_profile": "x89",
            "surface": f"{pl} où {s2} lit {o1} reste calme.",
            "expected_subject": 2, "expected_object": 1, "expected_agent": 0,
            "ast_depth": 2, "composition": "NP_REL_LOC_OU+COPULA",
        })
    cases.append({
        "case_id": "G6-TRF-OU-10", "family": "FR_LOC_OU_REL", "language": "fr",
        "expected_status": "AMBIGUOUS", "base_profile": "x89",
        "surface": "La salle où le garde observe la porte dans la tour reste calme.",
        "expected_subject": 0, "expected_object": 0, "expected_agent": 0,
        "ast_depth": 3, "composition": "NP_REL_LOC_OU+AMBIG_PP",
    })
    cases.append({
        "case_id": "G6-TRF-OU-11", "family": "FR_LOC_OU_REL", "language": "fr",
        "expected_status": "INVALID", "base_profile": "x89",
        "surface": "La salle où est ouvert par.",
        "expected_subject": 0, "expected_object": 0, "expected_agent": 0,
        "ast_depth": 1, "composition": "NP_REL_LOC_OU+INVALID",
    })
    cases.append({
        "case_id": "G6-TRF-OU-12", "family": "FR_LOC_OU_REL", "language": "fr",
        "expected_status": "INSUFFICIENT_EVIDENCE", "base_profile": "x89",
        "surface": "La salle où le garde.",
        "expected_subject": 0, "expected_object": 0, "expected_agent": 0,
        "ast_depth": 1, "composition": "NP_REL_LOC_OU+FRAGMENT",
    })

    # 12 FR_COORD_REL (9 VALID, 1 AMBIGUOUS, 1 INVALID, 1 INSUFFICIENT_EVIDENCE)
    for k in range(9):
        s1, _ = NOUNS_SUBJ[k % len(NOUNS_SUBJ)]
        o1 = NOUNS_OBJ[k % len(NOUNS_OBJ)]
        o2 = NOUNS_OBJ[(k + 2) % len(NOUNS_OBJ)]
        cases.append({
            "case_id": f"G6-TRF-CRD-{k+1:02d}", "family": "FR_COORD_REL", "language": "fr",
            "expected_status": "VALID", "base_profile": "x89",
            "surface": f"{s1.capitalize()} qui lit {o1} et qui observe {o2} parle.",
            "expected_subject": 3, "expected_object": 2, "expected_agent": 0,
            "ast_depth": 3, "composition": "NP_COORD_QUI_ET_QUI+MAIN",
        })
    cases.append({
        "case_id": "G6-TRF-CRD-10", "family": "FR_COORD_REL", "language": "fr",
        "expected_status": "AMBIGUOUS", "base_profile": "x89",
        "surface": "Le garde qui lit le livre et qui observe la lettre dans la cour parle.",
        "expected_subject": 0, "expected_object": 0, "expected_agent": 0,
        "ast_depth": 3, "composition": "NP_COORD_QUI+AMBIG_PP",
    })
    cases.append({
        "case_id": "G6-TRF-CRD-11", "family": "FR_COORD_REL", "language": "fr",
        "expected_status": "INVALID", "base_profile": "x89",
        "surface": "Le garde qui et qui observe par.",
        "expected_subject": 0, "expected_object": 0, "expected_agent": 0,
        "ast_depth": 1, "composition": "NP_COORD_QUI+INVALID",
    })
    cases.append({
        "case_id": "G6-TRF-CRD-12", "family": "FR_COORD_REL", "language": "fr",
        "expected_status": "INSUFFICIENT_EVIDENCE", "base_profile": "x89",
        "surface": "Le garde qui le livre et qui.",
        "expected_subject": 0, "expected_object": 0, "expected_agent": 0,
        "ast_depth": 1, "composition": "NP_COORD_QUI+FRAGMENT",
    })

    # 12 EN_WHOSE_REL (9 VALID, 1 AMBIGUOUS, 1 INVALID, 1 INSUFFICIENT_EVIDENCE)
    en_subjs = ["guard", "judge", "scribe", "witness", "shepherd", "neighbor", "baker", "mayor", "farmer"]
    en_objs = ["gate", "door", "book", "letter", "window", "box", "journal", "key", "note"]
    for k in range(9):
        cases.append({
            "case_id": f"G6-TRF-WHS-{k+1:02d}", "family": "EN_WHOSE_REL", "language": "en",
            "expected_status": "VALID", "base_profile": "x89",
            "surface": f"The {en_subjs[k]} whose dog opens the {en_objs[k]} waits.",
            "expected_subject": 2, "expected_object": 1, "expected_agent": 1,
            "ast_depth": 2, "composition": "EN_NP_WHOSE_POSS_REL+MAIN",
        })
    cases.append({
        "case_id": "G6-TRF-WHS-10", "family": "EN_WHOSE_REL", "language": "en",
        "expected_status": "AMBIGUOUS", "base_profile": "x89",
        "surface": "The guard whose dog opens the gate in the yard waits.",
        "expected_subject": 0, "expected_object": 0, "expected_agent": 0,
        "ast_depth": 3, "composition": "EN_WHOSE+AMBIG_PP",
    })
    cases.append({
        "case_id": "G6-TRF-WHS-11", "family": "EN_WHOSE_REL", "language": "en",
        "expected_status": "INVALID", "base_profile": "x89",
        "surface": "The guard whose is opened by.",
        "expected_subject": 0, "expected_object": 0, "expected_agent": 0,
        "ast_depth": 1, "composition": "EN_WHOSE+INVALID",
    })
    cases.append({
        "case_id": "G6-TRF-WHS-12", "family": "EN_WHOSE_REL", "language": "en",
        "expected_status": "INSUFFICIENT_EVIDENCE", "base_profile": "x89",
        "surface": "The guard whose dog.",
        "expected_subject": 0, "expected_object": 0, "expected_agent": 0,
        "ast_depth": 1, "composition": "EN_WHOSE+FRAGMENT",
    })

    assert len(cases) == 36
    return cases


def main() -> None:
    datasets = {
        "G6_DISCOVERY_60.jsonl": _build_60_set("G6-DISC", offset=0),
        "G6_CERTIFICATION_60.jsonl": _build_60_set("G6-CERT", offset=3),
        "G6_DELAYED_30.jsonl": _build_delayed_30(),
        "G6_TRANSFER_36.jsonl": _build_transfer_36(),
    }
    manifest: Dict[str, Any] = {"oracle_id": "G6_INDEPENDENT_ORACLE_V1", "sealed_before_repair": True, "datasets": {}}
    for fname, rows in datasets.items():
        p = ORACLE_DIR / fname
        p.write_text("\n".join(json.dumps(r, ensure_ascii=False) for r in rows) + "\n", encoding="utf-8")
        sha = hashlib.sha256(p.read_bytes()).hexdigest()
        families = sorted({r["family"] for r in rows})
        statuses = sorted({r["expected_status"] for r in rows})
        manifest["datasets"][fname] = {
            "count": len(rows),
            "sha256": sha,
            "families": families,
            "expected_statuses": statuses,
            "distinct_surfaces": len({r["surface"] for r in rows}),
            "distinct_compositions": len({r["composition"] for r in rows}),
        }
    scorer_p = ORACLE_DIR / "oracle_scorer_g6.py"
    manifest["scorer"] = {"file": "oracle_scorer_g6.py", "sha256": hashlib.sha256(scorer_p.read_bytes()).hexdigest()}
    (ORACLE_DIR / "G6_ORACLE_MANIFEST.json").write_text(json.dumps(manifest, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print("G6_ORACLE_MANIFEST sealed:", {k: v["count"] for k, v in manifest["datasets"].items()})


if __name__ == "__main__":
    main()
