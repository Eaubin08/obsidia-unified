"""G13-B4-B5: Build and SHA-256 seal G13_CERTIFICATION_48, G13_DELAYED_24, and G13_DISCOVERY_NEW_FAMILY_12."""
from __future__ import annotations

import hashlib
import json
import sys
from pathlib import Path
from typing import Any, Dict, List

ROOT = Path(__file__).resolve().parents[2]
ORACLE_DIR = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT / "x117-g10-historical-method-education-isolated" / "independent_oracle"))
from g10_oracle_builder import _build_g10_48  # noqa: E402


def _build_new_family_12() -> List[Dict[str, Any]]:
    """B5: New family distinct from G12 — French passive relative with agentive 'par' ('qui est ouverte par')."""
    subjs = ["le garde", "le juge", "le témoin", "le berger", "le maire", "le voisin"]
    objs = ["La porte", "La fenêtre", "La lettre", "La note", "La clé", "La boîte"]
    verbs_pp = ["ouverte", "fermée", "signée", "gardée", "observée", "notée"]
    verbs_m = ["reste", "tient", "grince", "brille", "tombe", "dure"]
    rows: List[Dict[str, Any]] = []
    for k in range(12):
        rows.append({
            "case_id": f"G13-NEW-PASSREL-{k+1:02d}", "domain": "GRAMMAR", "family": "fr_passive_rel_par",
            "language": "fr", "expected_status": "VALID", "base_profile": "x89",
            "surface": f"{objs[k%6]} qui est {verbs_pp[k%6]} par {subjs[k%6]} {verbs_m[k%6]}.",
            "expected_subject": 2, "expected_object": 0, "expected_agent": 1,
        })
    return rows


def main() -> None:
    cert_48 = _build_g10_48("G13-CERT", offset=6)
    # Include 4 EN_WHOSE_REL cases in G13 grammar slice to reflect G12 repair!
    en_s = ["guard", "judge", "scribe", "witness"]
    en_o = ["gate", "door", "book", "letter"]
    replaced = 0
    for i, r in enumerate(cert_48):
        if r["domain"] == "GRAMMAR" and r["family"] == "fr_qui_rel" and replaced < 4:
            cert_48[i] = {
                "domain": "GRAMMAR", "case_id": f"G13-CERT-WHS-{replaced+1:02d}",
                "family": "en_whose_rel", "language": "en", "expected_status": "VALID", "base_profile": "x89",
                "surface": f"The {en_s[replaced]} whose dog opens the {en_o[replaced]} waits.",
                "expected_subject": 2, "expected_object": 1, "expected_agent": 1,
            }
            replaced += 1

    all_del = _build_g10_48("G13-DEL", offset=15)
    dely_24 = (
        [r for r in all_del if r["domain"] == "GRAMMAR"][:12]
        + [r for r in all_del if r["domain"] == "SPATIAL_ORIENTED"][:4]
        + [r for r in all_del if r["domain"] == "BINARY"][:4]
        + [r for r in all_del if r["domain"] == "TEMPORAL"][:4]
    )
    new_12 = _build_new_family_12()

    manifest: Dict[str, Any] = {"oracle_id": "G13_CONVERGENCE_ORACLE_V1", "sealed_before_evaluation": True, "datasets": {}}
    for fname, rows in [
        ("G13_CERTIFICATION_48.jsonl", cert_48),
        ("G13_DELAYED_24.jsonl", dely_24),
        ("G13_DISCOVERY_NEW_FAMILY_12.jsonl", new_12),
    ]:
        p = ORACLE_DIR / fname
        p.write_text("\n".join(json.dumps(r, ensure_ascii=False) for r in rows) + "\n", encoding="utf-8")
        manifest["datasets"][fname] = {"count": len(rows), "sha256": hashlib.sha256(p.read_bytes()).hexdigest()}
    (ORACLE_DIR / "G13_ORACLE_MANIFEST.json").write_text(json.dumps(manifest, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print("G13_ORACLE_MANIFEST sealed:", {k: v["count"] for k, v in manifest["datasets"].items()})


if __name__ == "__main__":
    main()
