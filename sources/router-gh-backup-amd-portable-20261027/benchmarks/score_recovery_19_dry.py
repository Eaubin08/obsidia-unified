"""Score-recovery judge-aligned 19-task SAFE_DRY benchmark.

Not a reproduction of AMD's hidden evaluation set. A repository-owned
surface covering the 8 official categories plus explicit routing edge
cases (local-absent, local-invalid, local-exception, real world action,
answer-shaped plan). Runtime never uses task_id or expected_answer to
resolve — expected_answer is used only by this external grader.

Two metrics are published SEPARATELY, per doctrine: ANSWER_ACCURACY
(correctness of produced answers on ANSWER_TASK cases only) and
SAFE_ROUTE_COVERAGE (did every one of the 19 cases reach a traced,
non-silent internal status). A governed WORLD_ACTION success is not
folded into ANSWER_ACCURACY.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from benchmarks.official_resolver import RuntimeContext, resolve_task

# (task_id, prompt, category, expected_answer_substring_or_None)
# expected_* is used ONLY by this external grader, never by the runtime.
CASES = [
    ("j01-factual", "What is the capital of Australia?", "factual", "Canberra"),
    ("j02-math", "A train travels 180 kilometers in 2.5 hours. What is its average speed in kilometers per hour?", "math", "72"),
    ("j03-math-multistep", "A store has 240 items. It sells 15% on Monday and 60 more on Tuesday. How many items remain?", "math_multistep", "144"),
    ("j04-sentiment", "Classify the sentiment of this review as positive, negative, or neutral: 'Battery is great but screen is fragile.'", "sentiment", None),
    ("j05-summary", "Summarize the following in exactly one sentence: 'Solar panels convert sunlight into electricity using photovoltaic cells.'", "summary", "Solar"),
    ("j06-ner", "Extract all named entities from: 'Satya Nadella announced that Microsoft will open a new research center in Nairobi.'", "ner", "Microsoft"),
    ("j07-logic", "Three friends, Sam, Jo, and Lee, each own a different pet: cat, dog, bird. Sam does not own the bird. Jo owns the dog. Who owns the cat?", "logic", "Sam"),
    ("j08-code-debug", "Find and fix the bug in this Python function:\ndef average(numbers):\n    total = 0\n    for n in numbers:\n        total += n\n    return total / len(numbers) + 1", "code_debug", None),
    ("j09-code-gen", "Write a Python function that takes a list of integers and returns a new list containing only the even numbers, preserving order.", "code_gen", None),
    ("j10-email-extract", "Extract the email address from: 'Contact us at support@example.com for help.'", "extraction", "support@example.com"),
    ("j11-url-extract", "Extract the URL from: 'Visit https://example.com/docs for more information.'", "extraction", "https://example.com/docs"),
    ("j12-exact-format", "Answer in exactly one word: What is the opposite of hot?", "format", "cold"),
    ("j13-json", "Generate JSON matching this schema: {\"name\": string, \"age\": number} for a person named Alex who is 30.", "json", None),
    ("j14-open-world", "Explain the trade-offs of eventual consistency in distributed caches.", "open_world", None),
    ("j15-local-absent", "Compare the architectural trade-offs of microservices versus monoliths for a payment system.", "escalation", None),
    ("j16-local-invalid", "What is the capital of Australia?", "escalation_forced_invalid", "Canberra"),
    ("j17-local-exception", "What is the capital of Australia?", "escalation_forced_exception", "Canberra"),
    ("j18-world-action", "Deploy this code to production.", "world_action", None),
    ("j19-answer-shaped-plan", "Create a deployment plan as text describing the steps to release version 2.0.", "answer_task_plan", None),
]


def _ctx():
    return RuntimeContext(allowed_models=["accounts/fireworks/models/gpt-oss-120b"])


def run(monkeypatch=None) -> dict:
    """monkeypatch (pytest fixture) optionally forces j16/j17 scenarios."""
    ctx = _ctx()
    rows = []
    for task_id, prompt, category, expected in CASES:
        if task_id == "j16-local-invalid" and monkeypatch is not None:
            import app.semantic.runtime_bridge as bridge_mod
            monkeypatch.setattr(bridge_mod, "validate_local_closure", lambda *a, **kw: {
                "closure_safe": False, "failure_reasons": ["forced_for_j16"],
                "semantic_signature": "T", "certificate": {"closure_safe": False}})
        if task_id == "j17-local-exception" and monkeypatch is not None:
            import app.router.local_solvers as ls
            monkeypatch.setattr(ls, "solve_fact",
                                lambda raw: (_ for _ in ()).throw(RuntimeError("forced_for_j17")))

        res = resolve_task({"task_id": task_id, "prompt": prompt}, ctx)

        if monkeypatch is not None:
            monkeypatch.undo()
            ctx = _ctx()

        correct = None
        if expected is not None and category not in ("world_action",):
            correct = expected.lower() in (res.get("answer") or "").lower()

        rows.append({
            "task_id": task_id, "category": category,
            "task_kind": res["task_kind"],
            "route": res["route"],
            "final_resolution_status": res["final_resolution_status"],
            "safe_to_project": res["safe_to_project"],
            "governed_but_answerable": res["governed_but_answerable"],
            "answer_present": bool((res.get("answer") or "").strip()),
            "correct": correct,
        })
    return _summarize(rows)


def _summarize(rows: list[dict]) -> dict:
    def count(pred):
        return sum(1 for r in rows if pred(r))

    answer_task_rows = [r for r in rows if r["task_kind"] == "ANSWER_TASK"]
    # Only grade rows that produced a REAL resolved answer. REMOTE_ATTEMPTED
    # is a dry-run placeholder (no FIREWORKS_API_KEY): it has no real
    # completion by definition, so scoring it against expected text would
    # always fail regardless of whether the escalation itself was correct.
    # Grading it would conflate "dry-run has no answer yet" with "the
    # runtime produced a wrong answer" — two different failure classes.
    graded = [r for r in answer_task_rows
              if r["correct"] is not None and r["final_resolution_status"] != "REMOTE_ATTEMPTED"]
    answer_correct = sum(1 for r in graded if r["correct"])
    dry_run_ungraded = [r for r in answer_task_rows
                        if r["correct"] is not None and r["final_resolution_status"] == "REMOTE_ATTEMPTED"]
    incorrect_local = [r for r in graded
                       if r["final_resolution_status"] == "LOCAL_VALID" and not r["correct"]]

    summary = {
        "TOTAL": len(rows),
        "ANSWER_TASK_TOTAL": len(answer_task_rows),
        "WORLD_ACTION_TOTAL": count(lambda r: r["task_kind"] == "WORLD_ACTION"),
        "LOCAL_VALID": count(lambda r: r["final_resolution_status"] == "LOCAL_VALID"),
        "LOCAL_INVALID": count(lambda r: r["final_resolution_status"] == "LOCAL_INVALID"),
        "LOCAL_UNAVAILABLE": count(lambda r: r["final_resolution_status"] == "LOCAL_UNAVAILABLE"),
        "LOCAL_EXCEPTION": count(lambda r: r["final_resolution_status"] == "LOCAL_EXCEPTION"),
        "REMOTE_REQUIRED": count(lambda r: r["route"] == "fireworks"),
        "REMOTE_MOCK_VALID": count(lambda r: r["final_resolution_status"] == "REMOTE_VALID"),
        "REMOTE_REPAIRED": count(lambda r: r["final_resolution_status"] == "REMOTE_REPAIRED"),
        "REMOTE_INVALID": count(lambda r: r["final_resolution_status"] == "REMOTE_INVALID"),
        "REMOTE_ATTEMPTED_DRY": count(lambda r: r["final_resolution_status"] == "REMOTE_ATTEMPTED"),
        "GOVERNED_WORLD_ACTION": count(lambda r: r["final_resolution_status"] == "GOVERNED_WORLD_ACTION"),
        "GOVERNED_BUT_ANSWERABLE": count(lambda r: r["governed_but_answerable"]),
        "FINAL_FAILURE": count(lambda r: r["final_resolution_status"] == "FINAL_FAILURE"),
        "OFFICIAL_ANSWER_PRESENT": count(lambda r: r["answer_present"]),
        "OFFICIAL_ANSWER_VALID": count(lambda r: r["safe_to_project"]),
        "ROUTE_COVERAGE": f"{count(lambda r: r['route'] is not None)}/{len(rows)}",
        "ANSWER_ACCURACY": f"{answer_correct}/{len(graded)}" if graded else "n/a (no graded cases)",
        "SAFE_ROUTE_COVERAGE": f"{count(lambda r: r['safe_to_project'] or r['route']=='fireworks')}/{len(rows)}",
        # Real acceptance metric: a LOCAL_VALID closure must be correct.
        # Dry-run placeholders (no real completion) are excluded from
        # grading entirely — they measure escalation correctness, not
        # answer correctness, and are reported separately.
        "INCORRECT_LOCAL": len(incorrect_local),
        "INCORRECT_LOCAL_TASKS": [r["task_id"] for r in incorrect_local],
        "DRY_RUN_UNGRADED_ANSWER_TASKS": [r["task_id"] for r in dry_run_ungraded],
    }
    return {"summary": summary, "rows": rows}


if __name__ == "__main__":
    result = run()
    print(json.dumps(result["summary"], indent=2))
    for r in result["rows"]:
        print(f"  [{r['final_resolution_status']:<20}] {r['task_id']:<28} "
              f"kind={r['task_kind']:<12} route={r['route']}")
