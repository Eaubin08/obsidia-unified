"""Pytest harness for Track 1 AMD causal local closure certification.

Covers:
  1. Base closures
  2. Noise invariance (fail-closed: requires resolved base)
  3. Decisive substitution (fail-closed: requires resolved base)
  4. Required evidence ablation
  5. Neighbor rejection
  6. Cross-solver collision (cascade priority)
  7. Order independence (offline adapter simulation)
  8. Zero false closures (aggregate)
  9. Anti-tautology: harness MUST detect each class of error
 10. Base-missing failure modes (fail-closed schema)
 11. Collision detection (offline adapter simulation)
 12. Group certification completeness

Security:
  - No task_id used for routing.
  - No Fireworks, no network.
  - No expected_answer imported from external benchmark data.
"""
from __future__ import annotations

import json
from pathlib import Path
from typing import Callable

import pytest

from app.router.local_solvers import try_local_solvers_traced
from app.semantic.causal_scenario import (
    CausalCase,
    SolverAdapter,
    build_testable_adapters,
    detect_all_firing,
    detect_order_dependence,
    evaluate_relation,
    validate_relation_known,
    REQUIRED_INTERVENTION_TYPES,
    CONTROL_FAMILIES,
)

_CASES_PATH = Path(__file__).parent.parent / "benchmarks" / "data" / "causal_cases.json"


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def _load_cases(intervention_type: str | None = None) -> list[CausalCase]:
    with open(_CASES_PATH, encoding="utf-8") as f:
        data = json.load(f)
    cases = [
        CausalCase(
            scenario_id=c["scenario_id"],
            group_id=c["group_id"],
            family=c["family"],
            intervention_type=c["intervention_type"],
            prompt=c["prompt"],
            expected_solver=c.get("expected_solver"),
            expected_route=c["expected_route"],
            answer_relation=c["answer_relation"],
            notes=c.get("notes", ""),
        )
        for c in data["cases"]
    ]
    if intervention_type is not None:
        cases = [c for c in cases if c.intervention_type == intervention_type]
    return cases


def _run(prompt: str) -> dict | None:
    hit, _trace = try_local_solvers_traced(prompt)
    return hit


_ALL_CASES = _load_cases()


def _base_answer_for(group_id: str) -> str | None:
    for case in _ALL_CASES:
        if case.group_id == group_id and case.intervention_type == "base":
            hit = _run(case.prompt)
            return hit["answer"] if hit else None
    return None


# ---------------------------------------------------------------------------
# 1. Base cases
# ---------------------------------------------------------------------------

@pytest.mark.parametrize("case", _load_cases("base"), ids=lambda c: c.scenario_id)
def test_base_cases(case: CausalCase) -> None:
    """Every base case must fire locally with the expected answer."""
    hit = _run(case.prompt)
    passed, reason = evaluate_relation(case.answer_relation, hit)
    assert passed, (
        f"[{case.scenario_id}] base case failed: {reason}\n"
        f"  prompt: {case.prompt!r}\n"
        f"  hit: {hit}"
    )
    if case.expected_solver is not None and hit is not None:
        assert hit.get("solver") == case.expected_solver, (
            f"[{case.scenario_id}] wrong solver: "
            f"got {hit.get('solver')!r}, expected {case.expected_solver!r}"
        )


# ---------------------------------------------------------------------------
# 2. Noise invariance
# ---------------------------------------------------------------------------

@pytest.mark.parametrize("case", _load_cases("noise"), ids=lambda c: c.scenario_id)
def test_noise_invariance(case: CausalCase) -> None:
    """Irrelevant decorations must not change the answer (fail-closed)."""
    base_answer = _base_answer_for(case.group_id)
    hit = _run(case.prompt)
    passed, reason = evaluate_relation(case.answer_relation, hit, base_answer)
    assert passed, (
        f"[{case.scenario_id}] noise invariance failed: {reason}\n"
        f"  prompt: {case.prompt!r}\n"
        f"  hit: {hit}\n"
        f"  base_answer: {base_answer!r}"
    )


# ---------------------------------------------------------------------------
# 3. Decisive substitution
# ---------------------------------------------------------------------------

@pytest.mark.parametrize(
    "case", _load_cases("substitution"), ids=lambda c: c.scenario_id
)
def test_decisive_substitution(case: CausalCase) -> None:
    """Changing the decisive variable must produce a different answer (fail-closed)."""
    base_answer = _base_answer_for(case.group_id)
    hit = _run(case.prompt)
    passed, reason = evaluate_relation(case.answer_relation, hit, base_answer)
    assert passed, (
        f"[{case.scenario_id}] substitution sensitivity failed: {reason}\n"
        f"  prompt: {case.prompt!r}\n"
        f"  hit: {hit}\n"
        f"  base_answer: {base_answer!r}"
    )


# ---------------------------------------------------------------------------
# 4. Required evidence ablation
# ---------------------------------------------------------------------------

@pytest.mark.parametrize(
    "case", _load_cases("ablation"), ids=lambda c: c.scenario_id
)
def test_required_evidence_ablation(case: CausalCase) -> None:
    """Removing required input evidence must cause the solver to abstain (or NONE)."""
    hit = _run(case.prompt)
    passed, reason = evaluate_relation(case.answer_relation, hit)
    assert passed, (
        f"[{case.scenario_id}] ablation test failed: {reason}\n"
        f"  prompt: {case.prompt!r}\n"
        f"  hit: {hit}"
    )


# ---------------------------------------------------------------------------
# 5. Neighbor rejection
# ---------------------------------------------------------------------------

@pytest.mark.parametrize(
    "case", _load_cases("neighbor"), ids=lambda c: c.scenario_id
)
def test_neighbor_rejection(case: CausalCase) -> None:
    """Out-of-contract prompts must not produce a false local closure."""
    hit = _run(case.prompt)
    passed, reason = evaluate_relation(case.answer_relation, hit)
    assert passed, (
        f"[{case.scenario_id}] neighbor rejection failed: {reason}\n"
        f"  prompt: {case.prompt!r}\n"
        f"  hit: {hit}"
    )


# ---------------------------------------------------------------------------
# 6. Cross-solver collision (cascade priority check)
# ---------------------------------------------------------------------------

@pytest.mark.parametrize(
    "case", _load_cases("collision"), ids=lambda c: c.scenario_id
)
def test_cross_solver_collision(case: CausalCase) -> None:
    """The cascade must pick the correct winner (or abstain) on collision-prone prompts."""
    hit = _run(case.prompt)
    passed, reason = evaluate_relation(case.answer_relation, hit)
    assert passed, (
        f"[{case.scenario_id}] collision test failed: {reason}\n"
        f"  prompt: {case.prompt!r}\n"
        f"  hit: {hit}"
    )
    if case.expected_solver is not None and hit is not None:
        assert hit.get("solver") == case.expected_solver, (
            f"[{case.scenario_id}] wrong solver in collision: "
            f"got {hit.get('solver')!r}, expected {case.expected_solver!r}"
        )


# ---------------------------------------------------------------------------
# 7. Order independence (cascade result + offline adapter simulation)
# ---------------------------------------------------------------------------

_ADAPTERS, _UNTESTABLE = build_testable_adapters()


@pytest.mark.parametrize(
    "case", _load_cases("order"), ids=lambda c: c.scenario_id
)
def test_order_independence(case: CausalCase) -> None:
    """Correct family fires with correct answer AND simulation detects no dependence."""
    # 7a — cascade result check (normal order)
    hit = _run(case.prompt)
    passed, reason = evaluate_relation(case.answer_relation, hit)
    assert passed, (
        f"[{case.scenario_id}] order result failed: {reason}\n"
        f"  prompt: {case.prompt!r}\n"
        f"  hit: {hit}"
    )
    if case.expected_solver is not None and hit is not None:
        assert hit.get("solver") == case.expected_solver, (
            f"[{case.scenario_id}] wrong solver: "
            f"got {hit.get('solver')!r}, expected {case.expected_solver!r}"
        )

    # 7b — offline simulation: multiple orderings must agree
    if _ADAPTERS:
        is_dep, all_firing, winners = detect_order_dependence(_ADAPTERS, case.prompt)
        assert not is_dep, (
            f"[{case.scenario_id}] order dependence detected in offline simulation:\n"
            f"  firing: {[f['solver'] for f in all_firing]}\n"
            f"  winners across orderings: {[(w.get('solver'), (w.get('answer') or '')[:40]) for w in winners]}"
        )


# ---------------------------------------------------------------------------
# 8. Zero false closures (aggregate)
# ---------------------------------------------------------------------------

def test_zero_causal_false_closures() -> None:
    """No solver must fire when expected_route is 'none'."""
    false_closures: list[tuple[str, dict]] = []
    for case in _ALL_CASES:
        if case.expected_route == "none":
            hit = _run(case.prompt)
            if hit is not None:
                false_closures.append((case.scenario_id, hit))
    assert not false_closures, (
        f"{len(false_closures)} causal false local closure(s) detected:\n"
        + "\n".join(
            f"  {sid}: solver={h.get('solver')!r}, "
            f"answer={h.get('answer', '')[:60]!r}"
            for sid, h in false_closures
        )
    )


# ---------------------------------------------------------------------------
# 9. Anti-tautology tests — harness MUST detect each class of error
#
# Each test asserts that evaluate_relation returns (False, non-None).
# A passing anti-tautology test PROVES the harness is not trivially
# hardwired to return True.
# ---------------------------------------------------------------------------

class TestAntiTautology:
    """Prove the harness detects errors, not just produces 100%."""

    def test_substitution_with_unchanged_answer_fails(self) -> None:
        """answer_changes must fail when base and substitution answers are identical."""
        hit = {"answer": "42", "solver": "fake"}
        passed, reason = evaluate_relation("answer_changes", hit, base_answer="42")
        assert not passed, "harness should detect that answer did not change"
        assert reason is not None

    def test_noise_with_changed_answer_fails(self) -> None:
        """same_as_base must fail when the noise answer differs from base."""
        hit = {"answer": "different answer", "solver": "fake"}
        passed, reason = evaluate_relation(
            "same_as_base", hit, base_answer="original answer"
        )
        assert not passed, "harness should detect that noise changed the answer"
        assert reason is not None

    def test_ablation_with_present_answer_fails(self) -> None:
        """abstains must fail when a solver fires after ablation."""
        hit = {"answer": "spurious answer", "solver": "fake"}
        passed, reason = evaluate_relation("abstains", hit)
        assert not passed, "harness should detect unexpected solver fire after ablation"
        assert reason is not None

    def test_neighbor_with_present_answer_fails(self) -> None:
        """abstains must fail when a solver fires on a neighbor prompt."""
        hit = {"answer": "false closure", "solver": "neighbor_solver"}
        passed, reason = evaluate_relation("abstains", hit)
        assert not passed, "harness should detect false closure on neighbor"
        assert reason is not None

    def test_same_as_base_without_base_fails(self) -> None:
        """same_as_base must fail (not pass) when base_answer is None."""
        hit = {"answer": "some answer", "solver": "fake"}
        passed, reason = evaluate_relation("same_as_base", hit, base_answer=None)
        assert not passed, (
            "same_as_base must be fail-closed when base_answer is None"
        )
        assert reason is not None
        assert "base_answer" in reason.lower() or "base" in reason.lower()

    def test_answer_changes_without_base_fails(self) -> None:
        """answer_changes must fail (not pass) when base_answer is None."""
        hit = {"answer": "some answer", "solver": "fake"}
        passed, reason = evaluate_relation("answer_changes", hit, base_answer=None)
        assert not passed, (
            "answer_changes must be fail-closed when base_answer is None"
        )
        assert reason is not None
        assert "base_answer" in reason.lower() or "base" in reason.lower()

    def test_incompatible_collision_detected(self) -> None:
        """Two fake adapters returning different answers must register as incompatible collision."""

        def _always_x(_: str) -> str | None:
            return "answer_X_incompatible"

        def _always_y(_: str) -> str | None:
            return "answer_Y_incompatible"

        fake_adapters: list[SolverAdapter] = [
            (_always_x, "fake_solver_X"),
            (_always_y, "fake_solver_Y"),
        ]
        hits = detect_all_firing(fake_adapters, "any prompt")
        assert len(hits) == 2, "both fake adapters should fire"
        unique_answers = {h["answer"] for h in hits}
        assert len(unique_answers) == 2, "harness should detect incompatible answers"

    def test_order_dependence_detected_with_fake_adapters(self) -> None:
        """Two adapters with conflicting answers must be detected as order-dependent."""

        def _always_x(_: str) -> str | None:
            return "winner_X"

        def _always_y(_: str) -> str | None:
            return "winner_Y_different"

        fake_adapters: list[SolverAdapter] = [
            (_always_x, "fake_solver_X"),
            (_always_y, "fake_solver_Y"),
        ]
        is_dep, all_firing, winners = detect_order_dependence(
            fake_adapters, "any prompt"
        )
        assert is_dep, (
            "harness must detect order dependence when two adapters produce different answers"
        )
        assert len(all_firing) == 2
        assert len(winners) >= 2

    def test_unknown_relation_fails(self) -> None:
        """Unknown answer_relation must produce (False, non-None)."""
        hit = {"answer": "some answer", "solver": "fake"}
        passed, reason = evaluate_relation("invented_relation:X", hit)
        assert not passed, "unknown relation must fail"
        assert reason is not None
        assert "unknown" in reason.lower()

    def test_false_closure_detected_in_aggregate(self) -> None:
        """test_zero_causal_false_closures logic must detect a synthetic false closure."""
        # Simulate a case that expects abstention but the solver fired
        fake_case = CausalCase(
            scenario_id="synthetic_false_closure",
            group_id="synthetic",
            family="math",
            intervention_type="neighbor",
            prompt="unused",
            expected_solver=None,
            expected_route="none",
            answer_relation="abstains",
        )
        fake_hit = {"answer": "spurious", "solver": "fake_solver"}
        passed, reason = evaluate_relation(fake_case.answer_relation, fake_hit)
        assert not passed, "aggregate guard should catch this false closure"
        assert reason is not None


# ---------------------------------------------------------------------------
# 10. Fail-closed base requirements
# ---------------------------------------------------------------------------

def test_same_as_base_requires_resolved_base() -> None:
    """same_as_base must fail when the base abstained (base_answer=None)."""
    hit = {"answer": "any answer", "solver": "fake"}
    passed, reason = evaluate_relation("same_as_base", hit, base_answer=None)
    assert not passed
    assert reason is not None
    assert "base_answer" in reason.lower() or "base" in reason.lower()


def test_answer_changes_requires_resolved_base() -> None:
    """answer_changes must fail when the base abstained (base_answer=None)."""
    hit = {"answer": "any answer", "solver": "fake"}
    passed, reason = evaluate_relation("answer_changes", hit, base_answer=None)
    assert not passed
    assert reason is not None
    assert "base_answer" in reason.lower() or "base" in reason.lower()


def test_group_without_base_scenario_is_uncertifiable() -> None:
    """A group with no base scenario cannot be fully certified."""
    # All causal groups in the dataset must have a base scenario
    all_cases = _load_cases()
    by_group: dict[str, list[CausalCase]] = {}
    for c in all_cases:
        if c.family not in CONTROL_FAMILIES:
            by_group.setdefault(c.group_id, []).append(c)

    for gid, cases in by_group.items():
        base_cases = [c for c in cases if c.intervention_type == "base"]
        assert base_cases, (
            f"Group '{gid}' has no base scenario — cannot certify. "
            f"This is a configuration error."
        )


def test_base_abstains_makes_comparison_uncertifiable() -> None:
    """If a base case abstains, noise/subst cases in that group must fail-closed."""
    # Synthetic check: evaluate_relation with base_answer=None must fail for comparisons
    for relation in ("same_as_base", "answer_changes"):
        hit = {"answer": "irrelevant", "solver": "fake"}
        passed, reason = evaluate_relation(relation, hit, base_answer=None)
        assert not passed, (
            f"Relation '{relation}' should fail when base abstained "
            f"(base_answer=None), but got passed=True"
        )


# ---------------------------------------------------------------------------
# 11. Collision detection (offline simulation)
# ---------------------------------------------------------------------------

def test_collision_detection_detects_incompatible_collision() -> None:
    """Harness must detect incompatible collisions with controlled fake adapters."""

    def _solver_family_a(_: str) -> str | None:
        return "RESULT_FROM_FAMILY_A"

    def _solver_family_b(_: str) -> str | None:
        return "RESULT_FROM_FAMILY_B_INCOMPATIBLE"

    fakes: list[SolverAdapter] = [
        (_solver_family_a, "family_a_solver"),
        (_solver_family_b, "family_b_solver"),
    ]
    hits = detect_all_firing(fakes, "collision probe prompt")
    assert len(hits) >= 2, "both fake solvers must fire"
    unique_answers = {h["answer"] for h in hits}
    assert len(unique_answers) >= 2, (
        "harness must detect that two different answers were produced"
    )
    # Check that the answers ARE incompatible (different strings)
    answers = [h["answer"] for h in hits]
    assert answers[0] != answers[1], "answers must be genuinely different"


def test_order_simulation_detects_dependence_with_fake_adapters() -> None:
    """Order dependence simulation must catch two competing adapters."""

    def _fires_first(_: str) -> str | None:
        return "answer_from_first_position"

    def _fires_second(_: str) -> str | None:
        return "answer_from_second_position_DIFFERENT"

    fakes: list[SolverAdapter] = [
        (_fires_first, "fake_first"),
        (_fires_second, "fake_second"),
    ]
    is_dep, all_firing, winners = detect_order_dependence(fakes, "probe prompt")
    assert is_dep, (
        "simulation must detect order dependence when two adapters "
        "produce different answers"
    )
    # The winner should change when the order is reversed
    assert len(all_firing) == 2


# ---------------------------------------------------------------------------
# 12. True order simulation — all declared order cases must be independent
# ---------------------------------------------------------------------------

def test_true_order_simulation_all_cases_independent() -> None:
    """Offline simulation: all order-family cases must be order-independent."""
    if not _ADAPTERS:
        pytest.skip("No testable adapters available")

    order_cases = _load_cases("order")
    dependent: list[str] = []

    for case in order_cases:
        is_dep, all_firing, winners = detect_order_dependence(_ADAPTERS, case.prompt)
        if is_dep:
            dependent.append(
                f"{case.scenario_id}: "
                f"firing={[f['solver'] for f in all_firing]}, "
                f"winners={[(w.get('solver'), (w.get('answer') or '')[:30]) for w in winners]}"
            )

    assert not dependent, (
        f"{len(dependent)} order-dependent case(s) detected by simulation:\n"
        + "\n".join(f"  {d}" for d in dependent)
    )


# ---------------------------------------------------------------------------
# 13. Group certification completeness
# ---------------------------------------------------------------------------

def test_group_certification_all_groups_fully_certified() -> None:
    """All Track 1 causal groups must have all required intervention types present."""
    all_cases = _load_cases()
    by_group: dict[str, list[CausalCase]] = {}
    for c in all_cases:
        if c.family not in CONTROL_FAMILIES:
            by_group.setdefault(c.group_id, []).append(c)

    failures: list[str] = []
    for gid, cases in by_group.items():
        present = {c.intervention_type for c in cases}
        missing = REQUIRED_INTERVENTION_TYPES - present
        if missing:
            failures.append(
                f"Group '{gid}' missing intervention types: {sorted(missing)}"
            )

    assert not failures, (
        "Some groups are missing required intervention types:\n"
        + "\n".join(f"  {f}" for f in failures)
    )
