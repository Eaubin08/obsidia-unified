"""P6: Build and SHA-256 seal independent G8 datasets (72 DISCOVERY, 72 CERTIFICATION, 36 DELAYED, 36 TRANSFER)."""
from __future__ import annotations

import hashlib
import json
import shutil
from pathlib import Path
from typing import Any, Dict, List

ROOT = Path(__file__).resolve().parents[2]
G7_ORACLE = ROOT / "x117-g7-native-transfer-education-isolated" / "independent_oracle"
ORACLE_DIR = Path(__file__).resolve().parent

import sys
sys.path.insert(0, str(G7_ORACLE))
from g7_oracle_builder import _build_72_set, _build_delayed_36  # noqa: E402


def main() -> None:
    shutil.copy2(G7_ORACLE / "G7_HISTORICAL_TRANSFER_36.jsonl", ORACLE_DIR / "G8_HISTORICAL_TRANSFER_36.jsonl")
    disc = _build_72_set("G8-DISC", offset=1)
    cert = _build_72_set("G8-CERT", offset=8)
    dely = _build_delayed_36()
    for c in dely:
        c["case_id"] = c["case_id"].replace("G7-DEL-", "G8-DEL-")

    manifest: Dict[str, Any] = {"oracle_id": "G8_INDEPENDENT_ORACLE_V1", "sealed_before_evaluation": True, "datasets": {}}
    for fname, rows in [
        ("G8_DISCOVERY_72.jsonl", disc),
        ("G8_CERTIFICATION_72.jsonl", cert),
        ("G8_DELAYED_36.jsonl", dely),
    ]:
        p = ORACLE_DIR / fname
        p.write_text("\n".join(json.dumps(r, ensure_ascii=False) for r in rows) + "\n", encoding="utf-8")
        manifest["datasets"][fname] = {
            "count": len(rows),
            "sha256": hashlib.sha256(p.read_bytes()).hexdigest(),
            "families": sorted({r["family"] for r in rows}),
        }
    trf_p = ORACLE_DIR / "G8_HISTORICAL_TRANSFER_36.jsonl"
    manifest["datasets"]["G8_HISTORICAL_TRANSFER_36.jsonl"] = {
        "count": 36,
        "sha256": hashlib.sha256(trf_p.read_bytes()).hexdigest(),
    }
    (ORACLE_DIR / "G8_ORACLE_MANIFEST.json").write_text(json.dumps(manifest, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print("G8_ORACLE_MANIFEST sealed:", {k: v["count"] for k, v in manifest["datasets"].items()})


if __name__ == "__main__":
    main()
