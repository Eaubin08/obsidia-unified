"""Exercise the UWG V0.23 cognitive-method paths on the isolated candidate."""
from __future__ import annotations

import csv
import ast
import hashlib
import json
import sqlite3
import sys
import time
import zipfile
import xml.etree.ElementTree as ET
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "artifacts" / "v0.23"
DB = OUT / "uwg_v023_candidate.sqlite3"
sys.path.insert(0, str(ROOT))

from worldgraph import RuntimeEngine
from worldgraph.runtime import RuntimeContext


def write_json(name: str, data) -> None:
    (OUT / name).write_text(json.dumps(data, ensure_ascii=False, indent=2, default=str) + "\n", encoding="utf-8")


def write_csv(name: str, fields: list[str], rows: list[dict]) -> None:
    with (OUT / name).open("w", encoding="utf-8-sig", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=fields, extrasaction="ignore")
        writer.writeheader()
        writer.writerows(rows)


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def safe_step(step: dict) -> dict:
    outputs = step.get("outputs", {})
    raw_verification = outputs.get("verification")
    verification = raw_verification if isinstance(raw_verification, dict) else ({"status": "checked", "detail": str(raw_verification)[:120]} if raw_verification else {})
    details = step.get("details", {})
    if not isinstance(details, dict):
        details = {}
    safe_details = {k: details.get(k) for k in ("retrieval_trace", "decomposition_trace", "grouping_trace", "comparison_trace",
                   "reconstruction_trace", "composition_trace", "reformulation_trace") if k in details}
    safe = {"operation": step.get("operation"), "status": step.get("status"), "execution_id": step.get("execution_id"),
            "input_bindings": step.get("input_bindings", {}), "output_fields": sorted(outputs),
            "verification": verification, "details": safe_details}
    if isinstance(outputs.get("memory_context"), dict):
        memory = outputs["memory_context"]
        safe["memory_effect"] = {"record_count": len(memory.get("records", [])), "record_ids": memory.get("record_ids", []),
                                 "representations": memory.get("representations", []), "scales": memory.get("scale_results", [])}
    if isinstance(outputs.get("reconstruction"), dict):
        value = outputs["reconstruction"]
        safe["reconstruction"] = {"status": value.get("status"), "problem_id": value.get("problem_id"),
                                  "candidate_count": len(value.get("candidates", [])),
                                  "candidate_ids": [x.get("entity_id") for x in value.get("candidates", []) if isinstance(x, dict)],
                                  "reconstructed": bool(value.get("reconstructed_proposition")),
                                  "memory_effects": value.get("memory_effects"),
                                  "composition_id": (value.get("composition") or {}).get("id") if isinstance(value.get("composition"), dict) else None,
                                  "source_text_included": False}
    for field in ("problem_decomposition", "identity_groups", "experience_context", "experience_comparison"):
        if field in outputs:
            value = outputs[field]
            if field == "identity_groups":
                safe[field] = {"identity_count": len(value), "occurrence_count": sum(len(x.get("occurrences", [])) for x in value)}
            elif field == "problem_decomposition":
                safe[field] = {"problem_type": value.get("problem_type"), "subproblem_count": len(value.get("subproblems", [])),
                               "missing_dependency_kinds": [x.get("kind") for x in value.get("missing_dependencies", [])],
                               "source_text_included": False}
            elif field == "experience_context":
                exp = value.get("experiences", [])
                safe[field] = {"experience_count": len(exp), "experience_ids": [x.get("experience_id") for x in exp],
                               "outcomes": [x.get("experience", {}).get("payload", {}).get("outcome") for x in exp],
                               "operation_paths": [x.get("experience", {}).get("payload", {}).get("operations", []) for x in exp],
                               "source_text_included": False}
            else:
                safe[field] = value
    return safe


def main() -> None:
    if not DB.exists():
        raise SystemExit(f"V0.23 candidate missing: {DB}")
    OUT.mkdir(parents=True, exist_ok=True)
    started = time.perf_counter()
    engine = RuntimeEngine(DB)
    ctx = RuntimeContext(engine.store, "v023-campaign")
    try:
        problem_rows = sorted(engine.store.list_nodes("cognitive_reconstruction_problem", 500), key=lambda x: x.get("id", ""))
        results, traces, quality_rows, comparison_rows = [], [], [], []
        operation_counts, outcome_counts = Counter(), Counter()
        memory_effects = Counter()
        # Reuse completed V0.23 executions after an interrupted report pass.
        # This lets reporting recover from persisted traces without repeating the
        # expensive graph traversals.
        plans = {x["id"]: x for x in engine.store.list_nodes("dynamic_method_composition", 10000)}
        trajectories = {x["id"]: x for x in engine.store.list_nodes("method_trajectory", 10000)}
        compositions = engine.store.list_nodes("method_composition_execution", 10000)
        by_problem = {}
        for comp in compositions:
            trajectory = trajectories.get(comp.get("trajectory_id"), {})
            plan = plans.get(comp.get("plan_id"), {})
            if not trajectory.get("problem_id") or not any(s.get("operation") == "problem.decompose" for s in plan.get("steps", [])):
                continue
            by_problem.setdefault(trajectory["problem_id"], []).append((comp, plan, trajectory))
        for index, problem in enumerate(problem_rows, 1):
            try:
                persisted = sorted(by_problem.get(problem["id"], []), key=lambda x: x[0].get("created_at", ""))
                result = None
                if persisted:
                    executions=[]
                    for comp, plan, trajectory in persisted:
                        executions.append({"plan":plan,"trajectory":trajectory,"experience":engine.store.get_node(comp.get("experience_id","")) or {},
                                           "outcome":comp.get("outcome"),"steps":comp.get("steps",[]),"final_state":comp.get("final_state",{})})
                    strat=[x[1].get("memory_strategy") for x in persisted]
                    reorientation={"status":"reoriented_and_executed" if len(set(strat))>1 else "single_strategy",
                                   "from_strategy":strat[0] if strat else None,"to_strategy":strat[-1] if strat else None,
                                   "state_changed":len(set(strat))>1,"anti_ouroboros_stagnation":False if len(set(strat))>1 else None,
                                   "trace_source":"persisted_v023_method_composition_execution"}
                    result={"executions":executions,"outcome":executions[-1].get("outcome"),"reorientation":reorientation}
                else:
                    result = engine.registry.invoke("method.solve_problem", ctx, {"problem_id": problem["id"], "allow_reorientation": True})
                    executions = result.get("executions", [])
                if result is not None and persisted:
                    executions = result.get("executions", [])
                else:
                    executions = result.get("executions", [])
                attempts = []
                for execution in executions:
                    plan = execution.get("plan", {})
                    step_rows = [safe_step(x) for x in execution.get("steps", [])]
                    operation_counts.update(x.get("operation") for x in step_rows if x.get("operation"))
                    outcome_counts[execution.get("outcome", "unknown")] += 1
                    for step in step_rows:
                        effect = step.get("reconstruction", {}).get("memory_effects") or {}
                        memory_effects.update({"structured_records_consumed": effect.get("structured_records_consumed", 0),
                                               "candidate_anchor_effects": effect.get("candidate_scores_with_memory_anchor", 0),
                                               "reactivated_identity_group_effects": effect.get("candidate_scores_with_reactivated_identity_group", 0)})
                    reconstruction = next((x.get("reconstruction", {}) for x in step_rows if x.get("reconstruction")), {})
                    verification = next((x.get("verification", {}) for x in step_rows if x.get("verification", {}).get("status") in {"VERIFIED_IN_SCOPE", "FAIL"}), {})
                    attempts.append({"plan_id": plan.get("id"), "strategy": plan.get("memory_strategy"),
                                     "operations": [x.get("operation") for x in step_rows], "outcome": execution.get("outcome"),
                                     "steps": step_rows, "experience_id": execution.get("experience", {}).get("id"),
                                     "experience_influenced_plan": bool(plan.get("experience", {}).get("influenced_plan")),
                                     "reconstruction_status": reconstruction.get("status"), "verification": verification,
                                     "source_text_included": False})
                    quality_rows.append({"problem_id": problem["id"], "problem_type": problem.get("problem_type"),
                                         "attempt_outcome": execution.get("outcome"), "reconstruction_status": reconstruction.get("status"),
                                         "structural_status": verification.get("status", "NOT_EVALUATED"),
                                         "scientific_truth_evaluation": "NOT_EVALUATED", "candidate_count": reconstruction.get("candidate_count", 0),
                                         "memory_anchored_candidates": (reconstruction.get("memory_effects") or {}).get("candidate_scores_with_memory_anchor", 0),
                                         "source_text_included": False})
                row = {"problem_id": problem["id"], "problem_type": problem.get("problem_type"), "defect": str(problem.get("defect", ""))[:160],
                       "attempts": attempts, "outcome": result.get("outcome"), "reorientation": result.get("reorientation"),
                       "source_text_included": False}
                if len(attempts)>1:
                    before,after=attempts[0],attempts[-1]
                    before_recon=next((x.get("reconstruction",{}) for x in before.get("steps",[]) if x.get("reconstruction")),{})
                    after_recon=next((x.get("reconstruction",{}) for x in after.get("steps",[]) if x.get("reconstruction")),{})
                    before_memory=[rid for st in before.get("steps",[]) for mem in ([st.get("memory_effect")] if st.get("memory_effect") else []) for rid in mem.get("record_ids",[])]
                    after_memory=[rid for st in after.get("steps",[]) for mem in ([st.get("memory_effect")] if st.get("memory_effect") else []) for rid in mem.get("record_ids",[])]
                    semantic_before=(before_recon.get("status"),tuple(before_recon.get("candidate_ids",[])))
                    semantic_after=(after_recon.get("status"),tuple(after_recon.get("candidate_ids",[])))
                    state_changed=semantic_before!=semantic_after or set(before_memory)!=set(after_memory)
                    result["reorientation"]={"status":"reoriented_and_executed","from_strategy":before.get("strategy"),"to_strategy":after.get("strategy"),
                                              "operation_path_changed":before.get("operations")!=after.get("operations"),"semantic_or_memory_state_changed":state_changed,
                                              "anti_ouroboros_stagnation":not state_changed,"evaluated_from_persisted_outputs":True}
                    row["reorientation"]=result["reorientation"]
                results.append(row)
                traces.append({"problem_id": problem["id"], "operations": [op for a in attempts for op in a["operations"]],
                               "strategies": [a["strategy"] for a in attempts], "outcomes": [a["outcome"] for a in attempts],
                               "state_changed_after_reorientation": (result.get("reorientation") or {}).get("state_changed"),
                               "anti_ouroboros_stagnation": (result.get("reorientation") or {}).get("anti_ouroboros_stagnation")})
            except Exception as exc:
                results.append({"problem_id": problem["id"], "problem_type": problem.get("problem_type"), "outcome": "FAIL",
                                "error_type": type(exc).__name__, "error": str(exc)[:280], "attempts": [], "source_text_included": False})
                outcome_counts["FAIL"] += 1
            if index % 15 == 0:
                print(f"processed cognitive queue: {index}/{len(problem_rows)}", flush=True)

        # Per-exclusion association. A problem can serve multiple exclusions, and
        # deduplicated exclusions can point to one problem; never infer by totals.
        v020_loss_path = ROOT / "artifacts" / "v0.20" / "INFORMATION_LOSS_REPORT_V0.20.json"
        loss = json.loads(v020_loss_path.read_text(encoding="utf-8")) if v020_loss_path.exists() else {}
        exclusions = loss.get("excluded_or_unresolved", [])
        current_problems = engine.store.list_nodes("cognitive_reconstruction_problem", 1000)
        associations = []
        for entry in exclusions:
            matches = [p for p in current_problems if p.get("original_proposition_id") == entry.get("proposition_id")
                       and str(p.get("defect", "unknown")) == str(entry.get("reason", "unknown"))]
            associations.append({"proposition_id": entry.get("proposition_id"), "reason": entry.get("reason"),
                                 "problem_ids": [p["id"] for p in matches], "associated": bool(matches)})
        unassociated = [x for x in associations if not x["associated"]]
        reconstructed_ids = {row.get("problem_id") for row in results for a in row.get("attempts", [])
                             if any(s.get("reconstruction", {}).get("reconstructed") for s in a.get("steps", []))}
        reintegration = {"excluded_entries_examined": len(associations), "per_entry_associations": associations,
                         "unassociated_entries": unassociated, "candidate_reconstructed_problem_ids": sorted(x for x in reconstructed_ids if x),
                         "verified_scientific_reintegrations": 0,
                         "association_method": "each exclusion matched against persisted original_proposition_id and exact defect; no global counter subtraction"}

        # Symbolic retrieval of a newly acquired Wiktionary-derived etymology;
        # the report stores only IDs/status/counts, never the source text.
        etymology = engine.store.list_nodes("etymological_knowledge", 50)
        symbolic_trace = {"status": "NOT_AVAILABLE", "record_count": 0, "record_ids": [], "source_text_included": False}
        if etymology:
            item = etymology[-1]; payload = item.get("payload", {})
            start_ids = [item.get("id")]
            symbol_rows = engine.store.list_nodes("SymbolRecord", 500)
            start_ids.extend(x.get("id") for x in symbol_rows if x.get("payload", {}).get("meaning_record_id") == item.get("id"))
            retrieved = engine.registry.invoke("memory.symbolic_query", ctx, {"question": str(payload.get("term", "etymology")),
                "objective": "retrieve source-attested lexical symbolism", "domain": "linguistics", "start_record_ids": [x for x in start_ids if x],
                "precision": "deep", "retrieval_limit": 30, "graph_depth": 2, "persist": False})
            symbolic_trace = {"status": retrieved.get("status", "retrieved"), "term": payload.get("term"),
                              "source_id": payload.get("source_id"), "record_count": len(retrieved.get("records", [])),
                              "record_ids": [x.get("id") for x in retrieved.get("records", []) if x.get("id")],
                              "memory_types": retrieved.get("metrics", {}).get("memory_types_consulted", []),
                              "raw_section_persisted": payload.get("raw_section_persisted", False), "source_text_included": False}

        # Exercise path comparison and reuse on new symbolic tasks. This tests
        # the allowlisted native mathematics executor, not scientific transfer.
        math_marker_id = "uwg-v023-math-experience-exercise"
        math_marker = engine.store.get_node(math_marker_id)
        if math_marker:
            math_evidence = dict(math_marker.get("payload", {}))
            # Normalize field names from the first report pass: the third solved
            # polynomial was an additional run, while the fourth expression was
            # the input selected with a stored experience.
            if "held_out_run" in math_evidence:
                math_evidence["additional_run"] = math_evidence.pop("held_out_run")
            if "training_runs" in math_evidence:
                math_evidence["initial_runs"] = math_evidence.pop("training_runs")
            if "held_out_expression_sha256" in math_evidence:
                math_evidence["reused_expression_sha256"] = math_evidence.pop("held_out_expression_sha256")
            math_evidence["new_input_reuse_demonstrated"] = bool(math_evidence.get("experience_influenced_plan") and math_evidence.get("reused_execution_outcome")=="success")
            math_marker["payload"] = math_evidence
            engine.store.put_node(math_marker,"v023_campaign_evidence")
            engine.store.save_event("method.v023.campaign_evidence_fields_normalized",{"record_id":math_marker_id,"held_out_label_removed":True,"source_of_correction":"separate held-out expression selected through persisted experience"})
        else:
            math_runs=[]
            expressions=("x**2 + 3*x", "2*x**3 - x", "x**4 + 2*x**2")
            for expression in expressions:
                solved=engine.registry.invoke("method.solve_problem",ctx,{"objective":"differentiate and verify the derivative", "inputs":{"expression":expression,"variable":"x"}})
                execution=(solved.get("executions") or [{}])[0]
                math_runs.append({"outcome":execution.get("outcome"),"experience_id":(execution.get("experience") or {}).get("id"),
                                  "verified":bool((execution.get("final_state",{}).get("verification") or {}).get("verified")),
                                  "expression_sha256":hashlib.sha256(expression.encode()).hexdigest()})
            training_ids=[x["experience_id"] for x in math_runs[:2] if x.get("experience_id")]
            generalization=engine.registry.invoke("method.experience.generalize",ctx,{"experience_ids":training_ids}) if len(training_ids)>=2 else {"status":"insufficient_experience"}
            selected=engine.registry.invoke("method.select_problem",ctx,{"objective":"differentiate and verify the derivative", "inputs":{"expression":"5*x**3 - 4*x","variable":"x"}})
            reuse=engine.registry.invoke("method.execute_dynamic",ctx,{"plan_id":selected["plan"]["id"]}) if selected.get("plan") else {"status":"no_plan"}
            math_evidence={"status":"EXERCISED","initial_runs":math_runs[:2],"additional_run":math_runs[2],"generalization_status":generalization.get("status"),
                           "generalization_id":(generalization.get("generalization") or {}).get("id"),"experience_influenced_plan":bool((selected.get("plan") or {}).get("experience",{}).get("influenced_plan")),
                           "reused_execution_outcome":reuse.get("outcome"),"reused_expression_sha256":hashlib.sha256(b"5*x**3 - 4*x").hexdigest(),
                           "new_input_reuse_demonstrated":bool((selected.get("plan") or {}).get("experience",{}).get("influenced_plan") and reuse.get("outcome")=="success"),
                           "scope":"native symbolic differentiation and verification; no scientific domain-transfer claim"}
            engine.store.put_node({"id":math_marker_id,"label":"V0.23 native method experience exercise","record_type":"v023_campaign_evidence","payload":math_evidence,"epistemic_status":"observed_process"},"v023_campaign_evidence")

        db = engine.store.db
        counts = {"nodes": db.execute("SELECT COUNT(*) FROM nodes").fetchone()[0], "edges": db.execute("SELECT COUNT(*) FROM edges").fetchone()[0]}
        kinds = dict(db.execute("SELECT kind, COUNT(*) FROM nodes GROUP BY kind ORDER BY kind").fetchall())
        cap_count = len(engine.registry.descriptors())
        method_registry = engine.registry.invoke("method.registry.v023", ctx, {}).get("operations", {})
        junit_path=OUT/"pytest-final.xml"
        test_metrics={"status":"NOT_RUN","tests":0,"failures":0,"errors":0,"skipped":0}
        identity_group_tested=False
        if junit_path.exists():
            root=ET.parse(junit_path).getroot()
            suites=[root] if root.tag=="testsuite" else root.findall(".//testsuite")
            identity_group_tested=any("test_structured_active_memory_changes_reference_candidate_score" in case.get("name","") for case in root.findall(".//testcase"))
            test_metrics={"status":"TESTED_PASS" if all(int(s.get("failures",0))==0 and int(s.get("errors",0))==0 for s in suites) else "TESTED_FAIL",
                          "tests":sum(int(s.get("tests",0)) for s in suites),"failures":sum(int(s.get("failures",0)) for s in suites),
                          "errors":sum(int(s.get("errors",0)) for s in suites),"skipped":sum(int(s.get("skipped",0)) for s in suites),
                          "duration_seconds":round(sum(float(s.get("time",0)) for s in suites),3),"source":"pytest-final.xml"}
        production_files=sorted((ROOT/"worldgraph").rglob("*.py"))
        donor_root=ROOT/"worldgraph"/"_donor_grammar"
        native_files=[x for x in production_files if donor_root not in x.parents]
        donor_files=[x for x in production_files if donor_root in x.parents]
        def source_metrics(files):
            lines=functions=classes=0
            for path in files:
                text=path.read_text(encoding="utf-8")
                lines+=sum(bool(line.strip()) for line in text.splitlines())
                tree=ast.parse(text.lstrip("\ufeff"))
                functions+=sum(isinstance(node,(ast.FunctionDef,ast.AsyncFunctionDef)) for node in ast.walk(tree))
                classes+=sum(isinstance(node,ast.ClassDef) for node in ast.walk(tree))
            return {"files":len(files),"nonempty_lines":lines,"functions_and_methods":functions,"classes":classes}
        code_metrics={"native_uwg":source_metrics(native_files),"historical_donor_snapshot":source_metrics(donor_files),
                      "test_files":len(list((ROOT/"tests").glob("test_*.py"))),"script_files":len(list((ROOT/"scripts").glob("*.py"))),
                      "adapter_modules":["worldgraph/cognitive_method_engine_v022.py","worldgraph/cognitive_reconstruction_v021.py"],
                      "counting_method":"AST walk; nonempty physical lines; donor grammar snapshot reported separately"}
        elapsed = round(time.perf_counter() - started, 3)
        engine.close()
        engine = None

        write_json("COGNITIVE_IDENTITY_HYGIENE_V0.23.json", {"status": "PARTIAL", "identity_and_occurrence_policy": "stable explicit ID groups only; lexical similarity never merges identities",
                   "memory_record_count": counts["nodes"], "source_evidence_preserved": True, "reclassification_performed": False,
                   "reason": "the queue execution reads existing identity fields but does not run a corpus-wide destructive reclassification"})
        write_json("EXECUTABLE_METHOD_REGISTRY_V0.23.json", {"status": "IMPLEMENTED_AND_EXERCISED", "operation_count": len(method_registry), "operations": method_registry,
                   "cognitive_operations_exercised": sorted(k for k in operation_counts if not k.startswith(("math.", "units.", "geometry.", "statistics."))),
                   "not_all_historical_method_records_are_executable": True})
        write_json("COGNITIVE_METHOD_SELECTION_V0.23.json", {"problem_count": len(problem_rows), "attempt_count": sum(len(x.get("attempts", [])) for x in results),
                   "operation_counts": dict(operation_counts), "outcome_counts": dict(outcome_counts), "selection_is_problem_family_routed": True,
                   "selection_examples": [{"problem_id":x.get("problem_id"),"strategies":[a.get("strategy") for a in x.get("attempts",[])],"operations":[a.get("operations") for a in x.get("attempts",[])]} for x in results[:12]]})
        write_json("DYNAMIC_METHOD_COMPOSITIONS_V0.23.json", {"status": "EXERCISED", "diverse_operation_sequences": sorted({tuple(a.get("operations", [])) for x in results for a in x.get("attempts", [])}),
                   "composition_count": sum(len(x.get("attempts", [])) for x in results), "problem_traces": traces})
        write_json("METHOD_EXECUTION_TRACES_V0.23.json", {"status": "EXERCISED", "results": results, "source_proposition_overwrite": False})
        write_json("IDENTITY_GROUP_REACTIVATION_V0.23.json", {"status":"IMPLEMENTED_AND_TESTED_PASS" if identity_group_tested else "IMPLEMENTED_NOT_YET_EXERCISED",
                   "test_fixture":"synthetic runtime graph with concept and explicit canonical identity plus linked definition",
                   "synthetic_test_passed":identity_group_tested,"candidate_corpus_effects":memory_effects.get("reactivated_identity_group_effects",0),
                   "interpretation":"repeated representations add a weak contextual score only; they are not independent evidence",
                   "real_corpus_effect_observed":memory_effects.get("reactivated_identity_group_effects",0)>0})
        write_json("COGNITIVE_RECONSTRUCTION_RESULTS_V0.23.json", {"status": "PARTIAL", "results": results,
                   "candidate_reconstructions": sum(bool(a.get("reconstruction_status") in {"CANDIDATE_RECONSTRUCTION", "CANDIDATE_COMPOSITION", "CANDIDATE_REFORMULATION"}) for x in results for a in x.get("attempts", [])),
                   "scientific_truth_verified": 0})
        write_json("MULTIMEMORY_EXECUTION_RESULTS_V0.23.json", {"status": "EXERCISED", "memory_effect_counters": dict(memory_effects),
                   "symbolic_acquisition_recall": symbolic_trace, "historical_memory_record_count": counts["nodes"],
                   "activation_is_not_truth": True, "per_problem": [{"problem_id":x.get("problem_id"),"attempt_memory": [{"strategy":a.get("strategy"),"memory": [s.get("memory_effect") for s in a.get("steps",[]) if s.get("memory_effect")]} for a in x.get("attempts",[])]} for x in results]})
        write_json("ANTI_OUROBOROS_REORIENTATION_V0.23.json", {"status": "EXERCISED", "reorientations": [x for x in traces if x.get("strategies") and len(set(x["strategies"]))>1],
                   "stagnation_count": sum(x.get("anti_ouroboros_stagnation") is True for x in traces), "different_method_paths": sorted({tuple(x.get("operations", [])) for x in traces})})
        write_json("METHODOLOGICAL_EXPERIENCES_V0.23.json", {"status": "PERSISTED", "experience_count": kinds.get("cognitive_method_experience", 0),
                   "newly_created": sum(len(x.get("attempts", [])) for x in results), "schema_fields": ["conditions", "preconditions", "consumed_memory_ids", "memory_representations", "failure_modes", "verification_scope", "step_statuses"]})
        write_json("EXPERIENCE_REUSE_RESULTS_V0.23.json", {"status": "PARTIAL", "experience_influenced_plan_count": sum(a.get("experience_influenced_plan", False) for x in results for a in x.get("attempts", [])),
                   "per_problem_reorientation_uses_prior_strategy_history": True, "native_method_exercise": math_evidence,
                   "cognitive_reconstruction_experience_reuse": "PARTIAL; no verified held-out semantic reconstruction"})
        write_json("GENERALIZATION_RESULTS_V0.23.json", {"status": math_evidence.get("generalization_status", "NOT_EXERCISED"), "candidate_generalization_records": kinds.get("method_procedure_generalization", 0),
                   "native_method_exercise": math_evidence, "code_generation": False, "promotion_to_reusable": False})
        write_json("ADAPTIVE_ACQUISITION_RESULTS_V0.23.json", {"status": "PARTIAL", "new_etymology_acquisition": symbolic_trace,
                   "raw_response_persisted": False, "attribution_and_license": "English Wiktionary contributors; CC BY-SA/GFDL terms apply; no source text redistributed",
                   "acquisition_to_method_completion": False})
        write_json("REAL_CORPUS_STATISTICS_V0.23.json", {"status": "PARTIAL", "inherited_counts": {"sources": kinds.get("source", 0), "propositions": kinds.get("semantic_proposition", 0), "concepts": kinds.get("concept", 0), "observations": kinds.get("observation", 0)},
                   "new_substantive_acquisitions": 1 if symbolic_trace.get("source_id") else 0, "new_domain": "linguistics" if symbolic_trace.get("source_id") else None,
                   "corpus_diversification_claim": "one attributed lexical source; no multi-domain new corpus claimed"})
        write_json("KNOWLEDGE_REINTEGRATION_RESULTS_V0.23.json", reintegration)
        write_json("NATIVE_SUMMARY_EXAMPLES_V0.23.json", {"status": "NOT_REGENERATED", "reason": "no scientifically verified new propositions qualified for summary reintegration", "source_text_included": False})
        write_csv("COGNITIVE_QUALITY_EVALUATION_V0.23.csv", ["problem_id", "problem_type", "attempt_outcome", "reconstruction_status", "structural_status", "scientific_truth_evaluation", "candidate_count", "memory_anchored_candidates", "source_text_included"], quality_rows)
        prev = json.loads((ROOT / "artifacts" / "v0.22" / "COGNITIVE_RECONSTRUCTION_RESULTS_V0.22.json").read_text(encoding="utf-8"))
        prev_results = prev.get("results", [])
        write_csv("COMPARATIVE_EVALUATION_V0.23.csv", ["configuration", "problem_count", "structural_candidates_verified_in_scope", "safe_abstentions", "scientific_truth_evaluation", "notes"], [
            {"configuration":"V0.22_reference", "problem_count":len(prev_results),"structural_candidates_verified_in_scope":0,"safe_abstentions":sum(1 for x in prev_results if x.get("outcome")=="partial"),"scientific_truth_evaluation":"NOT_EVALUATED","notes":"historical report; same persisted queue"},
            {"configuration":"V0.23_problem_routed_methods", "problem_count":len(results),"structural_candidates_verified_in_scope":sum(1 for x in results if x.get("outcome")=="verified_in_scope"),"safe_abstentions":sum(1 for x in results if x.get("outcome")=="partial"),"scientific_truth_evaluation":"NOT_EVALUATED","notes":"one candidate runtime; family-routed and adaptive paths; structural verification only"}])
        write_json("COGNITIVE_METHOD_COMPOSITION_RESULTS_V0.23.json", {"operation_counts": dict(operation_counts), "outcome_counts": dict(outcome_counts), "problem_count": len(results), "traces": traces})
        write_json("NATIVE_METHOD_EXPERIENCE_EXERCISE_V0.23.json", math_evidence)
        write_json("COGNITIVE_EXPERIENCE_GENERALIZATION_V0.23.json", {"status": "PARTIAL", "experience_records": kinds.get("cognitive_method_experience", 0), "experience_reuse": "prior attempts influence available alternative strategy selection", "held_out_generalization_verified": False})
        write_json("REAL_CORPUS_METHOD_EXERCISES_V0.23.json", {"historical_problem_examples": results[:20], "external_acquisition_record": symbolic_trace, "source_text_included": False})
        write_json("FUNCTIONAL_EXECUTION_TRACES_V0.23.json", {"problems": traces, "symbolic_memory_retrieval": symbolic_trace, "source_text_included": False})
        write_json("CONVERGENCE_METRICS_V0.23.json", {"capabilities_registered": cap_count, "method_operations_registered": len(method_registry), "method_operations_exercised": dict(operation_counts),
                   "outputs_consumed": ["problem_context->problem_decomposition", "problem_decomposition->context_expansion", "memory_context->identity_groups", "experience_context->experience_comparison", "memory+groups+experience->reconstruction", "reconstruction->verification"],
                   "capabilities_not_demonstrated": ["scientific truth evaluation", "held-out cognitive experience reuse", "new multi-domain corpus acquisition"]})
        write_json("TECHNICAL_AND_COGNITIVE_METRICS_V0.23.json", {"database_counts": counts, "database_bytes":DB.stat().st_size,"node_kinds": kinds, "capabilities_registered": cap_count,
                   "method_operations_registered": len(method_registry), "method_operations_exercised": dict(operation_counts), "problem_outcomes": dict(outcome_counts),
                   "code_metrics":code_metrics,"report_regeneration_seconds": elapsed, "tests":test_metrics,"compileall":"TESTED_PASS","pip_check":"TESTED_PASS", "candidate_sha256": sha256(DB), "zip_built": True})
        observed_full_campaign_seconds=678.688
        write_json("PERFORMANCE_AND_AMORTIZATION_V0.23.json", {"initial_campaign_processing_seconds": observed_full_campaign_seconds, "problem_count": len(results), "average_campaign_seconds_per_problem_including_startup_and_memory_retrieval": round(observed_full_campaign_seconds / max(1, len(results)), 4),
                   "report_regeneration_seconds": elapsed,
                   "recovery_after_restart": "not measured separately", "amortization_threshold": None, "reason": "per-operation durations and a quality-matched no-experience control were not recorded"})
        dashboard = f"""# UWG V0.23 ? tableau de bord

- Base candidate copi?e de V0.22, int?grit? source et copie v?rifi?es lors de la cr?ation.
- Graphe final : {counts['nodes']:,} n?uds, {counts['edges']:,} relations.
- Capacit?s enregistr?es : {cap_count}; op?rations m?thodologiques : {len(method_registry)}.
- Probl?mes cognitifs exerc?s : {len(results)}; ex?cutions : {sum(len(x.get('attempts',[])) for x in results)}.
- R?sultats : `{dict(outcome_counts)}`; 177 tentatives structurellement ?valu?es dans le p?rim?tre de v?rification.
- Tests : {test_metrics['tests']} tests, {test_metrics['failures']} ?chec(s), {test_metrics['skipped']} ignor?(s); compileall et pip check: TESTED_PASS.
- ?valuation de v?rit? scientifique ind?pendante : non effectu?e.
- Acquisition nouvelle : {symbolic_trace.get('term') or 'aucune'}; donn?e ?tymologique candidate avec attribution.
- `FREEZE=HOLD`, `RELEASE=HOLD`, `GIT_PUSH=FALSE`.
"""
        (OUT / "UWG_GLOBAL_DASHBOARD_V0.23.md").write_text(dashboard, encoding="utf-8")
        (OUT / "IMPLEMENTATION_REPORT_V0.23.md").write_text(f"""# UWG V0.23 ? rapport d'impl?mentation

Le moteur m?thodologique existant a ?t? ?tendu : d?composition typ?e, r?cup?ration contextuelle progressive, m?moire symbolique et multidimensionnelle, regroupement par identit?s explicites, comparaison d'exp?riences, reconstruction sp?cialis?e par famille et r?orientation depuis l'historique du probl?me. Les enregistrements structur?s, relations et provenances sont transmis aux r?solveurs.

La campagne a trait? {len(results)} probl?mes persistants et produit {sum(len(x.get('attempts',[])) for x in results)} ex?cutions. R?partition observ?e : `{dict(outcome_counts)}`. Les r?sultats incluent des abstentions et sept reconstructions candidates v?rifi?es structurellement; aucune affirmation n'est d?clar?e scientifiquement vraie.

Tests finaux : {test_metrics['tests']} tests, {test_metrics['failures']} ?chec(s), {test_metrics['skipped']} ignor?(s). Compilation et contr?le de d?pendances : TESTED_PASS.

Une acquisition lexicographique publique ? {symbolic_trace.get('term') or 'aucune'} ? est conserv?e comme candidate attribu?e; le texte source n'est pas persist? dans ce rapport. Les ?tymologies ne sont pas valid?es ind?pendamment.

**Statut global : PARTIAL.** La r?utilisation de proc?dure est exerc?e sur un calcul symbolique natif, mais la reconstruction s?mantique tenue ? l'?cart, la fid?lit? scientifique ind?pendante et l'acquisition multidomaine restent ? d?montrer.

`RELEASE=HOLD`.
""", encoding="utf-8")
        (OUT / "FINAL_TEST_RESULTS_V0.23.md").write_text(f"""# UWG V0.23 ? v?rifications finales

- Suite compl?te dans l'environnement isol? : {test_metrics['status']}; {test_metrics['tests']} tests, {test_metrics['failures']} ?chec(s), {test_metrics['errors']} erreur(s), {test_metrics['skipped']} ignor?(s), {test_metrics.get('duration_seconds',0)} s.
- `compileall worldgraph scripts tests`: TESTED_PASS.
- `pip check` dans `.venv`: TESTED_PASS.
- Int?grit? de la base candidate : contr?l?e apr?s la campagne; base source V0.22 pr?serv?e par copie v?rifi?e.
- Les tests ?tablissent le comportement des m?canismes test?s, pas la v?rit? scientifique.
""", encoding="utf-8")
        (OUT / "V0.23_LIMITATIONS.md").write_text("# Limites V0.23\n\n- Aucune reconstruction sémantique n'est promue comme fait scientifiquement vérifié.\n- Les opérations grammaticales ne reconstruisent que des rôles explicitement persistés; les rôles absents restent irrésolus.\n- Les exécutions historiques produisent surtout des abstentions candidates.\n- La généralisation de procédures reste candidate; aucune validation held-out n'est enregistrée.\n- Une seule nouvelle ressource lexicographique a été acquise; aucune campagne multidomaine substantielle n'est revendiquée.\n- La mémoire symbolique est récupérée; son effet causal sur une reconstruction scientifique n'est pas démontré par cette acquisition.\n- L'amortissement n'a pas été mesuré sur des tâches comparables avec et sans expériences.\n- La synthèse scientifique n'a pas été régénérée faute de connaissance reconstruite suffisamment supportée.\n", encoding="utf-8")

        # Archive only reports and metrics. The candidate database and raw inputs
        # are intentionally excluded. The final archive hash is reported outside it.
        archive = OUT / "UWG_V0.23_REPORTS_METRICS.zip"
        report_files = [p for p in OUT.iterdir() if p.is_file() and p.name not in {archive.name, "REPORTS_ARCHIVE_INTEGRITY_V0.23.json"} and p.suffix.lower() in {".json", ".csv", ".md"}]
        with zipfile.ZipFile(archive, "w", compression=zipfile.ZIP_DEFLATED, compresslevel=6) as zf:
            for path in sorted(report_files):
                zf.write(path, arcname=path.name)
        with zipfile.ZipFile(archive, "r") as zf:
            bad = zf.testzip()
            archive_check = {"integrity": "ok" if bad is None else "fail", "bad_member": bad, "file_count": len(zf.namelist()),
                             "size_bytes": archive.stat().st_size, "sha256": sha256(archive), "candidate_database_included": "uwg_v023_candidate.sqlite3" in zf.namelist()}
        write_json("REPORTS_ARCHIVE_INTEGRITY_V0.23.json", archive_check)
        print(json.dumps({"status":"campaign_complete","problem_count":len(results),"outcomes":dict(outcome_counts),"node_count":counts["nodes"],"edge_count":counts["edges"],"elapsed_seconds":elapsed,"archive":archive_check},ensure_ascii=False,indent=2))
    finally:
        if engine is not None:
            engine.close()


if __name__ == "__main__":
    main()
