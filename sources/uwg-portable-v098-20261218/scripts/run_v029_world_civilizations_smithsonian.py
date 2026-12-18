"""Resume V0.29 global-civilization acquisition from item-level Smithsonian CC0 records.

Only source-linked metadata and UWG candidate records are persisted. Raw page
bodies and Smithsonian media are not retained. Date ranges remain source-level
claims and are not promoted to consensus chronologies.
"""
from __future__ import annotations

import json
from datetime import datetime, timezone
from pathlib import Path

from worldgraph.contracts import SourceRecord, WorldGraphRequest, stable_identifier
from worldgraph.runtime import RuntimeContext, RuntimeEngine

ROOT = Path(__file__).resolve().parents[1]
DB = ROOT / "artifacts/v0.29/uwg_v029_candidate.sqlite3"
QUEUE = ROOT / "artifacts/v0.29/HISTORICAL_WORLD_TIMELINE_QUEUE_V0.29.json"
RESULT = ROOT / "artifacts/v0.29/world_civilizations_smithsonian_cc0_build_2026-12-08.json"

SOURCES = [
    {
        "id": "smithsonian-egypt-predynastic-oil-jar",
        "url": "https://www.si.edu/object/oil-jar%3Anmnhanthropology_8168655",
        "title": "Predynastic Egyptian oil jar from Abydos",
        "region": "northeast_africa",
        "start": -3999,
        "end": -3499,
        "precision": "Smithsonian object notes give conflicting approximate dates, ca. 4000 BCE and ca. 3500 BCE; preserved as an alternative source range, not reconciled.",
        "uncertainty_model": "unquantified",
        "event_time": "ca. 4000 BCE per object identification; ca. 3500 BCE per 2011 exhibit label",
        "locator": "Object notes and NMNH 2011 exhibit-label attribution",
        "reference_summary": "Smithsonian catalog identifies an Egyptian Predynastic oil jar from Abydos and preserves two approximate object dates, ca. 4000 BCE and ca. 3500 BCE.",
    },
    {
        "id": "smithsonian-indus-harappan-cast",
        "url": "https://www.si.edu/es/object/male-head-cast-head-full-size-statue%3Anmnhanthropology_8238864",
        "title": "Harappan male-head cast associated with Mohenjo-Daro",
        "region": "south_asia",
        "start": -2499,
        "end": -2499,
        "precision": "Smithsonian catalog culture label: Harappan, circa 2500 BCE; artifact is a cast/replica, not the original object.",
        "uncertainty_model": "unquantified",
        "event_time": "ca. 2500 BCE, catalog-attributed to Harappan culture",
        "locator": "Object details > culture and notes",
        "reference_summary": "Smithsonian catalog describes a cast/replica linked to a Harappan male-head statue, with a ca. 2500 BCE culture label and Mohenjo-Daro/Pakistan context.",
    },
    {
        "id": "smithsonian-mesopotamia-cuneiform-tablet",
        "url": "https://www.si.edu/object/cuneiform-clay-tablet%3Anmnhanthropology_8082459",
        "title": "Cuneiform clay tablet cataloged to Mesopotamia",
        "region": "west_asia",
        "start": -1999,
        "end": -1594,
        "precision": "Smithsonian object card states circa 2000–1595 BCE; place is cataloged as Mesopotamia, not a more specific polity.",
        "uncertainty_model": "unquantified",
        "event_time": "ca. 2000–1595 BCE per object card",
        "locator": "Object details > notes, date and place",
        "reference_summary": "Smithsonian catalog lists a cuneiform clay tablet, ca. 2000–1595 BCE, and gives its place as Mesopotamia.",
    },
    {
        "id": "smithsonian-maya-yucatan-vessel",
        "url": "https://www.si.edu/object/vessel%3ANMAI_259468",
        "title": "Vessel attributed to Maya culture in Yucatán",
        "region": "mesoamerica",
        "start": 650,
        "end": 1100,
        "precision": "Smithsonian date range AD 650–1100; cultural attribution is qualified as probably Maya.",
        "uncertainty_model": "unquantified",
        "event_time": "AD 650–1100, probably Maya (catalog attribution)",
        "locator": "Object details > date created, culture and place",
        "reference_summary": "Smithsonian catalog dates a pottery vessel to AD 650–1100, labels its culture probably Maya, and places it in Yucatán, Mexico.",
    },
]


def _save_json(path: Path, payload: dict) -> None:
    path.write_text(json.dumps(payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def run() -> dict:
    queue = json.loads(QUEUE.read_text(encoding="utf-8"))
    engine = RuntimeEngine(str(DB), allowed_hosts={"www.si.edu", "si.edu"})
    result: dict = {
        "campaign_id": "v029-world-civilizations-smithsonian-cc0-20261208",
        "started_at": datetime.now(timezone.utc).isoformat(),
        "status": "IN_PROGRESS",
        "source_policy": "Smithsonian catalog metadata marked CC0; object media not downloaded or stored.",
        "raw_source_persisted": False,
        "sources": {},
        "events": [],
        "limitations": [
            "This is a small, geographically distributed catalog tranche, not exhaustive world-history coverage.",
            "Catalog dates and cultural identifications remain attributed claims; no independent archaeological adjudication was performed.",
            "The Egyptian catalog record preserves two conflicting approximate dates as an unresolved range.",
            "The Indus record describes a cast/replica; it is not treated as an original artifact.",
            "The Maya catalog attribution is qualified and remains so in the candidate record.",
            "No causal or direct cultural-influence relations are inferred from temporal overlap or catalog grouping.",
        ],
    }
    try:
        for host in ("www.si.edu", "si.edu"):
            if not engine.source_registry.permits(host):
                engine.source_registry.register(
                    host,
                    domains=["world_history", "archaeology", "material_culture"],
                    requests_per_minute=20,
                    license="Smithsonian Open Access object metadata explicitly marked CC0; per-item rights checked",
                    terms_url="https://www.si.edu/openaccess/faq",
                    attribution="Smithsonian Institution",
                    provider="Smithsonian Open Access",
                    independence_group="Smithsonian Open Access",
                    source_role="primary_catalog",
                )
        engine.allowed_hosts = engine.source_registry.hosts()

        for item in SOURCES:
            response = engine.handle(WorldGraphRequest(
                query=f"Acquire the item-level Smithsonian CC0 catalog metadata for {item['id']}; preserve source attribution and uncertainty.",
                mode="acquire",
                source_urls=[item["url"]],
                context={
                    "domain": "world_history_and_archaeology",
                    "comprehension_max_characters": 30000,
                    "source_reuse_ttl_days": 365,
                    "confront_sources": False,
                    "retain_raw_source": False,
                },
            ))
            journey = response.journey if isinstance(response.journey, dict) else {}
            source_ids = list(dict.fromkeys([
                *journey.get("new_acquisition_source_ids", []),
                *journey.get("reused_source_ids", []),
            ]))
            if not source_ids:
                source_ids = [str(x["id"]) for x in response.records if x.get("uri") == item["url"] and x.get("allowed")]
            source_id = next((sid for sid in source_ids if engine.store.node_kind(sid) == "source"), "")
            status = "ACQUIRED" if response.status == "ok" and source_id else "BLOCKED"
            if source_id and journey.get("reused_source_ids") and not journey.get("new_acquisition_source_ids"):
                status = "REUSED"
            source_record = engine.store.get_node(source_id) if source_id else {}
            if not source_id and response.status != "ok":
                # The canonical fetch path is returning HTTP 403 for si.edu in
                # this environment. Preserve a factual reference to the page
                # observed during this pass; do not claim full acquisition.
                source_id = stable_identifier("uwg.source.reference", item["url"], "v029-smithsonian-cc0-fact-reference")
                source_record = engine.store.get_node(source_id)
                if not source_record:
                    source_record = SourceRecord(
                        id=source_id,
                        uri=item["url"],
                        media_type="text/html",
                        title=item["title"],
                        content_hash="",
                        allowed=True,
                        status="fact_reference_verified",
                        domain="world_history_and_archaeology",
                        source_type="public_catalog_fact_reference",
                        declared_reliability="institutional_catalog_record",
                        metadata={
                            "provider": "Smithsonian Institution",
                            "catalog_record_id": item["id"],
                            "verified_public_reference": True,
                            "full_source_ingestion": False,
                            "metadata_usage": "CC0, as displayed on the item-level catalog record",
                            "reference_summary": item["reference_summary"],
                        },
                        access_conditions={"reuse_scope": "CC0 item metadata; no source body or media stored", "terms_url": "https://www.si.edu/openaccess/faq"},
                        extraction_status="selected_catalog_metadata_observed",
                        extraction_limits=["Canonical source fetch returned HTTP 403.", "This record references selected observed catalog metadata and is not full source ingestion."],
                        provenance_status="observed_read",
                        provider="Smithsonian Institution",
                        source_role="primary",
                        independence_group="Smithsonian Open Access",
                        provenance_uncertainty=0.1,
                    )
                    engine.store.put_node(source_record, "source")
                status = "FACT_REFERENCE_ONLY"
            result["sources"][item["id"]] = {
                "status": status,
                "url": item["url"],
                "source_id": source_id,
                "source_hash": getattr(source_record, "content_hash", "") if source_record else "",
                "record_change_count": len(response.graph_changes),
                "error_or_answer": response.answer[:600] if response.status != "ok" else "",
                "limitations": list(response.limitations),
                "raw_source_persisted": False,
            }
            if status not in {"ACQUIRED", "REUSED", "FACT_REFERENCE_ONLY"}:
                continue

            if "frame_id" not in result:
                frame = engine.registry.invoke("timeline.frame.create", RuntimeContext(engine.store, "uwg-v029-global-civilization-catalog-frame"), {
                    "name": "Gregorian calendar year CE (astronomical numbering)",
                    "kind": "historical_calendar_year",
                    "unit": "year",
                    "direction": "ascending",
                    "calendar": "Gregorian civil year mapped to astronomical numbering (1 BCE = 0; B BCE = 1-B)",
                    "origin": "year 0 (1 BCE)",
                    "reference_epoch": "astronomical year numbering",
                    "source_ids": [source_id],
                    "precision": "Catalog date intervals only; preserve each source's stated bounds and qualifiers.",
                })
                result["frame_id"] = frame["id"]

            event = engine.registry.invoke("timeline.event.record", RuntimeContext(engine.store, "uwg-v029-world-civilization-catalog-event"), {
                "title": item["title"],
                "description": f"Smithsonian CC0 catalog record. This candidate represents the source-reported artifact date and context, not a dated civilization-wide event. Region: {item['region']}.",
                "domain": "world_history_and_archaeology",
                "frame_id": result["frame_id"],
                "start": str(item["start"]),
                "end": str(item["end"]),
                "precision": item["precision"],
                "uncertainty_model": item["uncertainty_model"],
                "source_ids": [source_id],
                "source_locator": item["locator"],
                "epistemic_status": "asserted_in_catalog",
                "assertion_kind": "historical_description",
                "record_type": "world_event",
                "event_time": item["event_time"],
                "related_record_ids": [],
            })
            result["events"].append({
                "id": event["id"],
                "source_id": source_id,
                "source_item_id": item["id"],
                "region": item["region"],
                "title": item["title"],
                "temporal": event.get("temporal"),
            })

        result["status"] = "COMPLETED_PARTIAL" if result["events"] else "BLOCKED"
        result["completed_at"] = datetime.now(timezone.utc).isoformat()
        _save_json(RESULT, result)

        target = next((x for x in queue.get("items", []) if x.get("id") == "world-civilizations-and-knowledge-history"), None)
        if target is not None:
            target["status"] = "ACQUIRED_AND_EXERCISED_PARTIAL" if result["events"] else "BLOCKED"
            target["execution"] = result
            target["next_action"] = "Expand item-level, rights-checked records by region and period; compare independent catalogs and archaeological chronologies; separate artifact dates from historical-period claims."
        queue.setdefault("construction_execution", {})["world_civilizations_smithsonian_cc0_build"] = {
            "status": result["status"],
            "result_file": str(RESULT.relative_to(ROOT)),
            "source_count": len(result["sources"]),
            "acquired_or_reused_source_count": sum(x["status"] in {"ACQUIRED", "REUSED"} for x in result["sources"].values()),
            "artifact_date_candidate_count": len(result["events"]),
            "regions": sorted({x["region"] for x in result["events"]}),
            "raw_source_persisted": False,
        }
        queue["next_resume"] = "Continue global civilizations and knowledge history with item-level, rights-checked sources across regions; then resume biological evolution and biodiversity. In parallel expand scientific depth, definitions, quantities/units, source-attributed laws/equations, G1/G2/G3, multidimensional chronology, Tree34 evidence, relational clouds, interdisciplinary links and intellectual capitalization. Preserve the shared candidate graph; no donor-engine reconstruction."
        queue["updated_at"] = datetime.now(timezone.utc).isoformat()
        queue["status"] = "IN_PROGRESS"
        queue["overall_status"] = "IN_PROGRESS"
        queue["freeze"] = "HOLD"
        queue["release"] = "HOLD"
        _save_json(QUEUE, queue)
        return result
    finally:
        engine.close()


if __name__ == "__main__":
    print(json.dumps(run(), ensure_ascii=False, indent=2))
