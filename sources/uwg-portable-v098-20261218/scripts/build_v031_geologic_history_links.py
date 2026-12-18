from __future__ import annotations

import json
from pathlib import Path
from worldgraph.contracts import EntityRecord, stable_identifier
from worldgraph.runtime import RuntimeEngine, RuntimeContext


def main():
    engine = RuntimeEngine("artifacts/v0.31/uwg_v031_candidate.sqlite3")
    ctx = RuntimeContext(engine.store, "uwg-v031-geologic-history-native-links")
    source_id = "0c76ca24-b0b6-5def-ab4c-7ac70fcbcc4d"
    source = engine.store.get_node(source_id)
    if not source or source.get("provider") != "USGS":
        raise RuntimeError("The source-backed USGS 2023 chronostratigraphic statement is unavailable")
    organization_id = stable_identifier("uwg.v031.science-history.organization", "International Commission on Stratigraphy")
    organization = EntityRecord(
        id=organization_id, label="International Commission on Stratigraphy",
        entity_type="scientific_organization_candidate", domain="geochronology and stratigraphy",
        confidence=0.55,
        context={"identity_basis": "organization named in source-backed USGS synthesis",
                 "official_identity_cross-check": "not performed", "authority_claimed": False},
        provenance_ids=[source_id],
    )
    engine.store.put_node(organization, "entity")
    frame = engine.registry.invoke("timeline.frame.create", ctx, {
        "name": "Scientific chronology (Common Era)", "kind": "historical_year",
        "direction": "ascending", "calendar": "proleptic Gregorian year",
        "unit": "year CE", "origin": "1 CE", "reference_epoch": "Common Era",
        "precision": "calendar year", "source_ids": [source_id],
        "epistemic_status": "source_attributed_reference_frame",
    })
    event = engine.registry.invoke("timeline.event.record", ctx, {
        "title": "ICS geologic-time boundary-age update reported by USGS",
        "description": "The USGS geologic-time bookmark states that its boundary age estimates were ratified by the International Commission on Stratigraphy in 2023.",
        "domain": "history of geology and scientific standardization",
        "frame_id": frame["id"], "start": 2023, "end": 2023,
        "uncertainty": {"lower": 0, "upper": 0}, "uncertainty_model": "exact",
        "precision": "calendar year only; the month/day is not stated by this source",
        "calendar": "proleptic Gregorian year", "scale": "year CE",
        "source_ids": [source_id], "related_record_ids": [organization_id],
        "source_locator": "USGS GIP 141: 2023 geologic-time boundary-age note",
        "assertion_kind": "revision", "epistemic_status": "asserted_in_source",
    })
    report = {"status": "IMPLEMENTED", "source_id": source_id,
              "event_id": event["id"], "frame_id": frame["id"],
              "organization_entity_id": organization_id,
              "event": event, "frame": frame,
              "tree34_membership": "not added; no supported Tree34 mapping was established for this event",
              "causality_inferred": False}
    Path("artifacts/v0.31/V0.31_GEOLOGIC_HISTORY_LINKS.json").write_text(
        json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
    engine.close()
    print(json.dumps({"status": report["status"], "event_id": event["id"], "frame_id": frame["id"]}))


if __name__ == "__main__":
    main()
