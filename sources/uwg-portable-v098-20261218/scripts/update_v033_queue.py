from __future__ import annotations

import json
from collections import Counter
from pathlib import Path

from worldgraph.functional_expansion_v033 import OPERATIONS

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "artifacts/v0.33"
SOURCE = ROOT / "artifacts/v0.32/UWG_FUNCTIONAL_EXPANSION_QUEUE_V0.32.json"
TARGET = OUT / "UWG_FUNCTIONAL_EXPANSION_QUEUE_V0.33.json"

INTEGRATIONS = {
    "F01": ["F02", "F03", "F14", "F16", "F17"], "F02": ["F01", "F05", "F06", "F07", "F13"],
    "F03": ["F01", "F05", "F06", "F13", "F14", "F16", "F17"], "F05": ["F02", "F03", "F06", "F07", "F11", "F16"],
    "F06": ["F02", "F03", "F05", "F07", "F08", "F10", "F11", "F12", "F15", "F16"],
    "F07": ["F04", "F05", "F06", "F08", "F09", "F10", "F11", "F12", "F15"],
    "F08": ["F03", "F04", "F07", "F09", "F10", "F11", "F12", "F15", "F17"],
    "F14": ["F01", "F03", "F05", "F13", "F16", "F17"], "F17": ["F01", "F03", "F05", "F06", "F07", "F18"],
}


def main():
    queue = json.loads(SOURCE.read_text(encoding="utf-8"))
    queue["version"] = "V0.33"
    queue["parent"] = "V0.32"
    queue["status"] = "ACTIVE_BUILD_PARTIAL"
    queue["baseline_capabilities"] = 214
    queue["target_global_capabilities"] = 1000
    queue["target_v033_capability_range"] = [300, 334]
    queue["source_queue"] = str(SOURCE.relative_to(ROOT))
    queue["inherited_v032_next_build"] = queue.get("next_build")
    queue["last_family_treated"] = "F17"
    queue["last_capability_built"] = OPERATIONS[-1][2]
    by_family = {row["id"]: row for row in queue["families"]}
    for family, key, name, description, contract in OPERATIONS:
        row = by_family[family]
        row.setdefault("v032_checkpoint_status", row.get("status"))
        inputs, outputs = contract.split(" | ", 1)
        row.setdefault("v033_operations", []).append({
            "operation": name, "classification": "new_substantial_capability", "responsibility": description,
            "inputs": [x.strip() for x in inputs.split(",")], "outputs": [x.strip() for x in outputs.split(",")],
            "dependencies": row.get("dependencies", []), "handler": f"worldgraph/functional_expansion_v033.py:{key}",
            "integrations": INTEGRATIONS.get(family, []), "status": "IMPLEMENTED", "fixture_execution": "isolated synthetic graph; see execution receipts",
            "limitation": "No semantic equivalence, scientific validation, or source permission is inferred beyond the operation contract.",
        })
        row["status"] = "IMPLEMENTED_PARTIAL" if row.get("status") != "EXISTING_REUSED" else "IMPLEMENTED_PARTIAL"
        row["v033_next_action"] = "Continue remaining queue items; preserve external-access and domain-validation boundaries."
    names = [x[2] for x in OPERATIONS]
    queue["new_v033_runtime_capabilities"] = names
    queue["new_runtime_capabilities"] = sorted(set(queue.get("new_runtime_capabilities", [])) | set(names))
    queue["capability_count_addition_v033"] = len(names)
    queue["cumulative_v033_callable_target"] = 214 + len(names)
    queue["capability_family_distribution_v033"] = dict(Counter(x[0] for x in OPERATIONS))
    queue["next_build"] = [
        "Connect lawful source acquisition and structured parsers through the existing access-policy runtime; never infer permission from a cached URI.",
        "Exercise document and concept extraction on permitted source material, with source-linked candidates and coverage receipts.",
        "Extend relation composition rules and world-state transitions using domain-declared conditions and dimensional checks.",
        "Continue F04/F09/F10/F11/F12/F13/F15/F16/F18 work from the inherited queue without rebuilding Obsidia organs.",
    ]
    TARGET.write_text(json.dumps(queue, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps({"file":str(TARGET.relative_to(ROOT)),"families":len(queue["families"]),"v033_operations":len(names),"distribution":queue["capability_family_distribution_v033"]},ensure_ascii=True))


if __name__ == "__main__":
    main()
