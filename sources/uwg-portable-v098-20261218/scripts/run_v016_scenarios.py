"""Bounded real-source V0.16 exercise through UWG's canonical runtime."""
from __future__ import annotations

import json
from collections import Counter
from pathlib import Path
import sys
from urllib.parse import urlparse

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))
from worldgraph.contracts import ObservationRecord, SourceRecord, WorldGraphRequest
from worldgraph.runtime import RuntimeEngine

DB = ROOT / "data" / "v0.16_semantic_learning.sqlite3"
OUT = ROOT / "artifacts" / "v0.16"
SOURCES = [
    {"url": "https://openstax.org/books/university-physics-volume-1/pages/14-1-fluids-density-and-pressure", "title": "University Physics Volume 1, Fluids, Density, and Pressure", "domain": "physics", "provider": "OpenStax", "license": "OpenStax CC BY 4.0", "terms": "https://openstax.org/license"},
    {"url": "https://openstax.org/books/biology-2e/pages/18-1-understanding-evolution", "title": "Biology 2e, Understanding Evolution", "domain": "biology", "provider": "OpenStax", "license": "OpenStax CC BY 4.0", "terms": "https://openstax.org/license"},
    {"url": "https://www.nist.gov/pml/special-publication-811/nist-guide-si-chapter-8", "title": "NIST Guide to the SI, Chapter 8", "domain": "metrology", "provider": "NIST", "license": "Public access; third-party rights not assessed", "terms": "https://www.nist.gov/terms"},
    {"url": "https://openstax.org/books/college-physics-2e/pages/12-4-viscosity-and-laminar-flow-poiseuilles-law", "title": "College Physics 2e, Viscosity and Laminar Flow", "domain": "physics", "provider": "OpenStax", "license": "OpenStax CC BY 4.0", "terms": "https://openstax.org/license"},
]


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    engine = RuntimeEngine(DB)
    results = []
    try:
        for item in SOURCES:
            host = urlparse(item["url"]).hostname
            if not engine.source_registry.permits(host):
                engine.source_registry.register(host, domains=[item["domain"]], requests_per_minute=30, license=item["license"], terms_url=item["terms"], attribution=item["provider"], provider=item["provider"], independence_group=item["provider"])
                engine.allowed_hosts.add(host)
            response = engine.handle(WorldGraphRequest(query=f"Understand and represent {item['title']}", mode="understand", source_urls=[item["url"]], context={"domain": item["domain"], "level": "S2", "source_reuse_ttl_days": 0, "comprehension_max_characters": 90000}))
            source = next((x for x in engine.store.list_nodes("source", 1000) if x.get("uri") == item["url"]), None)
            source_id = source.get("id", "") if source else ""
            summaries = [x for x in engine.store.list_nodes("knowledge_summary", 1000) if x.get("context", {}).get("source_id") == source_id and x.get("context", {}).get("summary_type") == "UWG_semantic_composition"]
            summary = summaries[0] if summaries else None
            props = [engine.store.get_node(pid) for pid in (summary or {}).get("context", {}).get("proposition_ids", [])]
            results.append({"title": item["title"], "uri": item["url"], "provider": item["provider"], "domain": item["domain"], "access_note": item["license"], "status": response.status, "source_id": source_id or None, "summary_id": summary.get("id") if summary else None, "summary_content": summary.get("content", "") if summary else "", "proposition_ids": [p["id"] for p in props if p], "proposition_samples": [{"subject": p["subject"], "predicate": p["predicate"], "object": p["object_value"], "conditions": p["conditions"], "source_locator": p["source_locator"]} for p in props[:10] if p], "limitations": list(response.limitations), "source_body_retained": False})

        compositions = []
        for item in results:
            ids = item["proposition_ids"]
            if len(ids) >= 2:
                composed = engine.public_api.semantic_learning("compose", proposition_ids=ids[:20], domain=item["domain"], label=f"Candidate composition: {item['title']}")
                compositions.append({"source_title": item["title"], "status": composed["status"], "composition_id": composed.get("composition_id"), "proposition_ids": composed.get("proposition_ids", []), "limitations": composed.get("limitations", [])})

        # A controlled, explicitly labeled observation exercises automatic point
        # construction mechanics. It is not counted as acquired corpus data.
        source = SourceRecord(id="v016-controlled-measurement-source", uri="urn:uwg:v016:controlled-measurement", media_type="application/json", title="Controlled point construction fixture", content_hash="v016-controlled-measurement", allowed=True, status="fixture", domain="metrology")
        engine.store.put_node(source, "source")
        observation = ObservationRecord(id="v016-controlled-measurement", source_id=source.id, attributes={"temperature": {"value": 273.15, "unit": "K", "dimension": "thermodynamic_temperature"}, "pressure": {"value": 101325.0, "unit": "Pa", "dimension": "pressure"}}, provenance_ids=[source.id], context={"evaluation_data": "synthetic_controlled_fixture_not_real_world_acquisition"})
        engine.store.put_node(observation, "observation")
        point_result = engine.public_api.semantic_learning("pointcloud", observation_ids=[observation.id], axes=["temperature", "pressure"], space_id="controlled-metrology-test-space")
        method_result = engine.public_api.semantic_learning("execute", operation="math.parse", expression="F = m * a")

        kinds = Counter({row["kind"]: row["n"] for row in engine.store.db.execute("SELECT kind, COUNT(*) AS n FROM nodes GROUP BY kind")})
        stats = {"database": "data/v0.16_semantic_learning.sqlite3", "sources_attempted": len(results), "source_records": sum(bool(x["source_id"]) for x in results), "semantic_summaries": sum(bool(x["summary_id"]) for x in results), "semantic_propositions": sum(len(x["proposition_ids"]) for x in results), "domains": sorted({x["domain"] for x in results if x["source_id"]}), "providers": sorted({x["provider"] for x in results if x["source_id"]}), "node_counts": dict(kinds), "sources": results, "source_bodies_retained": False, "corpus_scope": "Four bounded page acquisitions from OpenStax and NIST; accessible selected sections only, not full books.", "pointcloud_fixture_count_excluded_from_real_corpus": 1}
        (OUT / "REAL_CORPUS_STATISTICS_V0.16.json").write_text(json.dumps(stats, ensure_ascii=False, indent=2), encoding="utf-8")
        (OUT / "EVOLVING_SUMMARY_EXAMPLES_V0.16.json").write_text(json.dumps({"sources": [{"source_id": x["source_id"], "summary_id": x["summary_id"], "content": x["summary_content"], "propositions": x["proposition_samples"], "source_body_retained": x["source_body_retained"]} for x in results if x["summary_id"]], "evolution_exercised": False, "reason": "This run composes per-source summaries; it does not claim cumulative revisions."}, ensure_ascii=False, indent=2), encoding="utf-8")
        (OUT / "KNOWLEDGE_COMPOSITION_EXAMPLES_V0.16.json").write_text(json.dumps(compositions, ensure_ascii=False, indent=2), encoding="utf-8")
        (OUT / "NATIVE_POINTCLOUD_RESULTS_V0.16.json").write_text(json.dumps({"status": point_result["status"], "results": point_result, "data_origin": "controlled_synthetic_fixture", "real_acquisition_count": 0}, ensure_ascii=False, indent=2), encoding="utf-8")
        (OUT / "METHOD_EXECUTION_RESULTS_V0.16.json").write_text(json.dumps({"status": method_result["status"], "result": method_result, "validation_claimed": False, "document_instructions_executed": False}, ensure_ascii=False, indent=2), encoding="utf-8")
        (OUT / "ADAPTIVE_ACQUISITION_RESULTS_V0.16.json").write_text(json.dumps({"acquisitions": results, "selection_mode": "four explicitly selected public pages through the canonical runtime", "gap_triggered_adaptive_source_discovery": False, "source_bodies_retained": False}, ensure_ascii=False, indent=2), encoding="utf-8")
        (OUT / "ETYMOLOGICAL_KNOWLEDGE_V0.16.json").write_text(json.dumps({"records": engine.store.list_nodes("etymological_knowledge", 500), "status": "candidate_records_only", "independently_verified": False}, ensure_ascii=False, indent=2), encoding="utf-8")
        print(json.dumps({"sources_attempted": stats["sources_attempted"], "source_records": stats["source_records"], "summaries": stats["semantic_summaries"], "propositions": stats["semantic_propositions"], "compositions": len(compositions), "pointcloud": point_result["status"], "method": method_result["status"], "node_counts": dict(kinds)}, ensure_ascii=False))
    finally:
        engine.close()


if __name__ == "__main__":
    main()
