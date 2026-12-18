from __future__ import annotations

import json
from pathlib import Path
from worldgraph.runtime import RuntimeEngine, RuntimeContext


def main():
    engine = RuntimeEngine("artifacts/v0.31/uwg_v031_candidate.sqlite3")
    engine.source_registry.register(
        "www.ebi.ac.uk", domains=["human evolution", "archaeology", "palaeontology"],
        requests_per_minute=12, license="Europe PMC API; article-level CC BY evidence retained per item",
        terms_url="https://dev.europepmc.org/Copyright",
        attribution="Cobo-Sánchez et al., PeerJ 10:e14148 (2022), DOI 10.7717/peerj.14148",
        provider="Europe PMC", source_role="secondary", independence_group="Europe PMC",
    )
    engine.allowed_hosts = engine.source_registry.hosts()
    ctx = RuntimeContext(engine.store, "uwg-v031-human-article-verified-license", metadata={
        "allowed_hosts": engine.allowed_hosts, "source_registry": engine.source_registry,
        "allowed_file_roots": engine.allowed_file_roots,
        "semantic_model_client": engine.semantic_model_client,
    })
    license_evidence = {
        "verification_status": "verified", "article_id": "PMC9586113",
        "license_uri": "https://creativecommons.org/licenses/by/4.0/",
        "evidence_uri": "https://pmc.ncbi.nlm.nih.gov/articles/PMC9586113/",
        "evidence_description": "Official PubMed Central article page, copyright and license section",
    }
    campaign_id = "uwg.v031.human-evolution.peerj.14148.ccby-verified"
    queued = engine.registry.invoke("scientific_campaign.create", ctx, {"campaign_id": campaign_id, "items": [{
        "url": "https://www.ebi.ac.uk/europepmc/webservices/rest/PMC9586113/fullTextXML",
        "title": "Computer vision supports primary access to meat by early Homo 1.84 million years ago",
        "domain": "human evolution and archaeology", "license_status": "open_license_identified",
        "acquisition_compatible": True, "ai_ingestion_restriction": False,
        "redistribution_status": "CC BY 4.0; attribution retained; full text processed transiently",
        "source_policy": {"article_license_verification": license_evidence,
                          "license_uri": license_evidence["license_uri"],
                          "license_verification_source": license_evidence["evidence_uri"],
                          "raw_body_persisted": False},
    }]})
    run = engine.registry.invoke("scientific_campaign.run", ctx, {"campaign_id": campaign_id,
                                                                  "limit": 1, "max_characters": 90000})
    Path("artifacts/v0.31/V0.31_VERIFIED_HUMAN_ARTICLE.json").write_text(
        json.dumps({"queue": queued, "run": run, "license_evidence": license_evidence,
                    "raw_body_persisted": False}, ensure_ascii=False, indent=2), encoding="utf-8")
    engine.close()
    print(json.dumps({"status": run.get("status"), "results": run.get("results")}, ensure_ascii=False))


if __name__ == "__main__":
    main()
