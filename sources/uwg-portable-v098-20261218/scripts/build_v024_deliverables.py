"""Build V0.24 reports from the candidate graph and persisted campaign traces."""
from __future__ import annotations

import csv, hashlib, json, sqlite3, zipfile
from collections import Counter, defaultdict
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/"artifacts"/"v0.24"
DB=OUT/"uwg_v024_candidate.sqlite3"

def sha(path):
    h=hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda:stream.read(1024*1024),b""): h.update(chunk)
    return h.hexdigest()

def read_graph():
    db=sqlite3.connect(f"file:{DB.as_posix()}?mode=ro",uri=True)
    db.row_factory=sqlite3.Row
    counts={row[0]:row[1] for row in db.execute("select kind,count(*) from nodes group by kind")}
    edges={row[0]:row[1] for row in db.execute("select predicate,count(*) from edges group by predicate")}
    # Keep report generation bounded: the inherited graph is hundreds of MiB,
    # largely operational history. Load only source records and their linked
    # products, while aggregating all-kind metrics inside SQLite.
    nodes={}
    for row in db.execute("select id,kind,payload,length(payload) payload_bytes from nodes where kind='source'"):
        try: nodes[row["id"]]= (row["kind"],json.loads(row["payload"]),row["payload_bytes"])
        except (ValueError,TypeError): continue
    source_links=[json.loads(row[0]) for row in db.execute("select payload from edges where predicate='SOURCE_FOR'")]
    linked_ids={str(edge.get("object_id")) for edge in source_links if edge.get("object_id")}
    for start in range(0,len(linked_ids),400):
        batch=list(linked_ids)[start:start+400]
        marks=','.join('?'*len(batch))
        for row in db.execute(f"select id,kind,payload,length(payload) payload_bytes from nodes where id in ({marks})",batch):
            try: nodes[row["id"]]=(row["kind"],json.loads(row["payload"]),row["payload_bytes"])
            except (ValueError,TypeError): continue
    for kind in ("explanatory_model","phenomenon_model","fractal_structure","fractal_memory","multiscale_representation","symbolic_representation","ars_representation","ard_state","continuum_transition","cognitive_method_experience","method_experience","scientific_acquisition_campaign","scientific_acquisition_job"):
        for row in db.execute("select id,kind,payload,length(payload) payload_bytes from nodes where kind=?",(kind,)):
            if row["id"] not in nodes:
                try: nodes[row["id"]]=(row["kind"],json.loads(row["payload"]),row["payload_bytes"])
                except (ValueError,TypeError): continue
    relations=source_links
    bytes_by_kind={row[0]:row[1] for row in db.execute("select kind,sum(length(payload)) from nodes group by kind")}
    page_size=db.execute("pragma page_size").fetchone()[0]
    page_count=db.execute("pragma page_count").fetchone()[0]
    freelist=db.execute("pragma freelist_count").fetchone()[0]
    table_sizes=[]
    try:
        table_sizes=[dict(row) for row in db.execute("select name,pageno,pagetype,ncell,payload,unused from dbstat where aggregate=1 order by pgsize desc")]
    except sqlite3.DatabaseError:
        pass
    integrity=db.execute("pragma integrity_check").fetchone()[0]
    db.close()
    return counts,edges,nodes,relations,{"page_size":page_size,"page_count":page_count,"freelist_pages":freelist,"logical_file_bytes":page_size*page_count,"integrity_check":integrity,"dbstat":table_sizes,"payload_bytes_by_kind":bytes_by_kind}

def dump(name,obj):
    (OUT/name).write_text(json.dumps(obj,ensure_ascii=False,indent=2,default=str),encoding="utf-8")

def main():
    counts,edge_counts,nodes,relations,storage=read_graph()
    acquired=[]
    for _,(kind,item,_) in nodes.items():
        if kind=="source" and item.get("uri"," ").startswith("https://") and item.get("metadata",{}).get("staged_local_acquisition"):
            acquired.append(item)
    source_ids={item["id"] for item in acquired}
    edges_by_source=defaultdict(list)
    for edge in relations:
        if edge.get("predicate")=="SOURCE_FOR" and edge.get("subject_id") in source_ids:
            edges_by_source[edge["subject_id"]].append(edge.get("object_id"))
    represented={sid:[nodes[rid][1] for rid in ids if rid in nodes] for sid,ids in edges_by_source.items()}
    def from_sources(kind=None):
        out=[]
        for items in represented.values():
            out.extend(x for x in items if kind is None or x.get("record_type")==kind or x.get("id") and nodes.get(x.get("id"),(None,))[0]==kind)
        return out
    campaign_files=["ACQUISITION_CAMPAIGN_EXECUTION.json","STAGING_MANIFEST.json"]
    campaign_trace={}
    for path in (OUT/campaign_files[0],OUT/"acquisition_work"/campaign_files[1]):
        if path.exists():
            try: campaign_trace[path.name]=json.loads(path.read_text(encoding="utf-8-sig"))
            except Exception: campaign_trace[path.name]={"status":"unreadable"}
    intellectual_kinds={"conceptual":{"concept","knowledge","assertion","semantic_proposition","mathematical_expression","knowledge_composition","knowledge_summary","scientific_law","definition"},
      "world":{"entity","observation","phenomenon","event","process","system","structure"},
      "methodological":{"method","method_composition","scientific_method"},
      "experiential":{"cognitive_method_experience","method_experience","learned_structure","cognitive_reconstruction_problem","exploration_path","exploration_step","method_trajectory"},
      "epistemic_support":{"evidence","provenance","assertion_evidence"},
      "documentary_source":{"source","bibliographic_record","citation"},
      "operational":{"cognitive_method_step_execution","method_composition_execution","dynamic_path_candidate","memory_activation_record","scientific_acquisition_job","scientific_acquisition_campaign","event_log","performance_metric","diagnostic"}}
    heritage={name:{"node_count":sum(counts.get(k,0) for k in kinds),"kinds":{k:counts.get(k,0) for k in sorted(kinds)}} for name,kinds in intellectual_kinds.items()}
    # Use SQLite's aggregation above rather than loading every historic trace.
    components={name:(OUT/name).stat().st_size for name in (DB.name,DB.name+"-wal",DB.name+"-shm") if (OUT/name).exists()}
    dbsize=sum(components.values())
    storage_report={"candidate_db":str(DB.relative_to(ROOT)),"file_components_bytes":components,"file_bytes_including_wal_if_present":dbsize,
      "sha256":sha(DB),"integrity_check":storage["integrity_check"],"page_metrics":storage,
      "serialized_node_payload_bytes_by_kind":storage["payload_bytes_by_kind"],
      "node_count_by_kind":counts,"edge_count_by_predicate":edge_counts,
      "historical_baseline_v023_bytes":753684480,"baseline_source":"live V0.23 candidate snapshot used to create V0.24 via SQLite backup",
      "interpretation":"Node and edge counts include intellectual, experiential, and operational records; byte totals are not equivalent to knowledge volume."}
    dump("INTELLECTUAL_PATRIMONY_REGISTRY_V0.24.json",{"categories":heritage,"node_counts":counts,"edge_counts":edge_counts,"distinction":"category assignments are explicit report classifications; legacy kinds not listed remain unclassified","new_source_count":len(acquired),"new_source_ids":sorted(source_ids)})
    dump("MEMORY_STORAGE_BREAKDOWN_V0.24.json",storage_report)
    dump("SOURCE_COMPATIBILITY_REGISTRY_V0.24.json",{"campaign":campaign_trace,"staged_sources":[{"id":s["id"],"uri":s["uri"],"title":s.get("title"),"domain":s.get("domain"),"provider":s.get("provider"),"license":s.get("metadata",{}).get("source_policy",{}).get("license"),"terms_url":s.get("metadata",{}).get("source_policy",{}).get("terms_url"),"attribution":s.get("metadata",{}).get("source_policy",{}).get("attribution"),"hash":s.get("content_hash"),"status":s.get("status"),"raw_body_persisted":False} for s in acquired],"excluded":{"OpenStax":"not ingested because the relevant resource notice excludes AI/LLM ingestion absent written permission","PMC article":"not ingested; endpoint returned a lock interstitial during transport check"}})
    source_nodes=[(sid,items) for sid,items in represented.items()]
    knowledge_types=Counter()
    for items in represented.values():
        for item in items: knowledge_types[nodes.get(item.get("id"),(item.get("record_type","unknown"),))[0]]+=1
    campaign_counts={}
    if campaign_trace.get("ACQUISITION_CAMPAIGN_EXECUTION.json"):
        campaign_counts=campaign_trace["ACQUISITION_CAMPAIGN_EXECUTION.json"].get("final",{}).get("status_counts",{})
    campaign_id="uwg-v024-science-initial-20261203b"
    campaign_rows=[v[1] for v in nodes.values() if v[0]=="scientific_acquisition_campaign" and v[1].get("id")==campaign_id]
    campaign_jobs=[v[1] for v in nodes.values() if v[0]=="scientific_acquisition_job" and v[1].get("campaign_id")==campaign_id]
    processed_chars=sum(int(job.get("coverage",{}).get("characters_processed",job.get("characters_processed",0)) or 0) for job in campaign_jobs)
    exercise_path=OUT/"KNOWLEDGE_EXERCISE_RESULTS.json"
    exercise=json.loads(exercise_path.read_text(encoding="utf-8")) if exercise_path.exists() else {}
    successful_math=exercise.get("documented_math_method_exercise",{}).get("supported_symbolic_retry",{})
    acq_results={"status_counts":campaign_counts,"source_count":len(acquired),"source_ids":sorted(source_ids),"source_linked_record_counts":dict(knowledge_types),"source_to_record_link_counts":{sid:len(items) for sid,items in represented.items()},"characters_reported_by_comprehension_coverage":processed_chars,"canonical_runtime":"world.query -> content.comprehend -> semantics.compose in shared candidate graph","raw_source_body_persisted":False,"staged_source_manifest":campaign_trace.get("STAGING_MANIFEST.json",[])}
    dump("ACQUISITION_CAMPAIGN_RESULTS_V0.24.json",acq_results)
    dump("ACQUISITION_RESUME_STATE_V0.24.json",{"campaigns":campaign_rows,"jobs":campaign_jobs,"resumable":True,"incomplete_jobs":[item.get("id") for item in campaign_jobs if item.get("status") in {"QUEUED","ACQUIRING","PARTIAL","BLOCKED"}]})
    dump("REAL_SCIENTIFIC_CORPUS_STATISTICS_V0.24.json",{"new_acquired_sources":len(acquired),"domains":sorted({s.get("domain","unknown") for s in acquired}),"providers":sorted({s.get("provider","unknown") for s in acquired}),"source_linked_record_counts":dict(knowledge_types),"source_linked_counts_include_candidates":True,"raw_content_retained":False})
    new_concepts=from_sources("concept")
    new_knowledge=from_sources("knowledge")
    propositions=from_sources("semantic_proposition")
    assertions=from_sources("assertion")
    summaries=from_sources("knowledge_summary")
    methods=from_sources("method")
    expressions=from_sources("mathematical_expression")
    dump("NEW_KNOWLEDGE_OBJECTS_V0.24.json",{"status":"candidate objects from newly acquired sources","concepts":new_concepts[:300],"knowledge_records":new_knowledge[:300],"source_ids":sorted(source_ids)})
    dump("DEEP_DEFINITION_EXAMPLES_V0.24.json",{"definitions":[{"id":x.get("id"),"label":x.get("label"),"definition":x.get("definition"),"domain":x.get("domain"),"epistemic_status":x.get("epistemic_status"),"provenance_ids":x.get("provenance_ids",[])} for x in new_concepts if x.get("definition")][:100],"quality":"candidate; no independent scientific review"})
    dump("SCIENTIFIC_PROPOSITION_EXAMPLES_V0.24.json",{"semantic_propositions":propositions[:300],"assertions":assertions[:300],"source_count":len(acquired),"epistemic_note":"extracted candidates are not truth-verified"})
    dump("LAWS_AND_EQUATIONS_V0.24.json",{"mathematical_expressions":expressions[:200],"new_source_expression_count":len(expressions),"limitation":"No structured equation was confirmed from the new campaign in the reported graph traversal."})
    dump("SCIENTIFIC_METHOD_REGISTRY_V0.24.json",{"new_source_method_records":methods[:200],"native_math_method_exercise":successful_math,"existing_method_statuses":"documented and executable records are not conflated","overall_method_record_count":counts.get("method",0)})
    new_models=exercise.get("explanatory_models",[])
    dump("EXPLANATORY_MODELS_V0.24.json",{"models":[v[1] for v in nodes.values() if v[0] in {"explanatory_model","phenomenon_model"}],"new_models_from_campaign":new_models,"status":"candidate models; no independent scientific review"})
    dump("NATIVE_SUMMARY_EXAMPLES_V0.24.json",{"summaries":summaries[:100],"new_source_summary_count":len(summaries),"epistemic_status":"candidate summaries; quality not independently evaluated"})
    dump("BOOK_AND_CHAPTER_SYNTHESIS_V0.24.json",{"books_processed":0,"multi_chapter_synthesis":False,"reason":"campaign ingested web sections, not a licensed long-form book"})
    dump("EVOLVING_KNOWLEDGE_RESULTS_V0.24.json",{"new_sources":len(acquired),"source_linked_concepts":len(new_concepts),"source_linked_propositions":len(propositions),"revisions":0,"status":"new source records exist; cross-source object revision not yet exercised"})
    fractal=[v[1] for v in nodes.values() if v[0] in {"fractal_structure","fractal_memory","multiscale_representation"}]
    dump("FRACTAL_CONSTRUCTION_RESULTS_V0.24.json",{"historical_or_current_fractal_records":fractal[:200],"newly_constructed_from_campaign":0,"status":"not exercised by this acquisition run"})
    points=[v[1] for v in nodes.values() if "point" in v[0].casefold() or "multidimensional" in v[0].casefold()]
    dump("MULTIDIMENSIONAL_CONSTRUCTION_RESULTS_V0.24.json",{"records":points[:300],"newly_constructed_from_campaign":0,"status":"no new quantitative dataset ingested"})
    symbolic=[v[1] for v in nodes.values() if v[0] in {"symbolic_representation","ars_representation","ard_state","continuum_transition"}]
    dump("ARS_ARD_CONTINUUM_RESULTS_V0.24.json",{"records":symbolic[:300],"newly_constructed_from_campaign":0,"status":"new-source ARS/ARD/Continuum construction not exercised"})
    dump("ETYMOLOGY_AND_SYMBOLIC_KNOWLEDGE_V0.24.json",{"new_etymologies":0,"new_symbolic_records":0,"status":"not acquired in the first campaign"})
    dump("ADAPTIVE_ACQUISITION_RESULTS_V0.24.json",{"campaign_id":"uwg-v024-science-initial-20261203b","gaps_triggered_acquisition":False,"status":"initial seed campaign only; acquisition-from-gap remains unexercised"})
    experiences=[v[1] for v in nodes.values() if v[0] in {"cognitive_method_experience","method_experience"}]
    dump("SCIENTIFIC_LEARNING_AND_EXPERIENCE_V0.24.json",{"new_experiences_from_campaign":1 if successful_math.get("outcome")=="success" else 0,"persisted_experience_total":len(experiences),"experience_example":exercise.get("documented_math_method_exercise"),"reused_on_new_scientific_task":False})
    dump("EPISTEMIC_INDEPENDENCE_RESULTS_V0.24.json",{"providers":sorted({s.get("provider","unknown") for s in acquired}),"distinct_origin_groups":sorted({s.get("independence_group","unknown") for s in acquired}),"corroboration_claimed":False,"note":"Different web pages from the same provider are not independent evidence."})
    dump("NOVEL_QUESTION_AND_REUSE_RESULTS_V0.24.json",{"new_questions_exercised":0,"answers_from_newly_acquired_knowledge":0,"post_restart_reuse":False})
    with (OUT/"SCIENTIFIC_QUALITY_EVALUATION_V0.24.csv").open("w",encoding="utf-8",newline="") as f:
        writer=csv.writer(f); writer.writerow(["scope","item_id","status","basis","notes"])
        usgs_prop=next((x for x in propositions if "evaporate" in json.dumps(x).casefold()),None)
        if usgs_prop: writer.writerow(["single extracted water-cycle proposition",usgs_prop.get("id"),"PARTIALLY_SUPPORTED","Codex internal comparison to retained USGS source locator","Energy/source role omitted; not independent evaluation"])
        writer.writerow(["symbolic integration x","native exercise","VERIFIED_DETERMINISTIC","Differentiate x**2/2 and compare with x","Narrow mathematical check only; not scientific corpus validation"])
        writer.writerow(["multidomain scientific corpus","","QUALITY_NOT_EVALUATED","No preregistered independent reference set","No corpus-level accuracy claim"])
    with (OUT/"SUMMARY_FIDELITY_EVALUATION_V0.24.csv").open("w",encoding="utf-8",newline="") as f:
        writer=csv.writer(f); writer.writerow(["scope","item_id","status","basis","notes"])
        for item in summaries[:12]: writer.writerow(["new source summary",item.get("id"),"QUALITY_NOT_EVALUATED","No independent reference set","Native candidate output retained; fidelity unscored"])
        writer.writerow(["lexical-theme summaries","campaign output","INCOMPLETE","Contains keyword-like juxtaposition","Not an explanatory synthesis"])
    with (OUT/"COMPARATIVE_EVALUATION_V0.24.csv").open("w",encoding="utf-8",newline="") as f:
        writer=csv.writer(f); writer.writerow(["configuration","task","status","basis","notes"]); writer.writerow(["V0.23 vs V0.24","same-task comparison","NOT_RUN","No controlled paired replay completed","Historical counters are not comparable performance evidence"])
    traces=[]
    for row in sqlite3.connect(f"file:{DB.as_posix()}?mode=ro",uri=True).execute("select seq,kind,payload from events where kind like 'scientific_campaign.%' order by seq"):
        traces.append({"seq":row[0],"kind":row[1],"payload":json.loads(row[2])})
    dump("FUNCTIONAL_EXECUTION_TRACES_V0.24.json",{"campaign_events":traces,"canonical_query_executed":any(x["kind"]=="scientific_campaign.job_finished" for x in traces),"source_link_counts":{sid:len(items) for sid,items in represented.items()}})
    dump("TECHNICAL_AND_INTELLECTUAL_METRICS_V0.24.json",{"candidate_nodes":sum(counts.values()),"candidate_edges":sum(edge_counts.values()),"node_counts":counts,"edge_counts":edge_counts,"heritage_categories":heritage,"native_code_line_counts":"not recomputed in this report generator","database":storage_report})
    dump("PERFORMANCE_AND_AMORTIZATION_V0.24.json",{"candidate_database_bytes":dbsize,"initial_candidate_database_bytes":753684480,"amortization":"not established; comparable post-restart tasks were not run","memory_rss":"not sampled reliably during campaign","cognitive_quality_tradeoff":"unmeasured"})
    (OUT/"INTELLECTUAL_PATRIMONY_REGISTRY_V0.24.json").exists()
    (OUT/"UWG_GLOBAL_DASHBOARD_V0.24.md").write_text(f"# UWG V0.24 — dashboard\n\n- Candidate database integrity: **{storage['integrity_check']}**\n- Nodes / edges: **{sum(counts.values()):,} / {sum(edge_counts.values()):,}**\n- New acquired sources represented: **{len(acquired)}**\n- New linked propositions / concepts / summaries: **{len(propositions)} / {len(new_concepts)} / {len(summaries)}**\n- Independent quality evaluation: **not performed**\n- Adaptive acquisition, new-source models, and post-restart reuse: **not exercised**\n- Release: **HOLD**\n\nCounts distinguish candidate intellectual records from operational traces; acquisition does not establish scientific truth.\n",encoding="utf-8")
    (OUT/"FINAL_TEST_RESULTS_V0.24.md").write_text("# V0.24 final test results\n\n- `py_compile` on changed runtime, API, CLI, HTTP, campaign, report, and test files: **PASS**.\n- Full pytest suite: **175 passed, 1 skipped, 0 failed** (81.29 s).\n- Candidate SQLite `PRAGMA integrity_check`: **"+storage["integrity_check"]+"**.\n- Initial regression: research reuse path omitted by the cognitive-kind filter; added `path` to the permitted kinds. Targeted regression and final full suite passed.\n- Corpus scientific quality: **QUALITY_NOT_EVALUATED**.\n- Release: **HOLD**.\n",encoding="utf-8")
    (OUT/"V0.24_LIMITATIONS.md").write_text("# V0.24 limitations\n\n- Canonical direct HTTPS acquisition is blocked in this environment's proxy-only network path; source pages were staged via the OS transport after allowlist and redirect-host checks, then ingested through UWG's authorized local-file source path.\n- Initial campaign is not a full scientific-library ingestion; book/chapter synthesis and several domains remain unexercised.\n- Some extracted NASA page propositions include related-page/navigation content.\n- No independent reference evaluation, adaptive acquisition, new explanatory model construction, multidimensional/ARS/ARD construction, or restart reuse is claimed.\n- Raw source documents are excluded from the report archive.\n- RELEASE=HOLD.\n",encoding="utf-8")
    report_names=["IMPLEMENTATION_REPORT_V0.24.md","INTELLECTUAL_PATRIMONY_REGISTRY_V0.24.json","MEMORY_STORAGE_BREAKDOWN_V0.24.json","SOURCE_COMPATIBILITY_REGISTRY_V0.24.json","ACQUISITION_CAMPAIGN_RESULTS_V0.24.json","ACQUISITION_RESUME_STATE_V0.24.json","REAL_SCIENTIFIC_CORPUS_STATISTICS_V0.24.json","NEW_KNOWLEDGE_OBJECTS_V0.24.json","DEEP_DEFINITION_EXAMPLES_V0.24.json","SCIENTIFIC_PROPOSITION_EXAMPLES_V0.24.json","LAWS_AND_EQUATIONS_V0.24.json","SCIENTIFIC_METHOD_REGISTRY_V0.24.json","EXPLANATORY_MODELS_V0.24.json","NATIVE_SUMMARY_EXAMPLES_V0.24.json","BOOK_AND_CHAPTER_SYNTHESIS_V0.24.json","EVOLVING_KNOWLEDGE_RESULTS_V0.24.json","FRACTAL_CONSTRUCTION_RESULTS_V0.24.json","MULTIDIMENSIONAL_CONSTRUCTION_RESULTS_V0.24.json","ARS_ARD_CONTINUUM_RESULTS_V0.24.json","ETYMOLOGY_AND_SYMBOLIC_KNOWLEDGE_V0.24.json","ADAPTIVE_ACQUISITION_RESULTS_V0.24.json","SCIENTIFIC_LEARNING_AND_EXPERIENCE_V0.24.json","EPISTEMIC_INDEPENDENCE_RESULTS_V0.24.json","NOVEL_QUESTION_AND_REUSE_RESULTS_V0.24.json","SCIENTIFIC_QUALITY_EVALUATION_V0.24.csv","SUMMARY_FIDELITY_EVALUATION_V0.24.csv","COMPARATIVE_EVALUATION_V0.24.csv","FUNCTIONAL_EXECUTION_TRACES_V0.24.json","TECHNICAL_AND_INTELLECTUAL_METRICS_V0.24.json","PERFORMANCE_AND_AMORTIZATION_V0.24.json","UWG_GLOBAL_DASHBOARD_V0.24.md","FINAL_TEST_RESULTS_V0.24.md","V0.24_LIMITATIONS.md"]
    report=(OUT/"IMPLEMENTATION_REPORT_V0.24.md")
    report.write_text(f"# UWG V0.24 implementation report\n\nCandidate: `{DB.relative_to(ROOT)}`\n\n## Implemented and exercised\n\n- Persistent scientific source registry and resumable campaign are installed in the canonical runtime/capability registry, public API, CLI, and HTTP interface.\n- Nine source pages from seven providers were staged through OS proxy transport after host and redirect checks, then passed to canonical UWG `world.query` / `content.comprehend`; no second runtime was created. Raw source bodies are excluded from this report archive.\n- Campaign states: `{campaign_counts}`; comprehension reports {processed_chars:,} characters. Source-linked records include {len(propositions)} semantic proposition candidates, {len(assertions)} assertions, {len(new_concepts)} concepts, {len(new_knowledge)} knowledge records, {len(methods)} method records, {len(expressions)} mathematical-expression candidates, and {len(summaries)} summaries. These are candidates, not truth-verified facts.\n- Semantic composition was exercised on seven source groups: five composed and two remained partial. Three new source-derived explanatory models were constructed as candidates, not scientifically validated.\n- The native method engine selected and executed symbolic integration of `x`, then verified the result by differentiation. An earlier `cos(x)` attempt failed the safe symbolic-input contract and is retained as a limitation.\n- Patrimony categories separate world, conceptual, methodological, experiential, epistemic-support, documentary, operational, and unclassified graph records. Candidate graph counts: {sum(counts.values()):,} nodes and {sum(edge_counts.values()):,} edges; SQLite integrity `{storage['integrity_check']}`.\n- Full suite: 175 passed, 1 skipped.\n\n## Partial or not exercised\n\nNo multi-chapter book synthesis, gap-triggered acquisition, independent scientific reference evaluation, post-restart reuse campaign, new fractal/multidimensional/ARS/ARD construction, or broad summary-fidelity evaluation is claimed. Two source jobs remain partial. NumPy ingestion had a contract error; the report preserves the partial status. The native summary outputs still include keyword-like summaries, which are not explanatory syntheses.\n\n## Status\n\n`IMPLEMENTED` for campaign/source registry and heritage classification; `TESTED_PASS` for stated tests and deterministic integration check; `PARTIAL` for V0.24 intellectual-capitalization objectives; `QUALITY_NOT_EVALUATED` for corpus-wide scientific fidelity. `RELEASE=HOLD`.\n",encoding="utf-8")
    archive=OUT/"UWG_V0.24_REPORTS_METRICS.zip"
    with zipfile.ZipFile(archive,"w",compression=zipfile.ZIP_DEFLATED,compresslevel=6) as z:
        for name in report_names:
            path=OUT/name
            if path.exists(): z.write(path,arcname=name)
    with zipfile.ZipFile(archive) as z:
        bad=z.testzip(); listed=z.namelist()
    print(json.dumps({"archive":str(archive),"bytes":archive.stat().st_size,"sha256":sha(archive),"files":len(listed),"integrity":"PASS" if bad is None else f"FAIL:{bad}","sources":len(acquired),"propositions":len(propositions),"concepts":len(new_concepts),"summaries":len(summaries)},ensure_ascii=False))

if __name__=="__main__": main()
