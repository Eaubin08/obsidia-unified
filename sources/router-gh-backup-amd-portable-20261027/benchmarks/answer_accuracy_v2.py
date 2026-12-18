"""Track 1 accuracy report V2 — layered grading across three named surfaces.

Runs every fixture through the real official resolution path
(benchmarks.official_resolver.resolve_task, the single official resolution
authority) — never a mock or a separate hardcoded answer table. Reports
schema/instruction/semantic/English compliance separately, per
PRACTICE_INSTRUCTION_GRADER_V2, for:

  A. AMD Participant Guide practice examples (repo-owned illustrative set)
  B. Repository legacy regression set (the original 8 practice tasks)
  C. Generalisation holdout (unseen variants) + adversarial false-positive
     fixtures (must all fail)

Official hidden AMD evaluation remains external and unknown.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from benchmarks.official_resolver import RuntimeContext, resolve_task
from benchmarks.practice_grader_v2 import grade_v2, GRADER_VERSION
from benchmarks.participant_guide_fixtures import (
    GUIDE_PRACTICE,
    GENERALISATION_HOLDOUT,
    ADVERSARIAL,
    load_legacy_regression_tasks,
)
from benchmarks.practice_grading import PRACTICE_GRADERS, grade_answer as legacy_grade


def _run_fixture_set(fixtures: list[dict], ctx: RuntimeContext) -> list[dict]:
    rows = []
    for fx in fixtures:
        r = resolve_task({"task_id": fx["task_id"], "prompt": fx["prompt"]}, ctx)
        answer = r.get("answer", "")
        g = grade_v2(fx["task_id"], fx["category"], fx["prompt"], answer, fx["check"])
        g["route"] = r.get("route")
        g["remote_calls"] = r.get("remote_calls", 0)
        g["tokens"] = r.get("total_tokens", 0)
        g["answer_excerpt"] = answer[:160]
        rows.append(g)
    return rows


def _run_legacy(ctx: RuntimeContext) -> list[dict]:
    tasks = load_legacy_regression_tasks()
    by_id = {tid: (cat, checks) for tid, cat, checks in PRACTICE_GRADERS}
    rows = []
    for t in tasks:
        tid = t["task_id"]
        cat, _ = by_id[tid]
        r = resolve_task({"task_id": tid, "prompt": t["prompt"]}, ctx)
        answer = r.get("answer", "")
        legacy = legacy_grade(tid, answer)
        g = grade_v2(tid, cat, t["prompt"], answer,
                      lambda a, _tid=tid: (legacy_grade(_tid, a)["pass"],
                                            [] if legacy_grade(_tid, a)["pass"]
                                            else [legacy_grade(_tid, a)["failure_reason"] or "semantic_fail"]))
        g["route"] = r.get("route")
        g["remote_calls"] = r.get("remote_calls", 0)
        g["tokens"] = r.get("total_tokens", 0)
        g["answer_excerpt"] = answer[:160]
        rows.append(g)
    return rows


def _run_adversarial() -> list[dict]:
    by_id = {fx["task_id"]: fx for fx in GUIDE_PRACTICE}
    rows = []
    for adv in ADVERSARIAL:
        target = by_id[adv["for_task"]]
        # Full grade_v2 pipeline (schema + instruction + semantic), not the
        # semantic layer alone — an adversarial answer must be rejected by
        # ANY applicable layer, e.g. missing a required explanation.
        g = grade_v2(adv["task_id"], target["category"], target["prompt"],
                      adv["answer"], target["check"])
        sem_ok = g["pass"]
        reasons = g["failure_reasons"]
        rows.append({
            "task_id": adv["task_id"],
            "for_task": adv["for_task"],
            "answer": adv["answer"],
            "semantic_pass": sem_ok,
            "correctly_rejected": not sem_ok,
            "failure_reasons": reasons,
        })
    return rows


def main() -> None:
    ctx = RuntimeContext(allowed_models=["accounts/fireworks/models/gpt-oss-120b"])

    guide_rows = _run_fixture_set(GUIDE_PRACTICE, ctx)
    legacy_rows = _run_legacy(ctx)
    holdout_rows = _run_fixture_set(GENERALISATION_HOLDOUT, ctx)
    adversarial_rows = _run_adversarial()

    def _summary(rows: list[dict]) -> dict:
        n = len(rows)
        return {
            "n": n,
            "schema_pass": sum(1 for r in rows if r["schema_pass"]),
            "instruction_pass": sum(1 for r in rows if r["instruction_pass"]),
            "semantic_pass": sum(1 for r in rows if r["semantic_pass"]),
            "english_pass": sum(1 for r in rows if r["english_pass"]),
            "overall_pass": sum(1 for r in rows if r["pass"]),
            "remote_calls": sum(r.get("remote_calls", 0) for r in rows),
            "tokens": sum(r.get("tokens", 0) for r in rows),
        }

    guide_sum = _summary(guide_rows)
    legacy_sum = _summary(legacy_rows)
    holdout_sum = _summary(holdout_rows)
    false_local_closures = sum(
        1 for r in holdout_rows
        if r["route"] == "local_solver" and not r["pass"]
    )
    adversarial_false_passes = sum(1 for r in adversarial_rows if not r["correctly_rejected"])

    print("=" * 70)
    print(f"AMD Participant Guide practice examples ({GRADER_VERSION})")
    print("=" * 70)
    print(f"Schema compliance:              {guide_sum['schema_pass']}/{guide_sum['n']}")
    print(f"Exact instruction compliance:   {guide_sum['instruction_pass']}/{guide_sum['n']}")
    print(f"Deterministic semantic checks:  {guide_sum['semantic_pass']}/{guide_sum['n']}")
    print(f"English compliance:             {guide_sum['english_pass']}/{guide_sum['n']}")
    print(f"Overall PASS (all layers):      {guide_sum['overall_pass']}/{guide_sum['n']}")
    print(f"Remote calls: {guide_sum['remote_calls']}   Fireworks tokens: {guide_sum['tokens']}")
    for r in guide_rows:
        status = "PASS" if r["pass"] else "FAIL"
        print(f"  [{status}] {r['task_id']:<20} route={r['route']:<14} "
              f"reasons={r['failure_reasons']}")

    print()
    print("=" * 70)
    print("Repository legacy regression set")
    print("=" * 70)
    print(f"Exact instruction compliance:   {legacy_sum['instruction_pass']}/{legacy_sum['n']}")
    print(f"Deterministic semantic checks:  {legacy_sum['semantic_pass']}/{legacy_sum['n']}")
    print(f"Overall PASS (all layers):      {legacy_sum['overall_pass']}/{legacy_sum['n']}")
    for r in legacy_rows:
        status = "PASS" if r["pass"] else "FAIL"
        print(f"  [{status}] {r['task_id']:<20} route={r['route']:<14} "
              f"reasons={r['failure_reasons']}")

    print()
    print("=" * 70)
    print(f"Generalisation holdout ({holdout_sum['n']} unseen variants)")
    print("=" * 70)
    print(f"Exact instruction compliance:   {holdout_sum['instruction_pass']}/{holdout_sum['n']}")
    print(f"Deterministic semantic checks:  {holdout_sum['semantic_pass']}/{holdout_sum['n']}")
    print(f"False local closures:           {false_local_closures}")
    for r in holdout_rows:
        status = "PASS" if r["pass"] else "FAIL"
        print(f"  [{status}] {r['task_id']:<20} route={r['route']:<14} "
              f"reasons={r['failure_reasons']}")

    print()
    print("=" * 70)
    print("Adversarial false-positive check")
    print("=" * 70)
    print(f"ADVERSARIAL_FALSE_PASSES = {adversarial_false_passes}")
    for r in adversarial_rows:
        status = "CORRECTLY REJECTED" if r["correctly_rejected"] else "FALSE PASS"
        print(f"  [{status}] {r['task_id']} (for {r['for_task']}): {r['failure_reasons']}")

    print()
    print("=" * 70)
    print("Official hidden AMD evaluation")
    print("=" * 70)
    print("Unknown")

    out = {
        "grader_version": GRADER_VERSION,
        "guide_practice": {"summary": guide_sum, "rows": guide_rows},
        "legacy_regression": {"summary": legacy_sum, "rows": legacy_rows},
        "generalisation_holdout": {
            "summary": holdout_sum, "rows": holdout_rows,
            "false_local_closures": false_local_closures,
        },
        "adversarial": {
            "false_passes": adversarial_false_passes, "rows": adversarial_rows,
        },
        "official_hidden_amd_evaluation": "unknown",
    }
    out_path = ROOT / "results" / "accuracy_hardening_report.json"
    out_path.write_text(json.dumps(out, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"\n-> {out_path}")


if __name__ == "__main__":
    main()
