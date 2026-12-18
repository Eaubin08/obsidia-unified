"""PRACTICE_INSTRUCTION_GRADER_V2 — layered grading authority (accuracy-hardening lot).

Three independent, never-merged validation layers:

  1. schema_pass       — non-empty, well-formed textual answer (the strict
                          [{"task_id","answer"}] JSON schema itself is
                          validated separately by
                          submission/track1/validate_output.py; this module
                          never re-implements that check, it only reports
                          whether the answer text itself is well-formed).
  2. instruction_pass  — output_constraints derived from the prompt
                          (language, allowed labels, sentence/bullet counts,
                          entity types, code-only, explanation-required).
  3. semantic_pass     — category-specific deterministic checks (facts,
                          math, sentiment coverage, summary coverage, entity
                          correctness, behavioral code execution, logic
                          constraint satisfaction).

Overall PASS = schema_pass AND instruction_pass AND semantic_pass AND
english_pass. Never presented as the hidden AMD LLM-Judge.
"""
from __future__ import annotations

import ast
import re
import subprocess
import sys
import tempfile
from pathlib import Path

from benchmarks.output_constraints import OutputConstraints, parse_output_constraints

GRADER_VERSION = "PRACTICE_INSTRUCTION_GRADER_V2"

_CODE_TIMEOUT_S = 5


# ── Layer 1: schema (text well-formedness only) ────────────────────────────

def _schema_pass(answer: str) -> tuple[bool, list[str]]:
    reasons = []
    if not answer or not answer.strip():
        reasons.append("empty_answer")
    if "[dry-run]" in answer or "[error]" in answer:
        reasons.append("dry_run_or_error_output")
    return (not reasons, reasons)


# ── Layer 2: instruction compliance (generic, from OutputConstraints) ──────

def _instruction_pass(answer: str, c: OutputConstraints) -> tuple[bool, list[str]]:
    reasons: list[str] = []

    if c.allowed_labels:
        low = answer.strip().lower()
        if not any(low.startswith(label) for label in c.allowed_labels):
            reasons.append(
                f"label_not_in_allowed_set:{c.allowed_labels}")

    if c.sentence_count is not None:
        n = len(re.findall(r"[.!?](?:\s|$)", answer.strip()))
        if n != c.sentence_count:
            reasons.append(
                f"sentence_count_mismatch:expected={c.sentence_count},found={n}")

    if c.bullet_count is not None:
        bullets = re.findall(r"^\s*[-*•]\s+.+$", answer, re.M)
        if len(bullets) != c.bullet_count:
            reasons.append(
                f"bullet_count_mismatch:expected={c.bullet_count},found={len(bullets)}")
        if c.max_words_per_bullet is not None:
            for b in bullets:
                words = len(b.split())
                if words > c.max_words_per_bullet:
                    reasons.append(
                        f"bullet_too_long:{words}>{c.max_words_per_bullet}")

    if c.required_entity_types:
        for et in c.required_entity_types:
            if et.upper() not in answer.upper():
                reasons.append(f"missing_entity_type:{et}")

    if c.code_only:
        stripped = answer.strip()
        if not (stripped.startswith("def ") or stripped.startswith("class ")):
            reasons.append("code_only_violated")

    if c.explanation_required:
        if len(answer.split()) < 4:
            reasons.append("explanation_missing")

    return (not reasons, reasons)


# ── Layer 3: semantic checks (category-specific) ───────────────────────────

def _semantic_factual(answer: str, required_facts: list[str]) -> tuple[bool, list[str]]:
    low = answer.lower()
    missing = [f for f in required_facts if f.lower() not in low]
    return (not missing, [f"missing_fact:{f}" for f in missing])


def _semantic_math(answer: str, expected_value: str) -> tuple[bool, list[str]]:
    if re.search(rf"\b{re.escape(expected_value)}\b", answer):
        return True, []
    return False, [f"wrong_value:expected={expected_value}"]


def _semantic_sentiment(answer: str, must_mention: list[str]) -> tuple[bool, list[str]]:
    low = answer.lower()
    missing = [w for w in must_mention if w.lower() not in low]
    return (not missing, [f"missing_aspect:{w}" for w in missing])


def _semantic_summary(answer: str, essential_terms: list[str], min_coverage: int) -> tuple[bool, list[str]]:
    low = answer.lower()
    covered = sum(1 for t in essential_terms if t.lower() in low)
    if covered < min_coverage:
        return False, [f"insufficient_coverage:{covered}/{len(essential_terms)}<{min_coverage}"]
    if answer.strip().startswith(("'", '"', "‘", "“")):
        return False, ["leading_quote_artifact"]
    if re.search(r"[.!?]['\"’”]\.\s*$", answer.strip()):
        return False, ["duplicated_terminal_punctuation"]
    return True, []


def _semantic_ner(answer: str, required_entities: list[tuple[str, str]]) -> tuple[bool, list[str]]:
    low = answer.lower()
    missing = []
    for name, etype in required_entities:
        if name.lower() not in low:
            missing.append(f"missing_entity:{name}")
        elif etype.upper() not in answer.upper():
            missing.append(f"missing_type_for:{name}:{etype}")
    return (not missing, missing)


def _extract_code(answer: str) -> str:
    m = re.search(r"```(?:python)?\n(.*?)```", answer, re.S)
    if m:
        return m.group(1).strip()
    m = re.search(r"(def\s+\w+.*)", answer, re.S)
    if m:
        return m.group(1).strip()
    return answer.strip()


def _semantic_code_behavioral(
    answer: str, func_name: str, cases: list[tuple[tuple, object]]
) -> tuple[bool, list[str]]:
    """AST-parse then execute in an isolated subprocess with a strict timeout."""
    code = _extract_code(answer)
    try:
        ast.parse(code)
    except SyntaxError as e:
        return False, [f"syntax_error:{e}"]

    harness_lines = [code, "", "import json, sys", f"_fn = {func_name}", "_results = []"]
    for args, _ in cases:
        harness_lines.append(f"_results.append(_fn(*{args!r}))")
    harness_lines.append("print(json.dumps(_results))")
    harness = "\n".join(harness_lines)

    with tempfile.TemporaryDirectory() as td:
        script = Path(td) / "candidate.py"
        script.write_text(harness, encoding="utf-8")
        try:
            proc = subprocess.run(
                [sys.executable, str(script)],
                capture_output=True, text=True, timeout=_CODE_TIMEOUT_S,
            )
        except subprocess.TimeoutExpired:
            return False, ["execution_timeout"]

    if proc.returncode != 0:
        return False, [f"execution_error:{proc.stderr.strip()[:200]}"]

    import json as _json
    try:
        results = _json.loads(proc.stdout.strip())
    except Exception:
        return False, ["unparseable_output"]

    reasons = []
    for (args, expected), got in zip(cases, results):
        if got != expected:
            reasons.append(f"case_failed:{args}->{got}!={expected}")
    return (not reasons, reasons)


def _semantic_logic(answer: str, expected_conclusion: str, must_not_contradict: list[str]) -> tuple[bool, list[str]]:
    low = answer.lower()
    reasons = []
    if expected_conclusion.lower() not in low:
        reasons.append(f"missing_conclusion:{expected_conclusion}")
    for bad in must_not_contradict:
        if bad.lower() in low:
            reasons.append(f"contradicts_constraint:{bad}")
    return (not reasons, reasons)


# ── English heuristic (Layer 4, reported separately) ────────────────────────

_FR_MARKERS = re.compile(
    r"[àâäéèêëîïôùûüçœ]|"
    r"\b(le|la|les|un|une|des|est|sont|dans|avec|pour|que|qui|cette|ces)\b",
    re.I,
)


def _english_pass(answer: str) -> tuple[bool, list[str]]:
    if _FR_MARKERS.search(answer):
        return False, ["non_english_markers_detected"]
    return True, []


# ── Public entry point ──────────────────────────────────────────────────────

def grade_v2(
    task_id: str,
    category: str,
    prompt: str,
    answer: str,
    semantic_check,
) -> dict:
    """Grade one answer across all layers.

    semantic_check: callable(answer) -> (bool, list[str]) specific to the task.
    """
    answer = answer or ""
    constraints = parse_output_constraints(prompt)

    schema_ok, schema_reasons = _schema_pass(answer)
    instr_ok, instr_reasons = _instruction_pass(answer, constraints)
    sem_ok, sem_reasons = (False, ["no_semantic_checker"]) if semantic_check is None \
        else semantic_check(answer)
    eng_ok, eng_reasons = _english_pass(answer)

    all_reasons = schema_reasons + instr_reasons + sem_reasons + eng_reasons

    return {
        "task_id": task_id,
        "category": category,
        "schema_pass": schema_ok,
        "instruction_pass": instr_ok,
        "semantic_pass": sem_ok,
        "english_pass": eng_ok,
        "format_compliant": bool(answer.strip()),
        "pass": schema_ok and instr_ok and sem_ok and eng_ok,
        "failure_reasons": all_reasons,
        "grader_version": GRADER_VERSION,
    }
