"""Reproducible, offline V0.5 cumulative-reuse comparison using synthetic transport."""
from __future__ import annotations

import hashlib
import json
import tempfile
from pathlib import Path
from unittest.mock import patch

from worldgraph import RuntimeEngine, WorldGraphRequest
from worldgraph.acquisition import AcquiredContent


URI="https://example.test/calibration.txt"
TEXT=("A weighing instrument must be calibrated before comparing sample mass.\n"
      "1. Record the instrument zero.\n2. Measure the sample mass.\n"
      "3. Compare it with a calibrated reference.")
QUESTION="weighing calibration method"


def fixture_acquire(*args,**kwargs):
    return AcquiredContent(url=URI,text=TEXT,media_type="text/plain",content_hash=hashlib.sha256(TEXT.encode()).hexdigest(),status=200,
                          metadata={"title":"Synthetic calibration fixture","fixture":True},source_id="fixture-source-calibration",
                          access_conditions={"fixture":True},provenance_status="synthetic_test_fixture")


def run():
    with tempfile.TemporaryDirectory(prefix="uwg-v05-") as directory:
        root=Path(directory); counters={"empty_graph":0,"enriched_graph_seed":0,"enriched_graph_second":0}
        def acquire_for(key):
            def counted(*args,**kwargs):
                counters[key]+=1
                return fixture_acquire(*args,**kwargs)
            return counted
        second_request=WorldGraphRequest(query=QUESTION,mode="research",source_urls=[URI],context={"domain":"physics"})
        with patch("worldgraph.capabilities.acquire",side_effect=acquire_for("enriched_graph_seed")):
            enriched=RuntimeEngine(root/"enriched.sqlite3",allowed_hosts={"example.test"})
            seed=enriched.handle(WorldGraphRequest(query=QUESTION,mode="research",source_urls=[URI],context={"domain":"physics"}))
        # Prior exploration must survive engine shutdown, then be consulted before source acquisition.
        enriched.close()
        with patch("worldgraph.capabilities.acquire",side_effect=acquire_for("enriched_graph_second")):
            enriched=RuntimeEngine(root/"enriched.sqlite3",allowed_hosts={"example.test"})
            second=enriched.handle(second_request)
            persisted=enriched.store.search(QUESTION,limit=100)
        enriched.close()
        with patch("worldgraph.capabilities.acquire",side_effect=acquire_for("empty_graph")):
            empty=RuntimeEngine(root/"empty.sqlite3",allowed_hosts={"example.test"})
            baseline=empty.handle(second_request)
            empty.close()
        def record_ids(response): return {item.get("id") for item in response.records if item.get("id")}
        reused_ids=record_ids(second)&record_ids(seed)
        reference_steps=["record the instrument zero","measure the sample mass","compare it with a calibrated reference"]
        def step_coverage(response):
            observed={" ".join(str(step).casefold().split()) for item in response.records if isinstance(item.get("steps"),list) for step in item["steps"]}
            matched=[step for step in reference_steps if any(step in candidate for candidate in observed)]
            return {"expected_steps":reference_steps,"matched_steps":matched,"coverage":round(len(matched)/len(reference_steps),4)}
        report={
            "classification":"synthetic_transport_fixture_not_internet_consultation",
            "question":QUESTION,
            "source_uri":URI,
            "same_question_and_source_in_both_scenarios":True,
            "source_content_sha256":hashlib.sha256(TEXT.encode()).hexdigest(),
            "calls":{"empty_graph_second_exploration":counters["empty_graph"],"enriched_graph_first_exploration":counters["enriched_graph_seed"],"enriched_graph_second_exploration":counters["enriched_graph_second"]},
            "empty_graph_second_exploration":{"status":baseline.status,"new_acquisitions":baseline.journey.get("new_acquisition_count"),"reused_counts":baseline.journey.get("reused_counts"),"returned_records":len(baseline.records),"contradictions":len(baseline.contradictions)},
            "enriched_graph_second_exploration":{"status":second.status,"new_acquisitions":second.journey.get("new_acquisition_count"),"reused_counts":second.journey.get("reused_counts"),"reused_source_ids":second.journey.get("reused_source_ids"),"returned_records":len(second.records),"shared_seed_record_ids":len(reused_ids),"contradictions":len(second.contradictions)},
            "synthetic_fixture_expected_step_coverage":{"empty_graph":step_coverage(baseline),"enriched_graph":step_coverage(second),"note":"Expected steps are a manually authored fixture oracle, not an independent external factual benchmark."},
            "restart_check":{"persisted_search_records":len(persisted),"first_path_id":seed.journey.get("path_id"),"second_path_id":second.journey.get("path_id")},
            "interpretation":"The warm second request reused persisted source representations and skipped the patched acquisition function. This demonstrates cache/retrieval behavior only; it is not evidence of Internet performance, factual accuracy, semantic understanding, or general learning improvement.",
        }
        if seed.status!="ok" or baseline.status!="ok" or second.status!="ok": raise RuntimeError("A cumulative scenario returned an error")
        if counters["empty_graph"]!=1 or counters["enriched_graph_seed"]!=1 or counters["enriched_graph_second"]!=0: raise RuntimeError("Unexpected acquisition count")
        if not second.journey.get("reused_source_ids") or second.journey.get("new_acquisition_count")!=0: raise RuntimeError("Warm graph did not reuse the fresh source")
        print(json.dumps(report,ensure_ascii=False,indent=2))


if __name__=="__main__": run()
