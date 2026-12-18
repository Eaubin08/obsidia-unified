"""Offline BASELINE/ENRICHED transfer-quality comparison through world.query."""
from __future__ import annotations

import hashlib
import json
import tempfile
from pathlib import Path
from time import perf_counter

from worldgraph import RuntimeEngine, WorldGraphRequest


SEED_TEXT=("A calibration protocol for laboratory samples.\n"
           "Assuming sample matrix effects have been assessed.\n"
           "1. Confirm that the measuring instrument calibration is current.\n"
           "2. Record measurement uncertainty and units.\n"
           "3. Compare the sample measurement with the calibrated reference.\n")
QUESTION="retrieve a calibration measurement protocol for a biology assay"
TARGET={"domain":"biology","established_conditions":[],"validated_assumptions":[],"contradicted_conditions":[]}
AVAILABLE_SOURCES=["https://example.test/biology-assay-protocol"]


def _request():
    return WorldGraphRequest(query=QUESTION,mode="transfer",context={"target_context":TARGET,"method_limit":5,"candidate_source_urls":AVAILABLE_SOURCES})


def _run_metrics(response, expected):
    assessment=response.journey["method_transfer"]
    candidate_ids={item.get("method_id") for item in assessment["candidates"]}
    relevant=expected["expected_method_count"]
    relevant_found=1 if expected["expected_method_id"] in candidate_ids else 0
    missing_found=sum(expected["expected_missing_condition"] in item.get("screen",{}).get("missing_conditions",[]) for item in assessment["candidates"])
    false_transfer=sum(item.get("status")=="TRANSFER_CANDIDATE_COMPATIBLE" and item.get("screen",{}).get("missing_conditions") for item in assessment["candidates"])
    return {"status":assessment["status"],"candidate_count":len(assessment["candidates"]),"expected_relevant_methods":relevant,
            "relevant_method_recall":round(relevant_found/relevant,4),"expected_missing_condition_found":bool(missing_found),
            "missing_condition_recall":round(min(1,missing_found),4),"unsafe_transfer_count":false_transfer,
            "acquisitions_during_analysis":response.journey.get("method_transfer",{}).get("acquisitions",0),
            "returned_method_ids":sorted(item for item in candidate_ids if item),"automatic_transfer":assessment["automatic_transfer"]}


def run():
    oracle_path=Path(__file__).resolve().parents[1]/"tests"/"fixtures"/"v06_transfer_evaluation_oracle.json"
    with tempfile.TemporaryDirectory(prefix="uwg-v06-eval-") as temporary:
        root=Path(temporary); seed_path=root/"prior_protocol.md"; seed_path.write_text(SEED_TEXT,encoding="utf-8")
        enriched=RuntimeEngine(root/"enriched.sqlite3",allowed_file_roots={str(root)})
        seed=enriched.handle(WorldGraphRequest(query="calibration measurement protocol laboratory sample",mode="research",source_files=[str(seed_path)],context={"domain":"physics"}))
        seed_methods=[item for item in seed.records if item.get("context",{}).get("extraction")=="numbered_step_sequence"]
        if seed.status!="ok" or not seed_methods: raise RuntimeError("Seed exploration did not yield a persisted numbered method")
        expected_id=seed_methods[0]["id"]; enriched.close()
        oracle=json.loads(oracle_path.read_text(encoding="utf-8"))
        reference={"expected_method_count":oracle["expected_relevant_method_count"],"expected_method_id":expected_id,"expected_missing_condition":oracle["expected_missing_condition"]}
        enriched=RuntimeEngine(root/"enriched.sqlite3")
        started=perf_counter(); warm=enriched.handle(_request()); warm_ms=round((perf_counter()-started)*1000,3)
        persisted=enriched.store.get_node(expected_id) is not None
        enriched.close()
        baseline=RuntimeEngine(root/"baseline.sqlite3")
        started=perf_counter(); cold=baseline.handle(_request()); cold_ms=round((perf_counter()-started)*1000,3)
        baseline.close()
        warm_metrics=_run_metrics(warm,reference); cold_metrics=_run_metrics(cold,reference)
        report={"classification":"synthetic_seed_and_heldout_target; no network source consulted",
                "question":QUESTION,"same_question_target_and_candidate_sources":True,"candidate_source_urls":AVAILABLE_SOURCES,
                "seed_sha256":hashlib.sha256(SEED_TEXT.encode()).hexdigest(),"runtime_restarted_before_enriched_evaluation":True,
                "seed_method_persisted_after_restart":persisted,"oracle_file":str(oracle_path.relative_to(oracle_path.parents[2])),
                "baseline":{**cold_metrics,"elapsed_ms":cold_ms},"enriched":{**warm_metrics,"elapsed_ms":warm_ms,"seed_method_id":expected_id},
                "oracle":{"expected_status":oracle["expected_method_status_with_relevant_prior_method"],"expected_transfer_action":oracle["expected_transfer_action"],"expected_missing_condition":oracle["expected_missing_condition"]},
                "interpretation":"The enriched graph retrieved the one prior method and exposed its unsatisfied precondition while refusing automatic transfer. The blank baseline correctly returned insufficient evidence but could not identify the missing method requirement. This is a narrow synthetic retrieval/condition-recall gain, not evidence of broader factual accuracy."}
        if warm.status!="ok" or cold.status!="ok" or not persisted: raise RuntimeError("Cumulative analysis failed or seed did not persist")
        if warm_metrics["relevant_method_recall"]!=1.0 or warm_metrics["missing_condition_recall"]!=1.0: raise RuntimeError("Enriched analysis missed the heldout condition reference: "+json.dumps({"seed_methods":seed_methods,"assessment":warm.journey.get("method_transfer"),"metrics":warm_metrics},ensure_ascii=False))
        if cold_metrics["relevant_method_recall"]!=0.0 or warm_metrics["unsafe_transfer_count"]!=0 or cold_metrics["unsafe_transfer_count"]!=0: raise RuntimeError("Unexpected baseline recall or unsafe transfer")
        output=oracle_path.parents[2]/"artifacts"/"v06_cumulative_evaluation.json"
        output.parent.mkdir(parents=True,exist_ok=True); output.write_text(json.dumps(report,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
        print(json.dumps({**report,"artifact":str(output)},ensure_ascii=False,indent=2))


if __name__=="__main__": run()
