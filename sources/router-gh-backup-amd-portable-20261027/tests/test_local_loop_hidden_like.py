"""Tests — local loop handles all 8 AMD task categories without crashing."""
from app.router.local_loop import run_local_loop, LocalMode

_VALID_STATUSES = {"VALID", "PLATEAU", "ABSTAINED", "TIMEOUT", "ZERO_BLOCKED"}

CATEGORY_PROMPTS = [
    ("factual",    "What is the capital of France?"),
    ("math",       "What is 12 * 8?"),
    ("sentiment",  "The sentiment of 'This is a great movie!' is positive, negative, or neutral?"),
    ("summary",    "Summarize in one sentence: The quick brown fox jumps over the lazy dog and runs away."),
    ("ner",        "Extract named entities from: Apple was founded by Steve Jobs in Cupertino."),
    ("code_debug", "Fix the bug in this Python code: def add(a, b): return a - b"),
    ("logic",      "If all birds can fly, and penguins are birds, can penguins fly?"),
    ("code_gen",   "Write a Python function that returns the maximum of two numbers."),
]


def test_all_categories_return_valid_result_object():
    for category, prompt in CATEGORY_PROMPTS:
        result = run_local_loop(prompt, mode=LocalMode.SAFE, remaining_tasks=1)
        assert result is not None, f"None result for {category}"
        assert result.final_status in _VALID_STATUSES, (
            f"Unexpected status {result.final_status!r} for {category}"
        )
        assert isinstance(result.remote_required, bool), (
            f"remote_required not bool for {category}"
        )
        assert result.local_elapsed_ms >= 0, f"Negative elapsed for {category}"


def test_all_categories_zero_mode():
    for category, prompt in CATEGORY_PROMPTS:
        result = run_local_loop(prompt, mode=LocalMode.ZERO, remaining_tasks=1)
        assert result.remote_required is False, (
            f"ZERO mode set remote_required=True for {category}"
        )
