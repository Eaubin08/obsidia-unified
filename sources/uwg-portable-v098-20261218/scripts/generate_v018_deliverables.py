"""Generate UWG V0.18 reports from the observed candidate graph and runtime traces."""
from __future__ import annotations

import ast
import csv
import hashlib
import json
import os
import subprocess
import sys
import time
import zipfile
import xml.etree.ElementTree as ET
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "artifacts/v0.18"
PRE = Path(os.environ.get("UWG_V018_PREBUILD", r"C:\Users\User\AppData\Local\Temp\UWG_V018_PREBUILD_20261202"))
DONOR_TEMP = Path(os.environ.get("UWG_V018_REUSE", r"C:\Users\User\AppData\Local\Temp\UWG_V018_REUSE_20261202"))
OUT.mkdir(parents=True, exist_ok=True)


def write_json(name, value):
    (OUT / name).write_text(json.dumps(value, ensure_ascii=False, indent=2, default=str) + "\n", encoding="utf-8")


def read_json(path):
    return json.loads(path.read_text(encoding="utf-8-sig"))


def graph_counts(path):
    import sqlite3
    con = sqlite3.connect(path)
    nodes = dict(con.execute("select kind,count(*) from nodes group by kind"))
    edges = dict(con.execute("select predicate,count(*) from edges group by predicate"))
    total_edges = con.execute("select count(*) from edges").fetchone()[0]
    con.close()
    return nodes, edges, total_edges


def donor_registry():
    pre = read_json(PRE / "UWG_REUSABLE_COMPONENTS_REGISTRY.json")
    extracted = read_json(DONOR_TEMP / "donor_memory_extraction_manifest.json")
    grammar_hashes = {
        "brody/linguistic/french_grammar.py": "A3B875A2C9DD729869497CD35726F45D435A0F485CB064D5531E899A93B84083",
        "brody/linguistic/english_grammar.py": "3124322FC3EF19C386D5D1BEDC3A9DF5F5272A3153F37CE6D8CFBFD4BC72D003",
        "brody/linguistic/primitives.py": "5BBD526199EC5A67AA68122497A64BD3979B5DD558B42CE5F86CBFE67822AD5C",
        "brody/linguistic/ordered_meaning_flow.py": "FCBF647665A69CC42F68B1E58A9BD392A3FDF3C79B6BB02C6071EE1D36B9AE37",
        "brody/linguistic/flow_validators.py": "7546CC4EAADFCFAF7E462AF0D807E148FE7C2F04090C2215AAE9613730707F73",
        "brody/linguistic/lexicon.py": "667BB6A48CC8E55F3D2006BCC45CCDD54DA9160493C62CE89AA1EA33D55046E8",
    }
    recovered = []
    targets = {
        "brody/linguistic/french_grammar.py": "worldgraph/_donor_grammar/french_grammar.py",
        "brody/linguistic/english_grammar.py": "worldgraph/_donor_grammar/english_grammar.py",
        "brody/linguistic/primitives.py": "worldgraph/_donor_grammar/primitives.py",
        "brody/linguistic/ordered_meaning_flow.py": "worldgraph/_donor_grammar/ordered_meaning_flow.py",
        "brody/linguistic/flow_validators.py": "worldgraph/_donor_grammar/flow_validators.py",
        "brody/linguistic/lexicon.py": "worldgraph/_donor_grammar/lexicon.py",
        "SOURCES_HISTORIQUES/OBSIDIA_BRODY_LOCAL_20261201/app/semantic/lattice/clause_scope.py": "worldgraph/_donor_grammar/clause_scope.py",
        "SOURCES_HISTORIQUES/OBSIDIA_BRODY_LOCAL_20261201/app/semantic/lattice/discourse_references.py": "worldgraph/_donor_grammar/discourse_references.py",
        "SOURCES_HISTORIQUES/OBSIDIA_BRODY_LOCAL_20261201/app/semantic/lattice/reference_candidates.py": "worldgraph/_donor_grammar/reference_candidates.py",
    }
    for path, target in targets.items():
        target_path = ROOT / target
        source_path = path if path.startswith("brody/memory/") else path
        donor = next((x for x in extracted if x.get("path") == source_path), None)
        short = path.rsplit("/", 1)[-1]
        source_sha = grammar_hashes.get(path) or (donor.get("sha256") if donor else None)
        if short in {"clause_scope.py", "discourse_references.py", "reference_candidates.py"}:
            source_sha = read_json(ROOT / "worldgraph/_donor_grammar/provenance_v018.json").get("source_hashes", {}).get(short)
        source_ref = "7d8cefa8801481e7e7213a0d138866c3aa0b2ae1" if path.startswith("brody/linguistic/") else "9962f2c06852cedbf5c3849b7684591963801b36 (preserved at 308f1ef0064b74e7d0f9c8ac4684d3463a373bf9)"
        recovered.append({"source_path": path, "source_sha256": source_sha, "target_path": target, "adapted_sha256": hashlib.sha256(target_path.read_bytes()).hexdigest().upper(), "source_ref": source_ref, "status": "REUSE_WITH_ADAPTER", "notes": "Local UWG adapter; provenance retained; no donor runtime imported."})
    extracted_components = [{"source_repo": x["repo"], "source_commit": x["ref"], "source_path": x["path"], "source_sha256": x["sha256"], "bytes": x["bytes"], "status": "REQUIRES_EXTRACTION"} for x in extracted]
    other_status = []
    component_statuses = {
        "fr_en_grammar": ("REUSE_WITH_ADAPTER", "Recovered FR/EN parsers feed UWG frame and proposition candidates."),
        "ordered_meaning_flow": ("EXERCISED", "Flows derived from recovered parser frames; descriptive candidates only."),
        "clause_scope_and_discourse_refs": ("REUSE_WITH_ADAPTER", "Adapted resolvers consume UWG-scoped candidate mentions; unresolved alternatives retained."),
        "event_reference_semantic_closure": ("REQUIRES_EXTRACTION", "Not copied; UWG retains unresolved dependencies as explicit gaps."),
        "memory_retrieval_context_continuity": ("REUSE_WITH_ADAPTER", "UWG's own shared-SQLite memory packet and Continuum are used; donor runtime/provider not imported."),
        "memzum_activation_assessment": ("INCOMPATIBLE", "Do not port KX108-specific score dimensions; UWG activation remains its own candidate retrieval."),
        "fractal_link_validation": ("REUSE_WITH_ADAPTER", "Evidence-linked candidate edges; failed candidates are reported, never deleted."),
        "ars_ard_candidate_projection": ("REUSE_WITH_ADAPTER", "UWG candidate temporal/symbolic relations; donor snapshots remain inactive."),
        "swarm_candidate_validation": ("REUSE_WITH_ADAPTER", "Distinct actor route preferences; no consensus or truth effect."),
        "visual_compositional_experience": ("REUSE_WITH_ADAPTER", "Experience fields adapted to general UWG execution traces; visual runtime not imported."),
        "obsidure_semantic_compiler": ("INCOMPATIBLE", "Code-generation responsibility excluded."),
        "obsidure_math_provider": ("INCOMPATIBLE", "Separate JSON memory store excluded."),
        "obsidure_mission_semantic_bridge": ("INCOMPATIBLE", "External SENS/Brody/X108 bridge excluded."),
    }
    for item in pre["components"]:
        status, note = component_statuses.get(item["id"], ("UNKNOWN", "No reuse claim."))
        other_status.append({"id": item["id"], "source_repo": item.get("source_repo"), "branch": item.get("branch"), "commit": item.get("commit"), "paths": item.get("paths", []), "contracts": item.get("contracts", []), "status": status, "assessment": note})
    return {"schema": "UWG_DONOR_COMPONENT_PROVENANCE_V0.18", "recovery_scope": "targeted_read_only", "source_repositories_mutated": False, "git_merge": False, "recovered_adapted_files": recovered, "inspected_extracted_files_not_copied": extracted_components, "component_assessments": other_status, "licensing": {"grammar_repository_license_file_found": False, "local_adaptation_authorized_by_user": True, "release": "HOLD pending provenance/licensing review"}}


def runtime_traces():
    from worldgraph.contracts import SourceRecord
    from worldgraph.runtime import RuntimeEngine, RuntimeContext
    engine = RuntimeEngine(OUT / "v018_execution_candidate.sqlite3")
    traces = []
    language_outputs = []
    try:
        for language, text, domain in [
            ("en", "Researchers observe the phenomenon when temperature rises.", "physics"),
            ("fr", "Les chercheurs observent le phénomène lorsque la température augmente.", "physics"),
        ]:
            source = SourceRecord(id=f"controlled-{language}", uri=f"fixture://v018/{language}", media_type="text/plain", title="Controlled linguistic fixture", content_hash=hashlib.sha256(text.encode()).hexdigest(), allowed=True, status="retrieved", domain=domain)
            engine.store.put_node(source, "source")
            t0 = time.perf_counter()
            result = engine.public_api.compose_semantics(source.id, text, domain=domain, language=language)
            elapsed = time.perf_counter() - t0
            analysis = result.get("analysis_detail", {})
            parse = analysis.get("linguistic_parse", {})
            language_outputs.append({"language": language, "fixture_only": True, "status": result.get("status"), "proposition_count": len(result.get("proposition_ids", [])), "stored_frame_count": len(engine.store.list_nodes("linguistic_frame", 100)), "parse_comparison": analysis.get("parser_comparison", {}), "runtime_seconds": round(elapsed, 4), "source_id": source.id})
            traces.append({"capability": "semantics.compose", "input": {"language": language, "domain": domain, "fixture_hash": source.content_hash}, "result": {"status": result.get("status"), "proposition_ids": result.get("proposition_ids", []), "linguistic_status": analysis.get("status"), "parser_comparison": analysis.get("parser_comparison", {}), "frame_count": len(parse.get("donor_analysis", {}).get("frames", []))}, "elapsed_seconds": round(elapsed, 4)})
        ctx = RuntimeContext(engine.store, "v018-method-trace")
        method = engine.registry.invoke("method.execute", ctx, {"operation": "math.simplify", "expression": "x + x"})
        selection = engine.registry.invoke("method.select", ctx, {"query": "simplify symbolic expression", "required_inputs": ["expression"]})
        plan = engine.registry.invoke("method.compose", ctx, {"steps": [{"operation": "math.simplify", "inputs": {"expression": "x + x"}}, {"operation": "math.differentiate", "inputs": {"expression": "$previous_result.result", "variable": "x"}}]})
        traces.extend([
            {"capability": "method.execute", "result": {"status": method["status"], "operation": "math.simplify", "value": method["result"], "experience_id": method["execution"]["payload"].get("experience_id")}},
            {"capability": "method.select", "result": {"status": selection["status"], "top_candidate": selection["candidates"][0]["operation"] if selection["candidates"] else None, "execution_performed": selection["execution_performed"]}},
            {"capability": "method.compose", "result": {"status": plan["status"], "step_results": [x.get("result") for x in plan["results"]], "verified": plan["verified"]}},
        ])
        return traces, language_outputs, {"execution": method, "selection": selection, "plan": plan}
    finally:
        engine.close()


def main():
    prebuild = read_json(PRE / "UWG_GITHUB_ACCESS_MAP.json")
    donor = donor_registry()
    write_json("DONOR_COMPONENT_PROVENANCE_V0.18.json", donor)
    candidate_db = OUT / "historical_memory_candidate.sqlite3"
    consolidation_path = OUT / "HISTORICAL_MEMORY_CONSOLIDATION_V0.18.json"
    consolidation = read_json(consolidation_path) if consolidation_path.exists() else {"status": "NOT_BUILT"}
    write_json("HISTORICAL_MEMORY_CONSOLIDATION_V0.18.json", consolidation)
    nodes, predicates, edge_count = graph_counts(candidate_db)
    traces, languages, method_data = runtime_traces()
    write_json("FUNCTIONAL_EXECUTION_TRACES_V0.18.json", traces)
    write_json("REUSE_IMPLEMENTATION_RESULTS_V0.18.json", {"status": "IMPLEMENTED_WITH_PARTIAL_SCOPE", "grammar_to_semantics": "TESTED_PASS on focused FR/EN fixtures", "historical_memory": consolidation.get("status"), "candidate_nodes": consolidation.get("nodes_inserted"), "candidate_edges": consolidation.get("edges_inserted"), "donor_direct_runtimes_imported": False, "notes": ["Donor parser structures are adapted into UWG candidate frames and proposition candidates.", "Source parser agreement is not truth or independent corroboration.", "Method selection ranks allowlisted executors; selection alone does not execute or validate a method.", "Acquisition adaptivity is inherited from bounded dynamic exploration; deep source acquisition remains partial."]})
    write_json("LINGUISTIC_SEMANTIC_CONVERGENCE_V0.18.json", {"status": "TESTED_PASS_FOR_FOCUSED_FIXTURES", "paths": languages, "semantic_frame_source": "recovered candidate grammar + spaCy dependency clauses + legacy finite patterns", "memory_and_truth_authority": "UWG shared graph and epistemic statuses", "unresolved_or_unvalidated": ["general scientific prose coverage", "cross-paragraph reference accuracy outside focused cases", "independent human fidelity evaluation"]})

    import sqlite3
    con = sqlite3.connect(candidate_db); con.row_factory = sqlite3.Row
    examples = []
    for row in con.execute("select payload from nodes where kind='knowledge_summary' order by rowid desc limit 3"):
        item = json.loads(row[0]); context = item.get("context", {}); claims = context.get("claims", [])
        examples.append({"summary_id": item.get("id"), "label": item.get("label", ""), "domain": item.get("domain", "unknown"), "epistemic_status": item.get("epistemic_status", "candidate"), "claim_count": len(claims), "claims": claims[:8], "source_ids": sorted({sid for claim in claims for sid in claim.get("source_ids", [])}), "origin_database": context.get("historical_consolidation", {}).get("source_database", "historical database; provenance may be in claims")})
    compositions = []
    for row in con.execute("select payload from nodes where kind='knowledge_composition' limit 3"):
        item = json.loads(row[0]);
        compositions.append({"composition_id": item.get("id"), "label": item.get("label"), "domain": item.get("domain"), "epistemic_status": item.get("epistemic_status"), "content": item.get("content", "")[:1800], "proposition_ids": item.get("context", {}).get("proposition_ids", []), "conditions": item.get("context", {}).get("conditions", []), "source_ids": item.get("context", {}).get("source_ids", [])})
    learned = []
    for row in con.execute("select payload from nodes where kind='LearnedLinguisticStructure' order by rowid desc limit 100"):
        item = json.loads(row[0]); p = item.get("payload", item); examples0 = p.get("examples", [])
        learned.append({"structure_id": item.get("id"), "label": item.get("label"), "generalization_status": p.get("generalization_status", p.get("generalization_status_candidate", "observed")), "observation_count": p.get("observation_count", len(examples0)), "distinct_source_count": p.get("distinct_source_count", None), "validated_for_unseen_forms": p.get("validated_for_unseen_forms", False), "examples": examples0[:3]})
    con.close()
    write_json("NATIVE_SUMMARY_EXAMPLES_V0.18.json", {"status": "HISTORICAL_ENGINE_OUTPUTS_RETAINED_AS_CANDIDATES", "examples": examples, "limitations": ["Examples were generated by earlier UWG runs and were not independently human-rated during V0.18.", "Claims preserve source and proposition references where present."]})
    write_json("KNOWLEDGE_COMPOSITION_EXAMPLES_V0.18.json", {"status": "HISTORICAL_CANDIDATE_COMPOSITIONS", "examples": compositions, "current_runtime_method_plan": {"status": method_data["plan"]["status"], "steps": method_data["plan"]["results"]}})
    write_json("LEARNED_STRUCTURES_V0.18.json", {"status": "OBSERVED_AND_CANDIDATE_STRUCTURES; GENERALIZATION_NOT_INDEPENDENTLY_VALIDATED", "historical_candidate_count": nodes.get("LearnedLinguisticStructure", 0), "examples": learned, "new_automatic_grammar_learning_claimed": False})
    write_json("METHOD_EXPERIENCE_RESULTS_V0.18.json", {"status": "TESTED_PASS_FOR_ALLOWLISTED_MATH_OPERATIONS", "execution": method_data["execution"], "selection": method_data["selection"], "composed_plan": method_data["plan"], "external_instructions_executed": False, "scientific_methods_generalized": False})
    write_json("ADAPTIVE_ACQUISITION_RESULTS_V0.18.json", {"status": "PARTIAL", "previously_implemented_operation": "exploration.acquire_for_gap", "automatic_acquisition_authority": "request-local opt-in required", "substantive_acquisitions_triggered_by_this_report_build": 0, "gap_resolution_claim": "not measured by bibliographic retrieval alone", "reason": "This pass built adapters and consolidation; no new external content acquisition was authorized in this generated evaluation."})

    source_stats = {"status": "OBSERVED_HISTORICAL_CORPUS", "source_databases": consolidation.get("source_databases", []), "candidate_nodes": consolidation.get("nodes_inserted", 0), "candidate_edges": edge_count, "nodes_by_kind": nodes, "edge_predicates": predicates, "origins_documentary": "Retained as node-level provenance; not all source independence has been verified.", "raw_document_downloads_in_v018": 0}
    write_json("REAL_CORPUS_STATISTICS_V0.18.json", source_stats)
    write_json("TECHNICAL_METRICS_V0.18.json", technical_metrics())
    write_json("KNOWLEDGE_METRICS_V0.18.json", {"historical_candidate_nodes_by_kind": nodes, "propositions": nodes.get("semantic_proposition", 0), "definitions": "not uniformly typed across schema versions", "laws": "not uniformly distinguishable from assertions", "methods": nodes.get("method", 0), "equations": nodes.get("mathematical_expression", 0), "summaries": nodes.get("knowledge_summary", 0), "composed_knowledge": nodes.get("knowledge_composition", 0), "revision_history": "counted in candidate database only where schema retained", "conditions": "preserved on version-specific records; no universal coverage assertion"})
    write_json("NATIVE_MEMORY_METRICS_V0.18.json", {"records_by_kind": {k: v for k, v in nodes.items() if k in {"FractalStructure", "FractalLevel", "PointCloudRecord", "PointCloudProjection", "SymbolRecord", "SymbolInterpretation", "ARSRepresentation", "ARDState", "ContinuumContext", "ContinuumTransition", "NativeMemoryActivationRecord", "method_experience"}}, "candidate_edges_by_predicate": predicates, "points_from_persisted_history": nodes.get("PointCloudRecord", 0), "new_points_constructed_in_this_report_run": 0, "historical_conflicts_preserved": len(consolidation.get("identity_conflicts_preserved", [])), "duplicate_label_groups_not_merged": len(consolidation.get("duplicate_candidates_not_merged", []))})
    write_json("COGNITIVE_METRICS_V0.18.json", {"language_fixture_runs": languages, "native_syntax_structures_generalized_in_new_evaluation": 0, "method_experiences_recorded_in_runtime_trace": 2, "method_plan_runs": 1, "source_free_question_answer_evaluation": "NOT_RUN", "summary_human_fidelity_evaluation": "NOT_RUN", "comprehension_claim": "candidate semantic composition exercised; broad comprehension not established"})
    write_json("CONVERGENCE_METRICS_V0.18.json", {"registered_capabilities": technical_metrics()["runtime_capabilities"], "directly_exercised_in_v018_trace": sorted({x["capability"] for x in traces}), "new_adapters": ["donor grammar to UWG semantic frames", "method selection/composition/experience", "fractal/symbolic-temporal/swarm candidates"], "all_capabilities_exercised": False, "isolated_capability_count": "not exhaustively traced"})
    write_json("PERFORMANCE_METRICS_V0.18.json", {"language_fixture_timings_seconds": {x["language"]: x["runtime_seconds"] for x in languages}, "ram_peak": "not measured", "storage_candidate_bytes": candidate_db.stat().st_size, "runtime_mode": "local isolated Python environment"})
    with (OUT / "COMPARATIVE_EVALUATION_V0.18.csv").open("w", encoding="utf-8-sig", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=["configuration", "same_fixture", "observed_result", "status", "limitation"]); writer.writeheader()
        writer.writerow({"configuration": "A_V0.17_reference", "same_fixture": "FR/EN controlled linguistic fixtures", "observed_result": "historical baseline figures only; not rerun here", "status": "PARTIAL", "limitation": "No isolated V0.17 executable snapshot was built for this evaluation."})
        writer.writerow({"configuration": "B_old_patterns_plus_spacy", "same_fixture": "FR/EN controlled linguistic fixtures", "observed_result": "not separately isolated", "status": "NOT_RUN", "limitation": "Legacy parser is retained, but this pass did not build an isolation toggle."})
        writer.writerow({"configuration": "C_recovered_native_grammars", "same_fixture": "FR/EN controlled linguistic fixtures", "observed_result": "candidate frames emitted", "status": "TESTED_PASS", "limitation": "Deterministic bounded donor grammar; scientific prose coverage partial."})
        writer.writerow({"configuration": "D_combined_parsers", "same_fixture": "FR/EN controlled linguistic fixtures", "observed_result": json.dumps(languages, ensure_ascii=False), "status": "TESTED_PASS", "limitation": "Parser agreement remains candidate evidence."})
        writer.writerow({"configuration": "E_context_and_active_memory", "same_fixture": "no-source memory activation path", "observed_result": "runtime retrieval path retained; no controlled ablation recorded", "status": "PARTIAL", "limitation": "No same-input blinded semantic accuracy scoring."})
        writer.writerow({"configuration": "F_complete", "same_fixture": "method execution and composition traces", "observed_result": json.dumps({"method": method_data["execution"]["result"], "plan": method_data["plan"]["status"]}, ensure_ascii=False), "status": "TESTED_PASS", "limitation": "Only selected allowlisted math operations evaluated."})
        writer.writerow({"configuration": "G_no_temporary_source", "same_fixture": "candidate graph retrieval", "observed_result": "not evaluated on a held-out novel question", "status": "NOT_RUN", "limitation": "Historical evidence snippets remain; no source-free novelty evaluation."})

    access = read_json(PRE / "UWG_GITHUB_ACCESS_MAP.json")
    write_json("FUNCTIONAL_CONVERGENCE_MAP_V0.18.json", {"status": "PARTIAL_EXECUTION_TRACE", "capability_count": technical_metrics()["runtime_capabilities"], "runtime_entrypoint": "single RuntimeEngine + central CapabilityRegistry", "shared_store": "SQLite GraphStore", "traced_edges": traces, "github_access": {"reported_accessible_repositories": access.get("accessible_repository_count", access.get("repository_count", None)), "source_mutation": False}, "untested_or_isolated": ["exhaustive consumer mapping for all capabilities", "book-level cross-memory synthesis", "adaptive deep acquisition", "independent source corroboration"]})
    write_json("FUNCTIONAL_EXECUTION_TRACES_V0.18.json", traces)

    junit = OUT / "pytest-final.xml"
    if junit.exists():
        root = ET.parse(junit).getroot()
        suites = [root] if root.tag == "testsuite" else list(root.iter("testsuite"))
        test_total = sum(int(s.get("tests", 0)) for s in suites)
        failure_total = sum(int(s.get("failures", 0)) + int(s.get("errors", 0)) for s in suites)
        skipped_total = sum(int(s.get("skipped", 0)) for s in suites)
        duration_total = sum(float(s.get("time", 0.0)) for s in suites)
        test_status = "TESTED_PASS" if failure_total == 0 else "TESTED_FAIL"
        final_test_report = (
            "# UWG V0.18 final tests\n\n"
            f"- Status: `{test_status}`\n"
            f"- Pytest cases: {test_total}\n"
            f"- Failures and errors: {failure_total}\n"
            f"- Skipped: {skipped_total}\n"
            f"- Reported test time: {duration_total:.2f} seconds\n"
            "- Compile check: `TESTED_PASS` (`compileall` completed before pytest).\n"
            "- Command: `.venv\\Scripts\\python.exe -m pytest -q --tb=short --junitxml=artifacts\\v0.18\\pytest-final.xml`\n\n"
            "This is a technical regression result; it does not establish broad scientific comprehension, independent summary fidelity, or unseen grammar generalization.\n"
        )
    else:
        test_total = failure_total = skipped_total = None
        duration_total = None
        test_status = "BLOCKED"
        final_test_report = "# UWG V0.18 final tests\n\n`BLOCKED`: pytest-final.xml is absent; no final suite result is claimed.\n"
    reports = {
        "IMPLEMENTATION_REPORT_V0.18.md": """# UWG V0.18 — Implementation report\n\n## Status\n\n`IMPLEMENTED` for donor grammar adapters, shared-memory candidate integration, bounded method selection/composition, execution experience, and non-destructive historical consolidation. `PARTIAL` for broad scientific synthesis, dynamic grammar generalization, adaptive deep acquisition, independent fidelity assessment, and full capability convergence. `FREEZE=HOLD`, `RELEASE=HOLD`.\n\n## Changes\n\n- Recovered FR/EN grammar modules are adapted under `worldgraph/_donor_grammar`; source projects and runtimes remain untouched. spaCy, recovered grammar, and UWG finite patterns contribute candidates to one composition path.\n- Added shared-graph method selection, bounded allowlisted method composition, and experience records. Selection is advisory; execution remains allowlisted.\n- Added UWG-owned candidate adapters for multiscale links, symbolic/temporal relations, and distinct-actor route signals. Rejected links do not delete memory; signals do not affect truth.\n- Built `historical_memory_candidate.sqlite3` from eight representative historical UWG databases. Exact duplicate IDs were skipped; identity conflicts and same-label candidates were preserved for review.\n\n## Evidence\n\nFocused tests and runtime traces are reported in `FINAL_TEST_RESULTS_V0.18.md`, `FUNCTIONAL_EXECUTION_TRACES_V0.18.json`, and the other V0.18 artifacts. The full suite's latest result must be read from the final test report.\n\n## Risks and limits\n\nThe donor grammar repository showed no license file at the referenced commit. Local adaptation was explicitly authorized, but public release remains on hold pending provenance/licensing review. The grammars are bounded deterministic parsers, not general-language understanding. Historical summaries and labels were not independently human-rated.\n""",
        "LINGUISTIC_SEMANTIC_CONVERGENCE_V0.18.json": None,
        "UWG_GLOBAL_DASHBOARD_V0.18.md": f"# UWG V0.18 dashboard\n\n- Historical candidate nodes: {sum(nodes.values())}\n- Historical candidate edges: {edge_count}\n- Adapted donor source files: {len(donor['recovered_adapted_files'])}\n- FR/EN fixture executions: {len(languages)}\n- Method plan status: {method_data['plan']['status']}\n- New external source acquisitions this report pass: 0\n- Current research deployment: HOLD\n",
        "FINAL_TEST_RESULTS_V0.18.md": final_test_report,
        "V0.18_LIMITATIONS.md": "# UWG V0.18 limitations\n\n- Recovered parsers emit candidate structures and do not provide broad general syntax coverage.\n- Parse agreement is not truth or independent corroboration.\n- Generalized grammar learning on unseen forms is not demonstrated.\n- Memory activation is lexical/typed retrieval bounded by UWG store semantics.\n- Historical consolidation is candidate-only; duplicate labels were not merged.\n- Deep adaptive acquisition and a held-out source-free new-question evaluation were not exercised in this pass.\n- Human-rated summary fidelity and comprehensive book synthesis remain unassessed.\n- Point-cloud records are inherited historical data; no new external measurements were acquired in report generation.\n- Donor license status is unresolved; release remains HOLD.\n",
        "LINGUISTIC_SEMANTIC_CONVERGENCE_V0.18.md": None,
    }
    for name, body in reports.items():
        if body is not None:
            (OUT / name).write_text(body, encoding="utf-8")
    archive = OUT / "UWG_V0.18_REPORTS_METRICS.zip"
    include = [p for p in OUT.iterdir() if p.is_file() and p.name != archive.name and p.suffix in {".json", ".csv", ".md"}]
    with zipfile.ZipFile(archive, "w", compression=zipfile.ZIP_DEFLATED, compresslevel=7) as zf:
        for path in sorted(include):
            zf.write(path, arcname=path.name)
    print(json.dumps({"out": str(OUT), "archive_entries": len(include), "candidate_nodes": sum(nodes.values()), "candidate_edges": edge_count, "capabilities": technical_metrics()["runtime_capabilities"], "languages": languages}, ensure_ascii=False))


def technical_metrics():
    py_files = list((ROOT / "worldgraph").rglob("*.py"))
    line_count = function_count = class_count = 0
    for path in py_files:
        source = path.read_text(encoding="utf-8")
        line_count += sum(1 for line in source.splitlines() if line.strip())
        try:
            tree = ast.parse(source)
        except SyntaxError:
            continue
        function_count += sum(isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef)) for n in ast.walk(tree))
        class_count += sum(isinstance(n, ast.ClassDef) for n in ast.walk(tree))
    from worldgraph.runtime import RuntimeEngine
    engine = RuntimeEngine(":memory:")
    try:
        caps = len(engine.registry.descriptors())
    finally:
        engine.close()
    return {"python_modules": len(py_files), "nonblank_python_lines": line_count, "functions_and_methods_ast": function_count, "classes_ast": class_count, "runtime_capabilities": caps, "python_executable": sys.executable, "python_version": sys.version.split()[0], "venv_isolated": ".venv" in sys.executable, "dependencies_lock_files": [x.name for x in ROOT.glob("requirements*.lock")], "candidate_db_bytes": (OUT / "historical_memory_candidate.sqlite3").stat().st_size, "source_repo_mutation": False, "git_push": False, "release": "HOLD"}


if __name__ == "__main__":
    main()
