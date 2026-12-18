"""Resume source-grounded scientific acquisition across existing UWG domains."""
from __future__ import annotations

import json
from pathlib import Path

from worldgraph.runtime import RuntimeContext, RuntimeEngine

ROOT = Path(__file__).resolve().parents[1]
DB = ROOT / "artifacts/v0.29/uwg_v029_candidate.sqlite3"
OUT = ROOT / "artifacts/v0.29/domain_acquisition_continuation_2026-12-03.json"
QUEUE = ROOT / "artifacts/v0.29/HISTORICAL_ADAPTATION_QUEUE_V0.29.json"
CAMPAIGN = "v029-scientific-continuation-20261203-modal-partial"

SOURCES = [
    {"domain":"astronomy", "title":"NASA Universe Overview", "url":"https://science.nasa.gov/universe/overview/", "host":"science.nasa.gov", "provider":"NASA Science", "group":"NASA"},
    {"domain":"earth_sciences", "title":"USGS Water Cycle FAQ", "url":"https://www.usgs.gov/water-science-school/faq", "host":"www.usgs.gov", "provider":"U.S. Geological Survey", "group":"USGS"},
    {"domain":"chemistry", "title":"NIST Chemistry WebBook", "url":"https://webbook.nist.gov/chemistry/", "host":"webbook.nist.gov", "provider":"National Institute of Standards and Technology", "group":"NIST-SRD69"},
    {"domain":"physics_and_metrology", "title":"NIST Unit Conversion Guidance", "url":"https://www.nist.gov/pml/owm/metric-si/unit-conversion", "host":"www.nist.gov", "provider":"National Institute of Standards and Technology", "group":"NIST-SI"},
    {"domain":"ecology_and_ocean_chemistry", "title":"NOAA Ocean Acidification Program: What Is Ocean Acidification?", "url":"https://oceanacidification.noaa.gov/what-is-ocean-acidification/", "host":"oceanacidification.noaa.gov", "provider":"NOAA Ocean Acidification Program", "group":"NOAA-OAP"},
]

POLICIES = {
    "science.nasa.gov": ("U.S. government informational content; retain attribution and exclude third-party credited content", "https://www.nasa.gov/nasa-brand-center/images-and-media/"),
    "www.usgs.gov": ("U.S. Geological Survey informational content; retain attribution and exclude third-party content", "https://www.usgs.gov/faqs/are-usgs-reportspublications-copyrighted"),
    "webbook.nist.gov": ("NIST Standard Reference Data; preserve contributor citations, conditions and warnings; no bulk redistribution", "https://www.nist.gov/disclaimer"),
    "www.nist.gov": ("U.S. government NIST informational content; preserve source version and attribution", "https://www.nist.gov/disclaimer"),
    "oceanacidification.noaa.gov": ("NOAA informational content; retain attribution and exclude third-party media", "https://www.noaa.gov/disclaimer"),
}


def get_source_nodes(engine, source_id):
    rows = engine.store.db.execute("SELECT payload FROM nodes WHERE kind='semantic_proposition'").fetchall()
    propositions = [json.loads(row[0]) for row in rows if json.loads(row[0]).get("source_id") == source_id]
    return propositions


def run():
    engine = RuntimeEngine(str(DB))
    try:
        for item in SOURCES:
            host = item["host"]
            if not engine.source_registry.permits(host):
                license_text, terms = POLICIES[host]
                engine.source_registry.register(host, domains=[item["domain"]], requests_per_minute=20,
                    license=license_text, terms_url=terms, attribution=item["provider"], provider=item["provider"],
                    independence_group=item["group"], source_role="primary")
        engine.allowed_hosts = engine.source_registry.hosts()

        prior = engine.public_api.scientific_campaign("status", campaign_id=CAMPAIGN)
        if prior.get("status") == "NOT_FOUND":
            items = [{**item, "acquisition_compatible": True, "ai_ingestion_restriction": False,
                "license_status":"identified", "redistribution_status":"no_raw_source_redistribution",
                "source_policy":{"scope":"selected page text processed transiently; persist attributed candidate knowledge only",
                    "provider":item["provider"], "independence_group":item["group"], "source_role":"primary",
                    "terms_url":POLICIES[item["host"]][1], "raw_source_persisted":False}}
                for item in SOURCES]
            created = engine.public_api.scientific_campaign("create", campaign_id=CAMPAIGN, items=items)
            if created.get("status") != "QUEUED":
                raise RuntimeError(f"campaign was not queued: {created}")

        acquisition = engine.public_api.scientific_campaign("run", campaign_id=CAMPAIGN,
            limit=len(SOURCES), max_characters=80000, retry_blocked=True)
        reconciliation = engine.public_api.scientific_campaign("reconcile", campaign_id=CAMPAIGN)
        status = engine.public_api.scientific_campaign("status", campaign_id=CAMPAIGN)
        results = []
        for job in status.get("jobs", []):
            source_id = job.get("source_id") or ""
            if not source_id or engine.store.node_kind(source_id) != "source":
                results.append({"job_id":job["id"], "title":job.get("title"), "domain":job.get("domain"), "status":job.get("status"), "source_id":source_id})
                continue
            ctx = RuntimeContext(engine.store, f"{CAMPAIGN}:{source_id}")
            props = get_source_nodes(engine, source_id)
            prop_ids = [p["id"] for p in props]
            g1 = engine.registry.invoke("semantic.g1_to_g2", ctx, {"source_id":source_id, "limit":800}) if prop_ids else {"items":[],"omitted":[]}
            g2_ids = [x["id"] for x in g1.get("items",[]) if x.get("id")]
            g3 = engine.registry.invoke("semantic.g2_to_g3", ctx, {"knowledge_ids":g2_ids,
                "label":f"Source-grounded G3 candidate: {job.get('title','')}", "objective":job.get("title",""), "max_relations":180}) if g2_ids else {}
            model = engine.registry.invoke("knowledge.world_representation_build", ctx,
                {"proposition_ids":prop_ids, "source_id":source_id, "domain":job.get("domain","unknown"),
                 "label":f"Typed world representation: {job.get('title','')}"}) if prop_ids else {}
            composition = engine.registry.invoke("knowledge.compose", ctx,
                {"proposition_ids":prop_ids, "label":f"Source-linked knowledge: {job.get('title','')}", "domain":job.get("domain","unknown")}) if len(prop_ids)>1 else {}
            summary = engine.registry.invoke("summary.compose", ctx,
                {"proposition_ids":prop_ids, "source_id":source_id, "title":job.get("title",""), "domain":job.get("domain","unknown")}) if prop_ids else {}
            representation = model.get("representation",{})
            summary_record = summary.get("summary",{})
            unresolved = engine.store.db.execute("SELECT count(*) FROM nodes WHERE kind='unresolved_semantic_candidate' AND json_extract(payload,'$.source_id')=?",(source_id,)).fetchone()[0]
            results.append({"job_id":job["id"], "domain":job.get("domain"), "title":job.get("title"), "status":job.get("status"),
                "source_id":source_id, "proposition_count":len(props), "g2_candidate_count":len(g2_ids),
                "g3_status":g3.get("status"), "g3_id":(g3.get("structure") or {}).get("id"),
                "g3_state_count":len((g3.get("structure") or {}).get("states",[])),
                "g3_transformation_count":len((g3.get("structure") or {}).get("state_transformations",[])),
                "world_representation_id":representation.get("id"),
                "world_representation_components":{k:len(v) for k,v in representation.get("payload",{}).get("components",{}).items()},
                "knowledge_composition_id":composition.get("composition_id"),
                "native_summary_id":summary_record.get("id"), "native_summary_claims":len(summary_record.get("context",{}).get("claims",[])),
                "unresolved_semantic_candidates":unresolved,
                "raw_source_persisted":False, "scientific_truth_promoted":False})

        out={"status":status.get("status"), "campaign_id":CAMPAIGN, "acquisition":acquisition,
            "reconciliation":reconciliation, "status_counts":status.get("status_counts",{}),
            "sources":results, "source_text_persisted":False, "scientific_truth_promoted":False,
            "limitations":["G2/G3 and unit statements remain source-attributed candidates until separately validated.",
                "NIST SP 811 is not used as current conversion authority; the acquisition uses its current unit-conversion page and preserves the source version caveat.",
                "NIST Chemistry WebBook records are contributor-attributed, condition-sensitive data; bulk data and third-party media are not redistributed."]}
        OUT.write_text(json.dumps(out,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
        q=json.loads(QUEUE.read_text(encoding="utf-8-sig"))
        q["scientific_continuation"]={"status":out["status"],"campaign_id":CAMPAIGN,"result_file":str(OUT.relative_to(ROOT)),
            "domain_scope":sorted({x["domain"] for x in SOURCES}),"source_count":len(SOURCES),
            "source_text_persistence":False,"scientific_truth_promoted":False,"sources":results,
            "next_resume":"Continue sources and concepts in the existing domains; deepen G3 states/transforms, units, equations and cross-domain relations; continue universal historical timeline beyond the current set."}
        q["overall_status"]="IN_PROGRESS"; q["freeze"]="HOLD"; q["release"]="HOLD"
        QUEUE.write_text(json.dumps(q,ensure_ascii=False,indent=2)+"\n",encoding="utf-8-sig")
        print(json.dumps({"status":out["status"],"campaign_id":CAMPAIGN,"status_counts":out["status_counts"],
            "sources":[{"domain":x.get("domain"),"status":x.get("status"),"propositions":x.get("proposition_count"),
                "g3":x.get("g3_id"),"summary":x.get("native_summary_id")} for x in results],"result_file":str(OUT.relative_to(ROOT))},ensure_ascii=False))
    finally:
        engine.close()


if __name__ == "__main__":
    run()
