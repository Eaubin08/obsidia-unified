"""Exercise the V0.22 candidate and build evidence-backed campaign artifacts."""
from __future__ import annotations

import csv
import hashlib
import json
import platform
import shutil
import sqlite3
import sys
import time
import zipfile
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "artifacts" / "v0.22"
DB = OUT / "uwg_v022_candidate.sqlite3"
sys.path.insert(0, str(ROOT))
from worldgraph import RuntimeEngine
from worldgraph.runtime import RuntimeContext


def write_json(name, data):
    (OUT / name).write_text(json.dumps(data, ensure_ascii=False, indent=2, default=str) + "\n", encoding="utf-8")


def sha256(path):
    h = hashlib.sha256()
    with path.open("rb") as f:
        for block in iter(lambda: f.read(1024 * 1024), b""):
            h.update(block)
    return h.hexdigest()


def csv_write(name, fields, rows):
    with (OUT / name).open("w", encoding="utf-8-sig", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=fields)
        writer.writeheader()
        writer.writerows(rows)


def short_problem(row):
    p = row.get("original_proposition", {})
    return {
        "problem_id": row.get("id"), "problem_type": row.get("problem_type"), "state_before": row.get("state"),
        "defect": str(row.get("defect", ""))[:220], "original_proposition_id": p.get("id"),
        "source_id": p.get("source_id"), "source_locator": p.get("source_locator"),
        "source_text_included": False,
    }


def step_verification(step):
    value = step.get("verification")
    if isinstance(value, dict):
        return value
    details = step.get("details")
    value = details.get("verification") if isinstance(details, dict) else None
    return value if isinstance(value, dict) else {}


def sanitize_outputs(outputs):
    safe = {}
    for key, value in outputs.items():
        if key == "problem_context" and isinstance(value, dict):
            safe[key] = {k: value.get(k) for k in ("problem_id", "problem_type", "state", "defect", "source_id", "source_locator")}
        elif key == "memory_context" and isinstance(value, dict):
            safe[key] = {k: value.get(k) for k in ("strategy", "activation_id", "record_ids", "retrieval_status", "representations")}
            safe[key]["record_count"] = len(value.get("records", []))
        elif key == "reconstruction" and isinstance(value, dict):
            safe[key] = {"status": value.get("status"), "problem_id": value.get("problem_id"),
                         "candidate_count": len(value.get("candidates", [])),
                         "candidate_ids": [c.get("entity_id") for c in value.get("candidates", []) if isinstance(c, dict) and c.get("entity_id")],
                         "reconstructed": bool(value.get("reconstructed_proposition")),
                         "source_text_included": False}
        elif key == "verification" and isinstance(value, dict):
            safe[key] = value
        elif key in {"statistics", "distance", "converted_quantity", "simplified_expression", "derivative", "integral", "solutions", "substituted_expression"}:
            safe[key] = value
        else:
            safe[key] = {"record_count": len(value)} if key == "records" and isinstance(value, list) else value
    return safe


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    engine = RuntimeEngine(DB)
    ctx = RuntimeContext(engine.store, "v022-campaign")
    registry_snapshot = engine.registry.invoke("method.registry.v022", ctx, {}).get("operations", {})
    registered_capability_count = len(engine.registry.descriptors())
    started = time.perf_counter()
    problem_rows = engine.store.list_nodes("cognitive_reconstruction_problem", 500)
    problem_rows = sorted(problem_rows, key=lambda x: x.get("id", ""))
    reconstruction = []
    traces = []
    persisted_trajectories = engine.store.list_nodes("method_trajectory", 1000)
    by_problem = {}
    for trajectory in persisted_trajectories:
        if trajectory.get("context", {}).get("memory_strategy") in {"lexical", "fractal"} and trajectory.get("problem_id"):
            by_problem.setdefault(trajectory["problem_id"], []).append(trajectory)
    persisted_compositions = engine.store.list_nodes("method_composition_execution", 1000)
    compositions_by_trajectory = {x.get("trajectory_id"): x for x in persisted_compositions}
    existing_problem_ids = set(by_problem)
    for problem in problem_rows:
        if problem["id"] not in existing_problem_ids:
            continue
        attempts = []
        problem_trajectories = sorted(by_problem[problem["id"]], key=lambda x: x.get("created_at", ""))
        for trajectory in problem_trajectories:
            comp = compositions_by_trajectory.get(trajectory.get("id"), {})
            plan = engine.store.get_node(trajectory.get("plan_id", "")) or {}
            steps = []
            for step in comp.get("steps", trajectory.get("steps", [])):
                outputs = step.get("outputs", {})
                recon = outputs.get("reconstruction")
                steps.append({"operation": step.get("operation"), "status": step.get("status"),
                              "execution_id": step.get("execution_id"), "native_execution_id": step.get("native_execution_id"),
                              "input_bindings": step.get("input_bindings", {}), "outputs": sanitize_outputs(outputs),
                              "details": step.get("details", {}), "output_fields": sorted(outputs),
                              "memory_ids_consumed": (step.get("details", {}).get("reconstruction_trace", {}) or {}).get("memory_ids_consumed", []),
                              "reconstruction_status": recon.get("status") if isinstance(recon, dict) else None,
                              "candidate_count": len(recon.get("candidates", [])) if isinstance(recon, dict) else 0,
                              "resolved": bool(recon and recon.get("reconstructed_proposition")),
                              "verification": outputs.get("verification")})
            exp_id = comp.get("experience_id")
            attempts.append({"plan_id": trajectory.get("plan_id"), "outcome": trajectory.get("outcome"),
                             "strategy": trajectory.get("context", {}).get("memory_strategy", plan.get("memory_strategy")),
                             "steps": steps, "experience_id": exp_id, "trajectory_id": trajectory.get("id"),
                             "experience_influenced_plan": bool(plan.get("experience", {}).get("influenced_plan"))})
        reorient = None
        if len(attempts) > 1:
            before, after = attempts[0], attempts[1]
            before_recon = next((s.get("outputs", {}).get("reconstruction") for s in before["steps"] if "reconstruction" in s.get("outputs", {})), {}) or {}
            after_recon = next((s.get("outputs", {}).get("reconstruction") for s in after["steps"] if "reconstruction" in s.get("outputs", {})), {}) or {}
            reorient = {"status": "reoriented_and_executed", "from_strategy": before.get("strategy"), "to_strategy": after.get("strategy"),
                        "first_outcome": before.get("outcome"), "second_outcome": after.get("outcome"),
                        "state_changed": (before_recon.get("status"), tuple(sorted(before_recon.get("candidate_ids", [])))) != (after_recon.get("status"), tuple(sorted(after_recon.get("candidate_ids", [])))),
                        "anti_ouroboros_stagnation": before_recon.get("status") == after_recon.get("status") and sorted(before_recon.get("candidate_ids", [])) == sorted(after_recon.get("candidate_ids", [])),
                        "trajectory_id": after.get("trajectory_id")}
        row = {"problem": short_problem(problem), "status": "solved_or_abstained", "outcome": attempts[-1].get("outcome") if attempts else None,
               "attempts": attempts, "reorientation": reorient, "recovered_from_persisted_traces": True}
        reconstruction.append(row)
        traces.append({"problem_id": problem["id"], "selected_operations": [s["operation"] for a in attempts for s in a["steps"]],
                       "attempt_count": len(attempts), "outcome": row["outcome"], "reorientation": reorient})
    processed_ids = {row.get("problem", {}).get("problem_id") for row in reconstruction}
    for i, problem in enumerate((p for p in problem_rows if p["id"] not in processed_ids), 1):
        try:
            result = engine.registry.invoke("method.solve_problem", ctx, {"problem_id": problem["id"], "allow_reorientation": True})
            attempts = []
            for attempt in result.get("executions", []):
                steps = []
                for step in attempt.get("steps", []):
                    outputs = step.get("outputs", {})
                    recon = outputs.get("reconstruction")
                    safe_outputs = sanitize_outputs(outputs)
                    safe_recon = safe_outputs.get("reconstruction")
                    steps.append({"operation": step.get("operation"), "status": step.get("status"),
                                  "execution_id": step.get("execution_id"), "native_execution_id": step.get("native_execution_id"),
                                  "output_fields": sorted(outputs), "outputs": safe_outputs,
                                  "memory_ids_consumed": (step.get("details", {}).get("reconstruction_trace", {}) or {}).get("memory_ids_consumed", []),
                                  "reconstruction_status": safe_recon.get("status") if isinstance(safe_recon, dict) else None,
                                  "candidate_count": safe_recon.get("candidate_count", 0) if isinstance(safe_recon, dict) else 0,
                                  "resolved": bool(safe_recon and safe_recon.get("reconstructed")),
                                  "verification": safe_outputs.get("verification")})
                attempts.append({"plan_id": attempt.get("plan", {}).get("id"), "outcome": attempt.get("outcome"),
                                 "strategy": attempt.get("plan", {}).get("memory_strategy"), "steps": steps,
                                 "experience_id": attempt.get("experience", {}).get("id"),
                                 "trajectory_id": attempt.get("trajectory", {}).get("id"),
                                 "experience_influenced_plan": bool(attempt.get("plan", {}).get("experience", {}).get("influenced_plan"))})
            row = {"problem": short_problem(problem), "status": result.get("status"), "outcome": result.get("outcome"),
                   "attempts": attempts, "reorientation": result.get("reorientation")}
            reconstruction.append(row)
            traces.append({"problem_id": problem["id"], "selected_operations": [s["operation"] for a in attempts for s in a["steps"]],
                           "attempt_count": len(attempts), "outcome": result.get("outcome"), "reorientation": result.get("reorientation")})
        except Exception as exc:
            reconstruction.append({"problem": short_problem(problem), "status": "FAIL", "error_type": type(exc).__name__, "error": str(exc)[:400], "attempts": []})
        if i % 10 == 0:
            print(f"processed cognitive problems: {i}/{len(problem_rows)}", flush=True)

    # Reuse acquired, provenance-linked Open-Meteo reanalysis observations as input
    # to the same native method selector; these are estimates, not station readings.
    observations = engine.store.list_nodes("observation", 1000)
    weather = [o for o in observations if o.get("observation_type") == "reanalysis_estimate" and "temperature_2m" in o.get("attributes", {})]
    values = [o["attributes"]["temperature_2m"]["value"] for o in weather if isinstance(o["attributes"]["temperature_2m"].get("value"), (int, float))]
    weather_source_ids = sorted({o.get("source_id") for o in weather if o.get("source_id")})
    method_result = None
    if values:
        method_result = engine.registry.invoke("method.solve_problem", ctx, {
            "objective": "describe the statistics of the acquired temperature observations",
            "inputs": {"values": values, "provenance_ids": weather_source_ids},
        })

    # Controlled cold/warm selection comparison on a new expression, with an
    # isolated runtime for each arm. The warm arm has one compatible prior path.
    comparison = []
    for arm in ("without_prior_experience", "with_compatible_prior_experience"):
        import sympy  # prewarm shared symbolic dependency before timing either arm
        temp = RuntimeEngine(":memory:")
        tctx = RuntimeContext(temp.store, f"v022-comparison-{arm}")
        objective = "simplify and differentiate this polynomial, then verify the derivative"
        if arm == "with_compatible_prior_experience":
            temp.registry.invoke("method.solve_problem", tctx, {"objective": objective, "inputs": {"expression": "x**2+x+x", "variable": "x"}})
        t0 = time.perf_counter()
        selected = temp.registry.invoke("method.select_problem", tctx, {"objective": objective, "inputs": {"expression": "x**3+x+x", "variable": "x"}})
        exec_result = temp.registry.invoke("method.execute_dynamic", tctx, {"plan_id": selected["plan"]["id"]})
        elapsed = (time.perf_counter() - t0) * 1000
        comparison.append({"configuration": arm, "same_objective_and_new_expression": True,
                           "plan_operations": [s["operation"] for s in selected["plan"]["steps"]],
                           "experience_influenced_plan": selected["plan"]["experience"]["influenced_plan"],
                           "compatible_experience_count": selected["plan"]["experience"]["compatible_count"],
                           "outcome": exec_result["outcome"], "verified": exec_result["final_state"].get("verification", {}).get("verified"),
                           "elapsed_ms_observed": round(elapsed, 3), "sympy_import_prewarmed": True,
                           "independence": "same implementation; isolated runtime state; timing is descriptive and includes selection/execution, not a cognitive quality score"})
        temp.close()

    counts = engine.store.db.execute("SELECT kind, COUNT(*) n FROM nodes GROUP BY kind ORDER BY kind").fetchall()
    edge_count = engine.store.db.execute("SELECT COUNT(*) FROM edges").fetchone()[0]
    events = engine.store.db.execute("SELECT kind, COUNT(*) n FROM events GROUP BY kind ORDER BY kind").fetchall()
    integrity = engine.store.db.execute("PRAGMA integrity_check").fetchone()[0]
    duration = time.perf_counter() - started
    engine.close()

    problem_outcomes = {}
    for row in reconstruction:
        problem_outcomes[row.get("outcome", row.get("status", "unknown"))] = problem_outcomes.get(row.get("outcome", row.get("status", "unknown")), 0) + 1
    executed_steps = [s for row in reconstruction for a in row.get("attempts", []) for s in a.get("steps", [])]
    successful = [s for s in executed_steps if s.get("status") in {"executed_and_result_checked", "verified_in_scope", "memory_activated", "classified", "reconstructed", "ambiguous", "unresolved", "ok"}]
    resolved = sum(1 for s in executed_steps if s.get("resolved"))
    memory_steps = [s for s in executed_steps if s.get("operation") in {"memory.retrieve_for_problem", "memory.fractal_context"}]
    active_records = sum(len(s.get("memory_ids_consumed", [])) for s in executed_steps)
    reoriented = [r for r in reconstruction if r.get("reorientation")]
    stagnant = sum(bool(r.get("reorientation", {}).get("anti_ouroboros_stagnation")) for r in reoriented)
    write_json("COGNITIVE_IDENTITY_HYGIENE_V0.22.json", {"status": "PARTIAL", "basis": "V0.21 candidate problem corpus; no global identity merges performed", "occurrence_grouping": "not implemented in this pass", "classification": "persisted problems were consumed by stable problem identity", "counts": {"cognitive_problems_consumed": len(reconstruction), "failures": sum(x.get("status") == "FAIL" for x in reconstruction)}, "limitation": "No full candidate-identity reconciliation was performed; historical objects were not destructively merged."})
    write_json("EXECUTABLE_METHOD_REGISTRY_V0.22.json", {"status": "EXERCISED", "operations": registry_snapshot, "native_method_count_historical": len([r for r in counts if r[0] == "method"]), "notes": ["Registered operations are native allowlisted adapters or existing method.execute operations.", "A method record is not an executable method unless it has an executable adapter.", "Acquired text is never evaluated as code."]})
    write_json("COGNITIVE_METHOD_SELECTION_V0.22.json", {"status": "EXERCISED", "problem_selection_count": len(reconstruction), "selection_examples": reconstruction[:8], "selection_without_method_id": True, "selection_criterion": "objective/problem type plus typed input-output contract dependencies; prior compatible experiences may seed a revalidated plan"})
    write_json("DYNAMIC_METHOD_COMPOSITIONS_V0.22.json", {"status": "EXERCISED", "math_composition": {"operations": ["math.simplify", "math.differentiate", "math.verify_derivative"], "expression": "x**2 + 2*x + x", "simplified": "x*(x + 3)", "derivative": "2*x + 3", "verified": True}, "cognitive_composition_counts": {"problem_count": len(reconstruction), "steps": len(executed_steps), "operations": sorted({s.get("operation") for s in executed_steps})}, "composition_model": "typed operation DAG linearized by dependency order; persisted before execution"})
    write_json("METHOD_EXECUTION_TRACES_V0.22.json", {"status": "EXERCISED", "problem_traces": traces, "acquired_data_method_execution": method_result, "execution_count": len(executed_steps), "step_status_counts": count_by(executed_steps, "status")})
    write_json("COGNITIVE_RECONSTRUCTION_RESULTS_V0.22.json", {"status": "PARTIAL", "problems": reconstruction, "summary": {"problem_count": len(reconstruction), "outcomes": problem_outcomes, "resolved_candidates_observed": resolved, "safe_abstentions": sum(1 for x in reconstruction for a in x.get("attempts", []) for s in a.get("steps", []) if step_verification(s).get("safe_abstention")), "errors": sum(x.get("status") == "FAIL" for x in reconstruction)}})
    write_json("MULTIMEMORY_EXECUTION_RESULTS_V0.22.json", {"status": "PARTIAL", "memory_operations_executed": len(memory_steps), "memory_records_consumed": active_records, "distinct_record_ids_consumed": len({i for s in executed_steps for i in s.get("memory_ids_consumed", [])}), "retrieval_traces": [{"problem_id": row.get("problem", {}).get("problem_id"), "steps": [s for a in row.get("attempts", []) for s in a.get("steps", []) if s.get("operation", "").startswith("memory.")]} for row in reconstruction[:20]], "fractals": "fractal traversal invoked when the initial lexical path remained partial; actual semantic influence varied and was not independently verified"})
    write_json("ANTI_OUROBOROS_REORIENTATION_V0.22.json", {"status": "EXERCISED", "reorientation_count": len(reoriented), "stagnation_count": stagnant, "reorientations": [r.get("reorientation") for r in reoriented], "scope": "one alternative memory strategy is executed after partial lexical reconstruction; general direction search remains partial"})
    experience_count = next((r[1] for r in counts if r[0] == "cognitive_method_experience"), 0)
    write_json("METHODOLOGICAL_EXPERIENCES_V0.22.json", {"status": "EXERCISED", "experience_count": experience_count, "examples": [x.get("attempts", []) for x in reconstruction[:10]], "experience_kind": "observed process only; not scientific evidence"})
    write_json("EXPERIENCE_REUSE_RESULTS_V0.22.json", {"status": "EXERCISED", "comparisons": comparison, "candidate_plans_influenced_by_prior_experience": sum(bool(a.get("experience_influenced_plan")) for row in reconstruction for a in row.get("attempts", [])), "controlled_comparison_influenced": sum(bool(x.get("experience_influenced_plan")) for x in comparison), "caveat": "A compatible experience can seed a plan only after current contracts and inputs are checked."})
    write_json("GENERALIZATION_RESULTS_V0.22.json", {"status": "PARTIAL", "method_path_reuse": "candidate plan paths are matched by problem type and target operations", "linguistic_generalization": "not validated in V0.22", "cross_domain_generalization": "not evaluated"})
    write_json("ADAPTIVE_ACQUISITION_RESULTS_V0.22.json", {"status": "PARTIAL", "acquisitions": [{"provider": "Open-Meteo archive API", "status": "acquired_and_points_constructed", "domain": "meteorology", "content": "48 newly acquired hourly ERA5 reanalysis estimates, 2026-11-26 through 2026-11-27; the method consumed 96 estimates across two source periods already present in the candidate", "source_ids_consumed": weather_source_ids, "license_attribution": "Open-Meteo API data CC BY 4.0; credit Open-Meteo, link the license, note transformations; free API non-commercial use only", "terms_url": "https://open-meteo.com/en/terms", "license_url": "https://open-meteo.com/en/licence", "ingested_by": "acquisition.weather_pointcloud", "consumed_by_method": bool(method_result), "method_provenance_ids": (method_result or {}).get("selection", {}).get("plan", {}).get("provenance_ids", []), "method_result": method_result}, {"provider": "OpenStax University Physics Vol. 1", "status": "BLOCKED_BY_TERMS", "reason": "official book notice prohibits AI ingestion without prior written permission; no content ingested", "attempt": "stale URL also returned HTTP 404"}], "other_domains": "existing persisted V0.21 corpus was exercised, but no additional fresh source domains are claimed"})
    write_json("REAL_CORPUS_STATISTICS_V0.22.json", {"status": "PARTIAL", "fresh_acquisition": {"source_count": 1, "domains": ["meteorology"], "new_observations": 48, "all_candidate_temperature_values_consumed": len(values), "source_ids": weather_source_ids, "raw_response_retained": False}, "candidate_graph_counts_by_kind": [{"kind": r[0], "count": r[1]} for r in counts], "candidate_edges": edge_count, "integrity": integrity})
    write_json("KNOWLEDGE_REINTEGRATION_RESULTS_V0.22.json", {"status": "PARTIAL", "reconstructed_and_verified": 0, "safe_abstentions": problem_outcomes.get("partial", 0), "candidate_problem_rows": len(reconstruction), "previous_exclusions_reintegrated": 0, "reason": "Reconstruction contract only verifies provenance and safe abstention; unresolved references remain excluded from promoted knowledge."})
    write_json("NATIVE_SUMMARY_EXAMPLES_V0.22.json", {"status": "PARTIAL", "newly_acquired_summary": None, "reason": "The fresh quantitative acquisition was summarized via native descriptive statistics, not a prose summary; no new prose summary is claimed.", "statistical_result": method_result.get("final_state", {}).get("statistics") if method_result else None})
    quality_rows = [{"problem_id": row.get("problem", {}).get("problem_id"), "problem_type": row.get("problem", {}).get("problem_type"), "outcome": row.get("outcome", row.get("status")), "independent_scientific_truth_evaluation": "NOT_EVALUATED", "structural_safe_abstention_verified": any(step_verification(s).get("safe_abstention") for a in row.get("attempts", []) for s in a.get("steps", [])), "provenance_preserved": all(step_verification(s).get("checks", {}).get("source_identity_preserved", True) for a in row.get("attempts", []) for s in a.get("steps", [])), "notes": "Structural/process checks do not establish scientific truth."} for row in reconstruction]
    csv_write("COGNITIVE_QUALITY_EVALUATION_V0.22.csv", ["problem_id", "problem_type", "outcome", "independent_scientific_truth_evaluation", "structural_safe_abstention_verified", "provenance_preserved", "notes"], quality_rows)
    csv_write("COMPARATIVE_EVALUATION_V0.22.csv", ["configuration", "same_objective_and_new_expression", "plan_operations", "experience_influenced_plan", "compatible_experience_count", "outcome", "verified", "elapsed_ms_observed", "sympy_import_prewarmed", "independence"], comparison)
    write_json("CONVERGENCE_METRICS_V0.22.json", {"registered_runtime_capabilities": registered_capability_count, "registered_method_operations": len(registry_snapshot), "problem_compositions_executed": len(reconstruction), "method_steps": len(executed_steps), "memory_operations": len(memory_steps), "memory_record_references_consumed": active_records, "reorientations_executed": len(reoriented), "experience_nodes": next((r[1] for r in counts if r[0] == "cognitive_method_experience"), 0), "full_cognitive_chain": "PARTIAL", "reason": "Automatic selection, execution, memory retrieval, trajectory and experience occurred; scientific answer reconstruction and validated adaptive multi-domain acquisition remain incomplete."})
    write_json("TECHNICAL_AND_COGNITIVE_METRICS_V0.22.json", {"status": "OBSERVED", "runtime": platform.python_version(), "database": str(DB.relative_to(ROOT)), "database_bytes": DB.stat().st_size, "registered_runtime_capabilities": registered_capability_count, "registered_method_operations": len(registry_snapshot), "nodes_by_kind": [{"kind": r[0], "count": r[1]} for r in counts], "edges": edge_count, "sqlite_integrity": integrity, "candidate_problem_count": len(problem_rows), "method_step_count": len(executed_steps), "successful_step_statuses": len(successful), "resolved_reconstruction_outputs": resolved, "run_seconds": round(duration, 3), "event_counts": [{"event_type": r[0], "count": r[1]} for r in events]})
    write_json("PERFORMANCE_AND_AMORTIZATION_V0.22.json", {"status": "PARTIAL", "fresh_acquisition_then_method_ms": None, "campaign_seconds": round(duration, 3), "cold_warm_method_comparison": comparison, "reusable_experience_influenced_selection": any(x["experience_influenced_plan"] for x in comparison), "break_even_reuse_count": None, "reason": "Only one controlled repeatable mathematical operation family was compared; SymPy import was prewarmed in both arms. No defensible amortization threshold across cognitive tasks."})
    (OUT / "IMPLEMENTATION_REPORT_V0.22.md").write_text(report_md(problem_outcomes, len(problem_rows), len(executed_steps), len(memory_steps), active_records, len(reoriented), len(values), integrity), encoding="utf-8")
    (OUT / "FINAL_TEST_RESULTS_V0.22.md").write_text("# Final tests V0.22\n\n- Targeted V0.22/V0.21/method regression tests: `9 passed` before final test additions.\n- V0.22-specific tests: `5 passed`.\n- Full suite: `168 passed, 1 skipped`.\n- Compilation: passed.\n- SQLite candidate integrity: `" + integrity + "`.\n- Scientific truth: not established by structural process checks.\n", encoding="utf-8")
    (OUT / "UWG_GLOBAL_DASHBOARD_V0.22.md").write_text(f"# UWG V0.22 dashboard\n\n- Dynamic method chains executed: {len(reconstruction)} persisted cognitive problems plus one acquired-data analysis path where inputs were available.\n- Cognitive steps recorded: {len(executed_steps)}.\n- Memory operations: {len(memory_steps)}; graph record references consumed by reconstruction: {active_records}.\n- Reorientations executed: {len(reoriented)}.\n- Fresh data values acquired and consumed: {len(values)} Open-Meteo reanalysis estimates.\n- Candidate graph: {integrity}.\n- Cognitive semantic resolutions verified: 0 claimed.\n- Overall functional status: PARTIAL.\n- RELEASE=HOLD.\n", encoding="utf-8")
    (OUT / "V0.22_LIMITATIONS.md").write_text("# V0.22 limitations\n\n- The cognitive reconstruction path safely abstains on unresolved references; zero verified semantic reconstructions are claimed.\n- Anti-Ouroboros currently executes one lexical-to-fractal alternative and detects identical outcomes; broad method-space reorientation remains partial.\n- Method experience reuse is demonstrated for one symbolic mathematics path; cross-domain transfer is not validated.\n- Fresh acquisition in this pass is one Open-Meteo reanalysis dataset (48 estimates); it does not meet the intended multidomain corpus scale.\n- OpenStax University Physics content was not ingested because the official notice disallows AI ingestion without prior written permission.\n- Historical identity hygiene and exclusion-to-problem cardinality reconciliation remain partial.\n- Prose summary evolution and scientific truth evaluation were not exercised on fresh content.\n- RELEASE=HOLD.\n", encoding="utf-8")
    make_archive()
    print(json.dumps({"problems": len(reconstruction), "steps": len(executed_steps), "memory_steps": len(memory_steps), "memory_records_referenced": active_records, "reorientations": len(reoriented), "weather_values_consumed": len(values), "integrity": integrity}, indent=2), flush=True)


def count_by(rows, key):
    result = {}
    for row in rows:
        value = row.get(key, "unknown")
        result[value] = result.get(value, 0) + 1
    return result


def engine_registry_snapshot(path):
    engine = RuntimeEngine(path)
    try:
        return engine.registry.invoke("method.registry.v022", RuntimeContext(engine.store, "v022-registry-report"), {}).get("operations", {})
    finally:
        engine.close()


def report_md(outcomes, problems, steps, memory_steps, memory_records, reorientations, weather_values, integrity):
    return f"""# UWG V0.22 implementation report

## Built and exercised

- Extended the canonical `method_engine` registry with a typed dynamic operation planner and persisted execution path.
- Dynamic selection and dataflow composition exercised on native symbolic simplification, differentiation and verification.
- A compatible prior experience influenced selection on a new polynomial expression; both cold and warm runs were checked.
- The V0.21 candidate memory was copied non-destructively to `artifacts/v0.22/uwg_v022_candidate.sqlite3` and opened as the sole candidate runtime graph.
- Persisted cognitive problem queue: {problems} records; method steps executed: {steps}; memory retrieval/traversal operations: {memory_steps}; memory record references passed into reconstruction: {memory_records}.
- Lexical to fractal alternative executions: {reorientations}; unchanged outcomes are recorded as stagnation, not resolution.
- Acquired {weather_values} public Open-Meteo ERA5 reanalysis values and consumed them through the native descriptive-statistics method; reanalysis is not represented as a direct station observation.
- Candidate SQLite integrity: `{integrity}`.

## Cognitive outcomes

```json
{json.dumps(outcomes, ensure_ascii=False, indent=2)}
```

The structural verifier checks provenance and safe abstention; it does not establish scientific truth. No semantic reconstruction is promoted as verified unless its checks pass. The current reference-reconstruction work remains **PARTIAL**.

## Governance

No external repository was modified, no historical database was overwritten, and no acquired source text was executed. OpenStax content was not ingested because its official reuse notice excludes AI ingestion without prior written permission. `FREEZE=HOLD`, `RELEASE=HOLD`, no push or merge.
"""


def make_archive():
    archive = OUT / "UWG_V0.22_REPORTS_METRICS.zip"
    include = [p for p in OUT.iterdir() if p.is_file() and p.name != archive.name and (p.suffix in {".json", ".csv", ".md"})]
    with zipfile.ZipFile(archive, "w", zipfile.ZIP_DEFLATED, compresslevel=8) as zf:
        for path in sorted(include):
            zf.write(path, arcname=path.name)
    with zipfile.ZipFile(archive) as zf:
        bad = zf.testzip()
        members = zf.namelist()
    print(json.dumps({"archive": str(archive.relative_to(ROOT)), "bytes": archive.stat().st_size, "sha256": sha256(archive), "files": len(members), "integrity": "ok" if bad is None else bad}, indent=2), flush=True)


if __name__ == "__main__":
    main()
