"""P7: Build and SHA-256 seal W1 (72 targeted), W2 (144 extended 18-family), and W3 (72 delayed) exams."""
from __future__ import annotations

import hashlib
import json
import sys
from pathlib import Path
from typing import Any, Dict, List

ROOT = Path(__file__).resolve().parents[2]
ORACLE_DIR = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT / "x117-g7-native-transfer-education-isolated" / "independent_oracle"))
from g7_oracle_builder import _build_72_set  # noqa: E402

PLACES = ["La salle", "La cour", "La pièce", "La tour", "La gare", "La maison"]
SUBJS = ["le garde", "le voisin", "le scribe", "le témoin", "le juge", "le chat", "le berger", "le maire"]
OBJS = ["le livre", "la lettre", "le dossier", "la porte", "la fenêtre", "le journal", "le seuil", "la note"]
EN_SUBJS = ["guard", "judge", "scribe", "witness", "shepherd", "neighbor", "baker", "mayor"]
EN_OBJS = ["gate", "door", "book", "letter", "window", "box", "journal", "key"]


def _build_w1_72() -> List[Dict[str, Any]]:
    """W1: 72 targeted cases (24 FR_LOC_OU_REL, 24 FR_COORD_REL, 24 EN_WHOSE_REL) across 4 statuses."""
    rows: List[Dict[str, Any]] = []
    # 24 FR_LOC_OU_REL: 18 VALID, 2 AMBIGUOUS, 2 INVALID, 2 INSUFFICIENT_EVIDENCE
    for k in range(18):
        rows.append({
            "case_id": f"G11-W1-OU-{k+1:02d}", "family": "FR_LOC_OU_REL", "language": "fr",
            "expected_status": "VALID", "base_profile": "x89",
            "surface": f"{PLACES[k % len(PLACES)]} où {SUBJS[k % len(SUBJS)]} lit {OBJS[k % len(OBJS)]} reste calme.",
            "expected_subject": 2, "expected_object": 1, "expected_agent": 0,
        })
    for k in range(2):
        rows.append({
            "case_id": f"G11-W1-OU-{19+k:02d}", "family": "FR_LOC_OU_REL", "language": "fr",
            "expected_status": "AMBIGUOUS", "base_profile": "x89",
            "surface": f"{PLACES[k]} où {SUBJS[k]} observe {OBJS[k]} dans la tour reste calme.",
            "expected_subject": 0, "expected_object": 0, "expected_agent": 0,
        })
    for k in range(2):
        rows.append({
            "case_id": f"G11-W1-OU-{21+k:02d}", "family": "FR_LOC_OU_REL", "language": "fr",
            "expected_status": "INVALID", "base_profile": "x89",
            "surface": f"{PLACES[k]} où est ouvert par.",
            "expected_subject": 0, "expected_object": 0, "expected_agent": 0,
        })
    for k in range(2):
        rows.append({
            "case_id": f"G11-W1-OU-{23+k:02d}", "family": "FR_LOC_OU_REL", "language": "fr",
            "expected_status": "INSUFFICIENT_EVIDENCE", "base_profile": "x89",
            "surface": f"{PLACES[k]} où {SUBJS[k]}.",
            "expected_subject": 0, "expected_object": 0, "expected_agent": 0,
        })

    # 24 FR_COORD_REL: 18 VALID, 2 AMBIGUOUS, 2 INVALID, 2 INSUFFICIENT_EVIDENCE
    for k in range(18):
        s1 = SUBJS[k % len(SUBJS)].capitalize()
        o1 = OBJS[k % len(OBJS)]
        o2 = OBJS[(k + 3) % len(OBJS)]
        rows.append({
            "case_id": f"G11-W1-CRD-{k+1:02d}", "family": "FR_COORD_REL", "language": "fr",
            "expected_status": "VALID", "base_profile": "x89",
            "surface": f"{s1} qui lit {o1} et qui observe {o2} parle.",
            "expected_subject": 3, "expected_object": 2, "expected_agent": 0,
        })
    for k in range(2):
        rows.append({
            "case_id": f"G11-W1-CRD-{19+k:02d}", "family": "FR_COORD_REL", "language": "fr",
            "expected_status": "AMBIGUOUS", "base_profile": "x89",
            "surface": f"{SUBJS[k].capitalize()} qui lit {OBJS[k]} et qui observe {OBJS[k+1]} dans la cour parle.",
            "expected_subject": 0, "expected_object": 0, "expected_agent": 0,
        })
    for k in range(2):
        rows.append({
            "case_id": f"G11-W1-CRD-{21+k:02d}", "family": "FR_COORD_REL", "language": "fr",
            "expected_status": "INVALID", "base_profile": "x89",
            "surface": f"{SUBJS[k].capitalize()} qui et qui observe par.",
            "expected_subject": 0, "expected_object": 0, "expected_agent": 0,
        })
    for k in range(2):
        rows.append({
            "case_id": f"G11-W1-CRD-{23+k:02d}", "family": "FR_COORD_REL", "language": "fr",
            "expected_status": "INSUFFICIENT_EVIDENCE", "base_profile": "x89",
            "surface": f"{SUBJS[k].capitalize()} qui {OBJS[k]} et qui.",
            "expected_subject": 0, "expected_object": 0, "expected_agent": 0,
        })

    # 24 EN_WHOSE_REL: 18 VALID, 2 AMBIGUOUS, 2 INVALID, 2 INSUFFICIENT_EVIDENCE
    for k in range(18):
        rows.append({
            "case_id": f"G11-W1-WHS-{k+1:02d}", "family": "EN_WHOSE_REL", "language": "en",
            "expected_status": "VALID", "base_profile": "x89",
            "surface": f"The {EN_SUBJS[k % len(EN_SUBJS)]} whose dog opens the {EN_OBJS[k % len(EN_OBJS)]} waits.",
            "expected_subject": 2, "expected_object": 1, "expected_agent": 1,
        })
    for k in range(2):
        rows.append({
            "case_id": f"G11-W1-WHS-{19+k:02d}", "family": "EN_WHOSE_REL", "language": "en",
            "expected_status": "AMBIGUOUS", "base_profile": "x89",
            "surface": f"The {EN_SUBJS[k]} whose dog opens the {EN_OBJS[k]} in the yard waits.",
            "expected_subject": 0, "expected_object": 0, "expected_agent": 0,
        })
    for k in range(2):
        rows.append({
            "case_id": f"G11-W1-WHS-{21+k:02d}", "family": "EN_WHOSE_REL", "language": "en",
            "expected_status": "INVALID", "base_profile": "x89",
            "surface": f"The {EN_SUBJS[k]} whose is opened by.",
            "expected_subject": 0, "expected_object": 0, "expected_agent": 0,
        })
    for k in range(2):
        rows.append({
            "case_id": f"G11-W1-WHS-{23+k:02d}", "family": "EN_WHOSE_REL", "language": "en",
            "expected_status": "INSUFFICIENT_EVIDENCE", "base_profile": "x89",
            "surface": f"The {EN_SUBJS[k]} whose dog.",
            "expected_subject": 0, "expected_object": 0, "expected_agent": 0,
        })

    assert len(rows) == 72
    return rows


def _build_w2_144() -> List[Dict[str, Any]]:
    """W2: 144 extended cases spanning 18 linguistic families (8 cases per family, FR/EN)."""
    families_18 = [
        ("fr_dont_rel", "fr", "VALID", "La dame discret dont {s} parle garde {o}.", 2, 1, 0),
        ("fr_que_rel", "fr", "VALID", "{S} discret que {s2} observe signe {o}.", 2, 2, 0),
        ("fr_qui_rel", "fr", "VALID", "{S} qui observe {o} signe {o2}.", 2, 2, 0),
        ("fr_lit_noun", "fr", "VALID", "{S} garde le lit.", 1, 1, 0),
        ("fr_lit_qui", "fr", "VALID", "{S} qui lit {o} ouvre {o2}.", 2, 2, 0),
        ("fr_loc_ou_rel", "fr", "VALID", "{P} où {s} lit {o} reste calme.", 2, 1, 0),
        ("fr_coord_rel", "fr", "VALID", "{S} qui lit {o} et qui observe {o2} parle.", 3, 2, 0),
        ("fr_coord_np", "fr", "VALID", "{S} et {s2} ouvrent {o}.", 2, 1, 0),
        ("fr_neg_simple", "fr", "VALID", "{S} ne ferme pas {o}.", 1, 1, 0),
        ("fr_passive_par", "fr", "VALID", "{O} est ouverte par {s}.", 1, 0, 1),
        ("fr_ambig_pp", "fr", "AMBIGUOUS", "{S} observe {o} dans {o2}.", 0, 0, 0),
        ("fr_invalid_passive", "fr", "INVALID", "{O} est ouvert sans {s} par.", 0, 0, 0),
        ("fr_insufficient", "fr", "INSUFFICIENT_EVIDENCE", "{S} dont {o}.", 0, 0, 0),
        ("en_rel_who", "en", "VALID", "The {es} who opens the {eo} watches the {eo2}.", 2, 2, 0),
        ("en_whose_rel", "en", "VALID", "The {es} whose dog opens the {eo} waits.", 2, 1, 1),
        ("en_simple_tr", "en", "VALID", "The {es} closes the {eo}.", 1, 1, 0),
        ("en_ambig_pp", "en", "AMBIGUOUS", "The {es} watches the {eo} in the {eo2}.", 0, 0, 0),
        ("en_insufficient", "en", "INSUFFICIENT_EVIDENCE", "The {es} whose {eo}.", 0, 0, 0),
    ]
    assert len(families_18) == 18
    rows: List[Dict[str, Any]] = []
    for f_idx, (fam, lang, st, tmpl, es, eo, ea) in enumerate(families_18):
        for k in range(8):
            s = SUBJS[(k + f_idx) % len(SUBJS)]
            s2 = SUBJS[(k + f_idx + 1) % len(SUBJS)]
            o = OBJS[(k + f_idx) % len(OBJS)]
            o2 = OBJS[(k + f_idx + 2) % len(OBJS)]
            p = PLACES[(k + f_idx) % len(PLACES)]
            es_w = EN_SUBJS[(k + f_idx) % len(EN_SUBJS)]
            eo_w = EN_OBJS[(k + f_idx) % len(EN_OBJS)]
            eo2_w = EN_OBJS[(k + f_idx + 3) % len(EN_OBJS)]
            surf = tmpl.format(s=s, S=s.capitalize(), s2=s2, o=o, O=o.capitalize(), o2=o2, P=p, es=es_w, eo=eo_w, eo2=eo2_w)
            rows.append({
                "case_id": f"G11-W2-{f_idx+1:02d}-{k+1:02d}", "family": fam, "language": lang,
                "expected_status": st, "base_profile": "x89", "surface": surf,
                "expected_subject": es, "expected_object": eo, "expected_agent": ea,
            })
    assert len(rows) == 144
    return rows


def main() -> None:
    w1 = _build_w1_72()
    w2 = _build_w2_144()
    w3 = _build_72_set("G11-W3", offset=17)

    manifest: Dict[str, Any] = {"oracle_id": "G11_INDEPENDENT_ORACLE_V1", "sealed_before_repair": True, "datasets": {}}
    for fname, rows in [("G11_W1_72.jsonl", w1), ("G11_W2_144.jsonl", w2), ("G11_W3_DELAYED_72.jsonl", w3)]:
        p = ORACLE_DIR / fname
        p.write_text("\n".join(json.dumps(r, ensure_ascii=False) for r in rows) + "\n", encoding="utf-8")
        manifest["datasets"][fname] = {
            "count": len(rows),
            "sha256": hashlib.sha256(p.read_bytes()).hexdigest(),
            "families": sorted({r["family"] for r in rows}),
            "distinct_surfaces": len({r["surface"] for r in rows}),
        }
    (ORACLE_DIR / "G11_ORACLE_MANIFEST.json").write_text(json.dumps(manifest, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print("G11_ORACLE_MANIFEST sealed:", {k: v["count"] for k, v in manifest["datasets"].items()})


if __name__ == "__main__":
    main()
