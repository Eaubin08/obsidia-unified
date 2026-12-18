"""Bounded live NASA/NIST Earth-gravity source consultation and graph confrontation."""
from __future__ import annotations

import json
import tempfile
from datetime import datetime, timezone
from pathlib import Path

from worldgraph import RuntimeEngine, WorldGraphRequest


NASA="https://nssdc.gsfc.nasa.gov/planetary/factsheet/earthfact.html"
NIST="https://www.nist.gov/pml/special-publication-811/nist-guide-si-appendix-b-conversion-factors/nist-guide-si-appendix-b9"


def run():
    with tempfile.TemporaryDirectory(prefix="uwg-v06-live-") as temporary:
        engine=RuntimeEngine(Path(temporary)/"live.sqlite3",allowed_hosts={"nssdc.gsfc.nasa.gov","www.nist.gov"})
        engine.source_registry.register("nssdc.gsfc.nasa.gov",domains=["physics","planetary science"],access_method="HTTPS public factsheet",source_type="web",requests_per_minute=30,license="NASA page; item-level reuse assessment unverified",terms_url="https://www.nasa.gov/nasa-brand-center/images-and-media/",attribution="NASA/NSSDC",provider="NASA National Space Science Data Center",independence_group="nasa:nssdc",source_role="primary")
        engine.source_registry.register("www.nist.gov",domains=["physics","metrology"],access_method="HTTPS public SI guide",source_type="web",requests_per_minute=30,license="US Government/NIST page; item-level reuse assessment unverified",terms_url="https://www.nist.gov/disclaimers",attribution="NIST",provider="NIST Physical Measurement Laboratory",independence_group="nist:pml",source_role="primary")
        try:
            result=engine.handle(WorldGraphRequest(query="Compare Earth's mean surface gravity with standard acceleration of gravity",mode="research",source_urls=[NASA,NIST],context={"domain":"physics","level":"S2","confront_sources":True}))
            sources=[item for item in result.records if item.get("uri") in {NASA,NIST}]
            assertions=[item for item in result.records if "subject" in item and "predicate" in item]
            confrontations=result.journey.get("source_confrontations",[])
            report={"classification":"live_public_read_only_multi_provider_consultation","consulted_at":datetime.now(timezone.utc).isoformat(),"status":result.status,
                    "sources":[{"id":item.get("id"),"uri":item.get("uri"),"title":item.get("title"),"status":item.get("status"),"provider":item.get("provider"),"independence_group":item.get("independence_group"),"source_role":item.get("source_role"),"published_at":item.get("published_at"),"content_sha256":item.get("content_hash"),"provenance_status":item.get("provenance_status")} for item in sources],
                    "assertion_count":len(assertions),"assertions":[{"id":item.get("id"),"subject":item.get("subject"),"predicate":item.get("predicate"),"object_value":item.get("object_value"),"unit":item.get("unit"),"epistemic_status":item.get("epistemic_status"),"source_ids":item.get("provenance_ids",[]),"context":{"source_locator":item.get("context",{}).get("source_locator"),"representation":item.get("context",{}).get("representation")}} for item in assertions],
                    "confrontation_count":len(confrontations),"confrontation_classifications":{name:sum(item.get("classification")==name for item in confrontations) for name in sorted({item.get("classification") for item in confrontations})},
                    "confrontations":[{"assertion_ids":item.get("assertion_ids"),"source_ids":item.get("source_ids"),"classification":item.get("classification"),"reason":item.get("comparison",{}).get("reason"),"independence":item.get("source_independence",{}).get("status")} for item in confrontations],
                    "graph_change_count":len(result.graph_changes),"limitations":result.limitations,
                    "source_policy_note":"Provider groups are configured from source publisher identity; they make independence a candidate only, not a proof. Text bodies are processed transiently.",
                    "all_sources_retrieved":len(sources)==2 and all(item.get("status")=="retrieved" for item in sources)}
            output=Path(__file__).resolve().parents[1]/"artifacts"/"v06_live_independent_sources.json"
            output.parent.mkdir(parents=True,exist_ok=True); output.write_text(json.dumps(report,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
            print(json.dumps({**report,"evidence_file":str(output)},ensure_ascii=False,indent=2))
            if result.status!="ok" or not report["all_sources_retrieved"]: raise SystemExit(1)
        finally: engine.close()


if __name__=="__main__": run()
