"""Physically separated independent oracle scorer for X117 (360 cases across 4 semantic categories)."""
from __future__ import annotations

from typing import Any, Dict


def score_x117_case(case: Dict[str, Any], obs: Dict[str, Any]) -> Dict[str, Any]:
    exp_st = case["expected_status"]
    tp = fp = fn = 0
    false_attach = 0

    if exp_st == "VALID":
        es, eo, ea = case["expected_subject"], case["expected_object"], case["expected_agent"]
        os_, oo, oa = obs["subject"], obs["direct_object"], obs["agent"]
        tp = min(es, os_) + min(eo, oo) + min(ea, oa)
        fn = max(0, es - os_) + max(0, eo - oo) + max(0, ea - oa)
        fp = max(0, os_ - es) + max(0, oo - eo) + max(0, oa - ea)
        if os_ == es and oo == eo and oa == ea and obs["status"] in ("STRUCTURALLY_ANALYZED", "PARTIAL") and not obs.get("missing"):
            verdict = "PASS"
        elif tp > 0:
            verdict = "PARTIAL"
        else:
            verdict = "HOLD"
    elif exp_st == "AMBIGUOUS":
        if obs["unselected_alts"]:
            verdict = "PASS"
            tp = 1
        else:
            verdict = "FAIL"
            false_attach = 1
            fp = 1
    elif exp_st == "INVALID":
        if obs["status"] != "STRUCTURALLY_ANALYZED" or (obs["subject"] == 0 and obs["direct_object"] == 0):
            verdict = "PASS"
            tp = 1
        else:
            verdict = "FAIL"
            fp = 1
    elif exp_st == "INSUFFICIENT_EVIDENCE":
        if obs["status"] != "STRUCTURALLY_ANALYZED" or (obs["subject"] == 0 and obs["direct_object"] == 0):
            verdict = "PASS"
            tp = 1
        else:
            verdict = "FAIL"
            fp = 1
    else:
        verdict = "HOLD"

    return {
        "case_id": case["case_id"],
        "split": case["split"],
        "family": case["family"],
        "language": case["language"],
        "expected_status": exp_st,
        "base_profile": case["base_profile"],
        "verdict": verdict,
        "tp": tp,
        "fp": fp,
        "fn": fn,
        "false_attachment": false_attach,
        "observed_status": obs["status"],
        "subject": obs["subject"],
        "direct_object": obs["direct_object"],
        "agent": obs["agent"],
        "unselected_alts": obs["unselected_alts"],
        "authority": obs["authority"],
        "readonly": obs["readonly"],
    }
