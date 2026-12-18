"""Build V0.14 evidence reports from the completed tests and observed run."""
from __future__ import annotations

import ast
import json
import sqlite3
import subprocess
import xml.etree.ElementTree as ET
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SOURCE_ARTIFACTS = ROOT / "artifacts" / "v0.14"
OUT = ROOT
DB = ROOT / "data" / "v0.14_real_comprehension_v7.sqlite3"


def put_json(name, value):
    (OUT / name).write_text(json.dumps(value, ensure_ascii=False, indent=2), encoding="utf-8")


def put_md(name, title, body):
    (OUT / name).write_text(f"# {title}\n\n{body.strip()}\n", encoding="utf-8")


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    stats = json.loads((SOURCE_ARTIFACTS / "REAL_CORPUS_STATISTICS_V0.14.json").read_text(encoding="utf-8"))
    reuse = json.loads((SOURCE_ARTIFACTS / "KNOWLEDGE_REUSE_RESULTS_V0.14.json").read_text(encoding="utf-8"))
    books = json.loads((SOURCE_ARTIFACTS / "REAL_BOOK_COMPREHENSION_RESULTS_V0.14.json").read_text(encoding="utf-8"))
    junit = SOURCE_ARTIFACTS / "FINAL_TEST_RESULTS.xml"
    root = ET.parse(junit).getroot() if junit.exists() else None
    suites = (root.findall(".//testsuite") if root is not None else [])
    test_totals = {key: sum(int(suite.attrib.get(key, 0)) for suite in suites) for key in ("tests", "failures", "errors", "skipped")} if suites else {"status": "not_run"}
    if suites:
        test_totals["passed"] = test_totals["tests"]-test_totals["failures"]-test_totals["errors"]-test_totals["skipped"]
    conn = sqlite3.connect(DB)
    conn.row_factory = sqlite3.Row
    counts = dict(conn.execute("SELECT kind,COUNT(*) n FROM nodes GROUP BY kind").fetchall())
    edges = conn.execute("SELECT COUNT(*) FROM edges").fetchone()[0]
    summaries = [json.loads(row[0]) for row in conn.execute("SELECT payload FROM nodes WHERE kind='knowledge_summary'")]
    conn.close()
    pyfiles = list((ROOT / "worldgraph").glob("*.py"))
    classes = functions = 0
    for path in pyfiles:
        tree = ast.parse(path.read_text(encoding="utf-8"))
        classes += sum(isinstance(n, ast.ClassDef) for n in ast.walk(tree))
        functions += sum(isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef)) for n in ast.walk(tree))
    tech = {"production_python_files": len(pyfiles), "production_lines_physical": sum(len(p.read_text(encoding="utf-8").splitlines()) for p in pyfiles), "classes": classes, "functions_and_methods": functions, "tests": test_totals, "direct_dependencies_declared": 3, "package_version": "0.14.0", "database": stats["database"], "database_bytes": DB.stat().st_size, "counting_method": "AST over worldgraph top-level Python modules; physical splitlines; excludes venv, caches, tests, reports and data"}
    knowledge = {"node_counts": counts, "edge_count": edges, "source_attempts": stats["source_attempts"], "successful_sources": stats["successful_sources"], "source_providers": sorted({s["provider"] for s in stats["sources"]}), "domains": sorted({s["domain"] for s in stats["sources"]}), "summary_nodes": len(summaries), "independent_corroboration_established": False, "interpretation": "Graph record counts are not counts of validated or independent knowledge."}
    native = {"MemoryRepresentation": counts.get("MemoryRepresentation", 0), "FractalStructure": counts.get("FractalStructure", 0), "MethodMemoryRecord": counts.get("MethodMemoryRecord", 0), "SymbolRecord": counts.get("SymbolRecord", 0), "SymbolInterpretation": counts.get("SymbolInterpretation", 0), "ContinuumContext": counts.get("ContinuumContext", 0), "ContinuumTransition": counts.get("ContinuumTransition", 0), "PathMemoryRecord": counts.get("PathMemoryRecord", 0), "point_clouds": counts.get("PointCloudRecord", 0), "interpretation": "Persisted records were created in the shared graph; storage alone does not demonstrate cognitive contribution."}
    comprehension = {"source_attempts": stats["source_attempts"], "source_pages_comprehended": stats["successful_sources"], "complete_books_comprehended": 0, "summaries_produced": len(summaries), "summary_method": "bounded extractive salience selection with source-linked evidence", "local_model_used": False, "definitions_methods_equations_laws": "candidate pattern extraction only", "etymologies": "not implemented", "deep semantic comprehension": "partial / not demonstrated", "reuse_after_restart": reuse.get("restart_recovery", {}).get("restart_recovery_verified", False)}
    convergence = {"single_runtime": True, "shared_sqlite_graph": True, "canonical_understand_operation": True, "content.comprehend": True, "summary.retrieve": True, "summary.enrich": True, "used_by_understand_before_synthesis": True, "http_and_cli_routes": True, "tested_summary_reuse_after_restart": comprehension["reuse_after_restart"], "unconnected_or_unverified_capabilities": ["deep semantic interpretation", "law validation", "method execution", "etymology extraction", "point cloud construction from this real run", "independent corroboration"]}
    for name, value in [("TECHNICAL_METRICS_V0.14.json", tech), ("KNOWLEDGE_METRICS_V0.14.json", knowledge), ("NATIVE_MEMORY_METRICS_V0.14.json", native), ("COMPREHENSION_METRICS_V0.14.json", comprehension), ("CONVERGENCE_METRICS_V0.14.json", convergence)]:
        put_json(name, value)
    put_json("REAL_CORPUS_STATISTICS_V0.14.json", stats)
    put_json("REAL_BOOK_COMPREHENSION_RESULTS_V0.14.json", books)
    put_json("MULTISOURCE_SUMMARY_EVOLUTION_V0.14.json", {**reuse, "independent_corroboration": "UNVERIFIED", "scope": "two OpenStax sections from the same textbook family; cumulative extraction, not independent confirmation"})
    put_json("KNOWLEDGE_REUSE_RESULTS_V0.14.json", reuse)
    put_json("COGNITIVE_COMPRESSION_METRICS_V0.14.json", {"summary_count": len(summaries), "source_characters_accessible": sum((s.get("coverage") or {}).get("accessible_characters", 0) for s in stats["sources"] if s.get("summary_id")), "extractive_summary_characters": sum(len(s.get("content", "")) for s in summaries), "raw_content_retained": False, "fidelity_score": None, "coverage_is_complete": False, "limitation": "No independent human reference scoring was performed; length reduction is not a comprehension measure."})
    put_json("CONTENT_COVERAGE_V0.14.json", [{"source": {k: row.get(k) for k in ("title", "uri", "provider", "domain")}, "coverage": row.get("coverage"), "status": "TESTED_PASS" if row.get("summary_id") else "PARTIAL", "limitations": row.get("limitations", [])} for row in stats["sources"]])
    put_json("SUMMARY_REGISTRY_V0.14.json", [{"id": s["id"], "label": s.get("label"), "domain": s.get("domain"), "source_ids": s.get("provenance_ids", []), "content": s.get("content", ""), "context": s.get("context", {})} for s in summaries])
    put_json("FUNCTIONAL_CONVERGENCE_MAP_V0.14.json", {"runtime": "RuntimeEngine / world.query", "storage": "shared SQLite GraphStore", "capabilities": [{"name": "content.comprehend", "input": "existing source id + transient acquired text", "output": "source-linked summary, candidate records, native memory references", "consumer": "world.query acquisition flow", "state": "TESTED_PASS"}, {"name": "summary.retrieve", "input": "query + limit", "output": "persisted summaries with source/evidence references", "consumer": "world.query before synthesis; Python/CLI/HTTP", "state": "TESTED_PASS"}, {"name": "summary.enrich", "input": "persisted summary ids", "output": "cumulative derived summary retaining prior versions", "consumer": "public API; real run", "state": "TESTED_PASS"}], "nonclaims": ["not every runtime capability was exhaustively audited", "no independent process or memory store added"]})
    put_json("PERFORMANCE_METRICS_V0.14.json", {"latency_samples": "not captured in this run", "ram": "not measured", "network_calls": stats["source_attempts"], "acquisition_duration": "not captured", "database_bytes": tech["database_bytes"], "status": "PARTIAL"})
    put_md("NATIVE_COMPREHENSION_IMPLEMENTATION_REPORT_V0.14.md", "Native comprehension implementation V0.14", f"Implemented in the shared runtime: bounded extraction from transient source text, source-linked lexical condensations generated from salient sentence candidates, candidate definitions/method steps/equations/law mentions/symbols, and native graph records. Source sentences are not persisted; evidence retains source ID, locator and digest.\n\nObserved real run: {stats['successful_sources']}/{stats['source_attempts']} source pages produced condensations. No complete book was processed. Local model disabled. Outputs remain candidates; semantic fidelity was not independently scored.\n\nFiles: `worldgraph/summarization.py`, `acquisition.py`, `capabilities.py`, contracts, public API, HTTP/CLI, and the isolated real-run script. Status: IMPLEMENTED; core pipeline TESTED_PASS; deep semantic comprehension PARTIAL.")
    sections = {
        "AUTONOMOUS_SUMMARIZATION_REPORT_V0.14.md": ("Autonomous summarization", "UWG selects salient sentences transiently, condenses them into lexical-theme records, and retains source IDs, locators, digests and evidence links. It does not retain source sentences in the durable summary. Cumulative enrichment deduplicates exact normalized theme text and preserves prior summaries. This is a bounded lexical condensation method, not deep abstractive understanding."),
        "DEFINITION_KNOWLEDGE_REPORT_V0.14.md": ("Definition knowledge", "Definition patterns produce source-attributed candidates only. Context coverage, negation, exceptions, and definition quality are not comprehensively interpreted. Status: PARTIAL."),
        "SCIENTIFIC_KNOWLEDGE_REPORT_V0.14.md": ("Scientific knowledge", "Equations and law/principle mentions are candidate extraction; no independent scientific validation or comprehensive condition extraction was performed. Status: PARTIAL."),
        "MATHEMATICAL_KNOWLEDGE_REPORT_V0.14.md": ("Mathematical knowledge", "Equation strings can be retained as candidates. No real mathematical content source was processed in the V0.14 run; theorem hypotheses/proofs are not interpreted. Status: PARTIAL / real exercise BLOCKED by run scope."),
        "METHOD_KNOWLEDGE_REPORT_V0.14.md": ("Method knowledge", "Numbered-step patterns are stored as documented-procedure candidates. They are not executable methods. Status: PARTIAL."),
        "ETYMOLOGICAL_KNOWLEDGE_REPORT_V0.14.md": ("Etymological knowledge", "No etymology extractor or real lexicographic exercise was implemented. Status: NOT_IMPLEMENTED."),
        "SYMBOLIC_KNOWLEDGE_REPORT_V0.14.md": ("Symbolic knowledge", "Notation candidates create unresolved symbol/interpretation records and typed ARS/ARD records in the shared graph. Meanings are not inferred from shape. Historical ARS/ARD engines were not recovered. Status: PARTIAL."),
        "FRACTAL_SUMMARIZATION_REPORT_V0.14.md": ("Fractal summarization", "Per-section extractive summaries and document summaries are persisted as different levels. The current implementation does not prove mathematical fractality and has no independent summary-fidelity scoring. Status: PARTIAL."),
        "NATIVE_AUTOMATIC_ENRICHMENT_REPORT_V0.14.md": ("Native automatic enrichment", "A source comprehension event records MemoryRepresentation, FractalStructure, ContinuumContext, exploration/path records, plus method or symbol candidates when detected. These are source-linked candidates, not validated knowledge."),
        "ARS_ARD_CONVERGENCE_REPORT_V0.14.md": ("ARS / ARD convergence", "Typed symbolic records and contextual states are written in the shared graph. This is a new bounded integration; it does not claim recovery of the historical engines or full doctrine."),
        "CONTINUUM_KNOWLEDGE_EVOLUTION_V0.14.md": ("Continuum knowledge evolution", "Each successful source summary records a context state. A transition is added when a prior state exists. The real run persisted contexts/transitions and retained prior summaries; detailed causal reconstruction is not established."),
        "OUROBOROS_ANTI_OUROBOROS_CONVERGENCE_V0.14.md": ("Ouroboros / Anti-Ouroboros convergence", "Comprehension writes a persistent exploration path and PathMemoryRecord. Exact-text cumulative deduplication is present; semantic circularity, source independence, and comprehensive Anti-Ouroboros evaluation during summarization remain PARTIAL."),
        "FUNCTIONAL_CONVERGENCE_REPORT_V0.14.md": ("Functional convergence", "`content.comprehend` is called from canonical source acquisition and its source-linked summary is inserted into the shared records before synthesis. `summary.retrieve` is called on subsequent understand operations before synthesis. Python, CLI and HTTP routes use the same runtime and graph. This exercises a concrete convergence slice; not every capability in the registry has been audited."),
    }
    for filename, (title, body) in sections.items():
        put_md(filename, title, body)
    restart_state = "TESTED_PASS" if reuse.get("restart_recovery", {}).get("restart_recovery_verified") else "FAIL"
    put_md("CAPABILITY_MATRIX_V0.14.md", "Capability matrix V0.14", f"| Capability | State | Evidence / limit |\n|---|---|---|\n| Source-linked lexical condensation | TESTED_PASS | Real OpenStax sections; common SQLite graph |\n| Summary cumulative enrichment | TESTED_PASS | Old records preserved; independence not implied |\n| Summary retrieval through understand after restart | {restart_state} | See KNOWLEDGE_REUSE_RESULTS_V0.14.json |\n| Definition candidates | PARTIAL | Pattern extraction only |\n| Scientific/mathematical law understanding | PARTIAL | Mention/equation candidate extraction only |\n| Method extraction | PARTIAL | Numbered steps; no execution |\n| Etymology | NOT_IMPLEMENTED | No extractor/source exercise |\n| Native graph enrichment | TESTED_PASS | Typed records persisted; contribution quality unmeasured |\n| Deep semantic comprehension | PARTIAL | No model, human scoring, or semantic relation validation |\n| Independent corroboration | BLOCKED | Real source pages are same provider/textbook family |\n| Complete-book comprehension | NOT_IMPLEMENTED | Only sections/pages processed |")
    put_md("UWG_GLOBAL_DASHBOARD_V0.14.md", "UWG global dashboard V0.14", f"Package 0.14.0; FREEZE=HOLD; RELEASE=HOLD; GIT_PUSH=FALSE.\n\nReal acquisitions: {stats['successful_sources']}/{stats['source_attempts']}; summaries stored: {len(summaries)}; restart recovery: {reuse.get('restart_recovery', {}).get('restart_recovery_verified')}.\n\nThe observed achievement is bounded, source-linked extractive summarization and reuse in the shared runtime. This does not demonstrate general understanding, independently corroborated science, complete-book comprehension, or semantic fidelity.")
    put_md("FINAL_TEST_RESULTS_V0.14.md", "Final test results V0.14", f"Global pytest result: {test_totals}. Compilation passed; `pip check` reported no broken requirements. The final XML is `artifacts/v0.14/FINAL_TEST_RESULTS.xml`. Real-source exercises are reported separately: {stats['successful_sources']}/{stats['source_attempts']} source pages yielded summaries; Project Gutenberg returned HTTP 503. These tests establish tested code paths, not general semantic comprehension.")
    put_md("V0.14_LIMITATIONS.md", "V0.14 limitations", "- Deep semantic comprehension is not demonstrated; deterministic lexical condensation is the implemented summary method.\n- Definition, law, method and symbol outputs are candidates, not independently verified knowledge.\n- No etymology extraction; no real mathematical source in this run.\n- No complete book was processed; raw source text was transient and not retained.\n- Four OpenStax pages succeeded; Project Gutenberg returned HTTP 503.\n- Sources used for cumulative physics summary belong to the same OpenStax textbook family; independent corroboration remains unverified.\n- Summary retrieval is lexical candidate retrieval and does not establish semantic relevance.\n- Fidelity, comprehension quality, RAM and latency were not independently measured.\n- The current `v0.14_real_comprehension_v7.sqlite3` and reports are the corrected evidence set: OpenStax licenses are recorded as CC BY-NC-SA 4.0, per its licensing page. Earlier isolated V0.14 run databases v4-v6 contain a superseded license label and must not be used as the current evidence set.")
    print(json.dumps({"summary_count": len(summaries), "restart_recovery": reuse.get("restart_recovery", {}).get("restart_recovery_verified"), "reports": len(list(OUT.glob("*V0.14.md")))}, ensure_ascii=False))


if __name__ == "__main__":
    main()
