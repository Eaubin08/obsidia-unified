"""Perform bounded live read-only REST summary consultations on five domains."""
from __future__ import annotations

import json
import tempfile
from datetime import datetime, timezone
from pathlib import Path
from urllib.parse import quote

from worldgraph import RuntimeEngine, WorldGraphRequest


CASES={
    "history":("Battle of Waterloo","Battle_of_Waterloo"),
    "physics":("Newtonian gravitation","Newton%27s_law_of_universal_gravitation"),
    "mathematics":("Pythagorean theorem","Pythagorean_theorem"),
    "biology":("DNA","DNA"),
    "technology":("Additive manufacturing","3D_printing"),
}


def run():
    summaries=[]
    with tempfile.TemporaryDirectory(prefix="uwg-v05-live-") as temporary:
        engine=RuntimeEngine(Path(temporary)/"live.sqlite3",allowed_hosts={"en.wikipedia.org"})
        engine.source_registry.register("en.wikipedia.org",domains=list(CASES),access_method="Wikimedia REST page summary",source_type="api_response",requests_per_minute=30,license="CC BY-SA 4.0 (Wikipedia article text)",terms_url="https://foundation.wikimedia.org/wiki/Policy:Terms_of_Use",attribution="Wikipedia contributors")
        try:
            for domain,(topic,page) in CASES.items():
                # The path component is restricted to fixed case constants, URL-escaped before access.
                url="https://en.wikipedia.org/api/rest_v1/page/summary/"+quote(page,safe="%_")
                result=engine.handle(WorldGraphRequest(query=f"Summarize concepts and methods about {topic}",mode="research",source_urls=[url],context={"domain":domain,"level":"S2"}))
                sources=[item for item in result.records if item.get("uri")==url or item.get("source_type")=="api_response"]
                summaries.append({"domain":domain,"topic":topic,"status":result.status,"source_ids":[item.get("id") for item in sources],"source_uris":[item.get("uri") for item in sources],"content_hashes":[item.get("content_hash") for item in sources],"candidate_records":len(result.records),"graph_changes":len(result.graph_changes),"contradictions":len(result.contradictions),"limitations":result.limitations[:6],"error":result.answer[:500] if result.status!="ok" else None})
        finally:
            engine.close()
    report={"classification":"live_public_read_only_source_consultation","consulted_at":datetime.now(timezone.utc).isoformat(),"endpoint":"English Wikipedia Wikimedia REST page summary","source_license_policy":"CC BY-SA 4.0 text attribution; see Wikimedia terms link in source metadata","sources":summaries,"all_succeeded":len(summaries)==len(CASES) and all(item["status"]=="ok" for item in summaries)}
    output=Path(__file__).resolve().parents[1]/"artifacts"/"v05_live_multidomain.json"
    output.parent.mkdir(parents=True,exist_ok=True)
    output.write_text(json.dumps(report,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    print(json.dumps({**report,"evidence_file":str(output)},ensure_ascii=False,indent=2))
    if not report["all_succeeded"]: raise SystemExit(1)


if __name__=="__main__": run()
