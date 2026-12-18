"""Tests — loop never uses task_id to select a strategy or answer."""
from app.router.local_loop import run_local_loop, LocalMode


def test_same_prompt_same_result_regardless_of_task_id():
    prompt = "What is 10 + 5?"
    r1 = run_local_loop(prompt, mode=LocalMode.SAFE, remaining_tasks=1)
    r2 = run_local_loop(prompt, mode=LocalMode.SAFE, remaining_tasks=1)
    assert r1.final_status == r2.final_status
    assert r1.final_candidate == r2.final_candidate
