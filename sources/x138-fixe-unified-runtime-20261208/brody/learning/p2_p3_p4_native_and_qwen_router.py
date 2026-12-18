"""P2-P4: Native Brody -> Sigma -> Obsidure loop prior to Qwen, then real Qwen Router invocation (HOLD_ROUTER_UNAVAILABLE if down)."""
from __future__ import annotations

import csv
import json
import sys
import tempfile
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
X106_DIR = ROOT / "x106-native-learning-loop-isolated"
X110_DIR = ROOT / "x110-autonomous-repair-proof-isolated"
X111_DIR = ROOT / "x111-autonomy-independent-proof-isolated"
X112_DIR = ROOT / "x112-qwen-guided-autonomy-isolated"
QWEN_REPO = ROOT.parent / "obsidia-brody-LLm--nouveau-genre-convergence-"

for p in (str(QWEN_REPO), str(ROOT), str(X106_DIR), str(X110_DIR), str(X111_DIR), str(X112_DIR / "independent_oracle")):
    if p not in sys.path:
        sys.path.insert(0, p)

from brody.orchestration.qwen_fallback import GovernedQwenFallback  # noqa: E402
from oracle_scorer_x112 import score_x112_case  # noqa: E402
from x106_runner import prepare_profiles  # noqa: E402
from x111_runner import eval_cfg  # noqa: E402
from p1_p2_p3_p4_native_chain_and_e4 import sigma_audit  # noqa: E402


def main() -> None:
    all_360 = [json.loads(l) for l in (X112_DIR / "X112_INDEPENDENT_EXAM.jsonl").read_text(encoding="utf-8").splitlines() if l.strip()]
    disc_120 = [c for c in all_360 if c["split"] == "DISCOVERY"]

    x106_ledger = [json.loads(l) for l in (X106_DIR / "X106_EXPERIENCE_LEDGER.jsonl").read_text(encoding="utf-8").splitlines() if l.strip()]
    all_en_ops = [op for e in x106_ledger for op in e["operations"]]

    # P2: Native Brody -> Sigma -> Obsidure on DISCOVERY_120 (NO Qwen)
    with tempfile.TemporaryDirectory(prefix="x112_p2_") as tmp:
        bp = prepare_profiles(Path(tmp) / "base")
        sc_disc, obs_disc, _, _, _ = eval_cfg(disc_120, bp, all_en_ops, "X110_E4", Path(tmp) / "disc", score_fn=score_x112_case)

    unresolved_disc = [(c, sc, ob) for c, sc, ob in zip(disc_120, sc_disc, obs_disc) if sc["verdict"] != "PASS"]
    gate = sigma_audit("X112-DISC-HOLD", [f"{c['case_id']}:{c['family']}" for c, _, _ in unresolved_disc[:5]])

    # P3: Invoke real existing GovernedQwenFallback ONLY on DISCOVERY diagnostics (never CERTIFICATION or DELAYED)
    fb = GovernedQwenFallback(enabled=True)
    safe_ctx = {
        "mission": "F10-X112",
        "split": "DISCOVERY_ONLY",
        "sigma_gate": gate,
        "unresolved_examples": [{"case_id": c["case_id"], "family": c["family"], "surface": c["surface"]} for c, _, _ in unresolved_disc[:3]],
        "constraints": ["KX108_ONLY", "auto_apply=False", "no_CERTIFICATION_exposure"],
    }
    t0 = time.perf_counter()
    qwen_res = fb.consult("Proposer une hypothèse structurelle pour fr_invalid_passive et en_invalid_agr (by) sans régresser.", preselected_context=safe_ctx)
    lat_s = round(time.perf_counter() - t0, 3)

    router_log = {
        "router_module": "brody/orchestration/qwen_fallback.py::GovernedQwenFallback",
        "endpoint": fb.endpoint,
        "model": fb.model_name,
        "status": qwen_res.get("status"),
        "verdict": "HOLD_ROUTER_UNAVAILABLE" if qwen_res.get("status") != "OK" else "QWEN_PROPOSAL_RECEIVED",
        "model_calls": qwen_res.get("model_calls", 0),
        "tokens_used": 0,
        "latency_s": lat_s,
        "decision_authority": qwen_res.get("decision_authority"),
        "error": qwen_res.get("error"),
        "discovery_only_context": True,
    }
    (X112_DIR / "X112_QWEN_ROUTER_CALLS.jsonl").write_text(json.dumps(router_log) + "\n", encoding="utf-8")

    # P4: Record experience ledger (no fake Qwen-supplied methods!)
    (X112_DIR / "X112_EXPERIENCE_LEDGER.jsonl").write_text(json.dumps({
        "experience_id": "EXP-X112-ROUTER-HOLD",
        "origin": "HOLD_ROUTER_UNAVAILABLE",
        "qwen_calls": router_log["model_calls"],
        "qwen_teacher_supplied_count": 0,
        "sigma_gate": gate,
    }) + "\n", encoding="utf-8")

    print("P2_DISCOVERY_PASS:", sum(1 for r in sc_disc if r["verdict"] == "PASS"), "/", len(disc_120), "unresolved=", len(unresolved_disc), "sigma_gate=", gate)
    print("P3_QWEN_ROUTER:", router_log["verdict"], "status=", router_log["status"], "lat_s=", lat_s)


if __name__ == "__main__":
    main()
