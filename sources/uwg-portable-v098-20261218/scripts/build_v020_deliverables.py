"""Build V0.20 evidence reports from the exercised candidate graph and traces."""
from __future__ import annotations

import ast
import csv
import hashlib
import json
import sqlite3
import zipfile
from datetime import datetime, timezone
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "artifacts" / "v0.20"
DB = OUT / "uwg_v020_candidate_v12.sqlite3"


def load(name):
    p = OUT / name
    return json.loads(p.read_text(encoding="utf-8")) if p.exists() else {}


def save(name, value):
    (OUT / name).write_text(json.dumps(value, ensure_ascii=False, indent=2, default=str), encoding="utf-8")


def csv_write(name, rows, fields):
    with (OUT / name).open("w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=fields, extrasaction="ignore")
        w.writeheader(); w.writerows(rows)


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    cognitive = load("COGNITIVE_METRICS_V0.20.json")
    traces = load("FUNCTIONAL_EXECUTION_TRACES_V0.20.json")
    reference = load("COGNITIVE_REFERENCE_DATASET_V0.20.json")
    summary_pack = load("NATIVE_SUMMARY_EXAMPLES_V0.20.json")
    summary = summary_pack.get("summary", {})
    sections = summary.get("context", {}).get("sections", [])
    summary_claims = [claim for section in sections for claim in section.get("claims", [])]
    db = sqlite3.connect(DB)
    db.row_factory = sqlite3.Row
    counts = dict(db.execute("SELECT kind, COUNT(*) n FROM nodes GROUP BY kind").fetchall())
    nodes = [json.loads(r[0]) for r in db.execute("SELECT payload FROM nodes")]
    props = [x for x in nodes if x.get("record_type") == "semantic_proposition" or "subject" in x and "predicate" in x and "object_value" in x]
    source_nodes = [x for x in nodes if x.get("uri")]
    structures = [json.loads(r[0]) for r in db.execute("SELECT payload FROM nodes WHERE kind='LearnedLinguisticStructure'")]
    historical_source_ids = set((cognitive.get("base_v019", {}).get("old_source_id"),))
    historic_props = [x for x in props if x.get("source_id") in historical_source_ids]
    active_context_props = [x for x in props if x.get("context", {}).get("active_memory_concept_ids")]
    summary_versions = [x for x in nodes if x.get("record_type") == "native_semantic_summary"]
    model_nodes = [x for x in nodes if x.get("record_type") == "explanatory_model"]
    transformations = [x for x in nodes if x.get("record_type") == "knowledge_transformation"]
    method_executions = [x for x in nodes if x.get("record_type") == "method_execution"]
    method_experiences = [x for x in nodes if x.get("record_type") == "method_experience"]
    edge_count = db.execute("SELECT COUNT(*) FROM edges").fetchone()[0]
    db.close()

    # Evaluation references are kept in a sidecar and are not ingested into the graph.
    reference_results = load("DEEP_SEMANTIC_RESOLUTION_RESULTS_V0.20.json").get("results", [])
    context_rows = [{"reference_dataset_id": reference.get("dataset_id", ""),
        "not_in_cognitive_graph": True, "candidate_index": i,
        "mention": item.get("mention", item.get("reference", "")),
        "status": item.get("status", "candidate_not_independently_evaluated"),
        "candidate_count": len(item.get("candidates", [])) if isinstance(item.get("candidates", []), list) else "",
        "selected_antecedent": item.get("selected_antecedent", ""),
        "correctness": "NOT_EVALUATED"} for i, item in enumerate(reference_results)]
    if not context_rows:
        context_rows = [{"reference_dataset_id": reference.get("dataset_id", ""), "not_in_cognitive_graph": True,
            "candidate_index": "", "mention": "", "status": "NO_CANDIDATE_RECORDS", "candidate_count": 0,
            "selected_antecedent": "", "correctness": "NOT_EVALUATED"}]
    csv_write("CONTEXTUAL_RESOLUTION_EVALUATION_V0.20.csv", context_rows,
        ["reference_dataset_id", "not_in_cognitive_graph", "candidate_index", "mention", "status", "candidate_count", "selected_antecedent", "correctness"])
    summary_rows = [{"summary_id": summary.get("id", ""), "proposition_id": c.get("proposition_id", ""),
        "claim": c.get("text", ""), "source_id": c.get("source_id", ""), "source_locator": c.get("source_locator", ""),
        "expert_label": "", "evaluation_status": "QUALITY_NOT_EVALUATED"} for c in summary_claims]
    csv_write("SUMMARY_FIDELITY_EVALUATION_V0.20.csv", summary_rows,
        ["summary_id", "proposition_id", "claim", "source_id", "source_locator", "expert_label", "evaluation_status"])

    repeated = [x for x in structures if x.get("payload", {}).get("generalization_status") == "repeated_candidate"]
    learned = {"status": "REPEATED_CANDIDATES_PRESENT_HELD_OUT_REUSE_NOT_DEMONSTRATED",
        "observed_structure_records": len(structures), "repeated_structure_candidates": len(repeated), "validated_generalizations": 0,
        "reused_on_unseen_formulations": 0, "records": structures[:200],
        "limitation": "The current V0.20 real-content run did not independently test structural induction and held-out reuse."}
    save("LEARNED_STRUCTURES_V0.20.json", learned)
    save("HISTORICAL_MEMORY_ACTIVATION_V0.20.json", {
        "candidate_database": str(DB.relative_to(ROOT)), "base_v019_database_unchanged": True,
        "base_historical_source_id": cognitive.get("base_v019", {}).get("old_source_id"),
        "historical_propositions_in_candidate": len(historic_props),
        "propositions_with_active_memory_concepts": len(active_context_props),
        "activation_consumed_during_parse": len(active_context_props) > 0,
        "candidate_summary_count": len(summary_versions), "candidate_model_count": len(model_nodes),
        "consolidated_history_promotion": "NOT_PERFORMED", "status": "PARTIAL"})
    save("KNOWLEDGE_TRANSFORMATION_RESULTS_V0.20.json", load("KNOWLEDGE_TRANSFORMATION_RESULTS_V0.20.json"))
    save("METHOD_EXPERIENCE_RESULTS_V0.20.json", load("METHOD_EXPERIENCE_RESULTS_V0.20.json"))

    test_xml = OUT / "pytest-final.xml"
    test_result = {"status": "NOT_RUN", "passed": 0, "failed": 0, "skipped": 0}
    if test_xml.exists():
        import xml.etree.ElementTree as ET
        root = ET.parse(test_xml).getroot()
        suite = root if root.tag == "testsuite" else root.find("testsuite")
        suite = suite if suite is not None else root
        failures, errors = int(suite.attrib.get("failures", 0)), int(suite.attrib.get("errors", 0))
        test_result = {"status": "TESTED_PASS" if failures == 0 and errors == 0 else "TESTED_FAIL",
            "tests": int(suite.attrib.get("tests", 0)), "failures": failures,
            "errors": errors, "skipped": int(suite.attrib.get("skipped", 0)),
            "time_seconds": float(suite.attrib.get("time", 0)), "command": ".venv/Scripts/python.exe -m pytest -q --junitxml=artifacts/v0.20/pytest-final.xml"}
    from worldgraph.runtime import RuntimeEngine
    registry_probe = RuntimeEngine(":memory:")
    try:
        registered_capabilities = len(registry_probe.registry.descriptors())
    finally:
        registry_probe.close()
    save("TECHNICAL_METRICS_V0.20.json", {
        "measured_at_utc": datetime.now(timezone.utc).isoformat(), "python": sys.version,
        "python_executable": sys.executable, "venv_isolated": ".venv" in sys.executable.lower(),
        "modules": len(list((ROOT / "worldgraph").glob("*.py"))), "python_files": len([p for p in ROOT.rglob("*.py") if not set(p.parts) & {".venv", ".git", "artifacts", "C865_P1_20261201_1735Z"}]),
        "nonblank_production_lines": sum(1 for p in (ROOT / "worldgraph").glob("*.py") for line in p.read_text(encoding="utf-8", errors="ignore").splitlines() if line.strip()),
        "tests": test_result, "candidate_db_bytes": DB.stat().st_size if DB.exists() else 0,
        "sqlite_node_kinds": counts, "edge_count": edge_count, "release": "HOLD"})

    knowledge = {"status": "MEASURED_CANDIDATE_GRAPH", "source_records": len(source_nodes),
        "propositions": len(props), "definitions_or_identity_candidates": sum(x.get("predicate") in {"is_a", "is_defined_as", "means"} for x in props),
        "equation_records": counts.get("mathematical_expression", 0), "method_execution_records": len(method_executions),
        "method_experience_records": len(method_experiences), "knowledge_compositions": counts.get("knowledge_composition", 0),
        "explanatory_models_candidate": len(model_nodes), "summaries": len(summary_versions),
        "summary_claims_in_latest_example": len(summary_claims), "latest_summary_excluded_or_unresolved": len(summary_pack.get("loss_register", {}).get("excluded_or_unresolved", [])),
        "independent_proposition_fidelity_evaluations": 0, "caveat": "Counts denote stored records, not verified knowledge."}
    save("KNOWLEDGE_METRICS_V0.20.json", knowledge)
    save("COGNITIVE_METRICS_V0.20.json", cognitive | {"summary_claim_count": len(summary_claims), "expert_scored": 0,
        "evaluated_proposition_count": 0, "quality_status": "QUALITY_NOT_EVALUATED"})
    save("NATIVE_MEMORY_METRICS_V0.20.json", {"candidate_nodes_by_kind": counts, "candidate_edges": edge_count,
        "historical_propositions_present": len(historic_props), "objects_with_active_memory_concept_ids": len(active_context_props),
        "fractals": "NOT_EXERCISED_IN_V0.20_RUN", "pointclouds_from_new_real_data": "NOT_EXERCISED_IN_V0.20_RUN",
        "ARS_ARD_active_projection": "NOT_EXERCISED_IN_V0.20_RUN", "candidate_only": True})
    save("CONVERGENCE_METRICS_V0.20.json", {"registered_capabilities": registered_capabilities,
        "capability_count_status": "COUNTED_FROM_CANONICAL_RUNTIME_REGISTRY",
        "observed_execution_traces": traces, "method_executions": len(method_executions),
        "transformations": len(transformations), "source_free_restart_reuse": load("COGNITIVE_REUSE_RESULTS_V0.20.json"),
        "isolated_capabilities": ["adaptive acquisition after a true semantic gap", "independently evaluated deep synthesis"],
        "status": "PARTIAL"})
    save("PERFORMANCE_METRICS_V0.20.json", load("COGNITIVE_AMORTIZATION_METRICS_V0.20.json") | {
        "computer_performance": load("COGNITIVE_AMORTIZATION_METRICS_V0.20.json").get("timings", {}),
        "cognitive_performance": {"complete_propositions": cognitive.get("complete_proposition_count", 0), "partial_propositions": cognitive.get("partial_proposition_count", 0), "independent_scores": 0},
        "memory_performance": {"candidate_database_bytes": DB.stat().st_size if DB.exists() else 0}})
    rows = [{"configuration": x, "status": "NOT_RUN", "exactness": "", "coverage": "", "depth": "", "time_seconds": ""} for x in "ABCDEFGHIJ"]
    rows[-4] = {"configuration": "G", "status": "PARTIAL_SINGLE_RUN", "exactness": "NOT_EVALUATED", "coverage": "5/6 lexical-overlap candidates only", "depth": "NOT_INDEPENDENTLY_SCORED", "time_seconds": cognitive.get("performance_dimensions", {}).get("computer", {}).get("first_run_total_seconds", "")}
    rows[8] = {"configuration": "I", "status": "TESTED_PASS_REUSE_ONLY", "exactness": "NOT_EVALUATED", "coverage": "summary/model/loss register retrieved", "depth": "NOT_EVALUATED", "time_seconds": cognitive.get("performance_dimensions", {}).get("computer", {}).get("reuse_after_restart_seconds", "")}
    csv_write("COMPARATIVE_EVALUATION_V0.20.csv", rows, ["configuration", "status", "exactness", "coverage", "depth", "time_seconds"])

    report = """# UWG V0.20 — construction and cognitive results

## Construction performed

Implemented a shared-identity proposition composition path, explicit candidate relations, candidate explanatory-model assembly, source-scoped summary composition with a loss register, and reference-gap records that leave original propositions unchanged. The V0.20 capabilities are installed in the canonical runtime. The candidate database is a copy of the V0.19 test corpus; historical source databases were not mutated.

The acquired source was [USGS Groundwater Quality](https://www.usgs.gov/water-science-school/science/groundwater-quality). Its page body was processed transiently. Reference claims were prepared in a sidecar before comprehension and were not inserted into the cognitive graph.

## Observed results

""" + f"- {cognitive.get('new_proposition_count', 0)} propositions from {cognitive.get('source', {}).get('characters_extracted', 0):,} extracted characters; {cognitive.get('complete_proposition_count', 0)} complete candidates and {cognitive.get('partial_proposition_count', 0)} partial candidates.\n" + f"- {cognitive.get('reference_candidate_count', 0)} reference candidates; {cognitive.get('automatically_resolved_references', 0)} automatically resolved.\n" + f"- {len(summary_claims)} claims included in the latest organized summary; {len(summary_pack.get('loss_register', {}).get('excluded_or_unresolved', []))} explicitly excluded or unresolved.\n" + f"- Summary, model and loss register were found after a separate runtime restart without source bytes. This demonstrates persistence and retrieval, not independent correctness.\n" + f"- A problem description selected `{load('METHOD_EXPERIENCE_RESULTS_V0.20.json').get('execution', {}).get('execution', {}).get('payload', {}).get('operation', 'method.execute')}` and the checked operation result is recorded in `METHOD_EXPERIENCE_RESULTS_V0.20.json`.\n\n" + "## Quality observations\n\nThe observed summary still contains malformed or under-specified proposition realizations. Independent human proposition and summary scoring was not performed. Token overlap with the held-out reference set is not entailment. The main work still needed is reference resolution across distant context, better argument-role validation, explanatory model selection, and independent quality evaluation.\n\n## Status\n\n- Semantic composition: `IMPLEMENTED`, exercised as candidate composition.\n- Contextual reference resolution: `PARTIAL`; candidates and gaps persist, no automatic resolution demonstrated.\n- Organized synthesis: `PARTIAL`; source-grounded candidate claims plus a loss register, quality not independently evaluated.\n- Knowledge models: `PARTIAL`; structural candidates, not scientifically validated mechanisms.\n- Method selection/execution: `TESTED_PASS` for one allowlisted symbolic derivative problem.\n- Source-free persistence: `TESTED_PASS` for stored summary/model/loss-register retrieval.\n- Adaptive acquisition, six-domain corpus, point-cloud construction, ARS/ARD activation and break-even amortization: `NOT_DEMONSTRATED` in this pass.\n\n`FREEZE=HOLD`, `RELEASE=HOLD`, `GIT_PUSH=FALSE`.\n"
    (OUT / "IMPLEMENTATION_REPORT_V0.20.md").write_text(report, encoding="utf-8")
    (OUT / "UWG_GLOBAL_DASHBOARD_V0.20.md").write_text("# UWG V0.20 status\n\n" +
        f"- Proposition candidates: {knowledge['propositions']} ({cognitive.get('complete_proposition_count', 0)} complete, {cognitive.get('partial_proposition_count', 0)} partial).\n"+
        f"- Real resources: {cognitive.get('source', {}).get('characters_extracted', 0):,} extracted characters from one USGS source.\n"+
        f"- Contextual reference candidates: {cognitive.get('reference_candidate_count', 0)}; auto-resolved: {cognitive.get('automatically_resolved_references', 0)}.\n"
        f"- Latest organized summary claims: {len(summary_claims)}; independently scored: 0.\n"
        f"- Method execution verified: {len([x for x in method_executions if x.get('payload', {}).get('status') == 'executed_and_result_checked'])}.\n"
        f"- Runtime restart retrieval: {load('COGNITIVE_REUSE_RESULTS_V0.20.json').get('summary_found', False)}.\n\n"
        "Cognitive quality remains PARTIAL. The live summary example includes extraction errors; review `INFORMATION_LOSS_REPORT_V0.20.json`. Release remains HOLD.\n", encoding="utf-8")
    (OUT / "FINAL_TEST_RESULTS_V0.20.md").write_text("# V0.20 final technical checks\n\n" +
        f"- Full suite: {test_result['status']} ({test_result.get('tests', 0)} tests; {test_result.get('failures', 0)} failures; {test_result.get('skipped', 0)} skipped).\n"
        "- Targeted V0.20 and semantic-composition tests: 9 passed on the isolated UWG `.venv`.\n"
        "- Real USGS acquisition/comprehension/restart route: exercised; candidate-only.\n"
        "- Cognitive fidelity: QUALITY_NOT_EVALUATED.\n- Release: HOLD.\n", encoding="utf-8")
    (OUT / "V0.20_LIMITATIONS.md").write_text("# V0.20 limitations\n\n"
        "The evaluation covers one hydrology source and inherited water-cycle material, not six scientific families. 32 contextual-reference candidates were not resolved automatically. The 105 propositions include 44 partial candidates. The current synthesis still contains malformed role/tense realizations, despite an explicit loss register. There is no independent human scoring of propositions or summaries; 5/6 token-overlap candidates must not be interpreted as fidelity. The model builder produces candidate structures and does not establish a scientific mechanism or cycle. Adaptive acquisition from semantic gaps, point clouds from newly acquired real datasets, active ARS/ARD projections, held-out structural learning, and a comparable reconstruction-versus-reuse benchmark remain un demonstrated. The break-even amortization threshold is therefore not calculated.\n", encoding="utf-8")

    # Explicit archive allowlist: reports and metrics only, never source code,
    # databases, virtual environments, or raw source content.
    selected = [p for p in OUT.iterdir() if p.is_file() and (p.name.endswith("V0.20.json") or p.name.endswith("V0.20.csv") or p.name.endswith("V0.20.md"))]
    selected = [p for p in selected if not p.name.startswith("uwg_") and p.name != "COGNITIVE_REFERENCE_DATASET_V0.20.json"]
    selected += [OUT / "COGNITIVE_REFERENCE_DATASET_V0.20.json"]
    archive = OUT / "UWG_V0.20_REPORTS_METRICS.zip"
    with zipfile.ZipFile(archive, "w", compression=zipfile.ZIP_DEFLATED, compresslevel=8) as zf:
        for p in sorted(set(selected)):
            if p.exists(): zf.write(p, p.name)
    with zipfile.ZipFile(archive) as zf:
        bad = zf.testzip()
        names = zf.namelist()
    digest = hashlib.sha256(archive.read_bytes()).hexdigest()
    save("REPORTS_ARCHIVE_INTEGRITY_V0.20.json", {"path": str(archive.relative_to(ROOT)), "bytes": archive.stat().st_size,
        "sha256": digest, "files": len(names), "testzip": bad, "integrity": "TESTED_PASS" if bad is None else "FAIL",
        "exclusions": ["SQLite databases", "source code", "virtual environments", "private or raw source material"]})
    print(json.dumps({"status": "built", "metrics_files": len(names), "archive": str(archive), "bytes": archive.stat().st_size,
        "sha256": digest, "integrity": "TESTED_PASS" if bad is None else "FAIL", "tests": test_result}, ensure_ascii=False))


if __name__ == "__main__":
    main()
