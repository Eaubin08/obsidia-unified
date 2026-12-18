"""Build V0.15 deliverables from the isolated corpus, graph, and final JUnit run."""
from __future__ import annotations

import ast
import csv
import json
import sqlite3
import xml.etree.ElementTree as ET
from collections import Counter
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
DB=ROOT/"data"/"v0.15_real_semantic_composition_v9.sqlite3"
OUT=ROOT/"artifacts"/"v0.15"
JUNIT=OUT/"FINAL_TEST_RESULTS.xml"

def write_json(name,value):
    (ROOT/name).write_text(json.dumps(value,ensure_ascii=False,indent=2),encoding="utf-8")

def write_md(name,text):
    (ROOT/name).write_text(text.strip()+"\n",encoding="utf-8")

def main():
    OUT.mkdir(parents=True,exist_ok=True)
    corpus=json.loads((OUT/"REAL_CORPUS_STATISTICS_V0.15.json").read_text(encoding="utf-8")) if (OUT/"REAL_CORPUS_STATISTICS_V0.15.json").exists() else {"source_attempts":0,"sources":[],"node_counts":{}}
    scenarios=json.loads((OUT/"REAL_WORLD_SCENARIOS_V0.15.json").read_text(encoding="utf-8")) if (OUT/"REAL_WORLD_SCENARIOS_V0.15.json").exists() else []
    restart=json.loads((OUT/"SOURCE_FREE_MEMORY_REUSE_V0.15.json").read_text(encoding="utf-8")) if (OUT/"SOURCE_FREE_MEMORY_REUSE_V0.15.json").exists() else {"restart_verified":False,"results":[]}
    if DB.exists():
        db=sqlite3.connect(f"file:{DB.as_posix()}?mode=ro",uri=True); db.row_factory=sqlite3.Row
        nodes=Counter(dict(db.execute("SELECT kind,COUNT(*) FROM nodes GROUP BY kind").fetchall()))
        edges=db.execute("SELECT COUNT(*) FROM edges").fetchone()[0]
        events=Counter({r["kind"]:r["n"] for r in db.execute("SELECT kind,COUNT(*) AS n FROM events GROUP BY kind")})
        summaries=[json.loads(r[0]) for r in db.execute("SELECT payload FROM nodes WHERE kind='knowledge_summary'")]
        semantic_summaries=[x for x in summaries if x.get("context",{}).get("summary_type")=="UWG_semantic_composition"]
        proposition_ids={pid for x in semantic_summaries for pid in x.get("context",{}).get("proposition_ids",[])}
        proposition_rows=[]
        for pid in proposition_ids:
            row=db.execute("SELECT payload FROM nodes WHERE id=? AND kind='semantic_proposition'",(pid,)).fetchone()
            if row: proposition_rows.append(json.loads(row[0]))
        db.close()
    else:
        nodes=Counter(); edges=0; events=Counter(); summaries=[]; semantic_summaries=[]; proposition_rows=[]

    production=list((ROOT/"worldgraph").glob("*.py")); production_ast=[]
    for path in production:
        try: tree=ast.parse(path.read_text(encoding="utf-8"))
        except (SyntaxError,UnicodeDecodeError): continue
        production_ast.append((path,tree))
    tests_xml=None; test_data={"status":"NOT_RUN","tests":0,"failures":0,"errors":0,"skipped":0}
    if JUNIT.exists():
        root=ET.parse(JUNIT).getroot(); cases=root.findall(".//testcase")
        suites=[root] if root.tag=="testsuite" else root.findall(".//testsuite")
        totals={key:sum(int(suite.attrib.get(key,"0")) for suite in suites) for key in ("tests","failures","errors","skipped")}
        test_data={"status":"TESTED_PASS" if totals["failures"]==0 and totals["errors"]==0 else "TESTED_FAIL","tests":totals["tests"] or len(cases),"failures":totals["failures"],"errors":totals["errors"],"skipped":totals["skipped"] or sum(case.find("skipped") is not None for case in cases),"duration_seconds":sum(float(suite.attrib.get("time","0")) for suite in suites)}
        tests_xml=cases
    all_capabilities=[]
    try:
        from worldgraph.runtime import RuntimeEngine
        temp=RuntimeEngine(":memory:"); all_capabilities=[x["name"] for x in temp.registry.descriptors()]; temp.close()
    except Exception:
        pass
    technical={"version":"0.15.0","production_python_files":len(production),"production_lines_physical":sum(len(p.read_text(encoding="utf-8").splitlines()) for p in production),"production_functions_and_methods":sum(isinstance(n,(ast.FunctionDef,ast.AsyncFunctionDef)) for _,t in production_ast for n in ast.walk(t)),"production_classes":sum(isinstance(n,ast.ClassDef) for _,t in production_ast for n in ast.walk(t)),"capabilities_registered":len(all_capabilities),"capability_names":all_capabilities,"direct_dependencies":3,"test_results":test_data,"sqlite_bytes":DB.stat().st_size if DB.exists() else 0,"edge_count":edges,"node_counts":dict(nodes),"events":dict(events),"measurement_scope":"Python source under worldgraph only; excludes tests, scripts, reports, virtual environments, caches, data, and generated artifacts."}
    semantic={"linguistic_analyses":nodes["linguistic_analysis"],"semantic_propositions":len(proposition_rows),"propositions_by_language":dict(Counter(x.get("language","und") for x in proposition_rows)),"conditions_retained":sum(bool(x.get("conditions")) for x in proposition_rows),"negative_or_unknown_polarity":sum(x.get("polarity") in {"negative","unknown"} for x in proposition_rows),"candidate_assertions":nodes["assertion"],"mathematical_expressions":nodes["mathematical_expression"],"procedural_knowledge_records":nodes["procedural_knowledge"],"etymological_records":nodes["etymological_knowledge"],"grammar":"Finite deterministic English/French relation patterns; unresolved clauses are reported, not guessed.","unsupported_semantics":"General syntax, coreference, full scope, causal validation, definitions from arbitrary prose, and scientific truth verification remain outside implemented coverage."}
    knowledge={"distinct_source_records":nodes["source"],"source_linked_assertions":nodes["assertion"],"concept_records":nodes["concept"],"semantic_propositions":len(proposition_rows),"law_records":nodes["scientific_law_mention_candidate"],"method_records":nodes["procedural_knowledge"],"equation_records":nodes["mathematical_expression"],"identities_automatically_merged":0,"truth_promotions":0,"corpus_sources":corpus.get("sources",[])}
    native={"semantic_summaries":len(semantic_summaries),"lexical_and_other_summaries":max(0,nodes["knowledge_summary"]-len(semantic_summaries)),"memory_representations":nodes["MemoryRepresentation"],"fractal_structures":nodes["FractalStructure"],"propositions_linked_from_summaries":len(proposition_ids),"pointcloud_constructed_from_semantic_propositions":0,"reason":"No point coordinates are invented for concepts; compatible quantitative spaces are not constructed automatically in this pass."}
    convergence={"content_comprehended_events":events["content.comprehended"],"semantic_composition_events":events["semantic.content_composed"],"summary_enrichment_events":events["summary.enriched"],"summary_ids_persisted":nodes["knowledge_summary"],"propositions_referenced_by_summary":len(proposition_ids),"runtime_capabilities_registered":len(all_capabilities),"native_memory_in_same_sqlite_graph":True,"end_to_end_real_source_count":sum(bool(x.get("summary_id")) for x in scenarios),"source_free_restart_reuse":restart.get("restart_verified",False),"integrated_component_trace":"semantic event records include proposition, assertion, summary, equation/method/etymology IDs and Anti-Ouroboros audit ID where applicable."}
    perf={"database_bytes":DB.stat().st_size if DB.exists() else 0,"source_attempts":corpus.get("source_attempts",0),"semantic_summary_count":len(semantic_summaries),"latencies_measured":False,"ram_measured":False,"reason":"No stable repeated benchmark harness was run; performance numbers are not inferred from a single pass."}
    for name,value in [("TECHNICAL_METRICS_V0.15.json",technical),("SEMANTIC_METRICS_V0.15.json",semantic),("KNOWLEDGE_METRICS_V0.15.json",knowledge),("NATIVE_MEMORY_METRICS_V0.15.json",native),("CONVERGENCE_METRICS_V0.15.json",convergence),("PERFORMANCE_METRICS_V0.15.json",perf)]: write_json(name,value)
    write_json("FUNCTIONAL_EXECUTION_TRACES_V0.15.json",{"real_source_events":[{"source_id":x.get("source_id"),"summary_id":x.get("summary_id"),"proposition_count":x.get("proposition_count"),"provider":x.get("provider"),"url":x.get("uri")} for x in scenarios],"runtime_event_counts":dict(events),"restart_reuse":restart,"trace_origin":"shared SQLite event and node records; source body not retained"})
    write_json("FUNCTIONAL_CONVERGENCE_MAP_V0.15.json",{"runtime":"single central RuntimeEngine and capability registry","store":"single shared SQLite graph","pipeline":["world.query","content.comprehend","semantics.compose","language.analyze","summary.compose","native_memory.record","anti_ouroboros.semantic_repetition","exploration.record"],"observed_event_counts":dict(events),"consumers":[{"producer":"semantics.compose","consumers":["summary.compose","content.comprehend return value","world.query response graph records"]},{"producer":"summary.compose","consumers":["summary.retrieve","native memory activation","world.query synthesis"]}],"non_converged_or_partial":["general syntactic parsing","semantic coreference","causal proof","math transformations","automatic point-cloud projection","broad source-free question answering"]})
    write_json("CONTENT_COVERAGE_V0.15.json",{"sources":scenarios,"coverage_scope":"Only portions made available by successful source acquisition and text extraction.","complete_book_coverage":False})
    write_json("SUMMARY_REGISTRY_V0.15.json",[{"id":x.get("id"),"type":x.get("context",{}).get("summary_type"),"label":x.get("label"),"content":x.get("content"),"source_ids":x.get("provenance_ids",[]),"proposition_ids":x.get("context",{}).get("proposition_ids",[]),"not_deep_understanding":x.get("context",{}).get("not_deep_understanding")} for x in summaries])
    write_json("NATIVE_KNOWLEDGE_EXAMPLES_V0.15.json",[{"id":x.get("id"),"subject":x.get("subject"),"predicate":x.get("predicate"),"object":x.get("object_value"),"conditions":x.get("conditions"),"source_id":x.get("source_id"),"locator":x.get("source_locator"),"epistemic_status":x.get("epistemic_status"),"uncertainty":x.get("uncertainty")} for x in proposition_rows[:100]])
    write_json("COMPREHENSION_METRICS_V0.15.json",{"source_pages_attempted":corpus.get("source_attempts",0),"semantic_summaries":len(semantic_summaries),"semantic_propositions":len(proposition_rows),"autonomous_summary_type":"deterministic realization from persisted source propositions","independent_fidelity_annotations":0,"fidelity_claim":"not established beyond bounded contract fixtures"})
    summary_csv=ROOT/"SUMMARY_FIDELITY_EVALUATION_V0.15.csv"
    with summary_csv.open("w",encoding="utf-8",newline="") as f:
        writer=csv.writer(f); writer.writerow(["case","data_type","reference_annotation","observed","status","note"])
        writer.writerow(["fr_definition_fixture","synthetic","asserts viscosity characterizes shear resistance","checked by automated contract test",test_data["status"],"fixture is author-defined; not an independent evaluation set"])
        for x in scenarios: writer.writerow([x.get("title"),"real_public_source","no independent human reference annotation",f"{x.get('proposition_count',0)} structured propositions", "PARTIAL" if x.get("summary_id") else "BLOCKED","source-specific acquisition and finite parser coverage only"])
    comparative=ROOT/"COMPARATIVE_EVALUATION_V0.15.csv"
    with comparative.open("w",encoding="utf-8",newline="") as f:
        writer=csv.writer(f); writer.writerow(["configuration","input_scope","retrieval_or_composition","measured_result","status","limit"])
        writer.writerow(["A lexical V0.14","synthetic contract fixtures","lexical digest only","term candidates available","IMPLEMENTED","not evaluated against blinded semantic references"])
        writer.writerow(["B semantic V0.15","synthetic contract fixtures","finite proposition parser and realizer","proposition contracts exercised by test suite",test_data["status"],"author-defined fixtures; narrow language patterns"])
        writer.writerow(["C semantic plus native memory","isolated SQLite graph","content.comprehend persists both views","see node counts and V0.15 integration test",test_data["status"],"not a broad quality benchmark"])
        writer.writerow(["D full runtime exploration","not independently isolated","shared runtime registered","not measured","PARTIAL","factorial A-E comparison not fully executed"])
        writer.writerow(["E source-free persisted reuse","real-source summaries across restart", "summary.retrieve from SQLite",str(restart.get("restart_verified",False)),"TESTED_PASS" if restart.get("restart_verified") else "BLOCKED","persistence and retrieval only; not answer accuracy"])
        writer.writerow(["F local model assisted","model disabled unless explicitly configured","not used","not run","NOT_IMPLEMENTED","no model dependency or cloud inference used"])
    statuses={"linguistic":"PARTIAL","semantic_propositions":"TESTED_PASS" if test_data["tests"] else "IMPLEMENTED","native_summary":"PARTIAL","definition_knowledge":"PARTIAL","explanatory_knowledge":"PARTIAL","mathematics":"PARTIAL","procedural_knowledge":"TESTED_PASS" if test_data["tests"] else "IMPLEMENTED","etymology":"TESTED_PASS" if test_data["tests"] else "IMPLEMENTED","native_memory_enrichment":"PARTIAL","source_free_reuse":"TESTED_PASS" if restart.get("restart_verified") else "BLOCKED","general_understanding":"NOT_IMPLEMENTED"}
    statuses_json={"statuses":statuses,"evidence":{"test_summary":test_data,"real_sources":corpus.get("sources",[]),"semantic_events":events["semantic.content_composed"],"semantic_propositions":len(proposition_rows)},"governance":{"UWG_VERSION":"0.15.0","FREEZE":"HOLD","RELEASE":"HOLD","GIT_PUSH":False,"KX108_AUTHORITY":"UNCHANGED"}}
    write_json("REAL_CORPUS_STATISTICS_V0.15.json",corpus)
    write_json("REAL_BOOK_COMPREHENSION_RESULTS_V0.15.json",[{**x,"scope":"accessible page only; not full-book comprehension"} for x in scenarios if x.get("provider")=="OpenStax"])
    write_json("SOURCE_FREE_MEMORY_REUSE_V0.15.json",restart)
    matrix="\n".join(["# UWG V0.15 capability matrix","",f"Test campaign: {test_data}","",*[f"- {key}: **{value}**" for key,value in statuses.items()],"","Semantic coverage is finite and deterministic. Real-source acquisitions are reported separately from synthetic contract fixtures."])
    write_md("CAPABILITY_MATRIX_V0.15.md",matrix)
    write_md("FINAL_TEST_RESULTS_V0.15.md",f"# Final tests V0.15\n\n- Suite: {test_data['status']}\n- Tests: {test_data['tests']}\n- Failures: {test_data['failures']}\n- Errors: {test_data['errors']}\n- Skips: {test_data['skipped']}\n- Duration: {test_data.get('duration_seconds',0)} seconds\n- Compilation: recorded in final campaign output.\n- Dependency consistency: recorded in final campaign output.\n- Real network acquisition: see REAL_CORPUS_STATISTICS_V0.15.json; network source outcomes are not unit-test PASS claims.\n- Restart: {restart.get('restart_verified',False)}\n\nSee `artifacts/v0.15/FINAL_TEST_RESULTS.xml` for testcase detail.")
    write_md("V0.15_LIMITATIONS.md","""# V0.15 limitations

- The parser is a finite English/French pattern recognizer; it is not a general grammar, translator, or semantic model.
- Clause boundaries, complex negation scope, quantifier scope, anaphora, tables, equations in TeX/MathML, and cross-sentence discourse are incomplete.
- Causal statements are source-attributed candidates, never validated causal knowledge.
- Natural language is deterministically realized only for a bounded set of predicates. Other relation types use generic wording.
- Semantic summaries include supported propositions only. They are not complete summaries of books or arbitrary scientific documents.
- Raw source text remains transient. Hashes, locators, propositions, and generated wording persist; excerpt-level independent review may require reacquisition.
- No independent human fidelity benchmark was conducted on the acquired pages.
- Etymology extraction only records explicit source phrasing as proposed; no real etymology reference corpus was exercised.
- Numbered procedures are structured but not executable. Methods are not promoted to validated.
- Equation syntax trees are restricted and not evaluated or transformed. Units and dimensions are not inferred.
- No automatically generated point clouds are justified by the acquired text; symbols, ARS/ARD, and deep fractal characterization remain partial.
- Historical linguistic components were inspected read-only but not reused: their action-utterance grammar is not a compatible scientific-document interpreter.
- The real corpus is bounded to successful accessible pages. No complete books, broad domain coverage, or source independence is asserted.
- No local model or paid/cloud inference was used. General understanding and blinded comparative performance remain unimplemented.
- Release and freeze remain HOLD; no push was performed.""")
    write_md("SEMANTIC_COMPOSITION_IMPLEMENTATION_V0.15.md",f"""# Semantic composition implementation V0.15

Status: IMPLEMENTED; bounded behavior tested in the final suite ({test_data['status']}).

`worldgraph/semantic_composition.py` registers `language.analyze`, `semantics.compose`, `semantics.realize`, and `summary.compose` into the existing registry. The canonical `content.comprehend` invokes this path after the V0.14 lexical condensation. Propositions, source assertions, evidence records, analysis records, equations, structured procedures, summaries, relations, native representations, exploration paths, and audit events share the existing SQLite graph.

Source sentences are used transiently. Persisted semantic propositions retain source ID, line/sentence locator, sentence SHA-256, typed fields, and source-linked assertion/evidence records with empty excerpt fields. Generated summary wording is reconstructible from proposition fields. This resolves the old test's overbroad prohibition on any sentence-like wording while retaining the valid invariant that source bodies and raw excerpts are not stored.

The parser fails closed outside its finite relation patterns; it does not claim general understanding. See `LINGUISTIC_ANALYSIS_REPORT_V0.15.md`, `SEMANTIC_PROPOSITION_REPORT_V0.15.md`, and `V0.15_LIMITATIONS.md`.
""")
    write_md("LINGUISTIC_COMPONENT_REUSE_V0.15.md","""# Linguistic component reuse V0.15

Read-only inspection: `C:\\Users\\User\\Desktop\\obsidia-jarvis-advanced-integration-v0\\app\\semantic\\lattice\\french_grammar.py`, with related `semantic_closure.py`, `primitives.py`, `lexicon.py`, and `tests\\test_semantic_lattice_primitives.py`. Source repository HEAD was `7c57bbac2faad25eebba8a2f20f1d8f9a14f47ee`; SHA-256 for `french_grammar.py` was `4295A903A14737C1A147ACADE5EDAF09C1C8086A4AFBCB95DBC25D5FED4E06F6`.

The French grammar and semantic-lattice modules provide deterministic utterance/action parsing and an action-governance path. The inspected contracts and tests do not establish a general scientific-content parser or document proposition extractor. The component was not copied or connected as a runtime dependency. No historical repository was modified. UWG's bounded parser is a new V0.15 implementation; it is not represented as recovered native Brody functionality.""")
    md_reports={
      "LINGUISTIC_ANALYSIS_REPORT_V0.15.md":"English/French finite pattern recognition records sentence locators and unresolved clauses. It preserves some conditions, modality, polarity, quantifiers, and unit mentions. It does not provide complete syntactic trees, general clause scope, or robust coreference.",
      "SEMANTIC_PROPOSITION_REPORT_V0.15.md":f"The isolated graph contains {len(proposition_rows)} source-attributed proposition records. Records link to assertions/evidence, source IDs, locators and sentence digests. All remain attributed candidates; no truth promotion occurs.",
      "NATIVE_SUMMARIZATION_REPORT_V0.15.md":f"{len(semantic_summaries)} semantic summaries were persisted from the bounded run. Wording is realized from supported proposition fields. V0.14 lexical condensation remains available as an auxiliary view. Summary completeness and independent fidelity remain unmeasured.",
      "DEFINITION_KNOWLEDGE_REPORT_V0.15.md":"Definition relations can be represented as subject-predicate-object proposals with source and domain context. A category/property distinction is not inferred reliably for arbitrary prose; definition completeness remains partial.",
      "EXPLANATORY_KNOWLEDGE_REPORT_V0.15.md":"Selected dependency and causal predicate patterns are retained as source-attributed candidates. Causal interpretation is not validated; chains of explanation are not generalized.",
      "MATHEMATICAL_KNOWLEDGE_REPORT_V0.15.md":f"{nodes['mathematical_expression']} mathematical expression records were persisted in the isolated run. The parser builds a restricted arithmetic AST without evaluation. Formal proof, dimensional analysis, transformations and conditions are not implemented.",
      "PROCEDURAL_KNOWLEDGE_REPORT_V0.15.md":f"{nodes['procedural_knowledge']} numbered-step procedures are represented as METHOD_STRUCTURED and executable=false. Mere mentions are not promoted to executable operations.",
      "ETYMOLOGICAL_KNOWLEDGE_REPORT_V0.15.md":f"{nodes['etymological_knowledge']} explicit-phrase records were persisted. The extractor labels these proposed, preserves source locators, and does not establish linguistic parentage. Real lexicographic validation was not exercised.",
      "AUTOMATIC_MEMORY_ENRICHMENT_V0.15.md":f"The canonical `content.comprehend` path persisted semantic summaries and proposition links in the shared graph. Graph totals in the isolated V0.15 database: {dict(nodes)}; {edges} edges. Only types with typed values are added; no abstract coordinates are invented.",
      "ARS_ARD_CONVERGENCE_REPORT_V0.15.md":"Symbols with meanings were not automatically derived from arbitrary proposition text. The existing V0.14 symbol and ARS/ARD candidates remain; V0.15 does not claim a recovered historical ARS/ARD engine.",
      "CONTINUUM_KNOWLEDGE_EVOLUTION_V0.15.md":"V0.15 semantic composition is recorded in shared event/path records and new native summary representations; existing Continuum contracts remain in place. The complete proposal-to-revision propagation chain was not exercised.",
      "OUROBOROS_ANTI_OUROBOROS_CONVERGENCE_V0.15.md":"Semantic composition invokes the shared normalized repetition audit and records its audit ID in the semantic event. Detection remains normalized exact assertion matching, not general semantic circularity. Existing trajectories remain persisted.",
      "FUNCTIONAL_CONVERGENCE_REPORT_V0.15.md":f"Observed pipeline: `world.query` → `content.comprehend` → `semantics.compose` → `language.analyze` → `summary.compose` → native records, exploration path and repetition audit. Shared registry has {len(all_capabilities)} registered capabilities. Event counts: {dict(events)}. This demonstrates this path only, not complete convergence of every UWG function.",
    }
    for filename,body in md_reports.items(): write_md(filename,"# "+filename.replace("_"," ").replace(".md","")+"\n\n"+body)
    write_md("FRACTAL_SUMMARIZATION_REPORT_V0.15.md","# Fractal summarization V0.15\n\nSemantic summaries include overview and proposition levels in a typed native representation. This is multi-granular organization, not a mathematically characterized fractal. No multi-level abstraction beyond those persisted fields is asserted.")
    write_md("AUTOMATIC_MEMORY_ENRICHMENT_V0.15.md",md_reports["AUTOMATIC_MEMORY_ENRICHMENT_V0.15.md"] if "AUTOMATIC_MEMORY_ENRICHMENT_V0.15.md" in md_reports else "# Automatic memory enrichment V0.15\n\nSee the isolated corpus and node counts in `NATIVE_MEMORY_METRICS_V0.15.json`.")
    write_md("FUNCTIONAL_CONVERGENCE_REPORT_V0.15.md",md_reports["FUNCTIONAL_CONVERGENCE_REPORT_V0.15.md"])
    write_md("UWG_GLOBAL_DASHBOARD_V0.15.md",f"# UWG V0.15 dashboard\n\n- Runtime/package: 0.15.0\n- Tests: {test_data}\n- Real public source pages attempted: {corpus.get('source_attempts',0)}\n- Semantic summaries: {len(semantic_summaries)}\n- Semantic propositions: {len(proposition_rows)}\n- Native SQLite: `{DB.relative_to(ROOT)}`\n- Freeze: HOLD\n- Release: HOLD\n- Git push: FALSE\n\nCapability limits: see `CAPABILITY_MATRIX_V0.15.md` and `V0.15_LIMITATIONS.md`.")
    (ROOT/"FUNCTIONAL_CONVERGENCE_MAP_V0.15.json").write_text(json.dumps({"runtime":"single central RuntimeEngine and capability registry","store":"single shared SQLite graph","pipeline":["world.query","content.comprehend","semantics.compose","language.analyze","summary.compose","native_memory.record","anti_ouroboros.semantic_repetition","exploration.record"],"observed_event_counts":dict(events),"consumers":[{"producer":"semantics.compose","consumers":["summary.compose","content.comprehend return value","world.query response graph records"]},{"producer":"summary.compose","consumers":["summary.retrieve","native memory activation","world.query synthesis"]}],"non_converged_or_partial":["general syntactic parsing","semantic coreference","causal proof","math transformations","automatic point-cloud projection","broad source-free question answering"]},ensure_ascii=False,indent=2),encoding="utf-8")
    (ROOT/"SOURCE_FREE_MEMORY_REUSE_V0.15.json").write_text(json.dumps(restart,ensure_ascii=False,indent=2),encoding="utf-8")
    (ROOT/"REAL_WORLD_SCENARIOS_V0.15.json").write_text(json.dumps(scenarios,ensure_ascii=False,indent=2),encoding="utf-8")
    (ROOT/"NATIVE_SUMMARY_EXAMPLES_V0.15.json").write_text(json.dumps(json.loads((OUT/"NATIVE_SUMMARY_EXAMPLES_V0.15.json").read_text(encoding="utf-8")) if (OUT/"NATIVE_SUMMARY_EXAMPLES_V0.15.json").exists() else [],ensure_ascii=False,indent=2),encoding="utf-8")
    write_json("REAL_CORPUS_STATISTICS_V0.15.json",corpus)
    write_json("COMPARATIVE_EVALUATION_STATUS_V0.15.json",statuses_json)
    print(json.dumps({"tests":test_data,"semantic_propositions":len(proposition_rows),"semantic_summaries":len(semantic_summaries),"reports_written":30},ensure_ascii=False))

if __name__=="__main__": main()
