"""Live, bounded NASA/USGS and NIST/BIPM confrontation with restart replay."""
from __future__ import annotations

import json
import tempfile
from datetime import datetime,timezone
from pathlib import Path

from worldgraph import RuntimeEngine,WorldGraphRequest

SOURCES=[
    ("https://physics.nist.gov/cgi-bin/cuu/Value?c","physics.nist.gov","NIST CODATA","nist-codata"),
    ("https://www.bipm.org/en/measurement-units/si-defining-constants","www.bipm.org","BIPM","bipm-si"),
    ("https://nssdc.gsfc.nasa.gov/planetary/factsheet/earthfact.html","nssdc.gsfc.nasa.gov","NASA NSSDC","nasa-nssdc"),
    ("https://ghsc.code-pages.usgs.gov/nshmp/nshmp-lib/gov/usgs/earthquake/nshmp/geo/Coordinates.html","ghsc.code-pages.usgs.gov","USGS NSHMP","usgs-nshmp"),
]


def run():
    with tempfile.TemporaryDirectory(prefix="uwg-v07-live-") as temporary:
        database=Path(temporary)/"worldgraph.sqlite3"
        engine=RuntimeEngine(database,allowed_hosts={item[1] for item in SOURCES})
        for _,host,provider,group in SOURCES:
            engine.source_registry.register(host,domains=["physics","earth science"],provider=provider,independence_group=group,source_role="primary",license="Public institutional reference; item-level reuse terms not assessed",requests_per_minute=30)
        try:
            response=engine.handle(WorldGraphRequest(query="Compare the vacuum speed of light and Earth radius definitions",mode="research",source_urls=[item[0] for item in SOURCES],context={"domain":"physics","level":"S2","confront_sources":True}))
            source_rows=[item for item in response.records if item.get("uri")]
            assertions=[item for item in response.records if item.get("canonical_subject_candidate")]
            comparisons=response.journey.get("source_confrontations",[])
            assertion_ids=[item["id"] for item in assertions if item.get("id")]
            relation_ids=[item["relation_id"] for item in comparisons if item.get("relation_id")]
            engine.close()

            engine=RuntimeEngine(database)
            persisted_sources=[engine.store.get_node(item["id"]) for item in source_rows]
            persisted_assertions=[engine.store.get_node(value) for value in assertion_ids]
            persisted_relations=[engine.store.get_relation(value) for value in relation_ids]
            replay=engine.public_api.confront_sources(assertion_ids)
            synthesis=engine.handle(WorldGraphRequest(query="speed of light Earth radius",mode="synthesize",context={"domain":"physics","level":"S2"}))
            restart_verified=bool(all(persisted_sources) and all(persisted_assertions) and all(persisted_relations) and synthesis.status=="ok")

            report={"classification":"live_https_read_only_public_sources","consulted_at":datetime.now(timezone.utc).isoformat(),"runtime_status":response.status,
                "sources":[{"id":item.get("id"),"uri":item.get("uri"),"title":item.get("title"),"status":item.get("status"),"provider":item.get("provider"),"author":item.get("author"),"independence_group":item.get("independence_group"),"source_role":item.get("source_role"),"published_at":item.get("published_at"),"retrieved_at":item.get("retrieved_at"),"content_hash":item.get("content_hash"),"access_conditions":item.get("access_conditions"),"source_policy":item.get("metadata",{}).get("source_policy")} for item in source_rows],
                "assertions":[{"id":item.get("id"),"subject":item.get("subject"),"canonical_subject_candidate":item.get("canonical_subject_candidate"),"predicate":item.get("predicate"),"value":item.get("object_value"),"original_unit":item.get("unit"),"normalized":item.get("context",{}).get("quantity_normalization"),"context":{key:value for key,value in item.get("context",{}).items() if key not in {"quantity_normalization","source_locator"}},"conditions":item.get("conditions"),"excerpt":item.get("source_excerpt"),"source_ids":item.get("provenance_ids"),"evidence_ids":item.get("evidence_ids"),"location":item.get("location")} for item in assertions],
                "confrontations":[{"assertion_ids":item.get("assertion_ids"),"source_ids":item.get("source_ids"),"classification":item.get("classification"),"alignment":item.get("alignment"),"comparison":item.get("comparison"),"source_independence":item.get("source_independence"),"relation_id":item.get("relation_id")} for item in comparisons],
                "counts":{key:sum(item.get("classification")==key for item in comparisons) for key in sorted({item.get("classification") for item in comparisons})},
                "after_restart":{"verified":restart_verified,"persisted_source_count":sum(bool(item) for item in persisted_sources),"persisted_assertion_count":sum(bool(item) for item in persisted_assertions),"persisted_relation_count":sum(bool(item) for item in persisted_relations),"replay_comparison_count":len(replay["comparisons"]),"synthesis_status":synthesis.status,"synthesis_references":synthesis.synthesis.get("references",[]) if synthesis.synthesis else []},
                "limitations":response.limitations+["Provider-group differences are candidates for independent support only, not proof of independent upstream research.","Source excerpts are bounded passages; they do not certify legal reuse or factual truth.","Extraction covers a bounded explicit set of physical quantities; other source claims may be missed."],
                "all_sources_retrieved":len(source_rows)==len(SOURCES) and all(item.get("status")=="retrieved" for item in source_rows),
                "has_real_agreement_candidate":any(item.get("classification")=="AGREEMENT_CANDIDATE" and item.get("source_independence",{}).get("status")=="independent_candidate" for item in comparisons),
                "has_real_context_difference":any(item.get("classification")=="CONTEXT_DIFFERENCE" for item in comparisons),"automatic_resolution":False,"automatic_merge":False}
            artifact=Path(__file__).resolve().parents[1]/"artifacts"/"v07_live_confrontation.json"
            artifact.parent.mkdir(parents=True,exist_ok=True); artifact.write_text(json.dumps(report,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
            print(json.dumps({"artifact":str(artifact),"runtime_status":report["runtime_status"],"source_count":len(source_rows),"assertion_count":len(assertions),"comparison_counts":report["counts"],"all_sources_retrieved":report["all_sources_retrieved"],"has_real_agreement_candidate":report["has_real_agreement_candidate"],"has_real_context_difference":report["has_real_context_difference"],"restart_verified":restart_verified},ensure_ascii=False,indent=2))
            if response.status!="ok" or not report["all_sources_retrieved"] or not restart_verified: raise SystemExit(1)
        finally: engine.close()


if __name__=="__main__": run()
