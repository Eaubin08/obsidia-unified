"""Shared fakes for remote-retry test files. Not collected by pytest itself
(no test_ prefix) — imported by the mandatory retry/parser/complexity tests."""
from __future__ import annotations


def fake_decision():
    return {
        "route": "brody",
        "level": 3,
        "ir": {"intent_type": "ask", "missing": [], "target_layer": "none"},
        "gate": {"verdict": "ALLOW", "matched": None},
        "output": "",
        "local_solver_exceptions": [],
    }


def make_fake_run_one():
    def _fake_run_one(prompt, metrics, memory_index, ladder, track1_profile=None):
        metrics.records.append({})
        return fake_decision()
    return _fake_run_one


def fw_ok(text="Nur-Sultan (Astana) and the Ishim River.", tokens=60, model="m1"):
    return {
        "dry_run": False, "error": None, "model": model, "text": text,
        "prompt_tokens": 10, "completion_tokens": tokens - 10, "total_tokens": tokens,
        "latency_s": 0.1, "finish_reason": "stop", "final_content_present": True,
        "reasoning_content_present": False, "reasoning_content_chars": 0,
        "truncated": False,
    }


def fw_no_final(tokens=170, model="m1", reasoning_chars=500):
    return {
        "dry_run": False, "error": "no_final_content", "model": model,
        "text": "", "prompt_tokens": 10, "completion_tokens": tokens - 10,
        "total_tokens": tokens, "latency_s": 0.1, "finish_reason": "stop",
        "final_content_present": False, "reasoning_content_present": True,
        "reasoning_content_chars": reasoning_chars, "truncated": False,
    }


def fw_length_exhausted(tokens=170, model="m1", reasoning_chars=500):
    return {
        "dry_run": False, "error": "truncated_before_final_content", "model": model,
        "text": "", "prompt_tokens": 10, "completion_tokens": tokens - 10,
        "total_tokens": tokens, "latency_s": 0.1, "finish_reason": "length",
        "final_content_present": False, "reasoning_content_present": True,
        "reasoning_content_chars": reasoning_chars, "truncated": True,
    }
