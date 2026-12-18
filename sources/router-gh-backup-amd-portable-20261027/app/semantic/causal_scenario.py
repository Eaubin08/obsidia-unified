"""Shared types and utilities for causal intervention scenarios (Track 1 AMD).

No task IDs, no benchmark answer imports, no network calls.
"""
from __future__ import annotations

import re
from dataclasses import dataclass
from typing import Callable

# ---------------------------------------------------------------------------
# Schema constants
# ---------------------------------------------------------------------------

SCHEMA_VERSION = "1.1"

# Canonical relation key in causal_cases.json
CANONICAL_RELATION_KEY = "answer_relation"

KNOWN_INTERVENTION_TYPES: frozenset[str] = frozenset({
    "base", "noise", "substitution", "ablation", "neighbor", "collision", "order",
})

KNOWN_RELATIONS: frozenset[str] = frozenset({
    "closes", "abstains",
    "numeric", "label", "contains",  # prefix variants
    "same_as_base", "answer_changes",
})

# Track 1 families (AMD certification scope)
TRACK1_FAMILIES: frozenset[str] = frozenset({
    "math", "sentiment", "ner", "logic",
    "code_debug", "code_gen", "factual", "summary",
})

# Control families — not counted as Track 1 causal groups
CONTROL_FAMILIES: frozenset[str] = frozenset({"collision", "order"})

# Required intervention types to fully certify a causal group
REQUIRED_INTERVENTION_TYPES: frozenset[str] = frozenset({
    "base", "noise", "substitution", "ablation", "neighbor",
})


# ---------------------------------------------------------------------------
# Dataclasses
# ---------------------------------------------------------------------------

@dataclass(frozen=True)
class CausalCase:
    """One intervention case from causal_cases.json."""

    scenario_id: str
    group_id: str
    family: str
    intervention_type: str
    prompt: str
    expected_solver: str | None
    expected_route: str           # "local" | "none"
    answer_relation: str
    notes: str = ""


@dataclass
class CausalResult:
    """Evaluation result for one CausalCase."""

    scenario_id: str
    group_id: str
    family: str
    intervention_type: str
    prompt: str
    hit: dict | None              # {"answer": str, "solver": str} or None
    expected_route: str
    answer_relation: str
    base_answer: str | None
    passed: bool
    failure_reason: str | None


# ---------------------------------------------------------------------------
# Relation evaluation (fail-closed)
# ---------------------------------------------------------------------------

def _extract_numeric(text: str) -> float | None:
    nums = re.findall(r"-?\d+(?:\.\d+)?", text or "")
    if not nums:
        return None
    try:
        return float(nums[-1])
    except ValueError:
        return None


def _norm_whitespace(s: str) -> str:
    return re.sub(r"\s+", " ", (s or "").strip())


def evaluate_relation(
    relation: str,
    hit: dict | None,
    base_answer: str | None = None,
) -> tuple[bool, str | None]:
    """Return (passed, failure_reason) for a relation descriptor.

    Fail-closed: same_as_base and answer_changes FAIL when base_answer is None.
    Unknown relation → explicit failure.

    Relation descriptors:
        closes          — any solver fires
        abstains        — no solver fires
        numeric:V       — solver fires and last numeric in answer equals V
        label:V         — answer starts with V (case insensitive)
        contains:V      — answer contains literal V
        same_as_base    — answer equals base_answer (whitespace-normalised)
        answer_changes  — answer differs from base_answer
    """
    answer = hit.get("answer", "") if hit else None
    solver = hit.get("solver", "") if hit else None

    if relation == "closes":
        if hit is None:
            return False, "expected local closure but no solver fired"
        return True, None

    if relation == "abstains":
        if hit is not None:
            return False, (
                f"expected abstention but solver '{solver}' fired "
                f"with '{(answer or '')[:60]}'"
            )
        return True, None

    if relation.startswith("numeric:"):
        expected_str = relation.split(":", 1)[1].strip()
        if hit is None:
            return False, f"expected numeric {expected_str!r} but no solver fired"
        got = _extract_numeric(answer or "")
        try:
            expected_f = float(expected_str)
        except ValueError:
            return False, f"malformed numeric relation: {relation!r}"
        if got is not None and abs(got - expected_f) < 1e-6:
            return True, None
        return False, (
            f"numeric mismatch: got {got} in '{(answer or '')[:60]}', "
            f"expected {expected_f}"
        )

    if relation.startswith("label:"):
        expected_label = relation.split(":", 1)[1].strip().lower()
        if hit is None:
            return False, f"expected label '{expected_label}' but no solver fired"
        if (answer or "").lower().startswith(expected_label):
            return True, None
        return False, (
            f"label mismatch: answer starts with '{(answer or '')[:20]}', "
            f"expected '{expected_label}'"
        )

    if relation.startswith("contains:"):
        needle = relation.split(":", 1)[1].strip()
        if hit is None:
            return False, f"expected answer containing {needle!r} but no solver fired"
        if needle in (answer or ""):
            return True, None
        return False, f"answer does not contain {needle!r}: '{(answer or '')[:60]}'"

    if relation == "same_as_base":
        if hit is None:
            return False, "expected local closure (same as base) but no solver fired"
        # FAIL-CLOSED: base_answer=None is a configuration error, not a free pass
        if base_answer is None:
            return False, (
                "same_as_base requires a resolved base_answer, but none was available "
                "(base case may have abstained or is missing from the group)"
            )
        if _norm_whitespace(answer or "") == _norm_whitespace(base_answer):
            return True, None
        return False, (
            f"noise answer differs from base: "
            f"got '{(answer or '')[:40]}', base '{base_answer[:40]}'"
        )

    if relation == "answer_changes":
        if hit is None:
            return False, "expected substitution to yield an answer but no solver fired"
        # FAIL-CLOSED: base_answer=None is a configuration error, not a free pass
        if base_answer is None:
            return False, (
                "answer_changes requires a resolved base_answer, but none was available "
                "(base case may have abstained or is missing from the group)"
            )
        if _norm_whitespace(answer or "") != _norm_whitespace(base_answer):
            return True, None
        return False, (
            f"answer did not change after substitution: still '{(answer or '')[:40]}'"
        )

    return False, f"unknown answer_relation: {relation!r}"


def validate_relation_known(relation: str) -> bool:
    """Return True if the relation is syntactically valid."""
    if relation in ("closes", "abstains", "same_as_base", "answer_changes"):
        return True
    for prefix in ("numeric:", "label:", "contains:"):
        if relation.startswith(prefix) and len(relation) > len(prefix):
            return True
    return False


# ---------------------------------------------------------------------------
# Solver adapter infrastructure for order/collision simulation
# ---------------------------------------------------------------------------

# Type alias: (solver_fn, solver_name)
SolverAdapter = tuple[Callable[[str], str | None], str]


def build_testable_adapters() -> tuple[list[SolverAdapter], list[str]]:
    """Return (testable_adapters, untestable_names).

    Testable adapters are pure functions (str -> str | None) with no network,
    no side effects, safe to call in any order. Import failures are caught and
    documented in untestable_names.
    """
    adapters: list[SolverAdapter] = []
    untestable: list[str] = []

    try:
        from app.router.local_solvers import (  # noqa: PLC0415
            solve_math_multistep,
            solve_rate,
            solve_math,
            solve_summary_one_sentence,
            solve_categorical_syllogism,
            solve_logic_puzzle,
            solve_order_puzzle,
            solve_ner,
            solve_sentiment,
            solve_brody_readonly,
            solve_distributed_cache_complexity,
            solve_consistency_availability_tradeoffs,
            solve_code_debug_average,
            solve_code_gen_even_filter,
            solve_code_debug_get_max,
            solve_code_generation_second_largest,
            solve_code_generation_token_bucket_tests,
            solve_code_email_normalize,
            solve_code_fibonacci,
            solve_code_prime,
        )
        from app.router.fact_resolver import solve_fact  # noqa: PLC0415
        from app.semantic.structural_logic import solve_structural_logic  # noqa: PLC0415
        from app.semantic.structural_ner import solve_structural_ner  # noqa: PLC0415
        from app.semantic.structural_code import solve_structural_code  # noqa: PLC0415

        adapters.extend([
            (solve_math_multistep,                    "math_multistep_local"),
            (solve_rate,                              "math_rate_local"),
            (solve_math,                              "math_local"),
            (solve_summary_one_sentence,              "summary_one_sentence_local"),
            (solve_structural_logic,                  "logic_structural_local"),
            (solve_categorical_syllogism,             "logic_categorical_local"),
            (solve_logic_puzzle,                      "logic_local"),
            (solve_order_puzzle,                      "logic_order_local"),
            (solve_structural_ner,                    "ner_structural_local"),
            (solve_ner,                               "ner_local"),
            (solve_sentiment,                         "sentiment_local"),
            (solve_fact,                              "fact_resolver"),
            (solve_brody_readonly,                    "brody_readonly_local"),
            (solve_distributed_cache_complexity,      "cache_complexity_local"),
            (solve_consistency_availability_tradeoffs,"cap_tradeoffs_local"),
            (solve_code_debug_average,                "code_debug_average_local"),
            (solve_code_gen_even_filter,              "code_gen_even_filter_local"),
            (solve_code_debug_get_max,                "code_debug_get_max_local"),
            (solve_code_generation_second_largest,    "code_gen_second_largest_local"),
            (solve_code_generation_token_bucket_tests,"code_gen_token_bucket_local"),
            (solve_code_email_normalize,              "code_email_normalize_local"),
            (solve_code_fibonacci,                    "code_fibonacci_local"),
            (solve_code_prime,                        "code_prime_local"),
            (solve_structural_code,                   "code_structural_local"),
        ])
    except ImportError as exc:
        untestable.append(f"import_failure: {exc}")

    return adapters, untestable


def run_first_match(
    adapters: list[SolverAdapter],
    prompt: str,
) -> dict | None:
    """Run adapters in given order; return first non-None result."""
    for fn, name in adapters:
        try:
            ans = fn(prompt)
            if ans is not None:
                return {"answer": ans, "solver": name}
        except Exception:
            pass
    return None


def detect_all_firing(
    adapters: list[SolverAdapter],
    prompt: str,
) -> list[dict]:
    """Return all (solver, answer) pairs for which an adapter fires."""
    hits: list[dict] = []
    for fn, name in adapters:
        try:
            ans = fn(prompt)
            if ans is not None:
                hits.append({"solver": name, "answer": ans})
        except Exception:
            pass
    return hits


def detect_order_dependence(
    adapters: list[SolverAdapter],
    prompt: str,
) -> tuple[bool, list[dict], list[dict]]:
    """Simulate multiple cascade orderings and detect if the winner changes.

    Returns (is_order_dependent, all_firing, ordering_winners).
    - all_firing: every adapter that produces a non-None result
    - ordering_winners: first-match winner per ordering tried
    - is_order_dependent: True when winner differs across orderings
    """
    all_firing = detect_all_firing(adapters, prompt)

    if len(all_firing) <= 1:
        # 0 or 1 solvers fire — trivially order-independent
        return False, all_firing, []

    n = len(adapters)
    # Build representative orderings: normal, reversed, two rotations
    orderings = [
        adapters,
        list(reversed(adapters)),
    ]
    k = max(1, n // 3)
    orderings.append(adapters[k:] + adapters[:k])
    orderings.append(adapters[2 * k:] + adapters[: 2 * k])

    winners: list[dict] = []
    for ordering in orderings:
        w = run_first_match(ordering, prompt)
        if w is not None:
            winners.append(w)
        else:
            winners.append({"solver": None, "answer": None})

    unique_answers = {
        _norm_whitespace(w.get("answer") or "")
        for w in winners
    }
    is_dependent = len(unique_answers) > 1

    return is_dependent, all_firing, winners
