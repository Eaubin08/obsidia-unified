"""Provenance-first temporal world records on the shared UWG graph.

This module stores temporal frames and events as typed graph nodes and links
them to existing UWG identities. It deliberately does not convert between
incompatible calendars or infer causality from temporal order.
"""
from __future__ import annotations

from decimal import Decimal, InvalidOperation
from typing import Any

from .contracts import CapabilityDescriptor, RelationRecord, RevisionRecord, SourceRecord, stable_identifier, utc_now


def _decimal(value: Any, label: str) -> Decimal:
    if isinstance(value, bool) or value is None:
        raise ValueError(f"{label} must be a finite decimal value")
    try:
        result = Decimal(str(value))
    except (InvalidOperation, ValueError):
        raise ValueError(f"{label} must be a finite decimal value") from None
    if not result.is_finite():
        raise ValueError(f"{label} must be a finite decimal value")
    return result


def _ics_chart_records(turtle: str) -> tuple[dict[str, dict], dict[str, Any]]:
    """Read the bounded ICS chart's documented unit shape, not arbitrary Turtle."""
    import re

    revision_match = re.search(r'dcterms:modified\s+"([^\"]+)"\^\^xsd:date', turtle)
    version_match = re.search(r'owl:versionInfo\s+"([^\"]+)"', turtle)
    records: dict[str, dict] = {}
    block_pattern = re.compile(r"^gtsd:([A-Za-z0-9_-]+)\s*\n([\s\S]*?)^\.\s*$", re.MULTILINE)
    for match in block_pattern.finditer(turtle):
        code, block = match.group(1), match.group(2)
        rank_match = re.search(r"gts:rank\s+rank:([A-Za-z]+)", block)
        if not rank_match:
            continue
        def capture(label: str) -> tuple[str | None, str | None]:
            part = re.search(rf"{label}\s*\[([\s\S]*?)\]\s*;", block)
            if not part:
                return None, None
            age = re.search(r"gtsd:inMYA\s+([0-9]+(?:\.[0-9]+)?)", part.group(1))
            margin = re.search(r"schema:marginOfError\s+([0-9]+(?:\.[0-9]+)?)", part.group(1))
            return (age.group(1) if age else None, margin.group(1) if margin else None)
        beginning, begin_error = capture("time:hasBeginning")
        ending, end_error = capture("time:hasEnd")
        if beginning is None or ending is None:
            continue
        label = re.search(r'skos:prefLabel\s+([\s\S]*?);', block)
        english = re.search(r'"((?:[^"\\]|\\.)*)"@en', label.group(1) if label else "")
        definition = re.search(r'skos:definition\s+([\s\S]*?);', block)
        english_definition = re.search(r'"((?:[^"\\]|\\.)*)"@en', definition.group(1) if definition else "")
        parent = re.search(r"skos:broader\s+gtsd:([A-Za-z0-9_-]+)", block)
        note = re.search(r'skos:changeNote\s+"((?:[^"\\]|\\.)*)"', block)
        order = re.search(r"sh:order\s+([0-9]+)", block)
        records[code] = {
            "code": code, "label": english.group(1) if english else code,
            "definition": english_definition.group(1) if english_definition else "",
            "rank": rank_match.group(1), "parent_code": parent.group(1) if parent else None,
            "beginning_mya": beginning, "beginning_margin_mya": begin_error,
            "ending_mya": ending, "ending_margin_mya": end_error,
            "change_note": note.group(1) if note else "",
            "chart_order": int(order.group(1)) if order else None,
        }
    if not revision_match or not version_match or len(records) < 100:
        raise ValueError("ICS chart content did not match the expected versioned unit schema")
    return records, {"modified": revision_match.group(1), "version": version_match.group(1)}


def install_world_timeline(engine, registry):
    """Install UWG-owned chronology operations into the existing registry."""

    def frame_create(ctx, payload):
        name = str(payload.get("name", "")).strip()
        kind = str(payload.get("kind", "")).strip()
        if not name or not kind:
            raise ValueError("name and kind are required")
        direction = payload.get("direction", "ascending")
        if direction not in {"ascending", "descending"}:
            raise ValueError("direction must be ascending or descending in the frame's numeric coordinates")
        if not isinstance(payload.get("source_ids", []), list):
            raise ValueError("source_ids must be a list")
        frame_id = str(payload.get("id") or stable_identifier("uwg.temporal_frame", kind, name, direction, payload.get("calendar"), payload.get("unit")))
        frame = {
            "id": frame_id,
            "record_type": "temporal_frame",
            "name": name,
            "kind": kind,
            "direction": direction,
            "calendar": payload.get("calendar"),
            "unit": payload.get("unit"),
            "origin": payload.get("origin"),
            "reference_epoch": payload.get("reference_epoch"),
            "precision": payload.get("precision"),
            "conversion_policy": "same_frame_only_unless_explicit_converter_registered",
            "source_ids": list(dict.fromkeys(str(item) for item in payload.get("source_ids", []))),
            "revision": int(payload.get("revision", 1)),
            "epistemic_status": payload.get("epistemic_status", "candidate"),
            "created_at": utc_now(),
        }
        for source_id in frame["source_ids"]:
            if ctx.store.node_kind(source_id) != "source":
                raise ValueError(f"source provenance does not resolve to a canonical source: {source_id}")
        existing = ctx.store.get_node(frame_id)
        if existing and existing.get("record_type") != "temporal_frame":
            raise ValueError("frame id is already used by a different canonical record")
        if existing and existing.get("record_type") == "temporal_frame":
            if any(existing.get(key) != frame.get(key) for key in ("name", "kind", "direction", "calendar", "unit", "origin", "reference_epoch", "precision")):
                raise ValueError("temporal frame identity already exists with a different definition; use an explicit revision")
            merged_sources = list(dict.fromkeys([*existing.get("source_ids", []), *frame.get("source_ids", [])]))
            if merged_sources != existing.get("source_ids", []):
                revised = {**existing, "source_ids": merged_sources, "revision": int(existing.get("revision", 1)) + 1, "updated_at": utc_now()}
                ctx.store.save_revision(RevisionRecord(record_id=frame_id, previous=existing, revised=revised,
                    reason="Additional compatible source provenance for the same temporal frame", actor="worldgraph_source_update"))
                ctx.store.put_node(revised, "temporal_frame")
                return revised
            return existing
        ctx.store.put_node(frame, "temporal_frame")
        return frame

    def event_record(ctx, payload):
        title = str(payload.get("title", "")).strip()
        frame_id = str(payload.get("frame_id", "")).strip()
        if not title or not frame_id:
            raise ValueError("title and frame_id are required")
        frame = ctx.store.get_node(frame_id)
        if not frame or frame.get("record_type") != "temporal_frame":
            raise ValueError("frame_id must resolve to a canonical temporal_frame")
        start = payload.get("start")
        end = payload.get("end", start)
        if start is not None:
            start_n = _decimal(start, "start")
            end_n = _decimal(end, "end")
            if (frame.get("direction", "ascending") == "ascending" and end_n < start_n) or (frame.get("direction") == "descending" and end_n > start_n):
                raise ValueError("end must not follow start in the temporal direction of the supplied frame")
        elif end is not None:
            raise ValueError("an end value requires a start value")
        uncertainty = payload.get("uncertainty", {})
        if not isinstance(uncertainty, dict):
            raise ValueError("uncertainty must be an object with optional lower and upper bounds")
        lower = uncertainty.get("lower")
        upper = uncertainty.get("upper")
        if lower is not None or upper is not None:
            if start is None or end is None or lower is None or upper is None:
                raise ValueError("uncertainty requires start, end, lower and upper")
            if _decimal(lower, "uncertainty.lower") < 0 or _decimal(upper, "uncertainty.upper") < 0:
                raise ValueError("uncertainty bounds must be non-negative")
        raw_links = payload.get("related_record_ids", payload.get("entity_ids", []))
        if not isinstance(raw_links, list) or not isinstance(payload.get("source_ids", []), list):
            raise ValueError("related_record_ids/entity_ids and source_ids must be lists")
        links = list(dict.fromkeys(str(item) for item in raw_links))
        link_records = {}
        for related_id in links:
            related = ctx.store.get_node(related_id)
            if not related:
                raise ValueError(f"related_record_id does not resolve in the canonical graph: {related_id}")
            link_records[related_id] = related
        source_ids = list(dict.fromkeys(str(item) for item in payload.get("source_ids", [])))
        if not source_ids:
            raise ValueError("at least one source_id is required for a historical world record")
        for source_id in source_ids:
            if ctx.store.node_kind(source_id) != "source":
                raise ValueError(f"source provenance does not resolve to a canonical source: {source_id}")
        temporal = {
            "frame_id": frame_id,
            "start": None if start is None else str(start),
            "end": None if end is None else str(end),
            "uncertainty": uncertainty,
            "precision": payload.get("precision"),
            "calendar": payload.get("calendar", frame.get("calendar")),
            "scale": payload.get("scale", frame.get("unit")),
            "uncertainty_model": payload.get("uncertainty_model", "quantified" if lower is not None and upper is not None else "unquantified"),
        }
        if temporal["uncertainty_model"] not in {"exact", "quantified", "unquantified"}:
            raise ValueError("uncertainty_model must be exact, quantified or unquantified")
        if temporal["uncertainty_model"] == "exact" and (lower not in (None, 0, "0", "0.0") or upper not in (None, 0, "0", "0.0")):
            raise ValueError("exact intervals cannot also carry non-zero uncertainty bounds")
        knowledge_times = {}
        for field in ("observation_time", "description_time", "theory_time", "confirmation_or_revision_time"):
            value = payload.get(field)
            if value is None:
                continue
            if not isinstance(value, dict):
                raise ValueError(f"{field} must use a typed temporal object with frame_id, start and optional end")
            time_sources = value.get("source_ids", source_ids)
            if not isinstance(time_sources, list):
                raise ValueError(f"{field}.source_ids must be a list")
            time_sources = list(dict.fromkeys(str(sid) for sid in time_sources))
            if any(ctx.store.node_kind(sid) != "source" for sid in time_sources):
                raise ValueError(f"{field}.source_ids must resolve to canonical source records")
            time_frame = ctx.store.get_node(str(value.get("frame_id", "")))
            if not time_frame or time_frame.get("record_type") != "temporal_frame":
                raise ValueError(f"{field}.frame_id must resolve to a canonical temporal_frame")
            time_start = value.get("start")
            time_end = value.get("end", time_start)
            if time_start is not None:
                ts, te = _decimal(time_start, f"{field}.start"), _decimal(time_end, f"{field}.end")
                if (time_frame.get("direction", "ascending") == "ascending" and te < ts) or (time_frame.get("direction") == "descending" and te > ts):
                    raise ValueError(f"{field} end must follow start in its temporal frame")
            elif time_end is not None:
                raise ValueError(f"{field} end requires a start")
            knowledge_times[field] = {**value, "start": None if time_start is None else str(time_start),
                "end": None if time_end is None else str(time_end), "source_ids": time_sources}
        event_id = str(payload.get("id") or stable_identifier("uwg.world_event", frame_id, title, temporal["start"], temporal["end"], source_ids))
        record = {
            "id": event_id,
            "record_type": "world_event" if payload.get("record_type", "world_event") != "world_period" else "world_period",
            "title": title,
            "description": str(payload.get("description", "")),
            "domain": str(payload.get("domain", "unknown")),
            "temporal": temporal,
            "event_time": payload.get("event_time"),
            "observation_time": knowledge_times.get("observation_time"),
            "description_time": knowledge_times.get("description_time"),
            "theory_time": knowledge_times.get("theory_time"),
            "confirmation_or_revision_time": knowledge_times.get("confirmation_or_revision_time"),
            "knowledge_times": knowledge_times,
            "uwg_acquisition_time": utc_now(),
            "spatial": payload.get("spatial", {}),
            "entity_ids": [item for item in links if ctx.store.node_kind(item) == "entity"],
            "related_record_ids": links,
            "source_ids": source_ids,
            "source_locator": payload.get("source_locator", ""),
            "epistemic_status": payload.get("epistemic_status", "asserted_in_source"),
            "assertion_kind": payload.get("assertion_kind", "historical_description"),
            "interpretation_id": payload.get("interpretation_id"),
            "revision": int(payload.get("revision", 1)),
            "created_at": utc_now(),
            "causality_inferred": False,
        }
        if record["assertion_kind"] not in {"historical_description", "observation", "theory", "discovery", "confirmation", "revision", "hypothesis", "model", "projection"}:
            raise ValueError("unsupported assertion_kind")
        existing = ctx.store.get_node(event_id)
        if existing:
            if existing.get("record_type") not in {"world_event", "world_period"}:
                raise ValueError("event id is already used by a different canonical record")
            comparison = {key: value for key, value in record.items() if key not in {"created_at", "uwg_acquisition_time", "revision"}}
            previous = {key: value for key, value in existing.items() if key not in {"created_at", "uwg_acquisition_time", "revision"}}
            if comparison != previous:
                record["revision"] = int(existing.get("revision", 1)) + 1
                ctx.store.save_revision(RevisionRecord(record_id=event_id, previous=existing, revised=record,
                    reason="New source-backed temporal record version", actor="worldgraph_source_update"))
        ctx.store.put_node(record, record["record_type"])
        frame_relation = RelationRecord(
            id=stable_identifier("uwg.event_in_frame", event_id, frame_id), subject_id=event_id,
            object_id=frame_id, participants=[event_id, frame_id], predicate="HAS_TEMPORAL_FRAME",
            temporal=temporal, epistemic_status=record["epistemic_status"], uncertainty=0.0,
            provenance_ids=source_ids, context={"temporal_relation_only": True, "causality_inferred": False},
        )
        ctx.store.put_edge(frame_relation)
        related_predicates = {
            "entity": "INVOLVES_ENTITY", "concept": "INVOLVES_CONCEPT",
            "phenomenon": "INVOLVES_PHENOMENON", "mathematical_expression": "INVOLVES_MODEL",
            "assertion": "HAS_HISTORICAL_ASSERTION", "knowledge": "RELATED_KNOWLEDGE",
            "knowledge_summary": "RELATED_SYNTHESIS", "world_event": "RELATED_WORLD_EVENT",
            "world_period": "BELONGS_TO_PERIOD", "method": "RELATED_METHOD",
        }
        for entity_id in links:
            related = link_records[entity_id]
            graph_kind = ctx.store.node_kind(entity_id) or "unknown"
            relation = RelationRecord(
                id=stable_identifier("uwg.event_entity", event_id, entity_id), subject_id=event_id,
                object_id=entity_id, participants=[event_id, entity_id], predicate=related_predicates.get(graph_kind, "RELATED_WORLD_RECORD"),
                temporal=temporal, epistemic_status=record["epistemic_status"], uncertainty=0.25,
                provenance_ids=source_ids, context={"source_locator": record["source_locator"], "related_record_kind": graph_kind, "causality_inferred": False},
            )
            ctx.store.put_edge(relation)
        return record

    def compare(ctx, payload):
        left = ctx.store.get_node(str(payload.get("left_id", "")))
        right = ctx.store.get_node(str(payload.get("right_id", "")))
        if not left or not right or not left.get("temporal") or not right.get("temporal"):
            return {"status": "UNKNOWN", "reason": "both records must have canonical temporal intervals"}
        lt, rt = left["temporal"], right["temporal"]
        if lt.get("frame_id") != rt.get("frame_id"):
            return {"status": "UNKNOWN", "reason": "temporal frames differ; no registered conversion was supplied", "left_frame_id": lt.get("frame_id"), "right_frame_id": rt.get("frame_id")}
        if lt.get("start") is None or rt.get("start") is None:
            return {"status": "UNKNOWN", "reason": "one or both intervals are undated"}
        if lt.get("uncertainty_model", "unquantified") not in {"exact", "quantified"} or rt.get("uncertainty_model", "unquantified") not in {"exact", "quantified"}:
            return {"status": "UNKNOWN", "reason": "one or both intervals lack a quantified uncertainty model"}
        frame = ctx.store.get_node(lt["frame_id"])
        if not frame:
            return {"status": "UNKNOWN", "reason": "canonical temporal frame is missing"}
        direction = frame.get("direction", "ascending")
        a0, a1 = _decimal(lt["start"], "left.start"), _decimal(lt.get("end", lt["start"]), "left.end")
        b0, b1 = _decimal(rt["start"], "right.start"), _decimal(rt.get("end", rt["start"]), "right.end")
        au, bu = lt.get("uncertainty", {}), rt.get("uncertainty", {})
        alo, ahi = min(a0,a1) - _decimal(au.get("lower", 0), "left uncertainty.lower"), max(a0,a1) + _decimal(au.get("upper", 0), "left uncertainty.upper")
        blo, bhi = min(b0,b1) - _decimal(bu.get("lower", 0), "right uncertainty.lower"), max(b0,b1) + _decimal(bu.get("upper", 0), "right uncertainty.upper")
        if direction == "ascending" and ahi < blo: status = "PRECEDES"
        elif direction == "ascending" and bhi < alo: status = "FOLLOWS"
        elif direction == "descending" and alo > bhi: status = "PRECEDES"
        elif direction == "descending" and blo > ahi: status = "FOLLOWS"
        elif alo == blo and ahi == bhi: status = "SAME_INTERVAL"
        else: status = "OVERLAP_OR_UNRESOLVED"
        return {"status": status, "frame_id": lt["frame_id"], "uncertainty_applied": bool(au or bu), "causality_inferred": False, "left_id": left["id"], "right_id": right["id"]}

    def relate(ctx, payload):
        result = compare(ctx, payload)
        if result["status"] == "UNKNOWN":
            return {**result, "persisted": False, "reason": result.get("reason", "temporal order is unresolved")}
        left = ctx.store.get_node(result["left_id"])
        right = ctx.store.get_node(result["right_id"])
        predicates = {
            "PRECEDES": (left["id"], right["id"], "PRECEDES"),
            "FOLLOWS": (right["id"], left["id"], "PRECEDES"),
            "SAME_INTERVAL": (left["id"], right["id"], "SAME_TEMPORAL_INTERVAL"),
            "OVERLAP_OR_UNRESOLVED": (left["id"], right["id"], "TEMPORALLY_OVERLAPS_OR_UNRESOLVED"),
        }
        subject_id, object_id, predicate = predicates[result["status"]]
        source_ids = list(dict.fromkeys([*left.get("source_ids", []), *right.get("source_ids", [])]))
        relation = RelationRecord(
            id=stable_identifier("uwg.temporal_relation", predicate, subject_id, object_id, result["frame_id"]),
            subject_id=subject_id, object_id=object_id, participants=[subject_id, object_id], predicate=predicate,
            temporal={"frame_id": result["frame_id"], "comparison": result["status"], "left_id": left["id"], "right_id": right["id"]},
            epistemic_status="candidate", uncertainty=0.2 if result["status"] in {"PRECEDES", "FOLLOWS", "SAME_INTERVAL"} else 0.5,
            provenance_ids=source_ids,
            compatibility_conditions=["The relation is derived from source-backed intervals in one temporal frame.", "Temporal order or overlap does not establish causality."],
            context={"derived_from_temporal_intervals": True, "causality_inferred": False, "uncertainty_applied": result["uncertainty_applied"]},
        )
        ctx.store.put_edge(relation)
        return {**result, "persisted": True, "relation_id": relation.id, "predicate": predicate,
                "subject_id": subject_id, "object_id": object_id, "epistemic_status": "candidate",
                "causality_inferred": False}

    def search(ctx, payload):
        frame_id = str(payload.get("frame_id", ""))
        frame = ctx.store.get_node(frame_id)
        if not frame or frame.get("record_type") != "temporal_frame":
            raise ValueError("frame_id must resolve to a canonical temporal_frame")
        lower = _decimal(payload["start"], "start") if payload.get("start") is not None else None
        upper = _decimal(payload["end"], "end") if payload.get("end") is not None else None
        if lower is not None and upper is not None and upper < lower:
            raise ValueError("numeric query end must not be less than numeric query start")
        limit = max(0, min(int(payload.get("limit", 100)), 1000))
        if limit == 0:
            return {"frame_id": frame_id, "results": [], "count": 0, "limit": 0,
                    "uncertainty_included": True, "causality_inferred": False,
                    "cross_frame_conversion": "not_performed"}
        rows = ctx.store.db.execute(
            "SELECT payload FROM nodes WHERE kind IN ('world_event','world_period') ORDER BY updated_at DESC,rowid DESC LIMIT 10000"
        ).fetchall()
        matches = []
        for row in rows:
            item = __import__("json").loads(row[0])
            temporal = item.get("temporal", {})
            if temporal.get("frame_id") != frame_id or temporal.get("start") is None:
                continue
            start = _decimal(temporal["start"], "record.start")
            end = _decimal(temporal.get("end", temporal["start"]), "record.end")
            uncertainty = temporal.get("uncertainty", {})
            coordinate_lower = min(start,end) - _decimal(uncertainty.get("lower", 0), "record.uncertainty.lower")
            coordinate_upper = max(start,end) + _decimal(uncertainty.get("upper", 0), "record.uncertainty.upper")
            start, end = coordinate_lower, coordinate_upper
            if lower is not None and end < lower: continue
            if upper is not None and start > upper: continue
            matches.append(item)
            if len(matches) >= limit: break
        return {"frame_id": frame_id, "results": matches, "count": len(matches), "limit": limit,
                "uncertainty_included": True, "causality_inferred": False,
                "cross_frame_conversion": "not_performed"}

    def import_ics_chart(ctx, payload):
        """Acquire the public ICS RDF chart transiently and materialize its units in the shared graph."""
        from .acquisition import acquire
        registry_policy = ctx.metadata.get("source_registry") or engine.source_registry
        uri = "https://raw.githubusercontent.com/i-c-stratigraphy/chart/6c565a046be6b2e8e9a9a7c59251e8c4991bd1af/chart.ttl"
        host = "raw.githubusercontent.com"
        if not registry_policy.permits(host):
            raise ValueError("raw.githubusercontent.com must be explicitly allowlisted before ICS chart acquisition")
        content = acquire(uri, ctx.metadata.get("allowed_hosts", set()), before_request=registry_policy.before_request)
        parsed, revision = _ics_chart_records(content.text)
        source_id = content.source_id or stable_identifier("uwg.source", uri, content.content_hash)
        source = SourceRecord(
            id=source_id, uri=uri, media_type=content.media_type, title="International Chronostratigraphic Chart RDF data",
            content_hash=content.content_hash, allowed=True, status="retrieved", domain="earth_sciences",
            source_type="versioned_open_dataset", declared_reliability="institutional_scientific_standard",
            metadata={"dataset_version": revision["version"], "dataset_modified": revision["modified"],
                      "git_commit": "6c565a046be6b2e8e9a9a7c59251e8c4991bd1af", "records_processed": len(parsed),
                      "source_format": "SKOS/RDF Turtle", "original_content_retained": False},
            access_conditions={"license": "CC BY 4.0", "attribution": "International Commission on Stratigraphy, International Chronostratigraphic Chart",
                               "source_commit": "https://github.com/i-c-stratigraphy/chart/commit/6c565a046be6b2e8e9a9a7c59251e8c4991bd1af",
                               "license_url": "https://creativecommons.org/licenses/by/4.0/"},
            extraction_status="structured_rdf_interpreted", extraction_limits=["Only ICS time-unit records with numerical beginning and end ages were materialized."],
            provenance_status="observed_read", provider="International Commission on Stratigraphy", source_role="primary",
            independence_group="International Commission on Stratigraphy", provenance_uncertainty=0.15,
        )
        ctx.store.put_node(source, "source")
        frame_id = stable_identifier("uwg.temporal_frame", "geologic_timescale", "International Chronostratigraphic Chart 2026-06", "descending", None, "Ma")
        frame = ctx.store.get_node(frame_id)
        if frame and frame.get("record_type") != "temporal_frame":
            raise ValueError("ICS timescale frame identity collides with another graph record")
        frame_record = {
            "id": frame_id, "record_type": "temporal_frame", "name": "International Chronostratigraphic Chart 2026-06",
            "kind": "geologic_timescale", "direction": "descending", "calendar": None, "unit": "Ma",
            "origin": "present", "reference_epoch": "present", "precision": "Source numerical ages with stated margins of error; chart units and boundaries retain their ICS basis.",
            "conversion_policy": "same_frame_only_unless_explicit_converter_registered", "source_ids": [source_id],
            "revision": 1, "epistemic_status": "asserted_in_source", "chart_version": revision["version"],
            "created_at": utc_now(),
        }
        if not frame:
            ctx.store.put_node(frame_record, "temporal_frame")
        else:
            for key in ("chart_version", "source_ids", "precision"):
                if frame.get(key) != frame_record.get(key):
                    updated = {**frame, **frame_record, "revision": int(frame.get("revision", 1)) + 1}
                    ctx.store.save_revision(RevisionRecord(record_id=frame_id, previous=frame, revised=updated,
                        reason="ICS chart version refresh", actor="worldgraph_source_update"))
                    ctx.store.put_node(updated, "temporal_frame")
                    frame_record = updated
                    break
        ids = {code: stable_identifier("uwg.ics_chronostratigraphic_unit", f"https://data.stratigraphy.org/data/gts/{code}") for code in parsed}
        changed = 0
        for code, item in parsed.items():
            begin = _decimal(item["beginning_mya"], f"{code}.beginning_mya")
            end = _decimal(item["ending_mya"], f"{code}.ending_mya")
            if begin < end:
                raise ValueError(f"ICS interval has an unexpected numeric direction: {code}")
            uncertainty = {"lower": item["ending_margin_mya"] or "0", "upper": item["beginning_margin_mya"] or "0"}
            record = {
                "id": ids[code], "record_type": "world_period", "title": item["label"],
                "definition": item["definition"], "description": item["definition"], "domain": "earth_sciences",
                "temporal": {"frame_id": frame_id, "start": item["beginning_mya"], "end": item["ending_mya"],
                             "uncertainty": uncertainty, "precision": "ICS chart numeric age; margins of error retained where supplied",
                             "uncertainty_model": "quantified" if item["beginning_margin_mya"] is not None and item["ending_margin_mya"] is not None else "unquantified",
                             "scale": "Ma", "source_interval": {"beginning_mya": item["beginning_mya"], "ending_mya": item["ending_mya"]}},
                "rank": item["rank"], "chart_code": code, "chart_order": item["chart_order"],
                "parent_record_id": ids.get(item["parent_code"]), "parent_code": item["parent_code"],
                "change_note": item["change_note"], "chart_version": revision["version"],
                "chart_modified": revision["modified"], "source_ids": [source_id],
                "source_locator": f"chart.ttl#gtsd:{code}", "epistemic_status": "asserted_in_source",
                "knowledge_representation": {"world_layer": "G3", "model_type": "chronostratigraphic_interval",
                                              "hierarchy_predicate": "STRATIGRAPHICALLY_WITHIN",
                                              "numerical_age_is_formal_boundary": False,
                                              "chart_boundaries_revisable": True},
                "created_at": utc_now(),
            }
            previous = ctx.store.get_node(record["id"])
            if previous:
                compare_new = {k: v for k, v in record.items() if k != "created_at"}
                compare_old = {k: v for k, v in previous.items() if k != "created_at"}
                if compare_new != compare_old:
                    record["revision"] = int(previous.get("revision", 1)) + 1
                    ctx.store.save_revision(RevisionRecord(record_id=record["id"], previous=previous, revised=record,
                        reason=f"ICS chart data revision {revision['version']}", actor="worldgraph_source_update"))
                    changed += 1
            ctx.store.put_node(record, "world_period")
        hierarchy_relations = 0
        for code, item in parsed.items():
            parent_id = ids.get(item["parent_code"])
            if not parent_id:
                continue
            relation = RelationRecord(
                id=stable_identifier("uwg.ics_hierarchy", ids[code], parent_id, revision["version"]),
                subject_id=ids[code], object_id=parent_id, participants=[ids[code], parent_id],
                participant_roles={ids[code]: "stratigraphic_subunit", parent_id: "broader_stratigraphic_unit"},
                predicate="STRATIGRAPHICALLY_WITHIN", temporal={"frame_id": frame_id},
                semantic={"rank": item["rank"], "chart_version": revision["version"]},
                epistemic_status="asserted_in_source", uncertainty=0.1, provenance_ids=[source_id],
                context={"source_locator": f"chart.ttl#gtsd:{code}", "relation_basis": "skos:broader", "causality_inferred": False},
            )
            ctx.store.put_edge(relation)
            hierarchy_relations += 1
        return {"status": "ACQUIRED_AND_MATERIALIZED", "source_id": source_id, "source_uri": uri,
                "source_hash": content.content_hash, "license": "CC BY 4.0", "chart_version": revision["version"],
                "chart_modified": revision["modified"], "frame_id": frame_id, "period_count": len(parsed),
                "hierarchy_relation_count": hierarchy_relations, "revised_period_count": changed,
                "raw_content_retained": False, "limits": ["Numerical chart ages are not automatically treated as formally ratified boundaries.",
                    "Only named, numerically bounded chart units were materialized; no causal relationships were inferred."]}

    registry.register(CapabilityDescriptor(name="timeline.frame.create", description="Create or recover a versioned temporal reference frame in the canonical UWG graph", inputs=["name", "kind", "direction", "calendar", "unit", "origin", "reference_epoch", "source_ids"], outputs=["temporal_frame"]), frame_create)
    registry.register(CapabilityDescriptor(name="timeline.event.record", description="Persist a sourced world event or period with uncertainty and distinct knowledge-time fields", inputs=["title", "frame_id", "start", "end", "uncertainty", "entity_ids", "source_ids"], outputs=["world_event or world_period", "canonical temporal relations"]), event_record)
    registry.register(CapabilityDescriptor(name="timeline.compare", description="Compare temporal intervals only within the same canonical frame; otherwise return UNKNOWN", inputs=["left_id", "right_id"], outputs=["PRECEDES", "FOLLOWS", "SAME_INTERVAL", "OVERLAP_OR_UNRESOLVED", "UNKNOWN"]), compare)
    registry.register(CapabilityDescriptor(name="timeline.relate", description="Persist a provenance-linked temporal-order or overlap candidate from compatible source-backed intervals without inferring causality", inputs=["left_id", "right_id"], outputs=["candidate temporal relation or UNKNOWN"]), relate)
    registry.register(CapabilityDescriptor(name="timeline.search", description="Retrieve sourced world events and periods inside a frame interval, including uncertainty overlap", inputs=["frame_id", "start", "end", "limit"], outputs=["world events and periods with source and epistemic time fields"]), search)
    registry.register(CapabilityDescriptor(name="timeline.import_ics_chart", version="0.29", description="Acquire and materialize the versioned CC BY 4.0 ICS chronostratigraphic RDF units and hierarchy in the shared UWG graph", inputs=["explicit raw.githubusercontent.com allowlist"], outputs=["versioned source record", "temporal frame", "world periods", "stratigraphic hierarchy relations"]), import_ics_chart)
