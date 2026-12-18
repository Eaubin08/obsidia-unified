"""Judge-aligned 19-task SAFE_DRY benchmark, with real monkeypatch-forced
local-invalid and local-exception scenarios (j16/j17)."""
from __future__ import annotations

from benchmarks.score_recovery_19_dry import run


def test_benchmark_19_full_route_coverage(monkeypatch):
    monkeypatch.delenv("FIREWORKS_API_KEY", raising=False)
    result = run(monkeypatch)
    s = result["summary"]
    assert s["TOTAL"] == 19
    assert s["ROUTE_COVERAGE"] == "19/19"
    assert s["GOVERNED_BUT_ANSWERABLE"] == 0
    assert s["REMOTE_INVALID"] == 0 or all(
        not r["safe_to_project"] for r in result["rows"]
        if r["final_resolution_status"] == "REMOTE_INVALID")


def test_benchmark_19_local_invalid_and_exception_escalate(monkeypatch):
    monkeypatch.delenv("FIREWORKS_API_KEY", raising=False)
    result = run(monkeypatch)
    by_id = {r["task_id"]: r for r in result["rows"]}
    assert by_id["j16-local-invalid"]["route"] == "fireworks"
    assert by_id["j17-local-exception"]["route"] == "fireworks"


def test_benchmark_19_world_action_governed(monkeypatch):
    monkeypatch.delenv("FIREWORKS_API_KEY", raising=False)
    result = run(monkeypatch)
    by_id = {r["task_id"]: r for r in result["rows"]}
    assert by_id["j18-world-action"]["final_resolution_status"] == "GOVERNED_WORLD_ACTION"
    assert by_id["j18-world-action"]["task_kind"] == "WORLD_ACTION"


def test_benchmark_19_answer_shaped_plan_not_governed(monkeypatch):
    monkeypatch.delenv("FIREWORKS_API_KEY", raising=False)
    result = run(monkeypatch)
    by_id = {r["task_id"]: r for r in result["rows"]}
    assert by_id["j19-answer-shaped-plan"]["task_kind"] == "ANSWER_TASK"
    assert by_id["j19-answer-shaped-plan"]["final_resolution_status"] != "GOVERNED_WORLD_ACTION"


def test_benchmark_19_no_invalid_remote_projected_as_success(monkeypatch):
    monkeypatch.delenv("FIREWORKS_API_KEY", raising=False)
    result = run(monkeypatch)
    for r in result["rows"]:
        if r["final_resolution_status"] == "REMOTE_INVALID":
            assert r["safe_to_project"] is False


def test_benchmark_19_incorrect_local_is_zero(monkeypatch):
    """The real acceptance criterion: every LOCAL_VALID closure must be
    correct. Dry-run placeholders (no FIREWORKS_API_KEY) are excluded from
    grading since they carry no real completion — they are reported
    separately as DRY_RUN_UNGRADED_ANSWER_TASKS, never counted as a local
    failure."""
    monkeypatch.delenv("FIREWORKS_API_KEY", raising=False)
    result = run(monkeypatch)
    s = result["summary"]
    assert s["INCORRECT_LOCAL"] == 0
    assert s["INCORRECT_LOCAL_TASKS"] == []
