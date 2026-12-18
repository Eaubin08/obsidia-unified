"""Bounded source-backed V0.15 composition run; response bodies remain transient."""
from __future__ import annotations

import json
from collections import Counter
from pathlib import Path
from urllib.parse import urlparse

from worldgraph.contracts import WorldGraphRequest
from worldgraph.runtime import RuntimeEngine

ROOT=Path(__file__).resolve().parents[1]
DB=ROOT/"data"/"v0.15_real_semantic_composition_v9.sqlite3"
OUT=ROOT/"artifacts"/"v0.15"
SOURCES=[
    {"url":"https://openstax.org/books/college-physics-2e/pages/12-4-viscosity-and-laminar-flow-poiseuilles-law","domain":"physics","provider":"OpenStax","title":"College Physics 2e, 12.4 Viscosity and Laminar Flow","license":"CC BY-NC-SA 4.0","terms":"https://help.openstax.org/s/article/Licensing-information-of-OpenStax-textbooks","attribution":"OpenStax College Physics 2e"},
    {"url":"https://www.nist.gov/pml/special-publication-811/nist-guide-si-chapter-8","domain":"metrology","provider":"NIST","title":"NIST Guide to the SI, Chapter 8","license":"Publicly accessible NIST publication; rights of third-party material not assessed","terms":"https://www.nist.gov/terms","attribution":"National Institute of Standards and Technology"},
]

def main():
    OUT.mkdir(parents=True,exist_ok=True)
    engine=RuntimeEngine(DB)
    results=[]
    try:
        for item in SOURCES:
            host=urlparse(item["url"]).hostname
            if not engine.source_registry.permits(host):
                engine.source_registry.register(host,domains=[item["domain"]],requests_per_minute=60,license=item["license"],terms_url=item["terms"],attribution=item["attribution"],provider=item["provider"],independence_group=item["provider"],source_role="secondary" if item["provider"]=="OpenStax" else "primary")
                engine.allowed_hosts.add(host)
            response=engine.handle(WorldGraphRequest(query=f"Understand the accessible content of {item['title']}",mode="understand",source_urls=[item["url"]],context={"domain":item["domain"],"level":"S2","source_reuse_ttl_days":0,"comprehension_max_characters":180000}))
            source=next((x for x in engine.store.list_nodes("source",1000) if x.get("uri")==item["url"]),None)
            source_id=source.get("id") if source else ""
            semantic=[x for x in engine.store.list_nodes("knowledge_summary",1000) if x.get("context",{}).get("source_id")==source_id and x.get("context",{}).get("summary_type")=="UWG_semantic_composition"]
            summary=semantic[0] if semantic else None
            propositions=[engine.store.get_node(pid) for pid in (summary or {}).get("context",{}).get("proposition_ids",[])]
            results.append({"title":item["title"],"uri":item["url"],"provider":item["provider"],"license_or_access_note":item["license"],"terms_url":item["terms"],"domain":item["domain"],"status":response.status,"response_error":response.answer if response.status=="error" else None,"source_id":source_id or None,"summary_id":summary.get("id") if summary else None,"summary_content":summary.get("content","") if summary else "","proposition_count":len(propositions),"proposition_samples":[{"subject":p["subject"],"predicate":p["predicate"],"object":p["object_value"],"conditions":p["conditions"],"locator":p["source_locator"],"source_sentence_sha256":p["source_sentence_sha256"],"epistemic_status":p["epistemic_status"],"parse_status":p["parse_status"]} for p in propositions[:12]],"accessible_coverage":summary.get("context",{}).get("coverage",{}) if summary else {},"limitations":([*response.limitations] if response.status!="error" else ["Canonical request returned an error; inspect persisted request.error and acquisition events."]),"raw_response_retained":False,"source_independence_established":False})
        kinds=Counter()
        for row in engine.store.db.execute("SELECT kind, COUNT(*) AS n FROM nodes GROUP BY kind"):
            kinds[row["kind"]]=row["n"]
        stats={"database":str(DB.relative_to(ROOT)),"source_attempts":len(results),"acquisitions_with_source_record":sum(bool(x["source_id"]) for x in results),"semantic_summaries":sum(bool(x["summary_id"]) for x in results),"semantic_propositions":sum(x["proposition_count"] for x in results),"node_counts":dict(kinds),"sources":results,"raw_source_bodies_retained":False,"scope":"Two bounded official sources; accessible pages only, not complete books or source families."}
        (OUT/"REAL_CORPUS_STATISTICS_V0.15.json").write_text(json.dumps(stats,ensure_ascii=False,indent=2),encoding="utf-8")
        (OUT/"REAL_WORLD_SCENARIOS_V0.15.json").write_text(json.dumps(results,ensure_ascii=False,indent=2),encoding="utf-8")
        examples=[]
        for item in results:
            if item.get("summary_id"):
                examples.append({"summary_id":item["summary_id"],"source_id":item["source_id"],"provider":item["provider"],"title":item["title"],"content":item["summary_content"],"propositions":item["proposition_samples"],"provenance_preserved":True,"epistemic_warning":"Source-attributed candidates; not independent scientific validation."})
        (OUT/"NATIVE_SUMMARY_EXAMPLES_V0.15.json").write_text(json.dumps(examples,ensure_ascii=False,indent=2),encoding="utf-8")
        print(json.dumps({k:stats[k] for k in ("database","source_attempts","acquisitions_with_source_record","semantic_summaries","semantic_propositions","node_counts")},ensure_ascii=False))
    finally:
        engine.close()
    restarted=RuntimeEngine(DB)
    try:
        recovered=[]
        for item in results:
            if not item.get("summary_id"): continue
            result=restarted.public_api.retrieve_summaries("",100)
            found=next((x for x in result["items"] if x["summary"]["id"]==item["summary_id"]),None)
            recovered.append({"summary_id":item["summary_id"],"recovered":bool(found),"content_available":bool(found and found["summary"].get("content")),"source_reference_available":bool(found and found["source"].get("uri"))})
        (OUT/"SOURCE_FREE_MEMORY_REUSE_V0.15.json").write_text(json.dumps({"restart_verified":bool(recovered) and all(x["recovered"] for x in recovered),"raw_source_bodies_required_for_retrieval":False,"results":recovered,"limitations":["This verifies persistence and summary reconstruction from structured propositions only for persisted summaries; it does not prove broad question-answering competence."]},ensure_ascii=False,indent=2),encoding="utf-8")
    finally:
        restarted.close()

if __name__=="__main__": main()
