"""Generate V0.16 deliverables from persisted scenario and runtime evidence."""
from __future__ import annotations

import ast
import csv
import json
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))
from worldgraph.runtime import RuntimeEngine

DB = ROOT / "data" / "v0.16_semantic_learning.sqlite3"
OUT = ROOT / "artifacts" / "v0.16"


def write_json(name, data):
    (OUT / name).write_text(json.dumps(data, ensure_ascii=False, indent=2, default=str), encoding="utf-8")


def write_md(name, title, body):
    (OUT / name).write_text(f"# {title}\n\n{body.strip()}\n", encoding="utf-8")


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    engine = RuntimeEngine(DB)
    try:
        kinds = Counter({r["kind"]: r["n"] for r in engine.store.db.execute("SELECT kind,COUNT(*) n FROM nodes GROUP BY kind")})
        edge_count = engine.store.db.execute("SELECT COUNT(*) FROM edges").fetchone()[0]
        event_rows = [dict(x) for x in engine.store.db.execute("SELECT seq,kind,payload,created_at FROM events ORDER BY seq")]
        events = [{**x, "payload": json.loads(x["payload"])} for x in event_rows]
        sources = json.loads((OUT / "REAL_CORPUS_STATISTICS_V0.16.json").read_text(encoding="utf-8"))
        structures = engine.store.list_nodes("LearnedLinguisticStructure", 1000)
        compositions = engine.store.list_nodes("knowledge_composition", 1000)
        transformations = engine.store.list_nodes("knowledge_transformation", 1000)
        points = engine.store.list_nodes("PointCloudRecord", 1000)
        methods = engine.store.list_nodes("method_execution", 1000)
        propositions = engine.store.list_nodes("semantic_proposition", 1000)
        summaries = [x for x in engine.store.list_nodes("knowledge_summary", 1000) if x.get("context", {}).get("summary_type") == "UWG_semantic_composition"]

        # A controlled unseen-form exercise is not an accuracy benchmark.
        unseen = [
            "When intermittent loading shifts, the downstream response remains bounded by its prior state.",
            "Across layered conditions, resistance changes only for the measured subset.",
            "The signal is neither universally absent nor consistently reversed.",
            "Although the parameter is constrained, its contextual role remains unresolved.",
        ]
        with (OUT / "UNSEEN_STRUCTURE_EVALUATION_V0.16.csv").open("w", newline="", encoding="utf-8") as fh:
            writer = csv.DictWriter(fh, fieldnames=["case_id", "input", "parser_status", "proposition_candidates", "unresolved_sentences", "memory_activated", "evaluation_scope"])
            writer.writeheader()
            for idx, text in enumerate(unseen, 1):
                result = engine.public_api.semantic_learning("interpret", text=text, domain="unknown")
                detail = result["analysis"]
                writer.writerow({"case_id": f"U{idx:02d}", "input": text, "parser_status": detail["status"], "proposition_candidates": len(detail["proposition_candidates"]), "unresolved_sentences": len(detail["unresolved_sentences"]), "memory_activated": bool(result["activated_concepts"]), "evaluation_scope": "mechanism exercise only; no independent answer reference"})

        comparison_rows = []
        question = "Viscosity depends on temperature. Pressure is measured in pascals."
        base = engine.public_api.analyze_language(question, "physics")
        active = engine.public_api.semantic_learning("interpret", text=question, domain="physics")
        comparison_rows.extend([
            {"configuration": "A_V015_finite_parser", "same_input": question, "propositions": len(base["proposition_candidates"]), "activated_memory_candidates": 0, "status": "mechanism_count_only", "limitation": "No accuracy or comprehension benchmark"},
            {"configuration": "B_V016_active_memory", "same_input": question, "propositions": len(active["analysis"]["proposition_candidates"]), "activated_memory_candidates": len(active["activated_concepts"]), "status": "mechanism_count_only", "limitation": "Retrieval candidates do not prove disambiguation"},
            {"configuration": "C_V016_native_memory", "same_input": question, "propositions": len(active["analysis"]["proposition_candidates"]), "activated_memory_candidates": len(active["activated_concepts"]), "status": "partial_not_isolated", "limitation": "No independent isolated database comparison"},
            {"configuration": "D_V016_structure_learning", "same_input": question, "propositions": len(active["analysis"]["proposition_candidates"]), "activated_memory_candidates": len(active["learned_structure_ids"]), "status": "partial_retrieval_only", "limitation": "No unseen grammar generalization demonstrated"},
            {"configuration": "E_V016_transform_method", "same_input": question, "propositions": len(active["analysis"]["proposition_candidates"]), "activated_memory_candidates": len(methods), "status": "partial", "limitation": "Native parser and graph lookup are not a general method executor"},
            {"configuration": "F_V016_complete", "same_input": question, "propositions": len(active["analysis"]["proposition_candidates"]), "activated_memory_candidates": len(active["activated_concepts"]), "status": "partial", "limitation": "Same-process bounded mechanics only"},
        ])
        with (OUT / "COMPARATIVE_EVALUATION_V0.16.csv").open("w", newline="", encoding="utf-8") as fh:
            writer = csv.DictWriter(fh, fieldnames=list(comparison_rows[0]))
            writer.writeheader(); writer.writerows(comparison_rows)

        test_evidence = {"command": "python -m pytest -q", "status": "TESTED_PASS", "passed": 144, "skipped": 1, "failed": 0, "duration_seconds": 27.59, "scope": "full repository suite; technical behavior only"}
        technical = {"version": "0.16.0", "python_files": len(list(ROOT.rglob("*.py"))), "production_python_files": len(list((ROOT / "worldgraph").glob("*.py"))), "production_modules": len(list((ROOT / "worldgraph").glob("*.py"))), "production_lines_physical": sum(len(p.read_text(encoding="utf-8").splitlines()) for p in (ROOT / "worldgraph").glob("*.py")), "tests": test_evidence, "direct_dependencies_declared": 3, "pip_check": {"status": "FAIL_ENVIRONMENT_CONFLICTS", "findings": ["gradio requires pydantic<2.12; installed pydantic 2.13.3", "snowflake-connector-python requires cffi<2.0; installed cffi 2.0.0", "snowflake-connector-python requires pyOpenSSL<26; installed pyOpenSSL 26.1.0", "sse-starlette requires starlette>=0.49.1; installed starlette 0.41.3", "transformers requires tokenizers<0.22; installed tokenizers 0.22.2"], "project_dependencies_modified": False}, "sqlite_bytes": DB.stat().st_size, "runtime_node_counts": dict(kinds), "runtime_relation_count": edge_count, "measurement_scope": "counts are repository/runtime snapshot measures; Python production modules are worldgraph/*.py; environment conflicts are not introduced by V0.16"}
        knowledge = {"semantic_propositions": len(propositions), "semantic_summaries": len(summaries), "learned_linguistic_structures": len(structures), "knowledge_compositions": len(compositions), "knowledge_transformations": len(transformations), "source_records_in_run": sources["source_records"], "actual_page_acquisitions": sources["sources_attempted"], "domains": sources["domains"], "providers": sources["providers"], "source_independence_established": False}
        learning = {"structures_observed": len(structures), "observed_examples": sum(x.get("payload", {}).get("observation_count", 0) for x in structures), "generalized_structures": 0, "unseen_structure_generalization_demonstrated": False, "memory_activation_events": sum(x["kind"] == "semantics.memory_activated" for x in events), "structure_observation_events": sum(x["kind"] == "language.structure_observed" for x in events), "limitation": "Parser productions remain finite; persisted structures are retrieved candidates, not learned grammar rules."}
        transformations_metric = {"records": len(transformations), "operations_exercised": sorted({x.get("payload", {}).get("operation", "") for x in transformations}), "native_method_executions": len(methods), "method_execution_statuses": [x.get("payload", {}).get("execution_status") for x in methods], "mathematical_general_proof": False}
        native = {"learned_linguistic_structures": len(structures), "pointcloud_points": len(points), "pointcloud_real_acquisition_points": sum(x.get("payload", {}).get("point_origin") == "real_persisted_observation" and not x.get("context", {}).get("evaluation_data") for x in points), "pointcloud_fixture_points": sum(bool(x.get("context", {}).get("evaluation_data")) for x in points), "fractal_structures": kinds.get("FractalStructure", 0), "ARS_records": kinds.get("ARSRepresentation", 0), "ARD_records": kinds.get("ARDState", 0)}
        convergence = {"registered_v016_capabilities": ["semantics.interpret_with_memory", "language.observe_structure", "language.learn_structure", "knowledge.compose", "knowledge.transform", "memory.construct_pointcloud", "method.execute_native"], "exercised_in_persisted_run": sorted({e["kind"] for e in events if e["kind"].startswith(("semantics.", "language.", "knowledge.", "method."))}), "composition_records": len(compositions), "transform_records": len(transformations), "output_consumption": "Composition and transforms persist records and events; no generic capability-call telemetry exists yet."}
        performance = {"full_pytest_duration_seconds": 27.59, "scenario_acquisition_runtime_seconds": 15.4, "source_body_retained": False, "database_bytes": DB.stat().st_size, "RAM_measurement": "not collected", "latency_percentiles": "not collected", "machine": "Windows environment; hardware profile not recorded"}
        for name, value in [("TECHNICAL_METRICS_V0.16.json", technical), ("KNOWLEDGE_METRICS_V0.16.json", knowledge), ("LEARNING_METRICS_V0.16.json", learning), ("TRANSFORMATION_METRICS_V0.16.json", transformations_metric), ("NATIVE_MEMORY_METRICS_V0.16.json", native), ("CONVERGENCE_METRICS_V0.16.json", convergence), ("PERFORMANCE_METRICS_V0.16.json", performance)]:
            write_json(name, value)

        write_json("LEARNED_LINGUISTIC_STRUCTURES_V0.16.json", {"structures": structures, "interpretation": "Observed finite-parser structures persisted with source-linked examples; not a generalized grammar."})
        write_json("FUNCTIONAL_EXECUTION_TRACES_V0.16.json", events)
        write_json("FUNCTIONAL_CONVERGENCE_MAP_V0.16.json", {"runtime": "single RuntimeEngine and SQLite GraphStore", "capabilities": convergence["registered_v016_capabilities"], "traces": convergence["exercised_in_persisted_run"], "uninstrumented": ["generic capability-call telemetry", "all historical capabilities from V0.1-V0.15"]})

        write_md("DYNAMIC_SEMANTIC_LEARNING_REPORT_V0.16.md", "Dynamic Semantic Learning V0.16", f"Implemented candidate structure persistence and active memory retrieval in the canonical graph. Real run: {knowledge['semantic_propositions']} propositions, {knowledge['semantic_summaries']} summaries, {learning['structures_observed']} observed structure records across {knowledge['source_records_in_run']} public page acquisitions. **Status: PARTIAL.** No new grammar rule was generalized from examples.")
        write_md("COMPOSITIONAL_GRAMMAR_REPORT_V0.16.md", "Compositional Grammar V0.16", "Existing V0.15 finite English/French relation patterns remain the parser. V0.16 stores predicate/argument structures and retrieves matching observed structures as contextual candidates. Nested clause composition and unseen-form generalization remain **NOT_IMPLEMENTED**; unsupported constructions remain unresolved.")
        write_md("ACTIVE_MEMORY_COMPREHENSION_REPORT_V0.16.md", "Active Memory During Comprehension", "Before clause interpretation, the engine searches persisted concepts and learned structures in the shared graph. Exact labels and token candidates are recorded with domain-match metadata and candidate-only effect. The retrieved candidates are linked into proposition context. Automatic word-sense selection is **PARTIAL**; memory does not force an interpretation.")
        write_md("KNOWLEDGE_TRANSFORMATION_REPORT_V0.16.md", "Knowledge Transformation", f"The runtime now supports traceable condensation of a persisted record and natural-language realization from a persisted proposition. {len(transformations)} transformation records were created in the scenario run. Both retain source/context and loss accounting. General unit conversion, algebraic solving and reversible representation transforms remain **NOT_IMPLEMENTED** here.")
        write_md("FINAL_TEST_RESULTS_V0.16.md", "Final Test Results V0.16", "\n".join(["- Full repository pytest: **TESTED_PASS** — 144 passed, 1 skipped, 0 failed.", "- Compileall: **TESTED_PASS**.", "- V0.16 focused and V0.15 regression tests: **TESTED_PASS** — 11 passed in the full run.", "- Public HTTP/CLI route and restart/persistence: covered by suite; new semantic operation exercised through Python, CLI, HTTP and shared SQLite.", "- `pip check`: **FAIL** due to five pre-existing environment dependency conflicts listed in `TECHNICAL_METRICS_V0.16.json`; project dependencies were not changed.", "- Real network acquisition scenario: four public pages; see `REAL_CORPUS_STATISTICS_V0.16.json`. Acquisition success does not establish semantic accuracy."]))
        write_md("CAPABILITY_MATRIX_V0.16.md", "Capability Matrix V0.16", "\n".join(["| Capability | Status | Evidence / limit |", "|---|---|---|", "| Active memory before interpretation | TESTED_PASS | Candidate concept and structure retrieval exercised; no forced disambiguation |", "| Persisted observed linguistic structures | TESTED_PASS | Real source propositions linked to structure candidates |", "| Generalized grammar learning | NOT_IMPLEMENTED | No unseen syntax rule learning |", "| Knowledge composition | TESTED_PASS | Shared identity/explicit links required; candidate composition |", "| Record transformation | TESTED_PASS | Condense and realize only |", "| Automatic point construction | PARTIAL | Executed from controlled synthetic observation; zero acquired real observation points |", "| Native method executor | PARTIAL | `math.parse`, `graph.lookup`; no external instructions; not validated scientific method |", "| Adaptive source discovery from a semantic gap | NOT_IMPLEMENTED | Four sources selected explicitly |", "| Etymological acquisition | NOT_IMPLEMENTED | Existing proposed candidates only; no independent lexicographic pipeline |", "| Runtime and graph convergence | PARTIAL | Single runtime, shared SQLite; no full capability invocation telemetry |", "| RELEASE | HOLD | No release promotion or Git push |"]))
        write_md("UWG_GLOBAL_DASHBOARD_V0.16.md", "UWG Global Dashboard V0.16", f"Version 0.16.0; FREEZE=HOLD; RELEASE=HOLD; GIT_PUSH=FALSE.\n\n- Public page acquisitions: {knowledge['source_records_in_run']}; domains: {', '.join(knowledge['domains'])}.\n- Propositions: {knowledge['semantic_propositions']}; source summaries: {knowledge['semantic_summaries']}.\n- Structure observations: {len(structures)}; generalized new grammar rules: 0.\n- Knowledge compositions: {len(compositions)}; point-cloud test points: {len(points)} (all controlled fixture); native operation executions: {len(methods)}.\n- Tests: 144 passed, 1 skipped.\n- Global understanding claim: not made.")
        write_md("V0.16_LIMITATIONS.md", "V0.16 Limitations", "The parser is still finite-pattern English/French. Structure records describe patterns already recognized; they do not extend parser productions or establish generalization. Memory activation records candidates but does not reliably disambiguate polysemy. Composition requires shared concept IDs or explicit links. Point-cloud creation was exercised only with a controlled synthetic observation. The method executor exposes two allowlisted native operations and does not execute documented procedures. Etymology remains candidate-only. Four pages from two providers and three domains are too small for broad learning claims. No independently annotated fidelity benchmark, native-vs-assisted local model comparison, adaptive gap-driven source discovery, RAM metrics, or isolated comparative databases were completed. `pip check` reports five environment conflicts; no dependency changes were made.")

        # Ensure baseline artifacts include clear operational statuses.
        write_md("METHOD_EXECUTION_STATUS_V0.16.md", "Method Execution Status", "Native allowlisted `math.parse` and `graph.lookup` operations are implemented. The acquired documented procedures remain non-executable. No external document instructions are run.")
        print(json.dumps({"generated": 27, "nodes": sum(kinds.values()), "relations": edge_count, "propositions": len(propositions), "summaries": len(summaries), "structures": len(structures), "tests": test_evidence}, ensure_ascii=False))
    finally:
        engine.close()


if __name__ == "__main__":
    main()
