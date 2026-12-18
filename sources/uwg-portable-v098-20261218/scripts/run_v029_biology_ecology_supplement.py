"""Resume biology/ecology acquisition with bounded official source pages."""
from __future__ import annotations

import json
import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from worldgraph.runtime import RuntimeEngine, RuntimeContext  # noqa: E402

DB = ROOT / "artifacts/v0.29/uwg_v029_candidate.sqlite3"
OUT = ROOT / "artifacts/v0.29/domain_acquisition_biology_ecology_dependency_enabled_2026-12-03.json"
CAMPAIGN = "v029-biology-ecology-supplement-dependency-enabled-20261203"
SOURCES = [
    {"domain": "biology", "title": "NASA Biosphere research overview",
     "url": "https://science.nasa.gov/earth-science/research/biosphere/", "host": "science.nasa.gov",
     "provider": "NASA Science", "independence_group": "NASA"},
    {"domain": "ecology", "title": "NOAA What is ecosystem science?",
     "url": "https://oceanservice.noaa.gov/facts/ecosci.html", "host": "oceanservice.noaa.gov",
     "provider": "National Ocean Service, NOAA", "independence_group": "NOAA-NOS"},
]


def ids_for(engine, kind, source_id):
    rows = engine.store.db.execute("SELECT payload FROM nodes WHERE kind=?", (kind,)).fetchall()
    return [item["id"] for row in rows if (item := json.loads(row[0])).get("source_id") == source_id]


def main():
    engine = RuntimeEngine(DB)
    try:
        for host, provider, group, url in (
            ("science.nasa.gov", "NASA Science", "NASA", "https://www.nasa.gov/nasa-brand-center/images-and-media/"),
            ("oceanservice.noaa.gov", "National Ocean Service, NOAA", "NOAA-NOS", "https://oceanservice.noaa.gov/"),
        ):
            if not engine.source_registry.permits(host):
                engine.source_registry.register(host, domains=[x["domain"] for x in SOURCES if x["host"] == host],
                    requests_per_minute=20, license="U.S. federal agency informational content; retain attribution and exclude third-party credited content",
                    terms_url=url, attribution=provider, provider=provider, independence_group=group, source_role="primary")
        engine.allowed_hosts = engine.source_registry.hosts()
        existing = engine.public_api.scientific_campaign("status", campaign_id=CAMPAIGN)
        if existing.get("status") == "NOT_FOUND":
            items = [{**item, "acquisition_compatible": True, "ai_ingestion_restriction": False,
                "license_status": "public_domain_claimed", "redistribution_status": "retain_source_attribution",
                "source_policy": {"provider": item["provider"], "independence_group": item["independence_group"],
                    "source_role": "primary", "scope": "selected source page text only; no full documents or third-party media"}}
                for item in SOURCES]
            created = engine.public_api.scientific_campaign("create", campaign_id=CAMPAIGN, items=items)
            if created.get("status") != "QUEUED":
                raise RuntimeError(f"supplement campaign creation failed: {created}")
        acquisition = engine.public_api.scientific_campaign("run", campaign_id=CAMPAIGN,
            limit=4, max_characters=60000, retry_blocked=True)
        status = engine.public_api.scientific_campaign("status", campaign_id=CAMPAIGN)
        results = []
        for job in status.get("jobs", []):
            source_id = job.get("source_id") or ""
            props = ids_for(engine, "semantic_proposition", source_id) if source_id else []
            if not props:
                results.append({"job_id": job["id"], "domain": job["domain"], "status": job["status"], "source_id": source_id})
                continue
            ctx = RuntimeContext(engine.store, f"{CAMPAIGN}:{source_id}")
            g1 = engine.registry.invoke("semantic.g1_to_g2", ctx, {"source_id": source_id, "limit": 500})
            g2_ids = [x["id"] for x in g1.get("items", []) if x.get("id")]
            g3 = engine.registry.invoke("semantic.g2_to_g3", ctx, {"knowledge_ids": g2_ids,
                "label": f"{job['domain']} source-grounded structure: {job['title']}", "objective": job["title"], "max_relations": 100}) if g2_ids else {}
            rep = engine.registry.invoke("knowledge.world_representation_build", ctx,
                {"proposition_ids": props, "source_id": source_id, "domain": job["domain"],
                 "label": f"Typed source-grounded world representation: {job['title']}"})
            summary = engine.registry.invoke("summary.compose", ctx, {"proposition_ids": props,
                "source_id": source_id, "title": job["title"], "domain": job["domain"]})
            representation = rep.get("representation", {})
            results.append({"job_id": job["id"], "domain": job["domain"], "status": job["status"],
                "source_id": source_id, "proposition_count": len(props), "g2_candidate_count": len(g2_ids),
                "g3_status": g3.get("status"), "g3_id": (g3.get("structure") or {}).get("id"),
                "typed_world_representation_id": representation.get("id"),
                "typed_world_components": {key: len(value) for key, value in representation.get("payload", {}).get("components", {}).items()},
                "summary_id": (summary.get("summary") or {}).get("id"), "summary_status": summary.get("status")})
        out = {"status": status.get("status"), "campaign_id": CAMPAIGN, "acquisition": acquisition,
            "sources": results, "source_text_persisted": False, "scientific_validation_promoted": False,
            "lineage": "Separate supplement campaign preserves the original two blocked source jobs and their evidence."}
        OUT.write_text(json.dumps(out, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        queue_path = ROOT / "artifacts/v0.29/HISTORICAL_ADAPTATION_QUEUE_V0.29.json"
        queue = json.loads(queue_path.read_text(encoding="utf-8-sig"))
        queue["biology_ecology_supplement_dependency_enabled"] = {"status": status.get("status"), "campaign_id": CAMPAIGN,
            "result_file": str(OUT.relative_to(ROOT)), "source_text_persistence": False,
            "science_truth_promotion": False, "source_count": len(SOURCES)}
        queue["overall_status"] = "IN_PROGRESS"
        queue["freeze"] = "HOLD"
        queue["release"] = "HOLD"
        queue_path.write_text(json.dumps(queue, ensure_ascii=False, indent=2) + "\n", encoding="utf-8-sig")
        print(json.dumps({"status": out["status"], "campaign_id": CAMPAIGN, "sources": results,
            "result_file": str(OUT.relative_to(ROOT))}, ensure_ascii=False))
    finally:
        engine.close()


if __name__ == "__main__":
    main()
