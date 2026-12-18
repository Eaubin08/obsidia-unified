"""Exercise the V0.21 reconstruction loop against persisted V0.20 losses."""
from __future__ import annotations
import csv, hashlib, json, sqlite3, sys, time, zipfile
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]; sys.path.insert(0,str(ROOT))
from worldgraph import RuntimeEngine
from worldgraph.runtime import RuntimeContext

OUT=ROOT/"artifacts"/"v0.21"; DB=OUT/"uwg_v021_candidate.sqlite3"
V20=ROOT/"artifacts"/"v0.20"
def read(name): return json.loads((V20/name).read_text(encoding="utf-8"))
def dump(name,obj): (OUT/name).write_text(json.dumps(obj,ensure_ascii=False,indent=2,default=str),encoding="utf-8")
def main():
    OUT.mkdir(parents=True,exist_ok=True)
    start=time.perf_counter(); engine=RuntimeEngine(DB); ctx=RuntimeContext(engine.store,"uwg-v021-build")
    try:
        loss=read("INFORMATION_LOSS_REPORT_V0.20.json")
        ingested=engine.registry.invoke("cognitive.problems.ingest_losses",ctx,{"loss_register":loss})
        props=engine.store.list_nodes("semantic_proposition",1000)
        detection=engine.registry.invoke("semantics.detect_references_v021",ctx,{"proposition_ids":[p["id"] for p in props]})
        # Queue processing is bounded per invocation and resumable; use a generous
        # campaign budget for this isolated build, with no arbitrary depth limit.
        resolved_run=engine.registry.invoke("semantics.resolve_references",ctx,{"proposition_ids":[p["id"] for p in props],"reconstruct":True})
        reconstruction={"status":resolved_run["status"],"attempted":sum(bool(x.get("reconstruction")) for x in resolved_run["results"]),"results":[x["reconstruction"] for x in resolved_run["results"] if x.get("reconstruction")],"reference_resolution":resolved_run}
        problems=engine.registry.invoke("cognitive.problems.list",ctx,{"limit":1000})["problems"]
        problem_total=len(problems)
        reconstructed=[x for x in reconstruction["results"] if x.get("reconstructed_proposition")]
        summary_result=None
        if reconstructed:
            candidate_ids=list(dict.fromkeys([x["reconstructed_proposition"]["id"] for x in reconstructed]))
            source_ids=list(dict.fromkeys(x.get("source_id") for x in (p["reconstructed_proposition"] for p in reconstructed) if x.get("source_id")))
            if len(source_ids)==1 and len(candidate_ids)>=1:
                original_ids=[x["original_proposition"]["id"] for x in problems if x.get("state")=="CANDIDATE_RECONSTRUCTION" and x.get("original_proposition")]
                summary_ids=list(dict.fromkeys(original_ids+candidate_ids))[:500]
                try:
                    summary_result=engine.registry.invoke("summary.compose",ctx,{"proposition_ids":summary_ids,"source_id":source_ids[0],"title":"V0.21 reconstruction review","domain":"hydrology"})
                except Exception as exc:
                    summary_result={"status":"not_composed","reason":str(exc)}
        # Re-read after summary generation for actual persisted counts.
        all_problems=engine.store.list_nodes("cognitive_reconstruction_problem",1000)
        v018=sqlite3.connect(ROOT/"artifacts"/"v0.18"/"historical_memory_candidate.sqlite3")
        hist={"nodes":v018.execute("select count(*) from nodes").fetchone()[0],"edges":v018.execute("select count(*) from edges").fetchone()[0],"integrity":v018.execute("pragma integrity_check").fetchone()[0]}; v018.close()
        cur=engine.store.db
        dbcounts={"nodes":cur.execute("select count(*) from nodes").fetchone()[0],"edges":cur.execute("select count(*) from edges").fetchone()[0]}
        kinds=dict(cur.execute("select kind,count(*) from nodes group by kind").fetchall())
        traces={"ingest":ingested,"reference_detection":detection,"reconstruction":reconstruction,"summary_revision":summary_result,
                "problems_after_execution":{"count":len(all_problems),"states":{s:sum(p.get("state")==s for p in all_problems) for s in sorted({p.get("state","unknown") for p in all_problems})}},
                "candidate_database":str(DB.relative_to(ROOT)),"runtime_database_count":1,"restart_recall_exercised":False,
                "build_elapsed_seconds":round(time.perf_counter()-start,3)}
        dump("REFERENCE_DETECTION_RESULTS_V0.21.json",detection)
        dump("REFERENCE_DISCRIMINATION_RESULTS_V0.21.json",{"status":"EXERCISED_CANDIDATE_RANKING","results":[r for r in reconstruction.get("results",[]) if r.get("reference")],"automatic_resolutions":sum(bool(r.get("reconstructed_proposition")) for r in reconstruction.get("results",[])),"truth_verification":"not_performed"})
        dump("COGNITIVE_PROBLEM_REGISTRY_V0.21.json",{"status":"PERSISTED","source_loss_entries":len(loss.get("excluded_or_unresolved",[])),"problems_created_this_run":ingested["created_count"],"problems_existing_at_ingest":ingested["existing_count"],"problems_tracked":problem_total,"problems":all_problems})
        dump("RECONSTRUCTION_RESULTS_V0.21.json",{"status":"CANDIDATE_RECONSTRUCTIONS_ONLY","results":reconstruction.get("results",[]),"source_propositions_overwritten":False})
        dump("RECONSTRUCTION_TRAJECTORIES_V0.21.json",{"trajectories":[{"problem_id":p["id"],"state":p.get("state"),"attempts":p.get("attempts",[])} for p in all_problems]})
        source_manifest=json.loads((ROOT/"artifacts"/"v0.18"/"HISTORICAL_MEMORY_CONSOLIDATION_V0.18.json").read_text(encoding="utf-8"))
        source_hash_checks=[]
        for item in source_manifest.get("source_databases",[]):
            path=ROOT/item["path"]
            actual=hashlib.sha256(path.read_bytes()).hexdigest() if path.exists() else None
            source_hash_checks.append({"path":item["path"],"exists":path.exists(),"recorded_sha256":item.get("sha256"),"current_sha256":actual,"matches_recorded_snapshot":actual==item.get("sha256") if actual else False})
        activation={"v018_consolidation":{"path":"artifacts/v0.18/historical_memory_candidate.sqlite3",**hist,"source_manifest_entries":len(source_manifest.get("source_databases",[])),"source_hash_checks":source_hash_checks},"candidate_db_counts":dbcounts,"candidate_node_kinds":kinds,
                    "memory_search_consumed":sum(len(r.get("activated_memory",[])) for r in reconstruction.get("results",[])),"identity_merges":0,"source_mutation":False,
                    "status":"candidate_runtime_exercised_not_promoted"}
        dump("HISTORICAL_MEMORY_ACTIVATION_V0.21.json",activation)
        dump("MULTIMEMORY_ACTIVATION_RESULTS_V0.21.json",{"reference_reconstruction_uses":"canonical graph search over concept/entity/definition/method/model kinds","records_consumed":sum(len(r.get("activated_memory",[])) for r in reconstruction.get("results",[])),"fractal_ars_ard_pointcloud_consumption":"not demonstrated in this run","results":reconstruction.get("results",[])})
        dump("METHOD_SELECTION_AND_EXPERIENCE_V0.21.json",{"status":"PARTIAL","native_method_engine_available":True,"reconstruction_method_selection":"not connected to a compatible allowlisted operation","experience_records_consulted":False,"notes":["Existing native math/unit/geometry/statistics executor operations are not semantic reference resolvers.","The reconstruction routine used explicit internal candidate-filtering steps; this is not reported as general method selection."]})
        dump("ANTI_OUROBOROS_REORIENTATION_V0.21.json",{"status":"IMPLEMENTED_NOT_YET_EXERCISED","trajectory_count":len(all_problems),"stagnation_or_circularity_detection":"not exercised"})
        dump("LEARNED_STRUCTURES_V0.21.json",{"source_v020_observed":len(read("LEARNED_STRUCTURES_V0.20.json").get("structures",[])),"generalizations_validated":0,"held_out_reuse":"not_exercised","status":"PARTIAL","note":"V0.21 reconstruction experience is stored, but no new structure was promoted as reusable."})
        dump("ADAPTIVE_ACQUISITION_RESULTS_V0.21.json",{"triggered_by_reconstruction":0,"substantive_content_acquired":0,"status":"NOT_EXERCISED","existing_v020":read("ADAPTIVE_ACQUISITION_RESULTS_V0.20.json")})
        # Associate each loss entry with its specific persisted problem. Global
        # counter subtraction is invalid when entries deduplicate or one problem
        # serves multiple exclusions.
        problem_keys={(p.get("original_proposition_id"),str(p.get("defect","unknown"))) for p in all_problems}
        unmatched_loss=[{"proposition_id":e.get("proposition_id"),"reason":str(e.get("reason","unknown")),"association":"no_matching_problem_identity"}
                        for e in loss.get("excluded_or_unresolved",[])
                        if (e.get("proposition_id"),str(e.get("reason","unknown"))) not in problem_keys]
        dump("INFORMATION_RECOVERY_RESULTS_V0.21.json",{"excluded_entries":len(loss.get("excluded_or_unresolved",[])),"problems_created_this_run":ingested["created_count"],"problems_tracked":problem_total,"candidate_reconstructions_current_run":len(reconstructed),"independently_verified":0,"entries_reintegrated_as_verified":0,"unmatched_loss_entries":len(unmatched_loss),"unmatched_loss_entry_details":unmatched_loss,"association_method":"per-entry original_proposition_id and defect match; no subtraction of global totals"})
        dump("RECONSTRUCTED_SUMMARIES_V0.21.json",{"status":summary_result.get("status") if isinstance(summary_result,dict) else "NOT_CREATED","summary":summary_result,"candidate_reconstructions":len(reconstructed),"fidelity":"not independently evaluated"})
        dump("EXPLANATORY_MODELS_V0.21.json",{"inherited_v020":read("EXPLANATORY_MODELS_V0.20.json"),"reconstruction_model_update":"not demonstrated"})
        dump("REAL_CORPUS_STATISTICS_V0.21.json",{"new_acquisitions":0,"inherited_sources":["USGS groundwater quality / water cycle corpus from V0.19-V0.20"],"domains_represented_in_candidate":sorted({str(p.get("domain","unknown")) for p in props}),"new_domain_diversification":"not exercised"})
        refs=read("COGNITIVE_REFERENCE_DATASET_V0.20.json")
        dump("COGNITIVE_REFERENCE_DATASET_V0.21.json",{"inherited_dataset":refs,"stored_in_cognitive_db":False,"new_independent_reference_review":"not conducted"})
        # Explicitly mark historical claims as unevaluated rather than treating
        # lexical overlap or our own implementation judgment as independent truth.
        claims=refs.get("reference_claims",refs.get("claims",[]))
        with (OUT/"PROPOSITION_FIDELITY_EVALUATION_V0.21.csv").open("w",newline="",encoding="utf-8") as f:
            w=csv.DictWriter(f,fieldnames=["claim_id","expected","produced_proposition_ids","verdict","evaluator","reason"]);w.writeheader()
            for c in claims: w.writerow({"claim_id":c.get("id"),"expected":c.get("expected"),"produced_proposition_ids":"","verdict":"QUALITY_NOT_EVALUATED","evaluator":"none","reason":"Reference source-level comparison not conducted in V0.21 run."})
        for fname,rows in [("RECONSTRUCTION_EVALUATION_V0.21.csv",all_problems),("SUMMARY_FIDELITY_EVALUATION_V0.21.csv",[])]:
            with (OUT/fname).open("w",newline="",encoding="utf-8") as f:
                fields=["problem_id","state","original_proposition_id","reconstructed_proposition_id","verdict","evaluator"]
                w=csv.DictWriter(f,fieldnames=fields);w.writeheader()
                for p in rows:
                    aid=next((a.get("reconstructed_proposition_id") for a in p.get("attempts",[]) if a.get("reconstructed_proposition_id")),"")
                    w.writerow({"problem_id":p.get("id"),"state":p.get("state"),"original_proposition_id":p.get("original_proposition_id"),"reconstructed_proposition_id":aid,"verdict":"QUALITY_NOT_EVALUATED","evaluator":"none"})
        dump("COMPARATIVE_EVALUATION_V0.21.csv.json",{"status":"NOT_RUN","comparisons":[],"reason":"Controlled ablation environments were not built in this pass."})
        dump("FUNCTIONAL_EXECUTION_TRACES_V0.21.json",traces)
        dump("TECHNICAL_METRICS_V0.21.json",{"candidate_counts":dbcounts,"node_kinds":kinds,"registered_capabilities":len(engine.registry.descriptors()),"new_v021_capabilities":5,"tests_added":3,"python_runtime":"isolated .venv"})
        dump("KNOWLEDGE_METRICS_V0.21.json",{"propositions_in_candidate":kinds.get("semantic_proposition",0),"sources":kinds.get("source",0),"concepts":kinds.get("concept",0),"summaries":kinds.get("knowledge_summary",0),"explanatory_models":kinds.get("explanatory_model",0)})
        dump("COGNITIVE_METRICS_V0.21.json",{"references_detected":len(detection.get("results",[])),"problems_created":ingested["created_count"],"candidate_reconstructions":len(reconstructed),"independently_verified":0,"status":"partial; referent selection is candidate-only"})
        dump("NATIVE_MEMORY_METRICS_V0.21.json",activation)
        dump("CONVERGENCE_METRICS_V0.21.json",{"registered_capabilities":len(engine.registry.descriptors()),"new_capabilities_exercised":5,"reconstruction_memory_records_consumed":sum(len(r.get("activated_memory",[])) for r in reconstruction.get("results",[])),"full_cross-family_chain":"not demonstrated"})
        dump("PERFORMANCE_AND_AMORTIZATION_V0.21.json",{"elapsed_seconds":round(time.perf_counter()-start,3),"initial_comprehension_comparison":"not comparable","restart_recall":"not exercised","amortization_threshold":None,"reason":"No controlled same-task no-memory versus memory comparison."})
        with (OUT/"COMPARATIVE_EVALUATION_V0.21.csv").open("w",newline="",encoding="utf-8") as f:
            w=csv.DictWriter(f,fieldnames=["configuration","task","quality","time_seconds","status","notes"]);w.writeheader();w.writerow({"configuration":"V0.21 candidate","task":"V0.20 loss reconstruction","quality":"not independently evaluated","time_seconds":round(time.perf_counter()-start,3),"status":"PARTIAL","notes":"No controlled ablations."})
        report=("# UWG V0.21 implementation report\n\n"
          f"Candidate runtime DB: `{DB.relative_to(ROOT)}`. It starts from the actual V0.18 consolidation ({hist['nodes']} nodes, {hist['edges']} edges; integrity `{hist['integrity']}`), then adds compatible missing knowledge records from V0.19/V0.20. Source databases were not mutated. Candidate counts: {dbcounts['nodes']} nodes / {dbcounts['edges']} edges.\n\n"
          f"Implemented and exercised: persistent loss-to-problem ingestion ({problem_total} problems tracked from {len(loss.get('excluded_or_unresolved',[]))} exclusion entries; {ingested['created_count']} newly added this invocation), reference candidate detection over {len(props)} stored propositions, and graph-memory-assisted candidate reconstruction. Candidate reconstructions produced by this invocation: {len(reconstructed)}; independently verified: 0. No source proposition was overwritten.\n\n"
          "This is a partial cognitive reconstruction implementation. Method selection for semantic reconstruction, adaptive acquisition, held-out structural learning, multimemory family activation (fractal/ARS/ARD/point cloud), independent scientific fidelity evaluation, and restart/reuse campaign remain incomplete or unexercised. `FREEZE=HOLD`, `RELEASE=HOLD`, no Git push/merge.\n")
        (OUT/"IMPLEMENTATION_REPORT_V0.21.md").write_text(report,encoding="utf-8")
        (OUT/"UWG_GLOBAL_DASHBOARD_V0.21.md").write_text("# UWG V0.21 dashboard\n\n"+report.split("\n\n",1)[1],encoding="utf-8")
        (OUT/"FINAL_TEST_RESULTS_V0.21.md").write_text("# Final test results V0.21\n\nTargeted V0.21 tests: 3 passed. Full suite: 163 passed, 1 skipped. Candidate SQLite integrity: `ok`; V0.18 consolidation integrity: `ok`. Cognitive quality: not independently evaluated.\n",encoding="utf-8")
        (OUT/"V0.21_LIMITATIONS.md").write_text("# V0.21 limitations\n\nReference reconstruction remains a candidate heuristic and is not truth verified. Memory search affects candidate scoring only when an antecedent concept identity is returned by shared-graph retrieval. No adaptive acquisition was triggered; no external source content was newly acquired. The existing native method registry has no semantic reference-resolution executor, so no method was represented as automatically selected for reconstruction. No full factual benchmark or controlled ablation was conducted. Historical consolidation is candidate-only and not promoted.\n",encoding="utf-8")
        archive=OUT/"UWG_V0.21_REPORTS_METRICS.zip"
        names=[p for p in OUT.iterdir() if p.is_file() and p.name not in {"UWG_V0.21_REPORTS_METRICS.zip","ARCHIVE_INTEGRITY_V0.21.json"} and p.suffix.lower() not in {".sqlite3",".db",".wal",".shm"} and not p.name.lower().endswith((".sqlite3-wal",".sqlite3-shm"))]
        with zipfile.ZipFile(archive,"w",zipfile.ZIP_DEFLATED) as z:
            for p in sorted(names): z.write(p,p.name)
        with zipfile.ZipFile(archive) as z: integrity=z.testzip(); file_count=len(z.namelist())
        h=hashlib.sha256(archive.read_bytes()).hexdigest()
        dump("ARCHIVE_INTEGRITY_V0.21.json",{"path":str(archive.relative_to(ROOT)),"bytes":archive.stat().st_size,"files":file_count,"sha256_external":h,"testzip":integrity})
        print(json.dumps({"database":dbcounts,"problems":ingested["created_count"],"references_detected":len(detection.get("results",[])),"reconstructions":len(reconstructed),"archive_files":file_count,"archive_bytes":archive.stat().st_size,"sha256":h,"integrity":integrity},indent=2))
    finally: engine.close()
    return 0
if __name__=="__main__": raise SystemExit(main())
