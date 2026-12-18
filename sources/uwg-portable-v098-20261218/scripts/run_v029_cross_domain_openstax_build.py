"""Acquire attributed, transiently processed foundational and historical sources."""
from __future__ import annotations

import json
from pathlib import Path

from worldgraph import RuntimeEngine
from worldgraph.runtime import RuntimeContext

ROOT = Path(__file__).resolve().parents[1]
DB = ROOT / "artifacts/v0.29/uwg_v029_candidate.sqlite3"
QUEUE = ROOT / "artifacts/v0.29/HISTORICAL_ADAPTATION_QUEUE_V0.29.json"
CAMPAIGN = "v029-cross-domain-openstax-build-20261203"
LICENSE_URL = "https://help.openstax.org/s/article/Openstax-textbook-licensing-and-customization"
SOURCES = [
    {"domain":"biology", "title":"Biology 2e, Understanding Evolution", "url":"https://openstax.org/books/biology-2e/pages/18-1-understanding-evolution", "host":"openstax.org", "provider":"OpenStax", "group":"OpenStax-Biology-2e"},
    {"domain":"world_history", "title":"World History Volume 1, The Neolithic Revolution", "url":"https://openstax.org/books/world-history-volume-1/pages/2-3-the-neolithic-revolution", "host":"openstax.org", "provider":"OpenStax", "group":"OpenStax-World-History-1"},
    {"domain":"mathematics", "title":"Algebra and Trigonometry 2e, Real Numbers", "url":"https://openstax.org/books/algebra-and-trigonometry-2e/pages/1-1-real-numbers-algebra-essentials", "host":"openstax.org", "provider":"OpenStax", "group":"OpenStax-Algebra-Trigonometry-2e"},
    {"domain":"biology_and_chemistry", "title":"Biology 2e, Atoms, Isotopes, Ions, and Molecules", "url":"https://openstax.org/books/biology-2e/pages/2-1-atoms-isotopes-ions-and-molecules-the-building-blocks", "host":"openstax.org", "provider":"OpenStax", "group":"OpenStax-Biology-2e"},
]


def get_source_nodes(engine, source_id):
    rows = engine.store.db.execute("SELECT payload FROM nodes WHERE kind='semantic_proposition'").fetchall()
    return [json.loads(row[0]) for row in rows if json.loads(row[0]).get("source_id") == source_id]


def run():
    engine = RuntimeEngine(str(DB))
    try:
        if not engine.source_registry.permits("openstax.org"):
            engine.source_registry.register("openstax.org", domains=sorted({x["domain"] for x in SOURCES}),
                requests_per_minute=12,
                license="CC BY-NC-SA 4.0; noncommercial use only; attribute title and OpenStax; share adaptations alike; no raw prose retained",
                terms_url=LICENSE_URL, attribution="OpenStax; include specific book title and section URL",
                provider="OpenStax", independence_group="OpenStax; per-book independence groups recorded in source metadata",
                source_role="secondary")
        engine.allowed_hosts = engine.source_registry.hosts()
        prior = engine.public_api.scientific_campaign("status", campaign_id=CAMPAIGN)
        if prior.get("status") == "NOT_FOUND":
            items = [{**item, "acquisition_compatible": True, "ai_ingestion_restriction": False,
                "license_status":"identified", "redistribution_status":"no_raw_source_redistribution",
                "source_policy":{"scope":"process selected section transiently; persist attributed candidate knowledge only",
                    "license":"CC BY-NC-SA 4.0; noncommercial only", "terms_url":LICENSE_URL,
                    "attribution":f"OpenStax, {item['title']}", "independence_group":item["group"],
                    "source_role":"secondary", "raw_source_persisted":False,
                    "adaptation_share_alike":"any adapted source expression must follow CC BY-NC-SA 4.0"}}
                for item in SOURCES]
            created = engine.public_api.scientific_campaign("create", campaign_id=CAMPAIGN, items=items)
            if created.get("status") != "QUEUED": raise RuntimeError(f"campaign was not queued: {created}")
        acquisition = engine.public_api.scientific_campaign("run", campaign_id=CAMPAIGN,
            limit=len(SOURCES), max_characters=130000, retry_blocked=True)
        reconciliation = engine.public_api.scientific_campaign("reconcile", campaign_id=CAMPAIGN)
        status = engine.public_api.scientific_campaign("status", campaign_id=CAMPAIGN)
        results = []
        for job in status.get("jobs", []):
            source_id = job.get("source_id") or ""
            if not source_id or engine.store.node_kind(source_id) != "source":
                results.append({"title":job.get("title"), "domain":job.get("domain"), "status":job.get("status"), "source_id":source_id})
                continue
            ctx = RuntimeContext(engine.store, f"{CAMPAIGN}:{source_id}")
            props = get_source_nodes(engine, source_id)
            ids = [p["id"] for p in props]
            g1 = engine.registry.invoke("semantic.g1_to_g2", ctx, {"source_id":source_id, "limit":1000}) if ids else {"items":[]}
            knowledge_ids = [x["id"] for x in g1.get("items",[]) if x.get("id")]
            g3 = engine.registry.invoke("semantic.g2_to_g3", ctx, {"knowledge_ids":knowledge_ids,
                "label":f"OpenStax attributed candidate G3: {job.get('title','')}",
                "objective":job.get("title",""), "max_relations":180}) if knowledge_ids else {}
            representation = engine.registry.invoke("knowledge.world_representation_build", ctx,
                {"proposition_ids":ids,"source_id":source_id,"domain":job.get("domain","unknown"),
                 "label":f"OpenStax typed representation: {job.get('title','')}",
                 "representation_kind":"source_attributed_foundational_or_historical_knowledge"}) if ids else {}
            composition = engine.registry.invoke("knowledge.compose", ctx,
                {"proposition_ids":ids,"label":f"Attributed OpenStax knowledge: {job.get('title','')}",
                 "domain":job.get("domain","unknown")}) if len(ids)>1 else {}
            summary = engine.registry.invoke("summary.compose", ctx,
                {"proposition_ids":ids,"source_id":source_id,"title":job.get("title",""),
                 "domain":job.get("domain","unknown")}) if ids else {}
            model = representation.get("representation",{})
            results.append({"job_id":job["id"],"title":job.get("title"),"domain":job.get("domain"),"status":job.get("status"),
                "source_id":source_id,"uri":job.get("url"),"proposition_count":len(props),"g2_candidate_count":len(knowledge_ids),
                "g3_id":(g3.get("structure") or {}).get("id"),"g3_state_count":len((g3.get("structure") or {}).get("states",[])),
                "g3_transformation_count":len((g3.get("structure") or {}).get("state_transformations",[])),
                "representation_id":model.get("id"),"representation_components":{k:len(v) for k,v in model.get("payload",{}).get("components",{}).items()},
                "composition_id":composition.get("composition_id"),"native_summary_id":(summary.get("summary") or {}).get("id"),
                "native_summary_claims":len((summary.get("summary") or {}).get("context",{}).get("claims",[])),
                "source_text_persisted":False,"scientific_truth_promoted":False,
                "license":"CC BY-NC-SA 4.0; noncommercial only; attributed; adaptations share alike"})
        out={"campaign_id":CAMPAIGN,"status":status.get("status"),"status_counts":status.get("status_counts",{}),
            "acquisition":acquisition,"reconciliation":reconciliation,"sources":results,
            "characters_processed":sum(int(x.get("characters_processed",0)) for x in acquisition.get("results",[])),
            "source_bodies_persisted":False,"raw_prose_redistributed":False,"truth_promoted":False,
            "license_limitations":["OpenStax is CC BY-NC-SA 4.0 and is noncommercial only.",
                "Source attribution and ShareAlike obligations are retained in queue/source metadata.",
                "Only attributed candidate knowledge and summaries are persisted; source bodies are transient."]}
        out_path=ROOT/"artifacts/v0.29/cross_domain_openstax_build_2026-12-03.json"
        out_path.write_text(json.dumps(out,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
        queue=json.loads(QUEUE.read_text(encoding="utf-8-sig"))
        queue["cross_domain_openstax_build"]={"status":out["status"],"campaign_id":CAMPAIGN,
            "result_file":str(out_path.relative_to(ROOT)),"license":"CC BY-NC-SA 4.0; noncommercial only",
            "source_text_persisted":False,"domains":sorted({x["domain"] for x in SOURCES}),"sources":results,
            "next_resume":"Continue broader scientific and world-history acquisitions; link dated assertions and deepen units, equations and G3."}
        queue["overall_status"]="IN_PROGRESS"; queue["freeze"]="HOLD"; queue["release"]="HOLD"
        QUEUE.write_text(json.dumps(queue,ensure_ascii=False,indent=2)+"\n",encoding="utf-8-sig")
        print(json.dumps({"status":out["status"],"status_counts":out["status_counts"],"characters_processed":out["characters_processed"],
            "sources":[{"domain":x.get("domain"),"status":x.get("status"),"propositions":x.get("proposition_count"),
                "g3":x.get("g3_id"),"summary":x.get("native_summary_id")} for x in results],
            "result_file":str(out_path.relative_to(ROOT))},ensure_ascii=False))
    finally:
        engine.close()


if __name__ == "__main__":
    run()
