"""P0: Build executable procedural method memory (X116_METHOD_MEMORY.jsonl) from X92-X115."""
from __future__ import annotations

import json
from pathlib import Path
from typing import Any, Dict, List

ROOT = Path(__file__).resolve().parents[1]
X115_DIR = ROOT / "x115-native-method-generalization-isolated"
X116_DIR = ROOT / "x116-goal-driven-autonomy-isolated"


def main() -> None:
    gm_list = [json.loads(l) for l in (X115_DIR / "X115_GENERALIZED_METHOD_MEMORY.jsonl").read_text(encoding="utf-8").splitlines() if l.strip()]
    enriched: List[Dict[str, Any]] = []
    for gm in gm_list:
        enriched.append({
            "method_id": gm["method_id"],
            "origin": gm["provenance"],
            "initial_problem": gm["origin_problem"],
            "target_goal": f"Resolve {gm['origin_problem']} without regressions",
            "demonstrated_cause": gm["demonstrated_cause"],
            "abstract_principle": gm["cognitive_principle"],
            "preconditions": gm["preconditions"],
            "invariants": gm["invariants_preserved"],
            "admissible_operations": [gm["python_implementation"]],
            "counterexamples": gm["counterexamples"],
            "red_green_results": gm["red_green_proof"],
            "known_limits": gm["restrictions"],
            "exact_provenance": gm["provenance"],
            "compatible_methods": gm["composable_with"],
            "prior_composition_failures": ["Overgeneralization of METH-X91 without GM-04 (X101-EX144-117)"],
        })
    out = X116_DIR / "X116_METHOD_MEMORY.jsonl"
    out.write_text("\n".join(json.dumps(x) for x in enriched) + "\n", encoding="utf-8")
    print("X116_METHOD_MEMORY_BUILT:", len(enriched))


if __name__ == "__main__":
    main()
