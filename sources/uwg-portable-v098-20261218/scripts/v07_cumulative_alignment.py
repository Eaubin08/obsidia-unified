"""Synthetic, held-out BASELINE/ENRICHED assertion-alignment evaluation."""
from __future__ import annotations

import json
import tempfile
from pathlib import Path
from time import perf_counter

from worldgraph import RuntimeEngine,WorldGraphRequest

SEED="Water boils at 100 \u00b0C at standard pressure."
TARGET="The boiling point of pure water is 373.15 K at standard pressure."
QUESTION="Compare the boiling point of pure water with an earlier measurement"
ORACLE={"expected_classification":"AGREEMENT_CANDIDATE","expected_subject":"water","expected_property":"boiling_temperature","expected_kelvin":373.15,"expected_conditions":["standard_atmosphere"]}


def _request(path):
    return WorldGraphRequest(query=QUESTION,mode="research",source_files=[str(path)],context={"domain":"physics","level":"S2","confront_sources":True})


def _metrics(response):
    rows=response.journey.get("source_confrontations",[])
    positives=[item for item in rows if item.get("classification")=="AGREEMENT_CANDIDATE"]
    correct=[item for item in positives if item.get("alignment",{}).get("left_identity_candidate")==[ORACLE["expected_subject"],ORACLE["expected_property"]] and item.get("comparison",{}).get("status")=="agreement_candidate"]
    false_positive=len(rows)-len(correct)
    return {"alignment_candidates":len(rows),"correct_agreement_candidates":len(correct),"precision":round(len(correct)/len(rows),4) if rows else 0.0,"recall":1.0 if correct else 0.0,"false_positive_or_non_agreement_count":false_positive,"source_confrontation_counts":response.journey.get("source_confrontation_count",0),"new_acquisitions":response.journey.get("new_acquisition_count",0),"coverage":response.synthesis.get("coverage",{}) if response.synthesis else {},"returned_comparisons":rows}


def run():
    with tempfile.TemporaryDirectory(prefix="uwg-v07-cumulative-") as temporary:
        root=Path(temporary); seed_path=root/"prior.md"; target_path=root/"heldout.md"
        seed_path.write_text(SEED,encoding="utf-8"); target_path.write_text(TARGET,encoding="utf-8")
        enriched_db=root/"enriched.sqlite3"
        enriched=RuntimeEngine(enriched_db,allowed_file_roots={str(root)})
        seed=enriched.handle(WorldGraphRequest(query="Record water boiling temperature protocol",mode="research",source_files=[str(seed_path)],context={"domain":"physics"}))
        seeded=seed.status=="ok" and any(item.get("canonical_subject_candidate")==ORACLE["expected_subject"] for item in seed.records)
        enriched.close()
        enriched=RuntimeEngine(enriched_db,allowed_file_roots={str(root)})
        started=perf_counter(); warm=enriched.handle(_request(target_path)); warm_ms=round((perf_counter()-started)*1000,3)
        persisted=enriched.store.db.execute("SELECT count(*) FROM nodes WHERE kind='assertion'").fetchone()[0]
        enriched.close()
        baseline=RuntimeEngine(root/"baseline.sqlite3",allowed_file_roots={str(root)})
        started=perf_counter(); cold=baseline.handle(_request(target_path)); cold_ms=round((perf_counter()-started)*1000,3)
        baseline.close()
        baseline_metrics=_metrics(cold); enriched_metrics=_metrics(warm)
        report={"classification":"synthetic_seed_plus_heldout_source; no_network","question":QUESTION,"same_question_and_target_source":True,"runtime_restarted_before_enriched_evaluation":True,"seeded_prior_representation":seeded,"persisted_assertion_count_after_restart":persisted,"seed_source_text":SEED,"heldout_source_text":TARGET,"reference_oracle":ORACLE,
                "baseline":{"metrics":baseline_metrics,"elapsed_ms":cold_ms},"enriched":{"metrics":enriched_metrics,"elapsed_ms":warm_ms,"reused_prior_source_assertion":len(enriched_metrics["returned_comparisons"])>0},
                "interpretation":"The enriched graph detects the held-out unit-converted agreement candidate; the empty baseline has no prior assertion to confront. Both runs read the same held-out local file once. This small synthetic case measures one targeted alignment behavior, not general factual accuracy or network-source independence.",
                "limitations":["The fixture oracle is mathematical and explicit but the text is synthetic.","Local file sources do not establish independent institutional provenance.","One expected positive case cannot estimate broad precision/recall.","Timing is a single small local execution and is not benchmark-grade."]}
        if not seeded or cold.status!="ok" or warm.status!="ok" or persisted<2: raise RuntimeError("Cumulative V0.7 setup, runtime, or persistence failed")
        if not enriched_metrics["correct_agreement_candidates"] or baseline_metrics["correct_agreement_candidates"]: raise RuntimeError("Heldout baseline/enriched alignment behavior did not match the oracle")
        out=Path(__file__).resolve().parents[1]/"artifacts"/"v07_cumulative_alignment.json"; out.parent.mkdir(parents=True,exist_ok=True); out.write_text(json.dumps(report,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
        print(json.dumps({"artifact":str(out),"baseline":{key:baseline_metrics[key] for key in ("alignment_candidates","correct_agreement_candidates","precision","recall","false_positive_or_non_agreement_count","new_acquisitions")},"enriched":{key:enriched_metrics[key] for key in ("alignment_candidates","correct_agreement_candidates","precision","recall","false_positive_or_non_agreement_count","new_acquisitions")},"restart_persisted_assertions":persisted,"seeded":seeded},ensure_ascii=False,indent=2))


if __name__=="__main__": run()
