from __future__ import annotations

import json
from pathlib import Path
from worldgraph.runtime import RuntimeEngine, RuntimeContext


def main():
    engine = RuntimeEngine("artifacts/v0.31/uwg_v031_candidate.sqlite3")
    engine.source_registry.register(
        "openstax.org", domains=["biology", "evolutionary biology", "ecology"],
        requests_per_minute=12, license="OpenStax Biology 2e CC BY-NC-SA 4.0 (noncommercial; attribution; share-alike)",
        terms_url="https://help.openstax.org/s/article/Licensing-information-of-OpenStax-textbooks",
        attribution="OpenStax, Biology 2e, Rice University; CC BY-NC-SA 4.0",
        provider="OpenStax", source_role="secondary", independence_group="OpenStax Biology 2e",
    )
    engine.allowed_hosts = engine.source_registry.hosts()
    ctx = RuntimeContext(engine.store, "uwg-v031-openstax-evolution", metadata={
        "allowed_hosts": engine.allowed_hosts, "source_registry": engine.source_registry,
        "allowed_file_roots": engine.allowed_file_roots,
        "semantic_model_client": engine.semantic_model_client,
    })
    campaign_id = "uwg.v031.biology.evolution.openstax"
    items = []
    for slug, title in [
        ("18-1-understanding-evolution", "Understanding Evolution"),
        ("19-1-population-evolution", "Population Evolution"),
    ]:
        items.append({
            "url": f"https://openstax.org/books/biology-2e/pages/{slug}", "title": title,
            "domain": "evolutionary biology", "license_status": "open_license_identified",
            "acquisition_compatible": True, "ai_ingestion_restriction": False,
            "redistribution_status": "CC BY-NC-SA 4.0; noncommercial, attribution and share-alike; raw body not retained",
            "source_policy": {"license": "CC BY-NC-SA 4.0", "license_uri": "https://creativecommons.org/licenses/by-nc-sa/4.0/",
                              "noncommercial": True, "share_alike": True,
                              "attribution_required": True, "raw_body_persisted": False},
        })
    queued = engine.registry.invoke("scientific_campaign.create", ctx, {"campaign_id": campaign_id, "items": items})
    result = engine.registry.invoke("scientific_campaign.run", ctx, {"campaign_id": campaign_id,
                                                                      "limit": len(items), "max_characters": 90000})
    Path("artifacts/v0.31/V0.31_OPENSTAX_EVOLUTION.json").write_text(
        json.dumps({"queue": queued, "run": result, "license": "CC BY-NC-SA 4.0",
                    "raw_body_persisted": False}, ensure_ascii=False, indent=2), encoding="utf-8")
    engine.close()
    print(json.dumps({"status": result.get("status"), "results": result.get("results")}, ensure_ascii=False))


if __name__ == "__main__":
    main()
