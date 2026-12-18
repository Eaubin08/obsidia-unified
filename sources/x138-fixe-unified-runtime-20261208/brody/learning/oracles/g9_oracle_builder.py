"""P2-P3: Build and SHA-256 seal the G9 multi-domain independent exam (Grammar, Temporal, Binary, Graph)."""
from __future__ import annotations

import hashlib
import json
import sys
from pathlib import Path
from typing import Any, Dict, List

ROOT = Path(__file__).resolve().parents[2]
G7_ORACLE = ROOT / "x117-g7-native-transfer-education-isolated" / "independent_oracle"
ORACLE_DIR = Path(__file__).resolve().parent
sys.path.insert(0, str(G7_ORACLE))
from g7_oracle_builder import _build_72_set  # noqa: E402


def _build_domain_tasks(prefix: str, offset: int) -> List[Dict[str, Any]]:
    rows: List[Dict[str, Any]] = []
    # 24 Grammar cases (subset of 72-set: 8 dont, 4 que, 4 qui, 2 lit_noun, 2 lit_qui, 2 ambig, 2 invalid)
    g_all = _build_72_set(f"{prefix}-GR", offset=offset)
    quotas = {"fr_dont_rel": 8, "fr_que_rel": 4, "fr_qui_rel": 4, "fr_lit_noun": 2, "fr_lit_qui": 2, "fr_ambig_pp": 2, "fr_invalid_passive": 2}
    cnt = {k: 0 for k in quotas}
    for c in g_all:
        f = c["family"]
        if f in quotas and cnt[f] < quotas[f]:
            cnt[f] += 1
            rows.append({"domain": "GRAMMAR", **c})

    # 8 Temporal B8 cases (4 same-frame VALID, 4 cross-frame TEMPORALLY_INDETERMINATE)
    for k in range(4):
        s1, e1 = 10 + k * 5 + offset, 30 + k * 5 + offset
        s2, e2 = s1 + 2, e1 - 2
        rows.append({
            "case_id": f"{prefix}-TMP-{k+1:02d}", "domain": "TEMPORAL", "family": "temporal_same_frame",
            "language": "symbolic", "frame_a": "F1", "a": [s1, e1], "frame_b": "F1", "b": [s2, e2],
            "expected_comparable": True, "expected_contains": True,
        })
    for k in range(4):
        rows.append({
            "case_id": f"{prefix}-TMP-{k+5:02d}", "domain": "TEMPORAL", "family": "temporal_cross_frame",
            "language": "symbolic", "frame_a": "F1", "a": [10 + k, 20 + k], "frame_b": f"F{k+2}", "b": [12 + k, 18 + k],
            "expected_comparable": False, "expected_contains": "TEMPORALLY_INDETERMINATE",
        })

    # 8 Binary / Symbolic 8x8 signature cases (4 matching, 4 mismatched)
    for k in range(4):
        pts = [(x, 2 + k) for x in range(1, 7)]
        rows.append({
            "case_id": f"{prefix}-BIN-{k+1:02d}", "domain": "BINARY", "family": "binary_match",
            "language": "binary", "pts_ref": pts, "pts_obs": pts, "expected_match": True,
        })
    for k in range(4):
        pts_r = [(x, 2) for x in range(1, 7)]
        pts_o = [(2, y) for y in range(1, 7)] + [(x, 6) for x in range(2, 7)]
        rows.append({
            "case_id": f"{prefix}-BIN-{k+5:02d}", "domain": "BINARY", "family": "binary_mismatch",
            "language": "binary", "pts_ref": pts_r, "pts_obs": pts_o, "expected_match": False,
        })

    # 8 Structural Graph CSG cases (4 SCENE_CANDIDATE, 2 MULTI contradiction, 2 HOLD dangling)
    for k in range(4):
        rows.append({
            "case_id": f"{prefix}-GRP-{k+1:02d}", "domain": "GRAPH", "family": "graph_consistent",
            "language": "graph", "nodes": ["A", "B", "C"],
            "edges": [["A", "B", "IN_FRONT_OF"], ["B", "C", "OVERLAPS"]],
            "expected_status": "SCENE_CANDIDATE",
        })
    for k in range(2):
        rows.append({
            "case_id": f"{prefix}-GRP-{k+5:02d}", "domain": "GRAPH", "family": "graph_contradiction",
            "language": "graph", "nodes": ["A", "B"],
            "edges": [["A", "B", "IN_FRONT_OF"], ["A", "B", "BEHIND"]],
            "expected_status": "MULTI",
        })
    for k in range(2):
        rows.append({
            "case_id": f"{prefix}-GRP-{k+7:02d}", "domain": "GRAPH", "family": "graph_dangling",
            "language": "graph", "nodes": ["A", "B"],
            "edges": [["A", "MISSING", "OVERLAPS"]],
            "expected_status": "HOLD",
        })

    assert len(rows) == 48
    return rows


def main() -> None:
    cert_48 = _build_domain_tasks("G9-CERT", offset=2)
    dely_24 = _build_domain_tasks("G9-DEL", offset=9)[:24]  # 24 Grammar + or stratified 12+4+4+4
    # Stratify delayed 24 across all 4 domains (12 Grammar, 4 Temporal, 4 Binary, 4 Graph)
    all_del = _build_domain_tasks("G9-DEL", offset=9)
    dely_24 = (
        [r for r in all_del if r["domain"] == "GRAMMAR"][:12]
        + [r for r in all_del if r["domain"] == "TEMPORAL"][:4]
        + [r for r in all_del if r["domain"] == "BINARY"][:4]
        + [r for r in all_del if r["domain"] == "GRAPH"][:4]
    )
    assert len(dely_24) == 24

    manifest: Dict[str, Any] = {"oracle_id": "G9_TRANSVERSAL_ORACLE_V1", "sealed_before_evaluation": True, "datasets": {}}
    for fname, rows in [("G9_CERTIFICATION_48.jsonl", cert_48), ("G9_DELAYED_24.jsonl", dely_24)]:
        p = ORACLE_DIR / fname
        p.write_text("\n".join(json.dumps(r, ensure_ascii=False) for r in rows) + "\n", encoding="utf-8")
        manifest["datasets"][fname] = {
            "count": len(rows),
            "sha256": hashlib.sha256(p.read_bytes()).hexdigest(),
            "domains": sorted({r["domain"] for r in rows}),
        }
    (ORACLE_DIR / "G9_ORACLE_MANIFEST.json").write_text(json.dumps(manifest, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print("G9_ORACLE_MANIFEST sealed:", {k: v["count"] for k, v in manifest["datasets"].items()})


if __name__ == "__main__":
    main()
