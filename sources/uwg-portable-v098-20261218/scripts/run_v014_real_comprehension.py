"""Bounded real-source V0.14 comprehension run; raw contents are not saved."""
from __future__ import annotations

import json
from pathlib import Path
from collections import Counter

from worldgraph.contracts import WorldGraphRequest
from worldgraph.runtime import RuntimeEngine

ROOT=Path(__file__).resolve().parents[1]
DB=ROOT/"data"/"v0.14_real_comprehension_v7.sqlite3"
OUT=ROOT/"artifacts"/"v0.14"
SOURCES=[
    {"url":"https://openstax.org/books/college-physics-2e/pages/11-1-what-is-a-fluid","domain":"physics","provider":"OpenStax","title":"College Physics 2e, 11.1 What Is a Fluid","license":"CC BY-NC-SA 4.0","attribution":"OpenStax College Physics 2e"},
    {"url":"https://openstax.org/books/college-physics-2e/pages/12-1-flow-rate-and-its-relation-to-velocity","domain":"physics","provider":"OpenStax","title":"College Physics 2e, 12.1 Flow Rate","license":"CC BY-NC-SA 4.0","attribution":"OpenStax College Physics 2e"},
    {"url":"https://openstax.org/books/biology-2e/pages/18-1-understanding-evolution","domain":"biology","provider":"OpenStax","title":"Biology 2e, 18.1 Understanding Evolution","license":"CC BY-NC-SA 4.0","attribution":"OpenStax Biology 2e"},
    {"url":"https://openstax.org/books/biology-2e/pages/19-introduction","domain":"biology","provider":"OpenStax","title":"Biology 2e, Chapter 19 Introduction","license":"CC BY-NC-SA 4.0","attribution":"OpenStax Biology 2e"},
    {"url":"https://www.gutenberg.org/files/2009/2009-h/2009-h.htm","domain":"history_of_science","provider":"Project Gutenberg","title":"On the Origin of Species, Sixth Edition (1872)","license":"Catalogued public-domain status in the United States; Project Gutenberg distribution terms apply; other jurisdictions not assessed","attribution":"Charles Darwin; Project Gutenberg eBook 2009","limit":5},
]

def main():
    OUT.mkdir(parents=True,exist_ok=True)
    engine=RuntimeEngine(DB)
    reports=[]
    try:
        for item in SOURCES:
            from urllib.parse import urlparse
            host=urlparse(item["url"]).hostname
            if not engine.source_registry.permits(host):
                engine.source_registry.register(host,domains=[item["domain"]],requests_per_minute=60,license=item["license"],terms_url="https://help.openstax.org/s/article/Licensing-information-of-OpenStax-textbooks" if item["provider"]=="OpenStax" else "https://www.gutenberg.org/policy/terms_of_use",attribution=item["attribution"],provider=item["provider"],independence_group=item["provider"],source_role="secondary")
                engine.allowed_hosts.add(host)
            response=engine.handle(WorldGraphRequest(query=f"Understand and summarize {item['title']}",mode="understand",source_urls=[item["url"]],context={"domain":item["domain"],"level":"S2","source_reuse_ttl_days":0,"comprehension_max_characters":300000}))
            source_ids=[x.get("id") for x in response.records if x.get("uri")==item["url"]]
            summary=next((x for x in response.records if x.get("record_type")=="knowledge_summary" and x.get("context",{}).get("source_id") in source_ids),None)
            reports.append({"title":item["title"],"uri":item["url"],"provider":item["provider"],"license_or_terms":item["license"],"domain":item["domain"],"runtime_status":response.status,"source_ids":source_ids,"summary_id":summary.get("id") if summary else None,"summary_content":summary.get("content","") if summary else "","coverage":summary.get("context",{}).get("coverage") if summary else None,"section_count":len(summary.get("context",{}).get("sections",[])) if summary else 0,"limitations":response.limitations,"external_raw_content_persisted":False,"error":response.answer if response.status=="error" else None})
        physics_summaries=[item["summary_id"] for item in reports if item.get("summary_id") and item["domain"]=="physics"]
        cumulative=engine.public_api.enrich_summaries(physics_summaries[:2]) if len(physics_summaries)>=2 else None
        reused=engine.handle(WorldGraphRequest(query="fluid flow rate velocity pressure viscosity",mode="understand",context={"domain":"physics","level":"S2"}))
        evolution={"input_summary_ids":physics_summaries[:2],"cumulative_summary_id":(cumulative or {}).get("summary",{}).get("id"),"prior_versions_preserved":(cumulative or {}).get("prior_versions_preserved",False),"independence_established":(cumulative or {}).get("independence_established",False),"claim_count":len((cumulative or {}).get("claims",[])),"reuse_query":"fluid flow rate velocity pressure viscosity","retrieved_summary_ids":[x.get("id") for x in reused.records if x.get("record_type"," ").endswith("summary")],"reuse_status":reused.status,"external_acquisition_performed":False,"limitations":["Summary reuse is lexical/record retrieval and does not establish semantic answer quality.","The chapter pages are portions of textbooks, not complete-book coverage."]}
        (OUT/"MULTISOURCE_SUMMARY_EVOLUTION_V0.14.json").write_text(json.dumps(evolution,ensure_ascii=False,indent=2),encoding="utf-8")
        (OUT/"KNOWLEDGE_REUSE_RESULTS_V0.14.json").write_text(json.dumps(evolution,ensure_ascii=False,indent=2),encoding="utf-8")
        kinds=Counter()
        for row in engine.store.db.execute("SELECT kind,COUNT(*) n FROM nodes GROUP BY kind"):
            kinds[row["kind"]]=row["n"]
        stats={"database":str(DB.relative_to(ROOT)),"source_attempts":len(reports),"successful_sources":sum(bool(x["summary_id"]) for x in reports),"sources":reports,"node_counts":dict(kinds),"knowledge_summary_count":kinds["knowledge_summary"],"native_memory_counts":{kind:kinds[kind] for kind in ("MemoryRepresentation","FractalStructure","MethodMemoryRecord","SymbolRecord","ContinuumContext","ContinuumTransition")},"raw_source_bodies_retained":False}
        (OUT/"REAL_CORPUS_STATISTICS_V0.14.json").write_text(json.dumps(stats,ensure_ascii=False,indent=2),encoding="utf-8")
        book=[{**item,"coverage_level":"one accessible textbook section only; complete book not processed"} for item in reports if item["provider"]=="OpenStax" and item["domain"]=="physics"]+[item for item in reports if item["provider"]=="Project Gutenberg"]
        (OUT/"REAL_BOOK_COMPREHENSION_RESULTS_V0.14.json").write_text(json.dumps(book,ensure_ascii=False,indent=2),encoding="utf-8")
        print(json.dumps({"source_attempts":len(reports),"successful_sources":stats["successful_sources"],"summaries":kinds["knowledge_summary"],"node_counts":dict(kinds),"results_path":str(OUT)},ensure_ascii=False))
    finally:
        engine.close()
    restarted=RuntimeEngine(DB)
    try:
        physics_ids=[item["summary_id"] for item in reports if item.get("summary_id") and item["domain"]=="physics"]
        query=restarted.handle(WorldGraphRequest(query="fluid flow rate velocity pressure viscosity",mode="understand",context={"domain":"physics"}))
        recovered={"prior_summary_ids":physics_ids,"reused_summary_ids":[item.get("id") for item in query.records if item.get("record_type")=="knowledge_summary"],"reused_summary_count":query.journey.get("summary_records_retrieved",0),"new_acquisition_count":query.journey.get("new_acquisition_count",0),"status":query.status,"restart_recovery_verified":bool(physics_ids and any(item.get("id") in physics_ids for item in query.records if item.get("record_type")=="knowledge_summary")),"query":query.query if hasattr(query,"query") else "fluid flow rate velocity pressure viscosity"}
        (OUT/"KNOWLEDGE_REUSE_RESULTS_V0.14.json").write_text(json.dumps({**evolution,"restart_recovery":recovered},ensure_ascii=False,indent=2),encoding="utf-8")
        stats["edge_count"]=restarted.store.db.execute("SELECT COUNT(*) FROM edges").fetchone()[0]
        stats["restart_recovery"]=recovered
        summaries=restarted.store.list_nodes("knowledge_summary",1000)
        (OUT/"SUMMARY_REGISTRY_V0.14.json").write_text(json.dumps([{"id":x["id"],"label":x.get("label"),"domain":x.get("domain"),"source_ids":x.get("provenance_ids",[]),"summary_type":x.get("context",{}).get("summary_type"),"coverage":x.get("context",{}).get("coverage"),"content":x.get("content","")} for x in summaries],ensure_ascii=False,indent=2),encoding="utf-8")
        (OUT/"REAL_CORPUS_STATISTICS_V0.14.json").write_text(json.dumps(stats,ensure_ascii=False,indent=2),encoding="utf-8")
    finally:
        restarted.close()

if __name__=="__main__": main()
