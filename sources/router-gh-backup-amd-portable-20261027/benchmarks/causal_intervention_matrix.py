"""Causal Intervention Matrix — Track 1 AMD local closure certification.

Runs all causal scenarios from benchmarks/data/causal_cases.json,
evaluates each result with a fail-closed harness, and writes:
  - reports/causal_local_closure.json  (machine-readable)
  - reports/CAUSAL_LOCAL_CLOSURE_REPORT.md  (human-readable)

Security constraints:
  - No Fireworks calls, no network, no subprocess model.
  - No task_id used for routing.
  - No expected_answer imported from benchmark data.
  - No API keys logged.
  - Token estimates are clearly marked as estimated_not_observed.
"""
from __future__ import annotations

import json
import sys
import time
from collections import defaultdict
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

_REPO_ROOT = Path(__file__).parent.parent
if str(_REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(_REPO_ROOT))

from app.router.local_solvers import try_local_solvers_traced
from app.semantic.causal_scenario import (
    CONTROL_FAMILIES,
    KNOWN_INTERVENTION_TYPES,
    REQUIRED_INTERVENTION_TYPES,
    TRACK1_FAMILIES,
    CausalCase,
    CausalResult,
    SolverAdapter,
    build_testable_adapters,
    detect_all_firing,
    detect_order_dependence,
    evaluate_relation,
    validate_relation_known,
)

_CASES_PATH = Path(__file__).parent / "data" / "causal_cases.json"
_REPORTS_DIR = _REPO_ROOT / "reports"

# ---------------------------------------------------------------------------
# Token estimation — canonical source
# ---------------------------------------------------------------------------

_TOKENS_AVAILABLE = False
_TOKENS_PER_CALL: float | None = None
_TOKENS_SOURCE: str | None = None

try:
    # Import only the module-level constant — no network, no file I/O at import time.
    from benchmarks.hidden_like_benchmark import (  # noqa: PLC0415
        LIVE_TOKENS_PER_REMOTE_CALL as _canonical_tokens,
    )
    _TOKENS_AVAILABLE = True
    _TOKENS_PER_CALL = float(_canonical_tokens)
    _TOKENS_SOURCE = "benchmarks/hidden_like_benchmark.py:LIVE_TOKENS_PER_REMOTE_CALL"
except Exception:
    pass


# ---------------------------------------------------------------------------
# Case loading with strict schema validation (schema 1.1)
# ---------------------------------------------------------------------------

def _load_cases() -> list[CausalCase]:
    with open(_CASES_PATH, encoding="utf-8") as f:
        data = json.load(f)

    schema_ver = data.get("schema_version", "unknown")

    cases: list[CausalCase] = []
    for raw in data["cases"]:
        sid = raw.get("scenario_id", "<unknown>")

        # answer_relation is the canonical key — missing key is a config error
        if "answer_relation" not in raw:
            raise ValueError(
                f"[{sid}] missing required key 'answer_relation' "
                f"(schema {schema_ver}). Do not use 'expected_answer_relation'."
            )

        relation = raw["answer_relation"]
        if not validate_relation_known(relation):
            raise ValueError(
                f"[{sid}] unknown answer_relation: {relation!r}. "
                f"Add it to KNOWN_RELATIONS or fix the typo."
            )

        itype = raw.get("intervention_type", "")
        if itype not in KNOWN_INTERVENTION_TYPES:
            raise ValueError(
                f"[{sid}] unknown intervention_type: {itype!r}. "
                f"Allowed: {sorted(KNOWN_INTERVENTION_TYPES)}"
            )

        cases.append(
            CausalCase(
                scenario_id=sid,
                group_id=raw["group_id"],
                family=raw["family"],
                intervention_type=itype,
                prompt=raw["prompt"],
                expected_solver=raw.get("expected_solver"),
                expected_route=raw["expected_route"],
                answer_relation=relation,
                notes=raw.get("notes", ""),
            )
        )
    return cases


# ---------------------------------------------------------------------------
# Case execution
# ---------------------------------------------------------------------------

def _run_case(case: CausalCase, base_answer: str | None) -> CausalResult:
    hit, _trace = try_local_solvers_traced(case.prompt)
    passed, failure_reason = evaluate_relation(
        case.answer_relation, hit, base_answer
    )
    return CausalResult(
        scenario_id=case.scenario_id,
        group_id=case.group_id,
        family=case.family,
        intervention_type=case.intervention_type,
        prompt=case.prompt,
        hit=hit,
        expected_route=case.expected_route,
        answer_relation=case.answer_relation,
        base_answer=base_answer,
        passed=passed,
        failure_reason=failure_reason,
    )


def run_matrix(cases: list[CausalCase]) -> list[CausalResult]:
    """Two-pass evaluation: build base_map first, then run all cases.

    Fail-closed: noise/substitution cases whose base abstained get
    base_answer=None and will fail with an explicit configuration error.
    """
    base_map: dict[str, str] = {}

    for case in cases:
        if case.intervention_type == "base":
            hit, _ = try_local_solvers_traced(case.prompt)
            if hit is not None:
                base_map[case.group_id] = hit["answer"]
            # If the base abstains, base_map[group_id] is not set → None

    results: list[CausalResult] = []
    for case in cases:
        base_answer: str | None = None
        if case.intervention_type in {"noise", "substitution"}:
            base_answer = base_map.get(case.group_id)
            # base_answer=None when base abstained → evaluate_relation will fail-closed
        results.append(_run_case(case, base_answer))

    return results


# ---------------------------------------------------------------------------
# Group certification
# ---------------------------------------------------------------------------

def _compute_group_certification(
    results: list[CausalResult],
) -> dict[str, Any]:
    """Compute per-group and aggregate certification metrics."""
    by_group: dict[str, list[CausalResult]] = defaultdict(list)
    for r in results:
        if r.family not in CONTROL_FAMILIES:
            by_group[r.group_id].append(r)

    total_groups = len(by_group)
    fully_certified = 0
    partially_certified = 0
    uncertified = 0
    causally_certified_closures = 0

    group_details: list[dict] = []

    for gid, gresults in sorted(by_group.items()):
        family = gresults[0].family
        present_types = {r.intervention_type for r in gresults}
        missing_types = REQUIRED_INTERVENTION_TYPES - present_types

        base_result = next(
            (r for r in gresults if r.intervention_type == "base"), None
        )
        base_closed = (
            base_result is not None
            and base_result.hit is not None
            and base_result.passed
        )
        base_solver = (
            base_result.hit.get("solver")
            if base_result and base_result.hit
            else None
        )

        passed_types = {r.intervention_type for r in gresults if r.passed}
        failure_reasons = [
            f"{r.scenario_id}: {r.failure_reason}"
            for r in gresults
            if not r.passed
        ]

        all_required_present = not missing_types
        all_required_passed = REQUIRED_INTERVENTION_TYPES.issubset(passed_types)
        fully_cert = all_required_present and all_required_passed and base_closed

        if fully_cert:
            fully_certified += 1
            causally_certified_closures += 1
        elif any(r.passed for r in gresults):
            partially_certified += 1
        else:
            uncertified += 1

        group_details.append({
            "group_id": gid,
            "family": family,
            "base_solver": base_solver,
            "base_closed": base_closed,
            "required_intervention_types": sorted(REQUIRED_INTERVENTION_TYPES),
            "present_intervention_types": sorted(present_types),
            "passed_intervention_types": sorted(passed_types),
            "missing_intervention_types": sorted(missing_types),
            "fully_certified": fully_cert,
            "failure_reasons": failure_reasons,
        })

    return {
        "total_causal_groups": total_groups,
        "fully_certified_causal_groups": fully_certified,
        "partially_certified_causal_groups": partially_certified,
        "uncertified_causal_groups": uncertified,
        "causally_certified_local_closures": causally_certified_closures,
        "group_details": group_details,
    }


# ---------------------------------------------------------------------------
# Order independence simulation
# ---------------------------------------------------------------------------

def _compute_order_independence(
    adapters: list[SolverAdapter],
    cases: list[CausalCase],
) -> dict[str, Any]:
    order_cases = [c for c in cases if c.intervention_type == "order"]

    testable_count = 0
    untestable_count = 0
    independent_count = 0
    dependent_details: list[dict] = []

    for case in order_cases:
        if not adapters:
            untestable_count += 1
            continue

        testable_count += 1
        is_dep, all_firing, winners = detect_order_dependence(adapters, case.prompt)

        if is_dep:
            dependent_details.append({
                "scenario_id": case.scenario_id,
                "all_firing": [
                    {"solver": h["solver"], "answer": h["answer"][:60]}
                    for h in all_firing
                ],
                "ordering_winners": [
                    {
                        "solver": w.get("solver"),
                        "answer": (w.get("answer") or "")[:60],
                    }
                    for w in winners
                ],
            })
        else:
            independent_count += 1

    dependent_count = len(dependent_details)
    dep_rate = (
        round(dependent_count / testable_count * 100, 1)
        if testable_count
        else 0.0
    )

    return {
        "order_testable_cases": testable_count,
        "order_untestable_cases": untestable_count,
        "order_independent_cases": independent_count,
        "order_dependent_cases": dependent_count,
        "order_dependence_rate": dep_rate,
        "order_dependence": dependent_count,  # public integer metric
        "dependent_details": dependent_details,
    }


# ---------------------------------------------------------------------------
# Cross-solver collision detection
# ---------------------------------------------------------------------------

def _compute_collision_detection(
    adapters: list[SolverAdapter],
    cases: list[CausalCase],
    results: list[CausalResult],
) -> dict[str, Any]:
    collision_cases = [c for c in cases if c.intervention_type == "collision"]
    result_map = {r.scenario_id: r for r in results}

    collision_total = len(collision_cases)
    raw_collision_count = 0
    incompatible_collision_count = 0
    rejection_cases = 0
    rejection_successes = 0
    details: list[dict] = []

    for case in collision_cases:
        all_firing = detect_all_firing(adapters, case.prompt) if adapters else []
        is_raw = len(all_firing) >= 2

        if is_raw:
            raw_collision_count += 1
            unique_answers = {
                h["answer"] for h in all_firing
            }
            is_incompatible = len(unique_answers) >= 2
            if is_incompatible:
                incompatible_collision_count += 1

            # Check if the cascade correctly handled this collision
            cascade_result = result_map.get(case.scenario_id)
            if cascade_result is not None:
                rejection_cases += 1
                if cascade_result.passed:
                    rejection_successes += 1

        details.append({
            "scenario_id": case.scenario_id,
            "all_firing": [
                {"solver": h["solver"], "answer": h["answer"][:60]}
                for h in all_firing
            ],
            "is_raw_collision": is_raw,
            "is_incompatible_collision": (
                len({h["answer"] for h in all_firing}) >= 2 if is_raw else False
            ),
            "cascade_passed": result_map.get(case.scenario_id, None) is not None
            and result_map[case.scenario_id].passed,
        })

    raw_rate = round(raw_collision_count / collision_total * 100, 1) if collision_total else 0.0
    rej_rate: float | str
    rej_rate = (
        round(rejection_successes / rejection_cases * 100, 1)
        if rejection_cases
        else "N/A"  # no raw collisions to reject
    )

    return {
        "collision_cases_total": collision_total,
        "observed_raw_collisions": raw_collision_count,
        "observed_incompatible_collisions": incompatible_collision_count,
        "raw_cross_solver_collision_rate": raw_rate,
        "collision_rejection_cases": rejection_cases,
        "collision_rejection_successes": rejection_successes,
        "cross_solver_collision_rejection_rate": rej_rate,
        "collision_details": details,
    }


# ---------------------------------------------------------------------------
# Token estimation
# ---------------------------------------------------------------------------

def _compute_tokens_avoided(
    causally_certified_closures: int,
) -> dict[str, Any]:
    """Estimate tokens avoided by fully certified local closures.

    C = certified groups where base fires (one avoided remote call each).
    T = ESTIMATION_BASELINE_TOKENS_PER_CALL from the canonical constant.
    This is an estimate, never an observed measurement.
    """
    if not _TOKENS_AVAILABLE or _TOKENS_PER_CALL is None:
        return {
            "available": False,
            "estimated_tokens": None,
            "reason": "LIVE_TOKENS_PER_REMOTE_CALL could not be imported from hidden_like_benchmark",
            "formula": None,
            "source": None,
        }

    certified = causally_certified_closures
    estimated = certified * _TOKENS_PER_CALL

    return {
        "available": True,
        "estimated_tokens": round(estimated, 1),
        "certified_closures": certified,
        "estimated_tokens_per_avoided_call": _TOKENS_PER_CALL,
        "formula": f"{certified} x {_TOKENS_PER_CALL}",
        "source": _TOKENS_SOURCE,
        "measurement_type": "estimated_not_observed",
    }


# ---------------------------------------------------------------------------
# Coverage
# ---------------------------------------------------------------------------

def _compute_coverage(
    results: list[CausalResult],
    group_details: list[dict],
) -> dict[str, Any]:
    """Compute Track 1 family coverage, separated from control groups."""
    by_family: dict[str, list[CausalResult]] = defaultdict(list)
    for r in results:
        by_family[r.family].append(r)

    # Build group_cert lookup
    group_cert: dict[str, bool] = {
        g["group_id"]: g["fully_certified"] for g in group_details
    }
    groups_by_family: dict[str, list[dict]] = defaultdict(list)
    for g in group_details:
        groups_by_family[g["family"]].append(g)

    track1_coverage: dict[str, Any] = {}
    for fam in sorted(TRACK1_FAMILIES):
        items = by_family.get(fam, [])
        glist = groups_by_family.get(fam, [])
        scenarios_total = len(items)
        scenarios_passed = sum(1 for r in items if r.passed)
        groups_total = len(glist)
        groups_fully = sum(1 for g in glist if g["fully_certified"])
        groups_partial = groups_total - groups_fully

        present_types_union = {r.intervention_type for r in items}
        req_covered = REQUIRED_INTERVENTION_TYPES.issubset(present_types_union)

        cert_rate = (
            round(groups_fully / groups_total * 100, 1) if groups_total else 0.0
        )

        track1_coverage[fam] = {
            "scenarios_total": scenarios_total,
            "scenarios_passed": scenarios_passed,
            "causal_groups_total": groups_total,
            "groups_fully_certified": groups_fully,
            "groups_partially_certified": groups_partial,
            "required_intervention_coverage": req_covered,
            "certification_rate": cert_rate,
        }

    # Intervention-type breakdown
    intervention_coverage: dict[str, dict] = {}
    for itype in sorted(KNOWN_INTERVENTION_TYPES):
        iresults = [r for r in results if r.intervention_type == itype]
        intervention_coverage[itype] = {
            "total": len(iresults),
            "passed": sum(1 for r in iresults if r.passed),
        }

    # Control groups
    collision_results = [r for r in results if r.family == "collision"]
    order_results = [r for r in results if r.family == "order"]

    collision_control = {
        "total": len(collision_results),
        "passed": sum(1 for r in collision_results if r.passed),
    }
    order_control = {
        "total": len(order_results),
        "passed": sum(1 for r in order_results if r.passed),
    }

    return {
        "track1_coverage_by_family": track1_coverage,
        "intervention_coverage_by_type": intervention_coverage,
        "collision_control_coverage": collision_control,
        "order_control_coverage": order_control,
    }


# ---------------------------------------------------------------------------
# Top-level metrics
# ---------------------------------------------------------------------------

def compute_metrics(
    cases: list[CausalCase],
    results: list[CausalResult],
    adapters: list[SolverAdapter],
) -> dict[str, Any]:
    total = len(results)
    passed = sum(1 for r in results if r.passed)
    failed = total - passed

    false_closures = [
        r for r in results
        if r.expected_route == "none" and r.hit is not None
    ]

    # Group certification
    group_cert = _compute_group_certification(results)
    certified = group_cert["causally_certified_local_closures"]

    # Order independence simulation
    order_metrics = _compute_order_independence(adapters, cases)

    # Collision detection
    collision_metrics = _compute_collision_detection(adapters, cases, results)

    # Token estimation
    tokens = _compute_tokens_avoided(certified)

    # Coverage
    coverage = _compute_coverage(results, group_cert["group_details"])

    # Intervention-type pass rates
    by_type: dict[str, list[CausalResult]] = defaultdict(list)
    for r in results:
        by_type[r.intervention_type].append(r)

    def _rate(items: list[CausalResult]) -> float:
        if not items:
            return 100.0
        return round(sum(1 for r in items if r.passed) / len(items) * 100, 1)

    return {
        "total_scenarios": total,
        "passed_scenarios": passed,
        "failed_scenarios": failed,
        "causal_validation_pass_rate": round(passed / total * 100, 1) if total else 0.0,

        # Intervention-type rates
        "irrelevant_noise_invariance": _rate(by_type.get("noise", [])),
        "decisive_substitution_sensitivity": _rate(by_type.get("substitution", [])),
        "required_evidence_ablation_success": _rate(by_type.get("ablation", [])),
        "neighbor_rejection_rate": _rate(by_type.get("neighbor", [])),

        # Group certification
        "total_causal_groups": group_cert["total_causal_groups"],
        "fully_certified_causal_groups": group_cert["fully_certified_causal_groups"],
        "partially_certified_causal_groups": group_cert["partially_certified_causal_groups"],
        "uncertified_causal_groups": group_cert["uncertified_causal_groups"],
        "causally_certified_local_closures": certified,

        # False closures
        "causal_false_local_closures": len(false_closures),
        "false_closure_details": [
            {
                "scenario_id": r.scenario_id,
                "solver": r.hit.get("solver") if r.hit else None,
                "answer_excerpt": (r.hit.get("answer", "") or "")[:80] if r.hit else None,
            }
            for r in false_closures
        ],

        # Order independence (from simulation)
        **order_metrics,

        # Collision detection (from simulation)
        **collision_metrics,

        # Token estimation
        "tokens_avoided_by_causally_certified_closures": tokens,

        # Coverage
        **coverage,

        # Group details (per-group certification breakdown)
        "group_certification_details": group_cert["group_details"],
    }


# ---------------------------------------------------------------------------
# Report generation
# ---------------------------------------------------------------------------

def _result_to_dict(r: CausalResult) -> dict[str, Any]:
    return {
        "scenario_id": r.scenario_id,
        "group_id": r.group_id,
        "family": r.family,
        "intervention_type": r.intervention_type,
        "expected_route": r.expected_route,
        "answer_relation": r.answer_relation,
        "solver_fired": r.hit.get("solver") if r.hit else None,
        "answer_excerpt": (r.hit.get("answer", "") or "")[:120] if r.hit else None,
        "passed": r.passed,
        "failure_reason": r.failure_reason,
    }


def write_json_report(
    cases: list[CausalCase],
    results: list[CausalResult],
    metrics: dict[str, Any],
    elapsed_s: float,
) -> Path:
    _REPORTS_DIR.mkdir(parents=True, exist_ok=True)
    output_path = _REPORTS_DIR / "causal_local_closure.json"
    payload = {
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "elapsed_seconds": round(elapsed_s, 3),
        "schema_version": "1.1",
        "metrics": metrics,
        "results": [_result_to_dict(r) for r in results],
    }
    with open(output_path, "w", encoding="utf-8") as f:
        json.dump(payload, f, ensure_ascii=False, indent=2)
    return output_path


def write_md_report(
    results: list[CausalResult],
    metrics: dict[str, Any],
    elapsed_s: float,
) -> Path:
    _REPORTS_DIR.mkdir(parents=True, exist_ok=True)
    output_path = _REPORTS_DIR / "CAUSAL_LOCAL_CLOSURE_REPORT.md"

    total = metrics["total_scenarios"]
    passed = metrics["passed_scenarios"]
    failed = metrics["failed_scenarios"]
    false_closures = metrics["causal_false_local_closures"]
    certified_groups = metrics["fully_certified_causal_groups"]
    certified_closures = metrics["causally_certified_local_closures"]
    order_dep = metrics["order_dependence"]

    target_ok = (
        false_closures == 0
        and order_dep == 0
        and metrics["required_evidence_ablation_success"] == 100.0
        and metrics["neighbor_rejection_rate"] == 100.0
    )
    verdict = "PASS" if (failed == 0 and target_ok) else "FAIL"

    tokens = metrics["tokens_avoided_by_causally_certified_closures"]
    tokens_str = (
        f"{tokens['estimated_tokens']} (estimated)"
        if tokens.get("available")
        else "unavailable"
    )

    lines: list[str] = [
        "# Causal Local Closure Report — Track 1 AMD",
        "",
        f"Generated: {datetime.now(timezone.utc).strftime('%Y-%m-%d %H:%M UTC')}  ",
        f"Schema: 1.1  ",
        f"Elapsed: {elapsed_s:.2f}s  ",
        f"Verdict: **{verdict}**",
        "",
        "## Scenario metrics",
        "",
        "| Metric | Value | Target |",
        "|--------|-------|--------|",
        f"| Total scenarios | {total} | — |",
        f"| Passed | {passed} | {total} |",
        f"| Failed | {failed} | 0 |",
        f"| Causal validation pass rate | {metrics['causal_validation_pass_rate']}% | 100% |",
        f"| Noise invariance | {metrics['irrelevant_noise_invariance']}% | 100% |",
        f"| Substitution sensitivity | {metrics['decisive_substitution_sensitivity']}% | 100% |",
        f"| Ablation success | {metrics['required_evidence_ablation_success']}% | 100% |",
        f"| Neighbor rejection | {metrics['neighbor_rejection_rate']}% | 100% |",
        "",
        "## Group certification",
        "",
        "| Metric | Value | Target |",
        "|--------|-------|--------|",
        f"| Total causal groups | {metrics['total_causal_groups']} | — |",
        f"| **Fully certified** | **{certified_groups}** | {metrics['total_causal_groups']} |",
        f"| Partially certified | {metrics['partially_certified_causal_groups']} | 0 |",
        f"| Uncertified | {metrics['uncertified_causal_groups']} | 0 |",
        f"| **Causally certified closures** | **{certified_closures}** | — |",
        f"| **Causal false local closures** | **{false_closures}** | **0** |",
        "",
        "## Order independence (simulation)",
        "",
        "| Metric | Value | Target |",
        "|--------|-------|--------|",
        f"| Testable cases | {metrics['order_testable_cases']} | — |",
        f"| Untestable cases | {metrics['order_untestable_cases']} | — |",
        f"| Independent | {metrics['order_independent_cases']} | — |",
        f"| **Dependent (order_dependence)** | **{order_dep}** | **0** |",
        f"| Dependence rate | {metrics['order_dependence_rate']}% | 0% |",
        "",
        "## Cross-solver collision detection (simulation)",
        "",
        "| Metric | Value |",
        "|--------|-------|",
        f"| Collision cases total | {metrics['collision_cases_total']} |",
        f"| Observed raw collisions (>=2 solvers fire) | {metrics['observed_raw_collisions']} |",
        f"| Observed incompatible collisions | {metrics['observed_incompatible_collisions']} |",
        f"| Raw collision rate (descriptive) | {metrics['raw_cross_solver_collision_rate']}% |",
        f"| Rejection cases | {metrics['collision_rejection_cases']} |",
        f"| Rejection successes | {metrics['collision_rejection_successes']} |",
        f"| **Collision rejection rate** | **{metrics['cross_solver_collision_rejection_rate']}** |",
        "",
        "## Tokens avoided (estimate)",
        "",
        f"**{tokens_str}**",
    ]
    if tokens.get("available"):
        lines.append(
            f"Formula: {tokens['formula']} | "
            f"Source: `{tokens['source']}` | "
            f"Type: {tokens['measurement_type']}"
        )

    lines += ["", "## Track 1 coverage by family", ""]
    lines.append("| Family | Groups | Certified | Scenarios | Passed | Cert% |")
    lines.append("|--------|--------|-----------|-----------|--------|-------|")
    for fam, stats in metrics["track1_coverage_by_family"].items():
        lines.append(
            f"| {fam} "
            f"| {stats['causal_groups_total']} "
            f"| {stats['groups_fully_certified']} "
            f"| {stats['scenarios_total']} "
            f"| {stats['scenarios_passed']} "
            f"| {stats['certification_rate']}% |"
        )

    if false_closures > 0:
        lines += ["", "## False local closures", ""]
        for detail in metrics["false_closure_details"]:
            lines.append(
                f"- `{detail['scenario_id']}` — solver `{detail['solver']}` "
                f"fired with `{detail['answer_excerpt']}`"
            )

    failures = [r for r in results if not r.passed]
    if failures:
        lines += ["", "## Failures", ""]
        for r in failures:
            lines.append(
                f"- `{r.scenario_id}` ({r.family}/{r.intervention_type}): "
                f"{r.failure_reason}"
            )

    lines += [
        "",
        "---",
        "**Scope:** Certification is limited to the declared scenarios.",
        "It does not prove general causal correctness beyond the tested fingerprints.  ",
        "**Order:** tested via offline simulation (normal, reversed, 2 rotations).  ",
        "**Collision:** raw collision rate is a descriptive measure; rejection rate is the target.  ",
        "**Tokens:** estimated_not_observed — never a measured value.  ",
        "**Escalation path:** local failure -> Qwen local -> provider-agnostic validation -> one bounded repair -> revalidation -> verified answer or UNRESOLVED.  ",
        "_Generated by causal_intervention_matrix.py — no remote calls._",
    ]

    with open(output_path, "w", encoding="utf-8") as f:
        f.write("\n".join(lines) + "\n")
    return output_path


# ---------------------------------------------------------------------------
# Entry point
# ---------------------------------------------------------------------------

def main() -> int:
    print("[causal_intervention_matrix] Loading cases...")
    cases = _load_cases()
    print(f"  {len(cases)} cases loaded (schema 1.1)")

    print("[causal_intervention_matrix] Building testable solver adapters...")
    adapters, untestable = build_testable_adapters()
    print(f"  {len(adapters)} testable adapters | {len(untestable)} untestable")

    print("[causal_intervention_matrix] Running case matrix (two passes)...")
    t0 = time.perf_counter()
    results = run_matrix(cases)
    elapsed = time.perf_counter() - t0

    print("[causal_intervention_matrix] Computing metrics...")
    metrics = compute_metrics(cases, results, adapters)

    json_path = write_json_report(cases, results, metrics, elapsed)
    md_path = write_md_report(results, metrics, elapsed)

    total = metrics["total_scenarios"]
    passed = metrics["passed_scenarios"]
    failed = metrics["failed_scenarios"]
    false_closures = metrics["causal_false_local_closures"]
    certified = metrics["fully_certified_causal_groups"]
    order_dep = metrics["order_dependence"]

    print(f"\n[causal_intervention_matrix] Done in {elapsed:.2f}s")
    print(
        f"  {passed}/{total} passed | {failed} failed | "
        f"false_closures={false_closures} | "
        f"certified_groups={certified} | "
        f"order_dependence={order_dep}"
    )
    print(f"  JSON -> {json_path}")
    print(f"  MD   -> {md_path}")

    if false_closures > 0:
        print(f"\n  ERROR: {false_closures} causal false local closure(s)!")
        for detail in metrics["false_closure_details"]:
            print(f"    {detail['scenario_id']}: {detail['solver']}: {detail['answer_excerpt']}")

    if order_dep > 0:
        print(f"\n  WARNING: {order_dep} order-dependent case(s) detected!")

    if failed > 0:
        print("\n  FAILURES:")
        for r in results:
            if not r.passed:
                print(f"    {r.scenario_id}: {r.failure_reason}")

    return 1 if (failed > 0 or false_closures > 0 or order_dep > 0) else 0


if __name__ == "__main__":
    sys.exit(main())
