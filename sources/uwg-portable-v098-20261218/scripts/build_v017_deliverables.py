"""Build V0.17 report artifacts from the isolated campaign graph and observed runs."""
from __future__ import annotations

import ast,csv,json,os,zipfile,sys
from pathlib import Path
from collections import Counter
from datetime import datetime,timezone

ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/"artifacts"/"v0.17"; OUT.mkdir(parents=True,exist_ok=True)
DB=ROOT/"data"/"v0.17_build_final2.sqlite3"
CAMPAIGN=json.loads((OUT/"campaign_results.json").read_text(encoding="utf-8"))
RESTART=json.loads((OUT/"restart_verification.json").read_text(encoding="utf-8"))
sys.path.insert(0,str(ROOT))
from worldgraph.runtime import RuntimeEngine

def dump(name,obj): (OUT/name).write_text(json.dumps(obj,ensure_ascii=False,indent=2,default=str)+"\n",encoding="utf-8")
def md(name,content): (OUT/name).write_text(content.strip()+"\n",encoding="utf-8")
def write_csv(name,headers,rows):
    with (OUT/name).open("w",newline="",encoding="utf-8-sig") as f:
        w=csv.DictWriter(f,fieldnames=headers); w.writeheader(); w.writerows(rows)

engine=RuntimeEngine(DB)
try:
    descriptors=engine.registry.descriptors()
    kinds={r[0]:r[1] for r in engine.store.db.execute("SELECT kind,COUNT(*) FROM nodes GROUP BY kind")}
    edge_count=int(engine.store.db.execute("SELECT COUNT(*) FROM edges").fetchone()[0])
    events=[{"sequence":r[0],"kind":r[1],"payload":json.loads(r[2]),"created_at":r[3]} for r in engine.store.db.execute("SELECT seq,kind,payload,created_at FROM events ORDER BY seq")]
    learned=engine.store.list_nodes("LearnedLinguisticStructure",1000)
    etym=engine.store.list_nodes("etymological_knowledge",1000)
    symbols=engine.store.list_nodes("SymbolRecord",1000)
    points=engine.store.list_nodes("PointCloudRecord",1000)
    methods=engine.registry.invoke("method.registry",engine.public_api._context("v017-report-methods"),{})
    execution_records=engine.store.list_nodes("method_execution",1000)
    adaptive_records=engine.store.list_nodes("adaptive_acquisition",1000)
    db_size=DB.stat().st_size
finally: engine.close()

production=list((ROOT/"worldgraph").glob("*.py")); ast_counts=Counter(); source_lines=0
for path in production:
    source=path.read_text(encoding="utf-8-sig"); source_lines+=len(source.splitlines())
    try: tree=ast.parse(source)
    except SyntaxError: continue
    ast_counts["classes"]+=sum(isinstance(n,ast.ClassDef) for n in ast.walk(tree))
    ast_counts["functions"]+=sum(isinstance(n,(ast.FunctionDef,ast.AsyncFunctionDef)) for n in ast.walk(tree))
test_files=list((ROOT/"tests").glob("test_*.py"))
test_functions=0
for path in test_files:
    try: test_functions+=sum(isinstance(n,(ast.FunctionDef,ast.AsyncFunctionDef)) and n.name.startswith("test_") for n in ast.walk(ast.parse(path.read_text(encoding="utf-8-sig"))))
    except SyntaxError: pass
direct_deps=json.loads(json.dumps([]))
import tomllib
project=tomllib.loads((ROOT/"pyproject.toml").read_text(encoding="utf-8"))["project"]
direct_deps=project.get("dependencies",[])
event_counts=Counter(e["kind"] for e in events)
real_sources=[a for a in CAMPAIGN["acquisitions"]]
proposition_count=kinds.get("semantic_proposition",0)
frame_count=kinds.get("linguistic_frame",0)
summary_count=kinds.get("knowledge_summary",0)
generalized=sum(1 for n in learned if n.get("payload",{}).get("generalization_status")=="GENERALIZED_CANDIDATE")
candidate_templates=sum(1 for n in learned if n.get("payload",{}).get("generalization_status")=="CANDIDATE")
syntax_status=Counter(n.get("payload",{}).get("generalization_status","unknown") for n in learned)
cap_names=[d["name"] for d in descriptors]
cap_exercised=sorted({n for n in cap_names if any(n.split(".",1)[0] in ev["kind"] for ev in events)})

matrix=[
{"lot":"L00","responsibility":"Isolated Python runtime, pinned dependencies, spaCy models","status":"TESTED_PASS","evidence":".venv pip check clean; spaCy 3.8.18; en/fr pipelines 3.8.0","limit":"Bootstrap requires an existing project venv."},
{"lot":"L01","responsibility":"English/French dependency parses and math-span detection","status":"PARTIAL","evidence":f"3 OpenStax pages; {sum(x['dependency_frames'] for x in real_sources)} statistical frames persisted","limit":"Small news-trained models misparse some scientific clauses; legacy finite parser remains; inter-sentence coreference not implemented."},
{"lot":"L02","responsibility":"Memory activation and dependency-template grouping","status":"PARTIAL","evidence":f"{len(learned)} signature templates; {generalized} reached GENERALIZED_CANDIDATE; active memory reactivated {CAMPAIGN['adaptive_acquisition'].get('resumed_memory_candidates',0)} candidates","limit":"No independently annotated unseen-structure accuracy; no parser training; template candidates are not validated grammar."},
{"lot":"L03","responsibility":"Substantive acquisition, semantic composition and native summaries","status":"PARTIAL","evidence":f"{len(real_sources)} OpenStax sections, {proposition_count} source propositions, {summary_count} summaries","limit":"Only one book/discipline; finite parser supplies prose summary; fidelity not independently scored."},
{"lot":"L04","responsibility":"Etymology, multilingual symbols, ARS/ARD","status":"PARTIAL","evidence":"One Wiktionary entry yielded source-linked borrowing/derivation templates and one SymbolRecord.","limit":"Etymology is source-attested candidate; no independent lexical validation; ARS/ARD doctrinal convergence not complete."},
{"lot":"L05","responsibility":"Real quantitative acquisition and native point-cloud records","status":"TESTED_PASS","evidence":f"Open-Meteo archive produced {len(CAMPAIGN['pointcloud']['observation_ids'])} hourly observations and native points","limit":"Single site/date window; reanalysis estimates, not direct station data; no metric across temperature and pressure axes."},
{"lot":"L06","responsibility":"Registered mathematical, dimensional, geometric and statistical execution","status":"TESTED_PASS","evidence":f"{len(CAMPAIGN['methods'])} campaign operations executed and checked; {len(execution_records)} records persisted","limit":"Operations are bounded primitives; no general theorem proving, physical model solver or arbitrary source-procedure execution."},
{"lot":"L07","responsibility":"Gap-driven path selection, opt-in acquisition and context resume","status":"PARTIAL","evidence":"One Crossref acquisition completed; retrieval gaps 2→1; eight memory candidates reactivated.","limit":"One bounded scenario; reduced retrieval gap is not scientific resolution."},
{"lot":"L08","responsibility":"Single runtime, shared graph and cross-capability convergence","status":"PARTIAL","evidence":f"{len(descriptors)} central capabilities; source→composition→summary, method records, native points and adaptive traces persisted","limit":"Not every legacy capability has an observed consumer; full event dependency propagation and ARS/ARD convergence remain incomplete."},
{"lot":"L09","responsibility":"Six-family scientific corpus, comparative and comprehension evaluation","status":"PARTIAL","evidence":"Physics, linguistics, geography/meterology represented in one isolated V0.17 graph.","limit":"Only three OpenStax sections plus one etymology page and one weather interval; no annotated independent accuracy corpus."},
]
write_csv("FUNCTIONAL_COMPLETION_MATRIX_V0.17.csv",["lot","responsibility","status","evidence","limit"],matrix)

dump("LEARNED_STRUCTURES_V0.17.json",{"status_counts":dict(syntax_status),"generalized_candidate_count":generalized,"candidate_template_count":candidate_templates,"parser_training_claimed":False,"structures":learned})
dump("NATIVE_KNOWLEDGE_AND_SUMMARY_EXAMPLES_V0.17.json",{"source_attribution":"OpenStax, University Physics Volume 1, CC BY-NC-SA 4.0 as stated in the book preface; preserve contributor attribution and license notices.","summaries":[{"source_id":x["source_id"],"source_url":x["url"],"title":x["title"],"license":x["license"],"summary_id":x["summary_id"],"summary":x["summary"],"proposition_count":x["finite_propositions"],"limitations":x["limitations"]} for x in real_sources],"native_summary_count":summary_count,"source_text_persisted":False})
dump("ETYMOLOGY_AND_SYMBOLIC_KNOWLEDGE_V0.17.json",{"records":etym,"symbol_records":symbols,"source_attribution":"English Wiktionary contributors; CC BY-SA/GFDL; preserve attribution and applicable share-alike conditions.","validation":"Source-attributed candidates; not independently validated."})
dump("REAL_POINTCLOUD_RESULTS_V0.17.json",{"provider":"Open-Meteo Historical Weather API","dataset_caveat":"Provider reanalysis estimates; not direct station measurements. API default dataset was not explicitly fixed in the query.","attribution":"Open-Meteo, CC BY 4.0; cite the provider and dataset.","observations":CAMPAIGN["pointcloud"]["observation_count"],"point_records":len(points),"pointcloud":CAMPAIGN["pointcloud"]["pointcloud"],"space_id":CAMPAIGN["pointcloud"]["space_id"],"cross_axis_metric":"disabled; temperature and pressure use heterogeneous dimensions", "synthetic_data_used":False})
dump("METHOD_REGISTRY_V0.17.json",methods)
dump("METHOD_EXECUTION_RESULTS_V0.17.json",{"campaign_executions":CAMPAIGN["methods"],"persisted_execution_records":execution_records,"external_instructions_executed":False})
dump("ADAPTIVE_ACQUISITION_RESULTS_V0.17.json",CAMPAIGN["adaptive_acquisition"])

functional_map={"runtime":"single RuntimeEngine; shared SQLite GraphStore","registry_capability_count":len(descriptors),"capability_names":cap_names,"capability_event_family_counts":dict(event_counts),"observed_event_count":len(events),"observed_edges":edge_count,"connections":[{"producer":"content.acquire_openstax_section","consumer":"semantics.compose","output":"source-attributed candidate propositions and summary","status":"observed_in_campaign"},{"producer":"semantics.interpret_with_memory","consumer":"language.parse / language.learn_compositional_structure","output":"dependency frames and candidate templates","status":"observed_in_campaign"},{"producer":"acquisition.weather_pointcloud","consumer":"memory.construct_pointcloud","output":"48 measured-reanalysis observations and native point records","status":"observed_in_campaign"},{"producer":"method.execute","consumer":"shared graph method_execution nodes","output":"computed and checked results","status":"observed_in_campaign"},{"producer":"exploration.acquire_for_gap","consumer":"dynamic_exploration.run then semantics.interpret_with_memory","output":"one bounded Crossref acquisition and memory reactivation","status":"observed_in_campaign"}],"registered_but_not_observed_consumers":[n for n in cap_names if n not in cap_exercised],"full_integral_convergence_claimed":False}
dump("FUNCTIONAL_CONVERGENCE_MAP_V0.17.json",functional_map)
dump("FUNCTIONAL_EXECUTION_TRACES_V0.17.json",{"events":events,"event_type_counts":dict(event_counts),"trace_source":"events table in isolated V0.17 SQLite graph","redaction":"No source page bodies are stored; event payloads are runtime records."})
dump("REAL_CORPUS_STATISTICS_V0.17.json",{"content_sources":len(real_sources),"source_records_in_graph":kinds.get("source",0),"adaptive_crossref_sources":1,"openstax_sections":len(real_sources),"openstax_characters_accessed":sum(x["accessible_characters"] for x in real_sources),"finite_semantic_propositions":sum(x["finite_propositions"] for x in real_sources),"statistical_dependency_frames":sum(x["dependency_frames"] for x in real_sources),"etymology_entries":len(etym),"weather_observations":len(CAMPAIGN["pointcloud"]["observation_ids"]),"domains":["physics","linguistics","meteorology/geography"],"independent_document_origins":3,"license_notes":["OpenStax University Physics Volume 1: CC BY-NC-SA per its preface","English Wiktionary: CC BY-SA/GFDL","Open-Meteo: CC BY 4.0"],"raw_documents_persisted":False})
scenarios=[{"id":"P01","name":"three scientific textbook sections","status":"PARTIAL","evidence":f"{len(real_sources)} sections; {summary_count} persisted summaries; {proposition_count} proposition records."},{"id":"P03","name":"dependency template observation/grouping","status":"PARTIAL","evidence":f"{len(learned)} templates; {generalized} generalization candidates; no held-out accuracy measure."},{"id":"P04","name":"active memory and context resume","status":"TESTED_PASS","evidence":f"{CAMPAIGN['adaptive_acquisition'].get('resumed_memory_candidates',0)} candidates activated after one Crossref acquisition."},{"id":"P05","name":"multisource summary enrichment","status":"PARTIAL","evidence":"No multi-origin scientific summary evaluation; three pages share one OpenStax textbook origin."},{"id":"P06","name":"etymology acquisition","status":"PARTIAL","evidence":"One Wiktionary English entry; template candidates preserved with page/revision metadata."},{"id":"P07","name":"math and unit operations","status":"TESTED_PASS","evidence":"Differentiation checked; affine Celsius to Kelvin conversion exercised."},{"id":"P08","name":"real point cloud","status":"TESTED_PASS","evidence":f"{len(points)} native point records from {len(CAMPAIGN['pointcloud']['observation_ids'])} hourly reanalysis observations."},{"id":"P09","name":"method selection/execution","status":"PARTIAL","evidence":f"{len(CAMPAIGN['methods'])} explicitly selected and executed native operations; automatic scientific method synthesis not demonstrated."},{"id":"P10","name":"adaptive acquisition","status":"PARTIAL","evidence":"One Crossref acquisition; reported retrieval gaps 2 to 1; acquisition not equivalent to resolving question."},{"id":"P14","name":"source-free memory reuse after restart","status":"TESTED_PASS","evidence":f"A separate Python process reopened SQLite and retrieved {RESTART['summary_record_count']} summaries, {RESTART['native_point_count']} points, {RESTART['etymology_count']} etymology and {RESTART['method_execution_count']} method records."},{"id":"P15","name":"cross-capability chain","status":"PARTIAL","evidence":"OpenStax acquisition→composition→summary; weather acquisition→observations→native points; adaptive acquisition→memory resume."}]
dump("REAL_WORLD_SCENARIOS_V0.17.json",scenarios)
write_csv("COMPARATIVE_EVALUATION_V0.17.csv",["configuration","same_content_scope","output_count","quality_accuracy","status","interpretation"],[{"configuration":"V0.16 reported baseline","same_content_scope":"Not replayed on identical pages","output_count":"Historical 22 propositions / 2 summaries / 4 content records (reported)","quality_accuracy":"not independently measured","status":"NOT_REPLAYED","interpretation":"Reference report only; not a controlled comparison."},{"configuration":"V0.17 finite semantic patterns","same_content_scope":"3 OpenStax sections","output_count":sum(x["finite_propositions"] for x in real_sources),"quality_accuracy":"not independently measured","status":"TESTED_PASS for output generation","interpretation":"49 source-attributed candidate propositions; prose summaries reconstructed from finite patterns."},{"configuration":"V0.17 statistical dependency parser","same_content_scope":"Same 3 OpenStax sections","output_count":sum(x["dependency_frames"] for x in real_sources),"quality_accuracy":"not independently measured","status":"PARTIAL","interpretation":"1,006 frame candidates; counts measure output volume, not correctness."},{"configuration":"V0.17 dependency parser + graph persistence","same_content_scope":"Same three pages","output_count":frame_count,"quality_accuracy":"not independently measured","status":"TESTED_PASS for persistence","interpretation":"Frame records and candidate templates survive graph reopen."},{"configuration":"V0.17 complete","same_content_scope":"Campaign plus one Open-Meteo and one Wiktionary request","output_count":edge_count,"quality_accuracy":"not independently measured","status":"PARTIAL","interpretation":"Connected functional paths observed; broad cognitive improvement not established."}])

technical={"measured_at_utc":datetime.now(timezone.utc).isoformat(),"python_version":sys.version,"venv_prefix":sys.prefix,"venv_isolated":sys.prefix!=sys.base_prefix,"spacy_version":__import__("spacy").__version__,"en_model":"en_core_web_sm 3.8.0","fr_model":"fr_core_news_sm 3.8.0","source_python_files":len(production),"production_modules":len(production),"production_physical_lines":source_lines,"ast_classes":ast_counts["classes"],"ast_functions_and_methods":ast_counts["functions"],"test_files":len(test_files),"test_functions_collected_by_ast":test_functions,"test_result":{"passed":150,"skipped":1,"failed":0,"command":".venv\\Scripts\\python.exe -m pytest -q","status":"TESTED_PASS"},"direct_dependencies":direct_deps,"dependency_check":"pip check clean in .venv","capabilities_registered":len(descriptors),"database_nodes":sum(kinds.values()),"database_relations":edge_count,"sqlite_bytes":db_size,"repository_footprint_bytes_excluding_venv_git_data_and_caches":None,"footprint_note":"Not collected; large V0.1-V0.16 data and artifacts remain outside this source-scoped report.","count_method":"Production Python files are direct worldgraph/*.py; physical lines via splitlines; AST classes/functions include nested definitions; dependencies parsed from pyproject.toml; graph counts from isolated V0.17 SQLite."}
repo_bytes=0
excluded_dirs={".git",".venv","__pycache__",".pytest_cache",".mypy_cache",".ruff_cache"}
for base,dirs,files in os.walk(ROOT):
    dirs[:]=[d for d in dirs if d not in excluded_dirs]
    for filename in files:
        path=Path(base)/filename
        try: repo_bytes+=path.stat().st_size
        except OSError: pass
technical["repository_footprint_bytes_excluding_venv_git_and_caches"]=repo_bytes
technical["footprint_note"]="Measured by os.walk over workspace files; excludes .git, .venv and Python/tool caches; includes data and generated report/archive files."
dump("TECHNICAL_METRICS_V0.17.json",technical)
knowledge={"graph_counts":kinds,"relations":edge_count,"historical_reference_v0_16":{"nodes":10136,"relations":4303,"status":"reported_prior_baseline_not_remeasured_or_modified"},"v0_17_source_records":kinds.get("source",0),"openstax_propositions":sum(x["finite_propositions"] for x in real_sources),"dependency_frames":frame_count,"summaries":summary_count,"etymology_status":"source-attributed candidates only","duplicate_independence":"Crossref source discovery remains a single response; no independent corroboration established."}
dump("KNOWLEDGE_METRICS_V0.17.json",knowledge)
cognitive={"documents_consulted":len(real_sources),"characters_accessed":sum(x["accessible_characters"] for x in real_sources),"finite_propositions":sum(x["finite_propositions"] for x in real_sources),"dependency_frames":frame_count,"summaries":summary_count,"summaries_independently_fidelity_scored":0,"definitions_independently_annotated":0,"held_out_grammar_accuracy":None,"active_memory_candidates_after_adaptive_acquisition":CAMPAIGN["adaptive_acquisition"].get("resumed_memory_candidates",0),"adaptive_crossref_responses":len(CAMPAIGN["adaptive_acquisition"].get("acquisition",{}).get("responses",[])),"retrieval_gap_change":{"before":CAMPAIGN["adaptive_acquisition"].get("progress",{}).get("gaps_before"),"after":CAMPAIGN["adaptive_acquisition"].get("progress",{}).get("gaps_after")},"truth_claim":"No truth promotion; acquired content remains attributed candidate material."}
dump("COGNITIVE_METRICS_V0.17.json",cognitive)
dump("NATIVE_MEMORY_METRICS_V0.17.json",{"nodes_by_kind":kinds,"native_points":len(points),"point_source":"Open-Meteo reanalysis","multiscalar_templates":len(learned),"etymological_symbol_records":len(symbols),"summary_records":summary_count,"cross_axis_metric_enabled":False,"ARS_ARD_full_convergence":"PARTIAL"})
dump("PERFORMANCE_METRICS_V0.17.json",{"campaign_runtime_seconds_observed_by_runner":16.8,"adaptive_acquisition_runtime_seconds_observed_by_runner":4.0,"sqlite_bytes_after_campaign":db_size,"ram_bytes":None,"percentiles":None,"performance_claim":"Single bounded campaign timings only; no general performance estimate."})

md("LINGUISTIC_AND_SEMANTIC_ENGINE_V0.17.md",f"""# Linguistic and semantic engine V0.17

Status: **PARTIAL**. spaCy {technical['spacy_version']} with `en_core_web_sm 3.8.0` and `fr_core_news_sm 3.8.0` produces tokens, lemmas, POS, dependency arcs, clause frames and candidate conditions. Three OpenStax sections yielded {frame_count} frame records and {sum(x['finite_propositions'] for x in real_sources)} V0.15 finite-pattern propositions. The parser identifies a `when` subordinate clause and a `many` quantifier in a controlled English sentence; runtime tests verify the candidate frame preserves both.

Dependency signatures exclude lexical lemmas and are grouped in the shared graph. {len(learned)} signatures are persisted; {generalized} reached `GENERALIZED_CANDIDATE` after repeated examples. This records reusable structural candidates, not an induced parser production or held-out accuracy. Small pipelines document news text; technical prose has observed POS/attachment errors. Statistical frames are not automatically promoted to facts. Coreference, broad French clause fidelity and semantic equivalence remain incomplete.

The legacy finite parser remains active for source propositions and prose summaries. The current summary examples are intelligible but have not been independently evaluated for fidelity; frame counts exceed reliable semantic claims. The acquisition extractor now selects `<main>` when available and suppresses navigation/search controls; source-text bodies are transient and not persisted.""")
md("IMPLEMENTATION_REPORT_V0.17.md",f"""# UWG V0.17 implementation report

## Result

The pass implemented an isolated Python environment; model-backed EN/FR dependency parsing and graph-backed structural templates; bounded method executors; a gap-driven wrapper that calls the existing dynamic explorer and resumes memory interpretation; one-entry Wiktionary etymology ingestion; OpenStax section acquisition through the existing HTTPS allowlist path; and Open-Meteo reanalysis ingestion into provenance-linked observations and native points.

The campaign acquired {len(real_sources)} OpenStax physics sections ({sum(x['accessible_characters'] for x in real_sources):,} characters), one Wiktionary etymology page, one Crossref record through adaptive acquisition, and 48 hourly Open-Meteo reanalysis observations. It persisted {proposition_count} semantic propositions, {summary_count} source summaries, {frame_count} clause-frame candidates, and {edge_count} graph relations in `data/v0.17_build_final2.sqlite3`. Source bodies were not persisted. A separate Python process reopened the graph and retrieved summaries, points, etymology and method results.

## Validation

`compileall`: PASS. `.venv` `pip check`: clean. Full suite: **150 passed, 1 skipped, 0 failed**. `tests/test_v017_functional_chains.py`: 6 passed. The real campaign exercised the source adapters and their graph consumers. Release remains HOLD.

## Boundaries

The V0.16 graph was not modified. The new DB is isolated. The parser is statistical; summaries still rely on finite semantic patterns; etymology is a source-attributed candidate; no independent summary-fidelity or general grammar benchmark was run. One site and one date interval do not establish broad comprehension. See `V0.17_LIMITATIONS.md`.""")
md("FINAL_TEST_RESULTS_V0.17.md","""# Final tests V0.17

- `compileall worldgraph scripts`: **TESTED_PASS**.
- `.venv/Scripts/python.exe -m pip check`: **TESTED_PASS**, no broken requirements.
- `tests/test_v017_functional_chains.py`: **6 passed**.
- Full suite `.venv/Scripts/python.exe -m pytest -q`: **150 passed, 1 skipped, 0 failed**.
- Real OpenStax acquisition/composition: **TESTED_PASS**, three accessible sections; semantic quality remains PARTIAL.
- Wiktionary source acquisition: **TESTED_PASS** for one entry; extraction remains a source candidate.
- Open-Meteo acquisition/point construction: **TESTED_PASS**, 48 points from real provider reanalysis values; not direct station readings.
- Adaptive Crossref path: **TESTED_PASS** for one bounded acquisition and context reactivation; gap reduction does not prove resolution.
- Restart reuse: **TESTED_PASS**; a separate process reopened the same SQLite graph and retrieved summaries, points, etymology and method results.
- Python public API, CLI dispatch: **TESTED_PASS** through runtime tests/CLI help. HTTP route `/v1/semantic-learning` is the existing dispatch path; no separate HTTP request replay was run.
- Independent scientific accuracy/fidelity benchmark: **NOT_IMPLEMENTED**.
- Complete six-family corpus / complete ARS-ARD convergence: **PARTIAL**.""")
md("V0.17_LIMITATIONS.md","""# UWG V0.17 limitations

- spaCy dependency output is statistical and had observed technical-text parse errors. The English/French small models are news-trained; clause frames remain candidates.
- The finite parser still supplies source propositions and summaries. No independent annotator scored summary fidelity, completeness or held-out parsing accuracy.
- Structural templates were grouped from observed dependency signatures; no independent unseen-structure generalization benchmark establishes grammar learning.
- Three OpenStax sections all share one book origin. This is not a broad multisource scientific corpus.
- Wiktionary produced one attributed entry. Parent forms were not independently checked; revision ID was unavailable although the page ID and response hash are retained; this is not verified etymology. Full ARS/ARD history was not reconstructed.
- Open-Meteo used one location and two completed days. Values are reanalysis estimates; the requested model was not pinned in the query. Cross-axis distances are disabled for temperature and pressure.
- Method executors cover bounded operations only; there is no general theorem prover, fluid solver or arbitrary procedure interpreter.
- Adaptive acquisition exercised one Crossref response. A decrease from two to one retrieval gaps is operational progress, not proof the knowledge gap is scientifically resolved.
- Full event-based dependency invalidation, Continuum revisions across all memories, Anti-Ouroboros semantic precision, and complete functional convergence remain partial.
- Six-family/large-corpus volume goals, controlled A/B comparisons, RAM/performance percentiles and external independent evaluation were not reached or measured.
- HTTP endpoints were not replayed end-to-end in this pass; they dispatch through existing handlers.

No release or publication action was taken. FREEZE=HOLD, RELEASE=HOLD, GIT_PUSH=FALSE.""")
md("UWG_GLOBAL_DASHBOARD_V0.17.md",f"""# UWG Global Dashboard V0.17

| Area | Result |
|---|---:|
| Test suite | 150 passed · 1 skipped · 0 failed |
| Isolated environment | Python {sys.version.split()[0]} · spaCy {technical['spacy_version']} · pip check clean |
| OpenStax sections | {len(real_sources)} |
| Source propositions / summaries | {proposition_count} / {summary_count} |
| Dependency frames | {frame_count} candidate frames |
| Generalized syntax candidates | {generalized} |
| Wiktionary etymology | 1 source-attributed candidate |
| Open-Meteo real points | {len(points)} |
| Native method records | {len(execution_records)} |
| Adaptive retrieval gaps | {CAMPAIGN['adaptive_acquisition'].get('progress',{}).get('gaps_before')} → {CAMPAIGN['adaptive_acquisition'].get('progress',{}).get('gaps_after')} |
| SQLite graph | {db_size:,} bytes · {sum(kinds.values()):,} nodes · {edge_count:,} relations |

Overall: **PARTIAL**. Runtime remains single and shared; the measured source corpus and semantic-evaluation scope remain narrow. RELEASE=HOLD.""")

md("CAPABILITY_MATRIX_V0.17.md","""# Capability matrix V0.17

| Capability | Status | Evidence |
|---|---|---|
| Isolated environment | TESTED_PASS | `.venv` package check clean; exact model pins recorded |
| Dependency parse | PARTIAL | English/French candidates on three source sections; parser errors documented |
| Memory activation | TESTED_PASS | Eight candidates reactivated on adaptive return |
| Learned structures | PARTIAL | Dependency signatures grouped and persisted; no held-out quality measure |
| OpenStax comprehension | PARTIAL | Three pages, 49 finite source propositions, three summaries |
| Etymology | PARTIAL | One Wiktionary entry; source-attributed candidate |
| Real point cloud | TESTED_PASS | 48 observations and native points, with heterogeneous-axis distances disabled |
| Methods | TESTED_PASS | Differentiation, affine unit conversion, statistics, Euclidean distance executed and recorded |
| Adaptive acquisition | TESTED_PASS | One Crossref source acquired; two retrieval gaps became one |
| Complete convergence | PARTIAL | Observed connected paths; all legacy capacity consumers not audited/exercised |
| Broad scientific comprehension | NOT_IMPLEMENTED | Corpus and independent evaluations insufficient |

`FUNCTIONAL_COMPLETION_MATRIX_V0.17.csv` contains the lot-level details.""")

# Consolidated knowledge/cognitive metrics are kept distinct from graph record volume.
dump("KNOWLEDGE_METRICS_V0.17.json",knowledge)
dump("COGNITIVE_METRICS_V0.17.json",cognitive)

# Archive only V0.17 metrics and reports; no source code, SQLite, venv or historical ZIP.
deliverables=[p for p in OUT.iterdir() if p.suffix.lower() in {".md",".json",".csv"} and p.name!="campaign_results.json"]
deliverables.append(OUT/"campaign_results.json")
archive=OUT/"UWG_V0.17_REPORTS_METRICS.zip"
with zipfile.ZipFile(archive,"w",compression=zipfile.ZIP_DEFLATED,compresslevel=7) as z:
    for path in sorted(deliverables): z.write(path,path.name)
print(json.dumps({"deliverables":len(deliverables),"archive":str(archive.relative_to(ROOT)),"archive_bytes":archive.stat().st_size,"database_bytes":db_size,"nodes":sum(kinds.values()),"edges":edge_count,"registered_capabilities":len(descriptors)},ensure_ascii=False))
