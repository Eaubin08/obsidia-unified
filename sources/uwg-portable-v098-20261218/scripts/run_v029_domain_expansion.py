"""Resume a governed multi-domain acquisition into the V0.29 shared graph.

Source text is processed transiently by UWG's canonical world.query pipeline.
Only source-linked knowledge candidates, typed graph records and summaries are
persisted. The campaign record and its jobs make the acquisition resumable.
"""
from __future__ import annotations

import json
import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from worldgraph.runtime import RuntimeEngine  # noqa: E402

DB = ROOT / "artifacts/v0.29/uwg_v029_candidate.sqlite3"
QUEUE = ROOT / "artifacts/v0.29/HISTORICAL_ADAPTATION_QUEUE_V0.29.json"
RESULT = ROOT / "artifacts/v0.29/domain_acquisition_2026-12-03.json"
CAMPAIGN_ID = "v029-universal-knowledge-domain-expansion-20261203"

SOURCES = [
    {
        "domain": "mathematics",
        "title": "How Streamflow is Measured — discharge, area and velocity",
        "url": "https://www.usgs.gov/water-science-school/science/how-streamflow-measured",
        "host": "www.usgs.gov",
    },
    {
        "domain": "physics",
        "title": "Orbits and Kepler's Laws — mechanics and orbital transformations",
        "url": "https://science.nasa.gov/solar-system/orbits-and-keplers-laws/",
        "host": "science.nasa.gov",
    },
    {
        "domain": "chemistry",
        "title": "Dissolved Oxygen and Water — concentration, solubility and reactions",
        "url": "https://www.usgs.gov/water-science-school/science/dissolved-oxygen-and-water",
        "host": "www.usgs.gov",
    },
    {
        "domain": "biology",
        "title": "Plants — biological roles and ecosystem dependencies",
        "url": "https://www.usgs.gov/science/science-explorer/biology/plants",
        "host": "www.usgs.gov",
    },
    {
        "domain": "ecology",
        "title": "Ecosystems — change, resilience and ecosystem services",
        "url": "https://www.usgs.gov/science/science-explorer/biology/ecosystems",
        "host": "www.usgs.gov",
    },
    {
        "domain": "earth_sciences",
        "title": "What is Hydrology? — water stores, flows and processes",
        "url": "https://www.usgs.gov/water-science-school/science/what-hydrology",
        "host": "www.usgs.gov",
    },
    {
        "domain": "astronomy",
        "title": "Solar System Facts — bodies, scales and formation",
        "url": "https://science.nasa.gov/solar-system/solar-system-facts/",
        "host": "science.nasa.gov",
    },
    {
        "domain": "computer_science",
        "title": "IoT-Enabled Smart City Framework — architecture and systems",
        "url": "https://pages.nist.gov/smartcitiesarchitecture/smartcitiesarchitecture/",
        "host": "pages.nist.gov",
    },
    {
        "domain": "linguistics",
        "title": "Census FAQs on language use — survey concepts and scope",
        "url": "https://www.census.gov/topics/population/language-use/about/faqs.html",
        "host": "www.census.gov",
    },
    {
        "domain": "history",
        "title": "Declaration of Independence — National Archives transcription",
        "url": "https://www.archives.gov/founding-docs/declaration-transcript",
        "host": "www.archives.gov",
    },
    {
        "domain": "geography",
        "title": "Census Geography Program Glossary — entities and spatial hierarchy",
        "url": "https://www.census.gov/programs-surveys/geography/about/glossary.html",
        "host": "www.census.gov",
    },
    {
        "domain": "human_sciences",
        "title": "How the Census Bureau Measures Poverty — definitions and conditions",
        "url": "https://www.census.gov/topics/income-poverty/poverty/guidance/poverty-measures.html",
        "host": "www.census.gov",
    },
]

POLICIES = {
    "www.usgs.gov": {
        "license": "USGS-authored information is U.S. public domain; page-specific third-party content excluded",
        "terms_url": "https://www.usgs.gov/faqs/are-usgs-reportspublications-copyrighted",
        "attribution": "U.S. Geological Survey",
        "provider": "U.S. Geological Survey",
        "independence_group": "USGS",
    },
    "science.nasa.gov": {
        "license": "NASA factual text generally reusable for informational use; third-party credits and media excluded",
        "terms_url": "https://www.nasa.gov/nasa-brand-center/images-and-media/",
        "attribution": "NASA Science",
        "provider": "NASA Science",
        "independence_group": "NASA",
    },
    "pages.nist.gov": {
        "license": "Public domain explicitly stated on the selected NIST framework page",
        "terms_url": "https://pages.nist.gov/smartcitiesarchitecture/smartcitiesarchitecture/",
        "attribution": "National Institute of Standards and Technology",
        "provider": "NIST",
        "independence_group": "NIST-Smart-Cities-Framework",
    },
    "www.census.gov": {
        "license": "U.S. government employee-authored informational content; third-party content excluded",
        "terms_url": "https://www.usa.gov/government-copyright",
        "attribution": "U.S. Census Bureau",
        "provider": "U.S. Census Bureau",
        "independence_group": "US-Census-Bureau",
    },
    "www.archives.gov": {
        "license": "Federal founding document transcription; public-domain government record",
        "terms_url": "https://www.archives.gov/faqs",
        "attribution": "National Archives and Records Administration",
        "provider": "National Archives and Records Administration",
        "independence_group": "NARA-primary-record",
    },
}


def context(engine, name):
    from worldgraph.runtime import RuntimeContext

    return RuntimeContext(
        engine.store,
        name,
        metadata={
            "allowed_hosts": engine.allowed_hosts,
            "allowed_file_roots": engine.allowed_file_roots,
            "source_registry": engine.source_registry,
            "semantic_model_client": engine.semantic_model_client,
        },
    )


def registered_ids(engine, kind, source_id):
    rows = engine.store.db.execute(
        "SELECT payload FROM nodes WHERE kind=?", (kind,)
    ).fetchall()
    return [
        item["id"]
        for row in rows
        if (item := json.loads(row[0])).get("source_id") == source_id
    ]


def update_persistent_queue(state):
    queue = json.loads(QUEUE.read_text(encoding="utf-8-sig"))
    queue["scientific_domain_expansion"] = state
    queue["mission_recenter"] = {
        "status": "IN_PROGRESS",
        "objective": "Enrich UWG's own source-grounded world knowledge and representations; preserve Obsidia compatibility without reconstructing donor engines",
        "implemented_this_pass": ["multi-domain source acquisition", "persisted typed G3 world representations", "source-anchored operation and method candidates", "native summaries and G1/G2/G3 candidate links"],
        "pending": ["resume biology and ecology acquisition from smaller authorized pages", "deepen unit/equation/state representations only where source evidence supports them", "quality campaigns and global regression at end of construction pass", "refresh consolidated reports after the campaign pass"],
        "source_documents_persisted": False,
        "truth_promotion": False,
        "donor_engine_reconstruction": False,
        "freeze": "HOLD",
        "release": "HOLD",
    }
    queue["overall_status"] = "IN_PROGRESS"
    queue["freeze"] = "HOLD"
    queue["release"] = "HOLD"
    QUEUE.write_text(json.dumps(queue, ensure_ascii=False, indent=2) + "\n", encoding="utf-8-sig")


def run():
    engine = RuntimeEngine(DB)
    try:
        for host, policy in POLICIES.items():
            if not engine.source_registry.permits(host):
                engine.source_registry.register(
                    host,
                    domains=[item["domain"] for item in SOURCES if item["host"] == host],
                    requests_per_minute=30,
                    license=policy["license"],
                    terms_url=policy["terms_url"],
                    attribution=policy["attribution"],
                    provider=policy["provider"],
                    independence_group=policy["independence_group"],
                    source_role="primary",
                )
        # RuntimeEngine snapshots hosts at construction; refresh the shared
        # context allowlist after registering these exact, policy-backed hosts.
        engine.allowed_hosts = engine.source_registry.hosts()
        existing = engine.public_api.scientific_campaign("status", campaign_id=CAMPAIGN_ID)
        if existing.get("status") == "NOT_FOUND":
            items = []
            for source in SOURCES:
                policy = POLICIES[source["host"]]
                items.append(
                    {
                        **source,
                        "acquisition_compatible": True,
                        "ai_ingestion_restriction": False,
                        "license_status": "public_domain_claimed",
                        "redistribution_status": "retain_source_attribution",
                        "source_policy": {
                            "provider": policy["provider"],
                            "independence_group": policy["independence_group"],
                            "source_role": "primary",
                            "terms_url": policy["terms_url"],
                            "attribution": policy["attribution"],
                            "scope": "selected source page text only; no full documents or uncredited third-party media",
                        },
                    }
                )
            created = engine.public_api.scientific_campaign(
                "create", campaign_id=CAMPAIGN_ID, items=items
            )
            if created.get("status") != "QUEUED":
                raise RuntimeError(f"campaign creation did not queue: {created}")
        update_persistent_queue({
            "status": "ACQUISITION_IN_PROGRESS",
            "campaign_id": CAMPAIGN_ID,
            "domain_scope": sorted({item["domain"] for item in SOURCES}),
            "source_count": len(SOURCES),
            "source_text_persistence": False,
            "campaign_result": str(RESULT.relative_to(ROOT)),
            "resume": "Run scripts/run_v029_domain_expansion.py again; its persisted campaign reclaims QUEUED/PARTIAL/ACQUIRING jobs.",
            "source_policy_basis": {host: policy for host, policy in POLICIES.items()},
            "source_urls": [item["url"] for item in SOURCES],
        })
        rebuild_only = "--rebuild-only" in sys.argv
        acquisition = ({"status": "REBUILD_ONLY", "network_accessed": False} if rebuild_only else
            engine.public_api.scientific_campaign("run", campaign_id=CAMPAIGN_ID, limit=20,
                max_characters=120000, retry_blocked=True))
        reconciled = ({"status": "SKIPPED_REBUILD_ONLY"} if rebuild_only else
            engine.public_api.scientific_campaign("reconcile", campaign_id=CAMPAIGN_ID))
        status = engine.public_api.scientific_campaign(
            "status", campaign_id=CAMPAIGN_ID
        )

        source_results = []
        for job in status.get("jobs", []):
            source_id = job.get("source_id") or ""
            if not source_id or not engine.store.get_node(source_id):
                source_results.append(
                    {"job_id": job["id"], "domain": job["domain"], "status": job["status"], "source_id": source_id}
                )
                continue
            propositions = registered_ids(engine, "semantic_proposition", source_id)
            assertions = registered_ids(engine, "assertion", source_id)
            concepts = registered_ids(engine, "concept", source_id)
            g1 = engine.registry.invoke(
                "semantic.g1_to_g2",
                context(engine, f"{CAMPAIGN_ID}:g1-g2:{source_id}"),
                {"source_id": source_id, "limit": 500},
            )
            g2_ids = list(dict.fromkeys(item.get("id", "") for item in g1.get("items", []) if item.get("id")))
            g3 = engine.registry.invoke(
                "semantic.g2_to_g3",
                context(engine, f"{CAMPAIGN_ID}:g2-g3:{source_id}"),
                {
                    "knowledge_ids": g2_ids,
                    "label": f"{job['domain']} source-grounded structure: {job['title']}",
                    "objective": job["title"],
                    "max_relations": 100,
                },
            ) if g2_ids else {"status": "no_usable_relations", "omitted": []}
            composition = engine.registry.invoke(
                "knowledge.compose",
                context(engine, f"{CAMPAIGN_ID}:compose:{source_id}"),
                {"proposition_ids": propositions, "label": f"Source-linked knowledge: {job['title']}", "domain": job["domain"]},
            ) if len(propositions) >= 2 else {"status": "insufficient_linked_propositions"}
            model = engine.registry.invoke(
                "knowledge.model_build",
                context(engine, f"{CAMPAIGN_ID}:model:{source_id}"),
                {"proposition_ids": propositions, "composition_id": composition.get("composition_id", ""),
                 "label": f"Evidence-linked candidate model: {job['title']}", "domain": job["domain"]},
            ) if propositions else {"status": "no_source_propositions"}
            world_representation = engine.registry.invoke(
                "knowledge.world_representation_build",
                context(engine, f"{CAMPAIGN_ID}:typed-world-representation:{source_id}"),
                {"proposition_ids": propositions, "label": f"Typed source-grounded world representation: {job['title']}",
                 "domain": job["domain"], "source_id": source_id},
            ) if propositions else {"status": "no_source_propositions"}
            summary = engine.registry.invoke(
                "summary.compose",
                context(engine, f"{CAMPAIGN_ID}:summary:{source_id}"),
                {"proposition_ids": propositions, "source_id": source_id,
                 "title": job["title"], "label": f"UWG native synthesis: {job['title']}", "domain": job["domain"]},
            ) if propositions else {"status": "no_source_propositions"}
            g3_record = g3.get("structure", {})
            model_record = model.get("model", {})
            summary_record = summary.get("summary", {})
            representation_record = world_representation.get("representation", {})
            source_results.append(
                {
                    "job_id": job["id"], "domain": job["domain"], "title": job["title"],
                    "status": job["status"], "source_id": source_id,
                    "proposition_count": len(propositions), "assertion_count": len(assertions),
                    "concept_count": len(concepts), "g2_candidate_count": len(g2_ids),
                    "g2_omitted_count": len(g1.get("omitted", [])),
                    "g3_status": g3.get("status"), "g3_id": g3_record.get("id", ""),
                    "g3_relation_count": len(g3_record.get("edges", [])),
                    "g3_typed_state_transition_count": len(g3_record.get("state_transformations", [])),
                    "g3_omitted": g3.get("omitted", []),
                    "composition_status": composition.get("status"),
                    "model_status": model.get("status"), "model_id": model_record.get("id", ""),
                    "model_missing_components": model_record.get("payload", {}).get("missing_components", []),
                    "typed_world_representation_status": world_representation.get("status"),
                    "typed_world_representation_id": representation_record.get("id", ""),
                    "typed_world_representation_components": {key: len(value) for key, value in representation_record.get("payload", {}).get("components", {}).items()},
                    "typed_world_representation_absent": representation_record.get("payload", {}).get("absent_components", []),
                    "native_summary_status": summary.get("status"), "native_summary_id": summary_record.get("id", ""),
                    "native_summary_claim_count": len(summary_record.get("context", {}).get("claims", [])),
                    "knowledge_record_count": len(job.get("knowledge_record_ids", [])),
                }
            )
        result = {
            "status": status.get("status"),
            "campaign_id": CAMPAIGN_ID,
            "domain_scope": sorted({item["domain"] for item in SOURCES}),
            "acquisition_result": acquisition,
            "reconciliation": reconciled,
            "job_status_counts": status.get("status_counts", {}),
            "source_results": source_results,
            "source_text_persisted": False,
            "truth_or_scientific_validation_promoted": False,
            "cross_domain_identity_merge_performed": False,
            "model_limit": "G1/G2/G3 outputs are source-linked candidates; typed states, measured values and transitions are only represented when explicitly present and typed in source records.",
        }
        RESULT.write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        update_persistent_queue({
            "status": "CAMPAIGN_RECORDED_PARTIAL_PENDING_REVIEW" if any(value != "COMPLETED_IN_SCOPE" for value in status.get("status_counts", {})) else "ACQUISITION_AND_STRUCTURE_BUILT",
            "campaign_id": CAMPAIGN_ID,
            "domain_scope": result["domain_scope"],
            "job_status_counts": status.get("status_counts", {}),
            "source_count": len(SOURCES),
            "typed_world_representation": "IMPLEMENTED; candidate records are reconstructible from stored proposition IDs and source locators; no truth promotion",
            "source_text_persistence": False,
            "result_file": str(RESULT.relative_to(ROOT)),
            "object_counts": {
                "propositions": sum(item.get("proposition_count", 0) for item in source_results),
                "assertions": sum(item.get("assertion_count", 0) for item in source_results),
                "g2_candidates": sum(item.get("g2_candidate_count", 0) for item in source_results),
                "g3_structures": sum(bool(item.get("g3_id")) for item in source_results),
                "native_syntheses": sum(bool(item.get("native_summary_id")) for item in source_results),
            },
            "source_results": source_results,
            "limitations": [
                "Candidate knowledge has source attribution; extraction is not independent scientific validation.",
                "OpenStax textbooks are excluded from this acquisition campaign pending separate authorization for AI knowledge-base ingestion.",
                "No historical donor engine was reconstructed; existing UWG/Obsidia compatibility adapters are preserved.",
                "No deduplication or source record deletion was performed.",
            ],
        })
        print(json.dumps({
            "status": result["status"], "campaign_id": CAMPAIGN_ID,
            "domain_scope": result["domain_scope"],
            "job_status_counts": result["job_status_counts"],
            "completed_sources": sum(bool(item.get("source_id")) for item in source_results),
            "propositions": sum(item.get("proposition_count", 0) for item in source_results),
            "assertions": sum(item.get("assertion_count", 0) for item in source_results),
            "g2": sum(item.get("g2_candidate_count", 0) for item in source_results),
            "g3_models": sum(bool(item.get("g3_id")) for item in source_results),
            "native_syntheses": sum(bool(item.get("native_summary_id")) for item in source_results),
            "result_file": str(RESULT.relative_to(ROOT)),
        }, ensure_ascii=False))
    finally:
        engine.close()


if __name__ == "__main__":
    run()
