"""P5: Build and SHA-256 seal the G10 multi-domain independent exam (Grammar, Oriented Spatial, Binary, Temporal)."""
from __future__ import annotations

import hashlib
import json
import shutil
import sys
from pathlib import Path
from typing import Any, Dict, List

ROOT = Path(__file__).resolve().parents[2]
G9_ORACLE = ROOT / "x117-g9-transversal-cognitive-education-isolated" / "independent_oracle"
G8_ORACLE = ROOT / "x117-g8-world-image-native-discovery-isolated" / "independent_oracle"
ORACLE_DIR = Path(__file__).resolve().parent

sys.path.insert(0, str(ROOT / "x117-g7-native-transfer-education-isolated" / "independent_oracle"))
from g7_oracle_builder import _build_72_set  # noqa: E402


def _build_g10_48(prefix: str, offset: int) -> List[Dict[str, Any]]:
    rows: List[Dict[str, Any]] = []
    # 24 Grammar cases
    g_all = _build_72_set(f"{prefix}-GR", offset=offset)
    quotas = {"fr_dont_rel": 8, "fr_que_rel": 4, "fr_qui_rel": 4, "fr_lit_noun": 2, "fr_lit_qui": 2, "fr_ambig_pp": 2, "fr_invalid_passive": 2}
    cnt = {k: 0 for k in quotas}
    for c in g_all:
        f = c["family"]
        if f in quotas and cnt[f] < quotas[f]:
            cnt[f] += 1
            rows.append({"domain": "GRAMMAR", **c})

    # 8 Oriented Spatial Relations (V4.1/V4.2 reciprocal orientation + contradictions)
    for k in range(4):
        rows.append({
            "case_id": f"{prefix}-SP-{k+1:02d}", "domain": "SPATIAL_ORIENTED", "family": "oriented_reciprocal_valid",
            "language": "spatial", "nodes": ["A", "B"],
            "edges": [["A", "B", "IN_FRONT_OF"], ["B", "A", "BEHIND"]],
            "expected_status": "SCENE_CANDIDATE",
        })
    for k in range(2):
        rows.append({
            "case_id": f"{prefix}-SP-{k+5:02d}", "domain": "SPATIAL_ORIENTED", "family": "oriented_non_reciprocal_contradiction",
            "language": "spatial", "nodes": ["A", "B"],
            "edges": [["A", "B", "IN_FRONT_OF"], ["B", "A", "IN_FRONT_OF"]],
            "expected_status": "MULTI",
        })
    for k in range(2):
        rows.append({
            "case_id": f"{prefix}-SP-{k+7:02d}", "domain": "SPATIAL_ORIENTED", "family": "oriented_insufficient_dangling",
            "language": "spatial", "nodes": ["A"],
            "edges": [["A", "UNKNOWN_NODE", "OCCLUDES"]],
            "expected_status": "HOLD",
        })

    # 8 Binary / Symbolic 8x8 signature cases
    for k in range(4):
        pts = [(x, 1 + k) for x in range(1, 7)]
        rows.append({
            "case_id": f"{prefix}-BIN-{k+1:02d}", "domain": "BINARY", "family": "binary_match",
            "language": "binary", "pts_ref": pts, "pts_obs": pts, "expected_match": True,
        })
    for k in range(4):
        rows.append({
            "case_id": f"{prefix}-BIN-{k+5:02d}", "domain": "BINARY", "family": "binary_mismatch",
            "language": "binary", "pts_ref": [(x, 2) for x in range(1, 7)],
            "pts_obs": [(2, y) for y in range(1, 7)] + [(x, 6) for x in range(2, 7)], "expected_match": False,
        })

    # 8 Temporal B8 cases
    for k in range(4):
        s1, e1 = 10 + k * 4 + offset, 30 + k * 4 + offset
        rows.append({
            "case_id": f"{prefix}-TMP-{k+1:02d}", "domain": "TEMPORAL", "family": "temporal_same_frame",
            "language": "symbolic", "frame_a": "F1", "a": [s1, e1], "frame_b": "F1", "b": [s1 + 2, e1 - 2],
            "expected_contains": True,
        })
    for k in range(4):
        rows.append({
            "case_id": f"{prefix}-TMP-{k+5:02d}", "domain": "TEMPORAL", "family": "temporal_cross_frame",
            "language": "symbolic", "frame_a": "F1", "a": [10 + k, 20 + k], "frame_b": f"F{k+2}", "b": [12 + k, 18 + k],
            "expected_contains": "TEMPORALLY_INDETERMINATE",
        })

    assert len(rows) == 48
    return rows


def main() -> None:
    shutil.copy2(G8_ORACLE / "G8_HISTORICAL_TRANSFER_36.jsonl", ORACLE_DIR / "G10_HISTORICAL_TRANSFER_36.jsonl")
    cert_48 = _build_g10_48("G10-CERT", offset=4)
    all_del = _build_g10_48("G10-DEL", offset=13)
    dely_24 = (
        [r for r in all_del if r["domain"] == "GRAMMAR"][:12]
        + [r for r in all_del if r["domain"] == "SPATIAL_ORIENTED"][:4]
        + [r for r in all_del if r["domain"] == "BINARY"][:4]
        + [r for r in all_del if r["domain"] == "TEMPORAL"][:4]
    )
    assert len(dely_24) == 24

    manifest: Dict[str, Any] = {"oracle_id": "G10_INDEPENDENT_ORACLE_V1", "sealed_before_evaluation": True, "datasets": {}}
    for fname, rows in [("G10_CERTIFICATION_48.jsonl", cert_48), ("G10_DELAYED_24.jsonl", dely_24)]:
        p = ORACLE_DIR / fname
        p.write_text("\n".join(json.dumps(r, ensure_ascii=False) for r in rows) + "\n", encoding="utf-8")
        manifest["datasets"][fname] = {"count": len(rows), "sha256": hashlib.sha256(p.read_bytes()).hexdigest(), "domains": sorted({r["domain"] for r in rows})}
    trf_p = ORACLE_DIR / "G10_HISTORICAL_TRANSFER_36.jsonl"
    manifest["datasets"]["G10_HISTORICAL_TRANSFER_36.jsonl"] = {"count": 36, "sha256": hashlib.sha256(trf_p.read_bytes()).hexdigest()}
    (ORACLE_DIR / "G10_ORACLE_MANIFEST.json").write_text(json.dumps(manifest, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print("G10_ORACLE_MANIFEST sealed:", {k: v["count"] for k, v in manifest["datasets"].items()})


if __name__ == "__main__":
    main()
