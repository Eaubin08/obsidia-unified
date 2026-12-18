from __future__ import annotations

import json
from pathlib import Path
from worldgraph.runtime import RuntimeEngine, RuntimeContext


def main():
    engine = RuntimeEngine("artifacts/v0.31/uwg_v031_candidate.sqlite3")
    engine.source_registry.register(
        "peerj.com", domains=["human evolution", "archaeology", "palaeontology"],
        requests_per_minute=12,
        license="PeerJ article 14148: CC BY 4.0 article-level license; source publisher policy checked",
        terms_url="https://peerj.com/about/policies-and-procedures/",
        attribution="Cobo-Sánchez et al., PeerJ 10:e14148 (2022), DOI 10.7717/peerj.14148; CC BY 4.0",
        provider="PeerJ", source_role="primary", independence_group="PeerJ article 14148",
    )
    engine.allowed_hosts = engine.source_registry.hosts()
    ctx = RuntimeContext(engine.store, "uwg-v031-peerj-human-evolution", metadata={
        "allowed_hosts": engine.allowed_hosts, "source_registry": engine.source_registry,
        "allowed_file_roots": engine.allowed_file_roots,
        "semantic_model_client": engine.semantic_model_client,
    })
    campaign_id = "uwg.v031.human-evolution.peerj.14148"
    queued = engine.registry.invoke("scientific_campaign.create", ctx, {"campaign_id": campaign_id, "items": [{
        "url": "https://peerj.com/articles/14148/",
        "title": "Computer vision supports primary access to meat by early Homo 1.84 million years ago",
        "domain": "human evolution and archaeology", "license_status": "open_license_identified",
        "acquisition_compatible": True, "ai_ingestion_restriction": False,
        "redistribution_status": "CC BY 4.0; text processed through UWG, raw body not retained",
        "source_policy": {"license": "CC BY 4.0", "license_uri": "https://creativecommons.org/licenses/by/4.0/",
                          "doi": "10.7717/peerj.14148", "attribution_required": True,
                          "raw_body_persisted": False},
    }]})
    run = engine.registry.invoke("scientific_campaign.run", ctx, {"campaign_id": campaign_id,
                                                                  "limit": 1, "max_characters": 90000})
    report = {"queue": queued, "run": run,
              "source": "https://peerj.com/articles/14148/",
              "rights_basis": "PeerJ article page/publisher policy and article citation; CC BY 4.0",
              "raw_body_persisted": False}
    Path("artifacts/v0.31/V0.31_PEERJ_HUMAN_EVOLUTION.json").write_text(
        json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
    engine.close()
    print(json.dumps({"status": run.get("status"), "results": run.get("results")}, ensure_ascii=False))


if __name__ == "__main__":
    main()
