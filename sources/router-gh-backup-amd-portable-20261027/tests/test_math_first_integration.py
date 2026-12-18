"""Tests for the Math-First minimal integration (LOTS M0-M5).

Covers: OperationGraph contracts (M2), order/implication logic parsing fed
into the existing ConstraintGraph (M3), runtime candidate validation (M0),
frame signature stability at runtime (M1), and closure-certificate emission
that never leaks into the official output (M5).
"""
from __future__ import annotations

import json
import random

import pytest

from app.semantic.operations import OperationGraph, OperationError, MAX_OPERATIONS
from app.router.local_solvers import solve_order_puzzle, solve_math_multistep
from app.semantic.runtime_bridge import validate_local_closure


# ── M2: OperationGraph ───────────────────────────────────────────────────────

def test_opgraph_derivation_recorded():
    g = OperationGraph()
    x = g.percent_of(15, 240)
    g.subtract(240, x)
    assert g.derivation_steps == ["15% of 240 = 36.0", "240 - 36.0 = 204.0"]


def test_opgraph_division_by_zero_refused():
    g = OperationGraph()
    with pytest.raises(OperationError):
        g.divide(10, 0)


def test_opgraph_rate_zero_duration_refused():
    with pytest.raises(OperationError):
        OperationGraph().rate(100, 0)


def test_opgraph_integral_contract():
    g = OperationGraph()
    with pytest.raises(OperationError):
        g.require_integral(19.5)
    assert g.require_integral(20.0) == 20


def test_opgraph_non_negative_contract():
    with pytest.raises(OperationError):
        OperationGraph().require_non_negative(-1)


def test_opgraph_operation_bound():
    g = OperationGraph()
    for _ in range(MAX_OPERATIONS):
        g.add(1, 1)
    with pytest.raises(OperationError):
        g.add(1, 1)


def test_opgraph_average_and_ratio():
    g = OperationGraph()
    assert g.average((2, 4, 6)) == 4
    assert g.ratio(6, 3) == 2


def test_math_solver_still_uses_contracts():
    # 13% of 150 = 19.5 -> integral contract fails -> abstain
    assert solve_math_multistep(
        "A store has 150 items. It sells 13% on Monday and 5 more. "
        "How many items remain?") is None


# ── M3: ordering puzzles through ConstraintGraph BEFORE/AFTER ────────────────

def test_order_unique_solution():
    a = solve_order_puzzle(
        "Three runners, Ana, Ben, and Cy, finished a race. Ana finished "
        "before Ben. Cy finished after Ben. Who finished first?")
    assert a is not None and a.startswith("Ana finished first.")
    assert "Ana first, Ben second, Cy third" in a


def test_order_last_position():
    a = solve_order_puzzle(
        "Four racers, Kai, Lia, Max, and Nia. Kai came before Lia. Lia "
        "came before Max. Max came before Nia. Who came last?")
    assert a is not None and a.startswith("Nia finished fourth.")


def test_order_underconstrained_abstains():
    assert solve_order_puzzle(
        "Three runners, Ana, Ben, and Cy, finished a race. Ana finished "
        "before Ben. Who finished first?") is None


def test_order_contradiction_abstains():
    assert solve_order_puzzle(
        "Three runners, Ana, Ben, and Cy, finished a race. Ana finished "
        "before Ben. Ben finished before Ana. Cy finished after Ben. "
        "Who finished first?") is None


_rng = random.Random(108)
_ORDER_NAMES = ["Ana", "Ben", "Cy", "Dee", "Eli", "Fay", "Gus", "Hana"]


@pytest.mark.parametrize("seed_case", range(8))
def test_order_metamorphic_renaming(seed_case):
    n1, n2, n3 = _rng.sample(_ORDER_NAMES, 3)
    a = solve_order_puzzle(
        f"Three runners, {n1}, {n2}, and {n3}, finished a race. {n1} "
        f"finished before {n2}. {n3} finished after {n2}. Who finished first?")
    assert a is not None and a.startswith(f"{n1} finished first.")


# ── M0: runtime candidate validation ─────────────────────────────────────────

def test_bridge_rejects_french_candidate():
    r = validate_local_closure("math_local", "combien font 2+2 ?",
                               "La réponse est quatre.")
    assert r["closure_safe"] is False
    assert "non_english_markers" in r["failure_reasons"]


def test_bridge_rejects_empty_candidate():
    r = validate_local_closure("math_local", "2+2?", "  ")
    assert r["closure_safe"] is False


def test_bridge_accepts_clean_candidate():
    r = validate_local_closure("math_multistep_local",
                               "A store has 240 items. It sells 15%...", "144")
    assert r["closure_safe"] is True


# ── M1: signature stability at runtime ───────────────────────────────────────

def test_bridge_signature_stable_under_values_and_names():
    p1 = "A store has 240 items. It sells 15% on Monday and 60 more. How many remain?"
    p2 = "A depot has 500 boxes. It ships 20% on Friday and 40 more. How many remain?"
    s1 = validate_local_closure("math_multistep_local", p1, "144")["semantic_signature"]
    s2 = validate_local_closure("math_multistep_local", p2, "360")["semantic_signature"]
    assert s1 == s2


def test_bridge_signature_changes_with_structure():
    p_math = "A store has 240 items. It sells 15% and 60 more. How many remain?"
    p_rate = "A train travels 180 kilometers in 2.5 hours. What is its speed?"
    s1 = validate_local_closure("math_multistep_local", p_math, "144")["semantic_signature"]
    s2 = validate_local_closure("math_rate_local", p_rate, "72")["semantic_signature"]
    assert s1 != s2


# ── M5: certificate audit-only, never in the official output ─────────────────

def test_certificate_emitted_into_metrics(monkeypatch):
    monkeypatch.delenv("FIREWORKS_API_KEY", raising=False)
    from benchmarks.official_resolver import RuntimeContext, resolve_task
    ctx = RuntimeContext(allowed_models=["accounts/fireworks/models/gpt-oss-120b"])
    resolve_task({"task_id": "t-cert", "prompt": "What is the capital of Australia?"}, ctx)
    rec = ctx.metrics.records[-1]
    assert "closure_certificate" in rec
    assert rec["closure_certificate"]["closure_safe"] is True
    assert "semantic_signature" in rec
    json.dumps(rec["closure_certificate"], sort_keys=True)  # deterministic


def test_certificate_never_in_official_output(monkeypatch):
    monkeypatch.delenv("FIREWORKS_API_KEY", raising=False)
    from benchmarks.official_resolver import (RuntimeContext, resolve_task,
                                               project_official_row)
    ctx = RuntimeContext(allowed_models=["accounts/fireworks/models/gpt-oss-120b"])
    res = resolve_task({"task_id": "t-leak", "prompt": "What is the capital of Australia?"}, ctx)
    row = project_official_row(res)
    assert set(row.keys()) == {"task_id", "answer"}
    assert "certificate" not in json.dumps(row).lower()
    assert "signature" not in json.dumps(row).lower()
