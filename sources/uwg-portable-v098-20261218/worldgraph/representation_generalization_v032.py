"""Composable knowledge representations and domain schemas for UWG V0.32.

These are shared-graph primitives, not a parallel cognitive engine. All
transformations keep an exact source snapshot and state their information loss.
"""
from __future__ import annotations

import csv
from datetime import datetime, timezone
import hashlib
import io
import json
import math
from collections import defaultdict
from typing import Any

from .contracts import CapabilityDescriptor, RelationRecord, stable_identifier, utc_now


def _canonical(value: Any) -> str:
    return json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":"), default=str)


def _hash(value: Any) -> str:
    return hashlib.sha256(_canonical(value).encode("utf-8")).hexdigest()


def _bounded_ids(payload: dict, key: str = "record_ids", maximum: int = 500) -> list[str]:
    raw = payload.get(key)
    if not isinstance(raw, list) or not raw or len(raw) > maximum:
        raise ValueError(f"{key} must contain between 1 and {maximum} IDs")
    if any(not isinstance(item, str) or not item.strip() for item in raw):
        raise ValueError(f"{key} entries must be non-empty strings")
    if len(set(raw)) != len(raw):
        raise ValueError(f"{key} must not contain duplicate IDs")
    return raw


def _graph_snapshot(ctx, ids: list[str]) -> dict:
    records, missing = [], []
    for record_id in ids:
        item = ctx.store.get_node(record_id)
        kind = ctx.store.node_kind(record_id)
        if item is None or kind is None:
            missing.append(record_id)
        else:
            records.append({"id": record_id, "kind": kind, "record": item})
    if missing:
        raise ValueError(f"All source records must exist in the shared graph; unresolved IDs: {missing[:10]}")
    marks = ",".join("?" for _ in ids)
    rows = ctx.store.db.execute(
        f"SELECT payload FROM edges WHERE source IN ({marks}) OR target IN ({marks}) ORDER BY rowid LIMIT 1000",
        [*ids, *ids],
    ).fetchall()
    edges = [json.loads(row[0]) for row in rows]
    return {"record_ids": ids, "records": records, "relations": edges}


def _table(snapshot: dict) -> dict:
    rows = []
    columns = ["id", "kind", "record_type", "label", "title", "domain", "epistemic_status", "provenance_ids", "opaque_record_json"]
    for wrapped in snapshot["records"]:
        record = wrapped["record"]
        rows.append({
            "id": wrapped["id"], "kind": wrapped["kind"],
            "record_type": record.get("record_type", ""),
            "label": record.get("label", ""), "title": record.get("title", ""),
            "domain": record.get("domain", ""),
            "epistemic_status": record.get("epistemic_status", "unknown"),
            "provenance_ids": json.dumps(record.get("provenance_ids", []), ensure_ascii=False),
            # Retaining the source row in an opaque column makes the tabular
            # projection exactly reconstructable, including unknown fields.
            "opaque_record_json": _canonical(record),
        })
    output = io.StringIO(newline="")
    writer = csv.DictWriter(output, fieldnames=columns, extrasaction="ignore", lineterminator="\n")
    writer.writeheader(); writer.writerows(rows)
    return {"columns": columns, "rows": rows, "csv": output.getvalue(), "unknown_fields_retained": True}


def _render(snapshot: dict, representation_type: str) -> dict:
    if representation_type == "structured_graph":
        return {"nodes": snapshot["records"], "edges": snapshot["relations"], "unknown_fields_retained": True}
    if representation_type == "adjacency":
        adjacency = {wrapped["id"]: [] for wrapped in snapshot["records"]}
        for edge in snapshot["relations"]:
            source, target = edge.get("subject_id"), edge.get("object_id")
            if source in adjacency:
                adjacency[source].append({"target_id": target, "predicate": edge.get("predicate"), "relation_id": edge.get("id")})
        return {"nodes": [wrapped["id"] for wrapped in snapshot["records"]], "adjacency": adjacency,
                "external_targets_preserved": True}
    if representation_type == "tabular":
        return _table(snapshot)
    if representation_type == "timeline_table":
        temporal = []
        unresolved = []
        for wrapped in snapshot["records"]:
            record, kind = wrapped["record"], wrapped["kind"]
            frame = record.get("temporal", {}) if isinstance(record.get("temporal"), dict) else {}
            start = record.get("start", record.get("valid_from", frame.get("start")))
            end = record.get("end", record.get("valid_to", frame.get("end", start)))
            if "event" in kind.casefold() or "period" in kind.casefold() or start is not None:
                temporal.append({"record_id": wrapped["id"], "kind": kind,
                                 "label": record.get("title", record.get("label", "")),
                                 "frame_id": record.get("frame_id", frame.get("frame_id")),
                                 "start": start, "end": end,
                                 "time_role": record.get("time_role", "unknown"),
                                 "uncertainty": record.get("uncertainty", "unknown"),
                                 "source_ids": record.get("source_ids", record.get("provenance_ids", [])),
                                 "opaque_record": record})
            else:
                unresolved.append({"record_id": wrapped["id"], "reason": "no recognized temporal fields; time remains unknown"})
        return {"events_and_periods": temporal, "unresolved_temporal_records": unresolved,
                "date_roles_conflated": False, "unknown_fields_retained": True}
    if representation_type == "scientific_bundle":
        groups = defaultdict(list)
        allowed = {"mathematical_expression", "scientific_variable", "scientific_parameter", "scientific_condition",
                   "scientific_calculation", "scientific_simulation", "observation", "explanatory_model", "phenomenon"}
        for wrapped in snapshot["records"]:
            if wrapped["kind"] in allowed:
                groups[wrapped["kind"]].append(wrapped["record"])
        return {"components_by_kind": dict(groups), "unrecognized_record_ids": [w["id"] for w in snapshot["records"] if w["kind"] not in allowed],
                "calculation_observation_simulation_distinct": True,
                "scientific_validation_inferred": False}
    raise ValueError("representation_type must be structured_graph, adjacency, tabular, timeline_table, or scientific_bundle")


def install_representation_generalization_v032(engine, registry) -> None:
    def reuse_cached_source(ctx, payload):
        source_id = str(payload.get("source_id", "")).strip()
        uri = str(payload.get("uri", "")).strip()
        ttl_days = payload.get("ttl_days", 30)
        if isinstance(ttl_days, bool) or not isinstance(ttl_days, (int, float)) or not math.isfinite(float(ttl_days)) or not 0 <= ttl_days <= 3650:
            raise ValueError("ttl_days must be finite and between 0 and 3650")
        source = ctx.store.get_node(source_id) if source_id else None
        if source is None and uri:
            row = ctx.store.db.execute("SELECT payload FROM nodes WHERE kind='source' ORDER BY updated_at DESC LIMIT 10000").fetchall()
            source = next((json.loads(item[0]) for item in row if json.loads(item[0]).get("uri") == uri), None)
        if source is None:
            return {"status": "NOT_FOUND", "source_id": source_id or None, "uri": uri or None,
                    "network_request_performed": False, "next_step": "Use an authorized source-discovery path; this operation never fetches."}
        # This operation reuses already-persisted graph records; it never
        # reconnects to the remote host. The original acquisition record must
        # be allowed/retrieved, and any explicit retention/reuse prohibition
        # remains binding.
        source_uri = str(source.get("uri", ""))
        access_conditions = source.get("access_conditions", {}) or {}
        source_policy = (source.get("metadata", {}) or {}).get("source_policy", {})
        explicit_reuse_denial = (access_conditions.get("internal_reuse_allowed") is False or
                                 access_conditions.get("retention_allowed") is False or
                                 source_policy.get("internal_reuse_allowed") is False or
                                 source_policy.get("retention_allowed") is False)
        allowed = bool(source.get("allowed")) and source.get("status") == "retrieved" and not explicit_reuse_denial
        if not allowed:
            return {"status": "BLOCKED", "source_id": source["id"], "uri": source_uri,
                    "network_request_performed": False, "permission_or_retrieval_status": "not currently admissible for reuse"}
        retrieved = source.get("retrieved_at")
        try:
            moment = datetime.fromisoformat(str(retrieved).replace("Z", "+00:00"))
            if moment.tzinfo is None: moment = moment.replace(tzinfo=timezone.utc)
            age_days = max(0.0, (datetime.now(timezone.utc) - moment.astimezone(timezone.utc)).total_seconds() / 86400)
            freshness = "FRESH" if age_days <= float(ttl_days) else "STALE"
        except (ValueError, TypeError):
            age_days, freshness = None, "UNKNOWN"
        links = ctx.store.db.execute("SELECT payload FROM edges WHERE source=? AND predicate='SOURCE_FOR' ORDER BY rowid LIMIT 500", (source["id"],)).fetchall()
        represented = [{"record_id": edge.get("object_id"), "kind": ctx.store.node_kind(edge.get("object_id", ""))}
                       for edge in (json.loads(row[0]) for row in links)]
        interpretation_rows = ctx.store.db.execute("SELECT payload FROM nodes WHERE kind='source_interpretation' ORDER BY rowid DESC LIMIT 2000").fetchall()
        interpretations = [json.loads(row[0]) for row in interpretation_rows if json.loads(row[0]).get("source_id") == source["id"]]
        return {"status": freshness, "source_id": source["id"], "uri": source_uri,
                "source_metadata_reused": True, "linked_record_count": len(represented), "linked_records": represented,
                "interpretation_statuses": sorted({item.get("status", "UNKNOWN") for item in interpretations}),
                "age_days": age_days, "ttl_days": float(ttl_days), "network_request_performed": False,
                "source_body_loaded": False, "cached_graph_internal_reuse": True,
                "remote_host_reconnected": False, "license_policy_rechecked_for_new_distribution": False,
                "limitations": ["Freshness is based on persisted retrieval time, not live verification.",
                                "Reuse does not grant redistribution rights or refresh an inaccessible source."]}
    registry.register(CapabilityDescriptor(name="sources.cache.reuse_v032", version="0.32",
        description="Reuse a permitted, previously retrieved source and its graph links without a network request; report staleness and license boundary", inputs=["source_id or uri", "ttl_days"], outputs=["source reuse status, linked records, freshness and no-fetch receipt"]), reuse_cached_source)

    def convert(ctx, payload):
        ids = _bounded_ids(payload)
        representation_type = str(payload.get("representation_type", ""))
        snapshot = _graph_snapshot(ctx, ids)
        rendered = _render(snapshot, representation_type)
        snapshot_hash = _hash(snapshot)
        record_id = stable_identifier("uwg.v032.knowledge-representation", representation_type, snapshot_hash)
        result = {"id": record_id, "record_type": "knowledge_representation_v032",
                  "representation_type": representation_type, "source_record_ids": ids,
                  "source_snapshot": snapshot, "source_snapshot_sha256": snapshot_hash,
                  "rendered": rendered, "created_at": utc_now(),
                  "epistemic_status": "representation_of_persisted_records",
                  "information_loss": [], "reversible_from_snapshot": True,
                  "unknowns_preserved": True,
                  "provenance_ids": sorted({pid for wrapped in snapshot["records"]
                                             for pid in wrapped["record"].get("provenance_ids", []) if isinstance(pid, str)}),
                  "limitations": ["A representation change does not establish semantic equivalence or scientific validity."]}
        ctx.store.put_node(result, "knowledge_representation_v032")
        ctx.store.save_event("representation.converted_v032", {"representation_id": record_id,
                                                                  "representation_type": representation_type,
                                                                  "source_record_count": len(ids),
                                                                  "source_snapshot_sha256": snapshot_hash})
        return result
    registry.register(CapabilityDescriptor(name="representation.convert_v032", version="0.32",
        description="Convert bounded shared-graph records into compatible graph, adjacency, tabular, timeline, or scientific-bundle forms while retaining exact source snapshots and unknown fields",
        inputs=["record_ids", "representation_type"], outputs=["persisted reversible knowledge representation with loss report"]), convert)

    def reconstruct(ctx, payload):
        representation_id = str(payload.get("representation_id", ""))
        representation = ctx.store.get_node(representation_id)
        if not representation or ctx.store.node_kind(representation_id) != "knowledge_representation_v032":
            raise ValueError("representation_id must identify a persisted V0.32 representation")
        snapshot = representation.get("source_snapshot")
        if not isinstance(snapshot, dict):
            return {"status": "BLOCKED", "reason": "source snapshot is absent", "exact": False}
        digest = _hash(snapshot)
        exact = digest == representation.get("source_snapshot_sha256")
        extant = all(ctx.store.get_node(rid) is not None for rid in representation.get("source_record_ids", []))
        return {"representation_id": representation_id, "status": "TESTED_PASS" if exact else "TESTED_FAIL",
                "exact": exact, "source_records_still_extant": extant,
                "reconstructed_snapshot": snapshot, "source_snapshot_sha256": digest,
                "rendered": representation.get("rendered"),
                "limitations": ["Exactness applies to the persisted snapshot at conversion time; it does not prove that the representation is semantically complete."]}
    registry.register(CapabilityDescriptor(name="representation.reconstruct_v032", version="0.32",
        description="Reconstruct and hash-check the exact source snapshot retained by a persisted representation", inputs=["representation_id"], outputs=["snapshot and exactness report"]), reconstruct)

    def compare_representations(ctx, payload):
        left_id, right_id = str(payload.get("left_representation_id", "")), str(payload.get("right_representation_id", ""))
        left, right = ctx.store.get_node(left_id), ctx.store.get_node(right_id)
        if not left or not right or any(ctx.store.node_kind(rid) != "knowledge_representation_v032" for rid in (left_id, right_id)):
            raise ValueError("Both IDs must identify persisted V0.32 representations")
        left_records = {item["id"]: _hash(item["record"]) for item in left["source_snapshot"]["records"]}
        right_records = {item["id"]: _hash(item["record"]) for item in right["source_snapshot"]["records"]}
        shared = set(left_records) & set(right_records)
        result = {"left_id": left_id, "right_id": right_id,
                  "left_type": left["representation_type"], "right_type": right["representation_type"],
                  "shared_record_ids": sorted(shared),
                  "unchanged_shared_records": sorted(rid for rid in shared if left_records[rid] == right_records[rid]),
                  "changed_shared_records": sorted(rid for rid in shared if left_records[rid] != right_records[rid]),
                  "left_only_record_ids": sorted(set(left_records) - set(right_records)),
                  "right_only_record_ids": sorted(set(right_records) - set(left_records)),
                  "structural_identity": left["source_snapshot_sha256"] == right["source_snapshot_sha256"],
                  "semantic_equivalence": "UNKNOWN", "causality_inferred": False,
                  "epistemic_status": "computed_snapshot_comparison"}
        result["id"] = stable_identifier("uwg.v032.representation-comparison", left_id, right_id)
        ctx.store.put_node(result, "representation_comparison_v032")
        return result
    registry.register(CapabilityDescriptor(name="representation.compare_v032", version="0.32",
        description="Compare persisted source snapshots across representations without promoting structural agreement to semantic equivalence", inputs=["left_representation_id", "right_representation_id"], outputs=["record-level exact comparison and explicit unknown semantic status"]), compare_representations)

    def schema_register(ctx, payload):
        domain = str(payload.get("domain", "")).strip()
        version = str(payload.get("version", "1")).strip()
        if not domain or not version:
            raise ValueError("domain and version are required")
        properties = payload.get("properties", [])
        relations = payload.get("relations", [])
        if not isinstance(properties, list) or not isinstance(relations, list):
            raise ValueError("properties and relations must be lists")
        for label, rows in (("properties", properties), ("relations", relations)):
            if any(not isinstance(item, dict) or not str(item.get("name", "")).strip() or not str(item.get("value_type", item.get("target_type", ""))).strip() for item in rows):
                raise ValueError(f"Each {label} item must declare a name and a type")
            names = [str(item["name"]).casefold() for item in rows]
            if len(names) != len(set(names)):
                raise ValueError(f"{label} names must be unique within a version")
        schema = {"id": stable_identifier("uwg.v032.domain-schema", domain, version),
                  "record_type": "domain_schema_v032", "domain": domain, "version": version,
                  "description": str(payload.get("description", ""))[:2000],
                  "properties": properties, "relations": relations,
                  "unknown_field_policy": "preserve_uninterpreted",
                  "applicability": payload.get("applicability", {}),
                  "epistemic_status": "declared_schema_not_domain_validation",
                  "provenance_ids": list(payload.get("provenance_ids", [])),
                  "created_at": utc_now()}
        ctx.store.put_node(schema, "domain_schema_v032")
        return schema
    registry.register(CapabilityDescriptor(name="domain.schema.register_v032", version="0.32",
        description="Register a versioned open-domain schema with typed properties/relations and explicit preservation of unknown fields", inputs=["domain", "version", "properties", "relations"], outputs=["persisted versioned domain schema"]), schema_register)

    def schema_extend(ctx, payload):
        base_id = str(payload.get("schema_id", ""))
        base = ctx.store.get_node(base_id)
        if not base or ctx.store.node_kind(base_id) != "domain_schema_v032":
            raise ValueError("schema_id must identify a persisted V0.32 domain schema")
        added_properties = payload.get("properties", [])
        added_relations = payload.get("relations", [])
        if not isinstance(added_properties, list) or not isinstance(added_relations, list):
            raise ValueError("properties and relations must be lists")
        merged = {**base, "version": str(payload.get("version", "" )).strip(),
                  "properties": [*base.get("properties", []), *added_properties],
                  "relations": [*base.get("relations", []), *added_relations],
                  "parent_schema_id": base_id, "created_at": utc_now(),
                  "change_reason": str(payload.get("reason", ""))[:1000]}
        if not merged["version"] or merged["version"] == base.get("version"):
            raise ValueError("an explicit new schema version is required")
        for label in ("properties", "relations"):
            rows = merged[label]
            names = [str(item.get("name", "")).casefold() for item in rows if isinstance(item, dict)]
            if len(names) != len(rows) or len(names) != len(set(names)):
                raise ValueError(f"schema extension has invalid or duplicate {label}; use a new version and explicit renaming for conflicts")
            for item in rows:
                type_field = "value_type" if label == "properties" else "target_type"
                if not str(item.get("name", "")).strip() or not str(item.get(type_field, "")).strip():
                    raise ValueError(f"each {label} item requires name and {type_field}")
        merged["id"] = stable_identifier("uwg.v032.domain-schema", merged["domain"], merged["version"])
        ctx.store.put_node(merged, "domain_schema_v032")
        return {"schema": merged, "parent_preserved": ctx.store.get_node(base_id) == base,
                "change_status": "versioned_extension_candidate", "unknown_fields_still_preserved": True}
    registry.register(CapabilityDescriptor(name="domain.schema.extend_v032", version="0.32",
        description="Create a non-destructive versioned extension of an existing domain schema and preserve its predecessor", inputs=["schema_id", "version", "properties", "relations", "reason"], outputs=["new schema version and predecessor link"]), schema_extend)

    def schema_compare(ctx, payload):
        ids = [str(payload.get("left_schema_id", "")), str(payload.get("right_schema_id", ""))]
        schemas = [ctx.store.get_node(rid) for rid in ids]
        if any(not item or ctx.store.node_kind(rid) != "domain_schema_v032" for rid, item in zip(ids, schemas)):
            raise ValueError("Both IDs must identify persisted V0.32 domain schemas")
        def keyed(schema, key): return {str(item["name"]): item for item in schema.get(key, [])}
        result = {"left_schema_id": ids[0], "right_schema_id": ids[1], "same_domain": schemas[0]["domain"] == schemas[1]["domain"], "properties": {}, "relations": {}}
        for collection in ("properties", "relations"):
            left, right = keyed(schemas[0], collection), keyed(schemas[1], collection)
            result[collection] = {"shared": sorted(set(left) & set(right)),
                "left_only": sorted(set(left) - set(right)), "right_only": sorted(set(right) - set(left)),
                "changed": sorted(name for name in set(left) & set(right) if left[name] != right[name])}
        result.update({"compatibility": "candidate" if result["same_domain"] else "cross_domain_candidate",
                       "automatic_mapping": False, "automatic_schema_merge": False,
                       "unmodeled_semantics": "UNKNOWN"})
        result["id"] = stable_identifier("uwg.v032.domain-schema-comparison", *ids)
        ctx.store.put_node(result, "domain_schema_comparison_v032")
        return result
    registry.register(CapabilityDescriptor(name="domain.schema.compare_v032", version="0.32",
        description="Compare declared schemas by typed fields and report differences without automatic mapping or merging", inputs=["left_schema_id", "right_schema_id"], outputs=["version-aware structural compatibility candidate"]), schema_compare)

    def compose_relation(ctx, payload):
        relation_ids = payload.get("relation_ids")
        sequence = payload.get("predicate_sequence")
        if not isinstance(relation_ids, list) or len(relation_ids) < 2 or len(relation_ids) > 20:
            raise ValueError("relation_ids must name a connected path of 2 to 20 persisted relations")
        relations = [ctx.store.get_relation(str(rid)) for rid in relation_ids]
        if any(item is None for item in relations):
            raise ValueError("every relation_id must exist in the shared graph")
        predicates = [item.get("predicate") for item in relations]
        if not isinstance(sequence, list) or sequence != predicates:
            raise ValueError("an explicit predicate_sequence matching the stored path is required")
        if any(relations[index].get("object_id") != relations[index + 1].get("subject_id") for index in range(len(relations) - 1)):
            raise ValueError("relations must form a directionally connected path")
        output_predicate = str(payload.get("output_predicate", "")).strip()
        conditions = payload.get("conditions")
        if not output_predicate or not isinstance(conditions, list) or not conditions or any(not isinstance(c, str) or not c.strip() for c in conditions):
            raise ValueError("output_predicate and explicit non-empty composition conditions are required")
        rule_id = str(payload.get("composition_rule_id", "")).strip()
        if not rule_id:
            raise ValueError("a named composition_rule_id is required; no universal transitivity is assumed")
        first, last = relations[0], relations[-1]
        result = RelationRecord(id=stable_identifier("uwg.v032.relation-composition", *relation_ids, rule_id, output_predicate),
            subject_id=first["subject_id"], object_id=last["object_id"],
            participants=[first["subject_id"], last["object_id"]], predicate=output_predicate,
            semantic={"composition_rule_id": rule_id, "predicate_sequence": predicates,
                      "input_relation_ids": relation_ids, "composition_conditions": conditions},
            epistemic_status="candidate", uncertainty=1.0,
            provenance_ids=sorted({pid for edge in relations for pid in edge.get("provenance_ids", [])}),
            evidence_ids=sorted({eid for edge in relations for eid in edge.get("evidence_ids", [])}),
            compatibility_conditions=conditions,
            context={"composition_is_not_universal_transitivity": True,
                     "causality_inferred": False, "domain_validity": payload.get("domain_validity", "UNKNOWN")})
        ctx.store.put_edge(result)
        ctx.store.save_event("relation.composed_v032", {"relation_id": result.id, "input_relation_ids": relation_ids,
                                                         "rule_id": rule_id})
        return {"status": "candidate", "relation": result.model_dump(),
                "input_relations_preserved": True, "epistemic_transition_performed": False}
    registry.register(CapabilityDescriptor(name="relations.compose_candidate_v032", version="0.32",
        description="Compose only an explicit connected relation path under a named, conditioned rule; output remains a candidate", inputs=["relation_ids", "predicate_sequence", "composition_rule_id", "output_predicate", "conditions"], outputs=["provenance-linked candidate relation"]), compose_relation)

    def spatial_compare(ctx, payload):
        left_id, right_id = str(payload.get("left_id", "")), str(payload.get("right_id", ""))
        left, right = ctx.store.get_node(left_id), ctx.store.get_node(right_id)
        if not left or not right:
            raise ValueError("left_id and right_id must resolve in the shared graph")
        a, b = payload.get("left_bounds"), payload.get("right_bounds")
        frame_a, frame_b = str(payload.get("left_frame", "")), str(payload.get("right_frame", ""))
        axes = payload.get("axes")
        if not isinstance(axes, list) or not axes or len(set(axes)) != len(axes):
            raise ValueError("axes must be a non-empty unique ordered list")
        if not frame_a or frame_a != frame_b:
            return {"status": "BLOCKED", "reason": "UNKNOWN: spatial reference frames are absent or incompatible", "spatial_relation": "UNKNOWN"}
        def valid(bounds):
            if not isinstance(bounds, dict): return False
            for axis in axes:
                pair = bounds.get(axis)
                if not isinstance(pair, list) or len(pair) != 2 or any(not isinstance(x, (int, float)) or not math.isfinite(float(x)) for x in pair) or pair[0] > pair[1]:
                    return False
            return True
        if not valid(a) or not valid(b):
            return {"status": "BLOCKED", "reason": "UNKNOWN: bounds are missing, malformed, or non-finite", "spatial_relation": "UNKNOWN"}
        intersects = all(max(a[axis][0], b[axis][0]) <= min(a[axis][1], b[axis][1]) for axis in axes)
        left_contains = all(a[axis][0] <= b[axis][0] and a[axis][1] >= b[axis][1] for axis in axes)
        right_contains = all(b[axis][0] <= a[axis][0] and b[axis][1] >= a[axis][1] for axis in axes)
        relation = "equal_bounds" if left_contains and right_contains else "left_contains_right" if left_contains else "right_contains_left" if right_contains else "intersects" if intersects else "disjoint"
        record = RelationRecord(id=stable_identifier("uwg.v032.spatial-bounds", left_id, right_id, frame_a, axes, a, b),
            subject_id=left_id, object_id=right_id, participants=[left_id, right_id], predicate="BOUNDS_RELATION_COMPUTED",
            spatial={"frame": frame_a, "axes": axes}, semantic={"relation": relation, "left_bounds": a, "right_bounds": b},
            epistemic_status="computed_in_declared_coordinate_frame", uncertainty=0.0,
            provenance_ids=sorted(set([*left.get("provenance_ids", []), *right.get("provenance_ids", [])])),
            context={"algorithm": "axis_aligned_interval_topology", "physical_geography_inferred": False,
                     "frame_compatibility_checked": True})
        ctx.store.put_edge(record)
        return {"status": "computed", "spatial_relation": relation, "relation": record.model_dump(),
                "metric_distance": "UNKNOWN", "geographic_meaning": "UNKNOWN"}
    registry.register(CapabilityDescriptor(name="spatial.bounds.compare_v032", version="0.32",
        description="Compare explicit axis-aligned bounds only within an identical declared frame; keep geographic meaning and metric distance unknown", inputs=["left_id", "right_id", "left_bounds", "right_bounds", "left_frame", "right_frame", "axes"], outputs=["computed frame-relative topology or explicit UNKNOWN"]), spatial_compare)

    def multimodal_chain(ctx, payload):
        roles = ["visual_record_id", "object_id", "concept_id", "phenomenon_id", "spatial_context_id", "scientific_model_id"]
        expected = {"visual_record_id": {"observation", "entity", "visual_representation", "knowledge_representation_v032"},
                    "object_id": {"entity"}, "concept_id": {"concept"}, "phenomenon_id": {"phenomenon"},
                    "spatial_context_id": {"PointCloudRecord", "spatial_context", "geographic_region", "entity"},
                    "scientific_model_id": {"explanatory_model", "scientific_model", "scientific_model_v031"}}
        stages, links, unknown = {}, [], []
        for role in roles:
            record_id = str(payload.get(role, "")).strip()
            if not record_id:
                stages[role] = {"status": "UNKNOWN", "record_id": None}
                unknown.append(role); continue
            kind = ctx.store.node_kind(record_id)
            record = ctx.store.get_node(record_id)
            if record is None:
                stages[role] = {"status": "UNKNOWN", "record_id": record_id, "reason": "record not present in shared graph"}
                unknown.append(role); continue
            if kind not in expected[role]:
                stages[role] = {"status": "UNRESOLVED_TYPE", "record_id": record_id, "actual_kind": kind,
                                "expected_kinds": sorted(expected[role])}
                unknown.append(role); continue
            stages[role] = {"status": "PRESENT_CANDIDATE", "record_id": record_id,
                            "kind": kind, "epistemic_status": record.get("epistemic_status", "unknown"),
                            "provenance_ids": record.get("provenance_ids", [])}
        raw_links = payload.get("explicit_links", [])
        if not isinstance(raw_links, list) or len(raw_links) > 30:
            raise ValueError("explicit_links must be a list bounded to 30")
        for item in raw_links:
            if not isinstance(item, dict):
                continue
            subject, object_id = str(item.get("subject_id", "")), str(item.get("object_id", ""))
            evidence_ids = item.get("evidence_ids", [])
            predicate = str(item.get("predicate", "")).strip()
            if (subject not in {stages[r].get("record_id") for r in roles} or
                object_id not in {stages[r].get("record_id") for r in roles} or subject == object_id or
                not predicate or not isinstance(evidence_ids, list) or not evidence_ids or
                any(ctx.store.node_kind(str(eid)) != "evidence" for eid in evidence_ids)):
                continue
            rel = RelationRecord(id=stable_identifier("uwg.v032.multimodal-link", subject, predicate, object_id, evidence_ids),
                subject_id=subject, object_id=object_id, participants=[subject, object_id], predicate=predicate,
                semantic={"explicit_link_payload": item.get("statement", "")[:1000]}, epistemic_status="candidate",
                uncertainty=1.0, evidence_ids=[str(eid) for eid in evidence_ids],
                provenance_ids=sorted({pid for eid in evidence_ids for pid in (ctx.store.get_node(str(eid)) or {}).get("provenance_ids", [])}),
                compatibility_conditions=["The supplied evidence must be reviewed for the stated link and context."],
                context={"link_was_explicitly_supplied": True, "image_recognition_verified": False,
                         "scientific_interpretation_verified": False})
            ctx.store.put_edge(rel); links.append(rel.model_dump())
        chain_status = "partial_with_unknowns" if unknown else "candidate_links_present" if links else "records_present_links_unestablished"
        chain = {"id": stable_identifier("uwg.v032.multimodal-science-chain", stages, payload.get("scenario_id", "")),
                 "record_type": "multimodal_science_chain_v032", "stages": stages,
                 "explicit_candidate_links": links, "unknown_stages": unknown,
                 "chain_status": chain_status,
                 "scientific_validity": "UNKNOWN", "object_identity_established": False,
                 "spatial_geographic_identity_established": False,
                 "epistemic_status": "candidate_representation_chain",
                 "provenance_ids": sorted({pid for stage in stages.values() for pid in stage.get("provenance_ids", [])}),
                 "limitations": ["Presence of records does not establish semantic links.",
                                 "Missing stages remain UNKNOWN; no species, location, property, or law is inferred."]}
        ctx.store.put_node(chain, "multimodal_science_chain_v032")
        ctx.store.save_event("multimodal.science_chain_built_v032", {"chain_id": chain["id"],
                                                                        "chain_status": chain["chain_status"],
                                                                        "unknown_stage_count": len(unknown),
                                                                        "candidate_link_count": len(links)})
        return chain
    registry.register(CapabilityDescriptor(name="multimodal.science_chain_v032", version="0.32",
        description="Connect explicitly identified visual, object, concept, phenomenon, spatial and scientific-model records while preserving missing knowledge as UNKNOWN", inputs=["visual_record_id", "object_id", "concept_id", "phenomenon_id", "spatial_context_id", "scientific_model_id", "explicit_links"], outputs=["persisted multimodal chain with unknown stages and evidence-bound candidate links"]), multimodal_chain)

    def model_readiness(ctx, payload):
        model_id = str(payload.get("model_id", ""))
        model = ctx.store.get_node(model_id)
        if not model or ctx.store.node_kind(model_id) != "explanatory_model":
            raise ValueError("model_id must identify a persisted explanatory_model")
        equations = [ctx.store.get_node(str(rid)) for rid in model.get("equation_ids", [])]
        variables = [ctx.store.get_node(str(rid)) for rid in model.get("variable_ids", [])]
        parameters = [ctx.store.get_node(str(rid)) for rid in model.get("parameter_ids", [])]
        conditions = [ctx.store.get_node(str(rid)) for rid in model.get("condition_ids", [])]
        missing_ids = ([rid for rid, item in zip(model.get("equation_ids", []), equations) if item is None] +
                       [rid for rid, item in zip(model.get("variable_ids", []), variables) if item is None] +
                       [rid for rid, item in zip(model.get("parameter_ids", []), parameters) if item is None] +
                       [rid for rid, item in zip(model.get("condition_ids", []), conditions) if item is None])
        symbols = sorted({str(symbol) for equation in equations if equation for symbol in equation.get("variables", [])})
        declared = {str(item.get("symbol")) for item in [*variables, *parameters] if item and item.get("symbol")}
        unresolved = sorted(set(symbols) - declared)
        unit_unknown = sorted(str(item.get("symbol", item.get("id"))) for item in [*variables, *parameters]
                              if item and not str(item.get("unit", "")).strip())
        parse_gaps = [equation["id"] for equation in equations if equation and
                      str((equation.get("syntax_tree") or {}).get("parse_status", "")).startswith(("unparsed", "unparsed_source"))]
        requirements = {"equations_present": bool(equations) and not missing_ids,
                        "all_formula_symbols_declared": not unresolved,
                        "all_declared_units_present": not unit_unknown,
                        "source_present": bool(model.get("source_id") and ctx.store.get_node(str(model.get("source_id")))),
                        "conditions_present": bool(conditions) or bool(model.get("model_assumptions")),
                        "symbolic_parse_gaps_absent": not parse_gaps}
        ready = all(requirements.values())
        result = {"id": stable_identifier("uwg.v032.model-readiness", model_id, requirements),
                  "record_type": "scientific_model_readiness_v032", "model_id": model_id,
                  "status": "READY_FOR_BOUNDED_CALCULATION" if ready else "PARTIAL_MISSING_REQUIREMENTS",
                  "requirements": requirements, "unresolved_symbols": unresolved,
                  "unit_unknown_symbols": unit_unknown, "missing_record_ids": missing_ids,
                  "equation_parse_gaps": parse_gaps,
                  "scientific_validation": model.get("validation_status", "NOT_VALIDATED"),
                  "calculation_performed": False, "simulation_performed": False,
                  "provenance_ids": model.get("provenance_ids", []),
                  "limitations": ["Readiness checks representation completeness only; it does not validate a scientific law or its applicability."]}
        ctx.store.put_node(result, "scientific_model_readiness_v032")
        return result
    registry.register(CapabilityDescriptor(name="scientific.model.readiness_v032", version="0.32",
        description="Check model equations, symbols, units, conditions, source and parse gaps before calculation without executing or validating the model", inputs=["model_id"], outputs=["persisted readiness report with unresolved requirements"]), model_readiness)

    def compare_calculation_observation(ctx, payload):
        calculation_id, observation_id = str(payload.get("calculation_id", "")), str(payload.get("observation_id", ""))
        calculation, observation = ctx.store.get_node(calculation_id), ctx.store.get_node(observation_id)
        if not calculation or ctx.store.node_kind(calculation_id) != "scientific_calculation":
            raise ValueError("calculation_id must identify a persisted scientific_calculation")
        if not observation or ctx.store.node_kind(observation_id) != "observation":
            raise ValueError("observation_id must identify a persisted observation")
        ctx_bits = observation.get("context", {}) or {}
        if any(ctx_bits.get(flag) is True for flag in ("synthetic", "simulated", "is_simulation", "model_output")):
            return {"status": "BLOCKED", "reason": "A synthetic, simulated, or model-output record cannot be treated as an empirical observation.",
                    "residual": "UNKNOWN", "calculation_id": calculation_id, "observation_id": observation_id}
        attrs = observation.get("attributes", {}) or {}
        observed = next((attrs[key] for key in ("value", "measurement", "observed_value") if key in attrs), None)
        obs_unit = str(attrs.get("unit", attrs.get("units", ""))).strip()
        calc_unit = str(calculation.get("unit", "")).strip()
        calc_value = calculation.get("value")
        if isinstance(observed, bool) or not isinstance(observed, (int, float)) or not math.isfinite(float(observed)):
            return {"status": "BLOCKED", "reason": "UNKNOWN: observation has no explicit finite numeric value", "residual": "UNKNOWN"}
        if not obs_unit or not calc_unit:
            return {"status": "BLOCKED", "reason": "UNKNOWN: both calculation and observation units are required", "residual": "UNKNOWN"}
        if isinstance(calc_value, bool) or not isinstance(calc_value, (int, float)) or not math.isfinite(float(calc_value)):
            raise ValueError("calculation result must contain a finite numeric value")
        try:
            import pint
            ureg = pint.UnitRegistry()
            converted = (float(calc_value) * ureg(calc_unit)).to(obs_unit)
            residual = float(converted.magnitude) - float(observed)
            normalized = {"calculation_value_in_observation_unit": float(converted.magnitude),
                          "observation_value": float(observed), "residual": residual,
                          "unit": obs_unit, "absolute_residual": abs(residual)}
        except Exception as exc:
            return {"status": "BLOCKED", "reason": f"Unit conversion or dimensional comparison is unavailable: {type(exc).__name__}",
                    "residual": "UNKNOWN", "calculation_unit": calc_unit, "observation_unit": obs_unit}
        source_id = str(observation.get("source_id", ""))
        observed_status = observation.get("epistemic_status") == "observed" and bool(source_id) and ctx.store.get_node(source_id) is not None
        result = {"id": stable_identifier("uwg.v032.calculation-observation-comparison", calculation_id, observation_id),
                  "record_type": "calculation_observation_comparison_v032",
                  "status": "COMPUTED_MEASUREMENT_COMPARISON" if observed_status else "CANDIDATE_MEASUREMENT_COMPARISON",
                  "calculation_id": calculation_id, "observation_id": observation_id,
                  "normalized_comparison": normalized, "units_compatible": True,
                  "source_observation": observed_status,
                  "temporal_alignment": "UNKNOWN", "conditions_compatible": "UNKNOWN",
                  "model_validation_established": False, "causality_inferred": False,
                  "provenance_ids": sorted(set([*calculation.get("provenance_ids", []), *observation.get("provenance_ids", [])]))}
        ctx.store.put_node(result, "calculation_observation_comparison_v032")
        return result
    registry.register(CapabilityDescriptor(name="scientific.result.compare_observation_v032", version="0.32",
        description="Compare a stored calculation with a separately stored numeric observation using Pint-compatible units and retain UNKNOWN temporal/condition alignment", inputs=["calculation_id", "observation_id"], outputs=["persisted unit-normalized residual and epistemic comparison status"]), compare_calculation_observation)

    def revision_impact(ctx, payload):
        record_id = str(payload.get("record_id", ""))
        if not record_id or ctx.store.get_node(record_id) is None:
            raise ValueError("record_id must identify a persisted graph record")
        max_depth = max(1, min(int(payload.get("max_depth", 3)), 5))
        frontier, seen = {record_id}, {record_id}
        impacted, traversed = [], []
        for depth in range(1, max_depth + 1):
            next_frontier = set()
            for current in frontier:
                rows = ctx.store.db.execute("SELECT payload FROM edges WHERE source=? OR target=? ORDER BY rowid DESC LIMIT 250", (current, current)).fetchall()
                for row in rows:
                    edge = json.loads(row[0]); other = edge.get("object_id") if edge.get("subject_id") == current else edge.get("subject_id")
                    if not other or other in seen: continue
                    seen.add(other); next_frontier.add(other)
                    kind = ctx.store.node_kind(other)
                    traversed.append({"relation_id": edge.get("id"), "predicate": edge.get("predicate"),
                                      "record_id": other, "kind": kind, "depth": depth})
                    if kind in {"knowledge_representation_v032", "knowledge_summary", "explanatory_model",
                                "mathematical_expression", "scientific_calculation", "scientific_simulation",
                                "world_event", "world_period", "concept", "assertion", "semantic_proposition"}:
                        impacted.append(other)
                    if len(traversed) >= 1000: break
                if len(traversed) >= 1000: break
            frontier = next_frontier
            if not frontier or len(traversed) >= 1000: break
        result = {"id": stable_identifier("uwg.v032.revision-impact", record_id, max_depth),
                  "record_type": "revision_impact_candidate_v032", "record_id": record_id,
                  "max_depth": max_depth, "potentially_affected_ids": sorted(set(impacted)),
                  "dependency_edges": traversed, "status": "CANDIDATE_IMPACT_MAP",
                  "records_modified": False, "revisions_propagated": False,
                  "limitations": ["Graph adjacency indicates possible dependencies, not semantic dependence or a required revision."]}
        ctx.store.put_node(result, "revision_impact_candidate_v032")
        return result
    registry.register(CapabilityDescriptor(name="revision.impact.discover_v032", version="0.32",
        description="Map bounded graph dependencies that may be affected by a revision without applying changes or propagating them automatically", inputs=["record_id", "max_depth"], outputs=["persisted candidate impact map and untouched-record declaration"]), revision_impact)

    def exact_duplicate_assessment(ctx, payload):
        ids = _bounded_ids(payload, "record_ids", 1000)
        records, missing = [], []
        for record_id in ids:
            record, kind = ctx.store.get_node(record_id), ctx.store.node_kind(record_id)
            if record is None or kind is None:
                missing.append(record_id); continue
            content = {key: value for key, value in record.items() if key != "id"}
            records.append({"id": record_id, "kind": kind, "hash": _hash({"kind": kind, "content": content})})
        groups = defaultdict(list)
        for item in records: groups[(item["kind"], item["hash"])].append(item["id"])
        duplicates = [{"kind": kind, "content_sha256_without_identity": digest, "record_ids": sorted(values),
                       "exact_content_except_identity": True, "merge_proposed": False}
                      for (kind, digest), values in groups.items() if len(values) > 1]
        result = {"id": stable_identifier("uwg.v032.exact-duplicate-assessment", ids),
                  "record_type": "exact_duplicate_assessment_v032", "input_count": len(ids),
                  "missing_ids": missing, "duplicate_groups": duplicates,
                  "status": "CANDIDATE_EXACT_DUPLICATES_FOUND" if duplicates else "NO_EXACT_DUPLICATES_IN_INPUT",
                  "records_deleted_or_merged": False,
                  "limitations": ["Identity field alone is excluded from content hashing; provenance, timestamps, epistemic status and every other field must match.",
                                  "Semantic similarity is not tested and variants are not merged."]}
        ctx.store.put_node(result, "exact_duplicate_assessment_v032")
        return result
    registry.register(CapabilityDescriptor(name="patrimony.exact_duplicates.assess_v032", version="0.32",
        description="Find byte-structure-equivalent persisted records in an explicit bounded set without deletion, merging, or semantic similarity claims", inputs=["record_ids"], outputs=["hash-backed exact duplicate candidates"]), exact_duplicate_assessment)

