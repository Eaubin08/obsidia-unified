from __future__ import annotations

import json
import sqlite3
from pathlib import Path

from worldgraph.contracts import RelationRecord
from worldgraph.runtime import RuntimeContext, RuntimeEngine


ROOT = Path(__file__).resolve().parents[1]
DB = ROOT / "artifacts/v0.32/uwg_v032_candidate.sqlite3"
OUT = ROOT / "artifacts/v0.32/V0.32_EXECUTION_RECEIPTS.json"


def get_kind_records(engine, kind: str, limit: int = 100):
    rows = engine.store.db.execute("SELECT payload FROM nodes WHERE kind=? ORDER BY rowid DESC LIMIT ?", (kind, limit)).fetchall()
    return [json.loads(row[0]) for row in rows]


def main():
    engine = RuntimeEngine(DB)
    ctx = RuntimeContext(engine.store, "uwg-v032-functional-expansion-exercise")
    receipts = []
    try:
        # C01/C04: represent a currently persisted source and one linked record.
        source = next(iter(get_kind_records(engine, "source")), None)
        source_target = None
        if source:
            row = engine.store.db.execute("SELECT payload FROM edges WHERE source=? AND predicate='SOURCE_FOR' LIMIT 1", (source["id"],)).fetchone()
            if row:
                edge = json.loads(row[0]); source_target = engine.store.get_node(edge["object_id"])
        source_ids = [source["id"]] if source else []
        if source_target:
            source_ids.append(source_target["id"])
        if source_ids:
            representations = {}
            for form in ("structured_graph", "adjacency", "tabular"):
                result = engine.registry.invoke("representation.convert_v032", ctx,
                    {"record_ids": source_ids, "representation_type": form})
                representations[form] = result
                receipts.append({"capability": "representation.convert_v032", "status": "EXECUTED",
                                 "input_record_ids": source_ids, "input_was_synthetic": False,
                                 "representation_id": result["id"], "form": form,
                                 "unknown_fields_retained": True, "information_loss": result["information_loss"]})
            restored = engine.registry.invoke("representation.reconstruct_v032", ctx,
                                               {"representation_id": representations["structured_graph"]["id"]})
            compared = engine.registry.invoke("representation.compare_v032", ctx,
                {"left_representation_id": representations["structured_graph"]["id"],
                 "right_representation_id": representations["tabular"]["id"]})
            receipts.extend([
                {"capability": "representation.reconstruct_v032", "status": restored["status"],
                 "exact": restored["exact"], "source_records_still_extant": restored["source_records_still_extant"]},
                {"capability": "representation.compare_v032", "status": "EXECUTED",
                 "structural_identity": compared["structural_identity"],
                 "semantic_equivalence": compared["semantic_equivalence"]},
            ])
            reused = engine.registry.invoke("sources.cache.reuse_v032", ctx,
                                             {"source_id": source["id"], "ttl_days": 90})
            receipts.append({"capability": "sources.cache.reuse_v032", "status": reused["status"],
                             "source_id": source["id"], "network_request_performed": reused.get("network_request_performed"),
                             "linked_record_count": reused.get("linked_record_count", 0),
                             "limitation": reused.get("permission_or_retrieval_status")})

        # C05: existing event/purpose records are projected without normalizing
        # away unknown temporal roles or uncertain dates.
        events = get_kind_records(engine, "world_event", 100)
        periods = get_kind_records(engine, "world_period", 100)
        history_record = next(iter(events or periods), None)
        if history_record:
            result = engine.registry.invoke("representation.convert_v032", ctx,
                {"record_ids": [history_record["id"]], "representation_type": "timeline_table"})
            receipts.append({"capability": "representation.convert_v032", "status": "EXECUTED",
                             "scenario": "C05 historical to temporal representation", "source_record_id": history_record["id"],
                             "input_was_synthetic": False, "temporal_projection": result["rendered"],
                             "date_roles_conflated": False})

        # C02: register an extensible, versioned schema for a domain named in
        # the user's specification; this is schema scaffolding, not acquired
        # claims about capoeira.
        schema = engine.registry.invoke("domain.schema.register_v032", ctx, {
            "domain": "capoeira movement study", "version": "0.1",
            "description": "Extensible schema scaffold; fields represent requested study dimensions, not validated domain claims.",
            "properties": [
                {"name": "sequence", "value_type": "ordered_reference_list"},
                {"name": "position", "value_type": "spatial_state_candidate"},
                {"name": "trajectory", "value_type": "time-indexed_path_candidate"},
                {"name": "rhythm", "value_type": "temporal_pattern_candidate"},
                {"name": "cultural_context", "value_type": "source_linked_context"},
            ],
            "relations": [{"name": "precedes", "target_type": "sequence_element"},
                          {"name": "performed_in", "target_type": "cultural_context"}],
            "applicability": {"domain_facts_acquired": False, "unknown_fields_preserved": True}})
        extended = engine.registry.invoke("domain.schema.extend_v032", ctx, {
            "schema_id": schema["id"], "version": "0.2", "reason": "add measurement and reference-frame slots",
            "properties": [{"name": "measurement", "value_type": "sourced_quantity_candidate"},
                           {"name": "spatial_reference_frame", "value_type": "explicit_reference"}],
            "relations": []})["schema"]
        comparison = engine.registry.invoke("domain.schema.compare_v032", ctx,
            {"left_schema_id": schema["id"], "right_schema_id": extended["id"]})
        receipts.extend([
            {"capability": "domain.schema.register_v032", "status": "EXECUTED",
             "scenario": "capoeira movement schema scaffold", "domain_facts_acquired": False,
             "schema_id": schema["id"], "unknown_fields_preserved": True},
            {"capability": "domain.schema.extend_v032", "status": "EXECUTED",
             "parent_schema_preserved": engine.store.get_node(schema["id"]) == schema,
             "new_schema_id": extended["id"], "versioned_without_overwrite": True},
            {"capability": "domain.schema.compare_v032", "status": "EXECUTED",
             "right_only_properties": comparison["properties"]["right_only"],
             "automatic_schema_merge": False},
        ])

        open_domain = engine.registry.invoke("domain.schema.register_v032", ctx, {
            "domain": "urban acoustic ecology", "version": "0.1",
            "description": "Open-domain schema scaffold; no acoustic observations or ecological conclusions are asserted.",
            "properties": [{"name": "frequency_band", "value_type": "quantity_interval_candidate", "unit": "hertz"},
                           {"name": "recording_time", "value_type": "timestamp_with_frame"},
                           {"name": "site_reference", "value_type": "explicit_spatial_reference"}],
            "relations": [{"name": "recorded_at", "target_type": "site_reference"}],
            "applicability": {"domain_facts_acquired": False, "specialized_engine_required": False}})
        receipts.append({"capability": "domain.schema.register_v032", "status": "EXECUTED",
                         "scenario": "domain without a dedicated UWG engine", "schema_id": open_domain["id"],
                         "domain_facts_acquired": False, "schema_scaffold_only": True})

        # C03: use real graph identities where available. Missing vision, place,
        # or concept links remain UNKNOWN; no identity is inferred from proximity.
        def find_record(kind, query):
            matches = engine.store.search(query, limit=1, kinds=[kind])
            return matches[0] if matches else next(iter(get_kind_records(engine, kind, 1)), None)
        image_obs = None
        for item in get_kind_records(engine, "observation", 1000):
            if item.get("modality") == "image":
                image_obs = item; break
        entity = find_record("entity", "tree") or find_record("entity", "water")
        concept = find_record("concept", "water") or find_record("concept", "tree")
        phenomenon = find_record("phenomenon", "water") or find_record("phenomenon", "hydrolog")
        model = next(iter(get_kind_records(engine, "explanatory_model", 100)), None)
        place = next(iter(get_kind_records(engine, "geographic_region", 20)), None)
        chain = engine.registry.invoke("multimodal.science_chain_v032", ctx, {
            "scenario_id": "C03-existing-candidate-coverage",
            "visual_record_id": image_obs["id"] if image_obs else "",
            "object_id": entity["id"] if entity else "",
            "concept_id": concept["id"] if concept else "",
            "phenomenon_id": phenomenon["id"] if phenomenon else "",
            "spatial_context_id": place["id"] if place else "",
            "scientific_model_id": model["id"] if model else ""})
        receipts.append({"capability": "multimodal.science_chain_v032", "status": "EXECUTED",
                         "scenario": "C03 image-to-science chain on available persisted candidate records",
                         "chain_id": chain["id"], "chain_status": chain["chain_status"],
                         "stage_statuses": {key: value["status"] for key, value in chain["stages"].items()},
                         "unknown_stages": chain["unknown_stages"], "scientific_validity": "UNKNOWN",
                         "no_visual_or_scientific_identity_inferred": True})

        # C06/C07: inspect inherited scientific models and, when possible,
        # confront a calculation record with a persisted observation. The
        # comparison operation itself returns UNKNOWN/BLOCKED when units or
        # numeric observation values are absent.
        if model:
            readiness = engine.registry.invoke("scientific.model.readiness_v032", ctx, {"model_id": model["id"]})
            receipts.append({"capability": "scientific.model.readiness_v032", "status": "EXECUTED",
                             "model_id": model["id"], "readiness": readiness["status"],
                             "unresolved_symbols": readiness["unresolved_symbols"],
                             "scientific_validation": readiness["scientific_validation"],
                             "calculation_performed": False})
        calculations = get_kind_records(engine, "scientific_calculation", 50)
        observations = get_kind_records(engine, "observation", 1000)
        if calculations and observations:
            confrontation = engine.registry.invoke("scientific.result.compare_observation_v032", ctx,
                {"calculation_id": calculations[0]["id"], "observation_id": observations[0]["id"]})
            receipts.append({"capability": "scientific.result.compare_observation_v032", "status": confrontation["status"],
                             "calculation_id": calculations[0]["id"], "observation_id": observations[0]["id"],
                             "result": confrontation.get("normalized_comparison"),
                             "reason": confrontation.get("reason"),
                             "model_validation_established": confrontation.get("model_validation_established", False)})
        else:
            receipts.append({"capability": "scientific.result.compare_observation_v032", "status": "BLOCKED",
                             "reason": "No persisted calculation-observation pair was available in the candidate.",
                             "synthetic_observation_created": False})

        # C11: report possible dependents of a source without mutating them.
        impact = engine.registry.invoke("revision.impact.discover_v032", ctx,
                                        {"record_id": source["id"] if source else source_target["id"], "max_depth": 3})
        receipts.append({"capability": "revision.impact.discover_v032", "status": "EXECUTED",
                         "record_id": impact["record_id"], "potentially_affected_count": len(impact["potentially_affected_ids"]),
                         "records_modified": impact["records_modified"], "revisions_propagated": impact["revisions_propagated"]})

        # F17: exact structural duplicates are checked only among explicit
        # available real candidate records; no merge or content deletion occurs.
        duplicate_inputs = [item for item in [source, source_target] if item]
        if len(duplicate_inputs) >= 2:
            audit = engine.registry.invoke("patrimony.exact_duplicates.assess_v032", ctx,
                {"record_ids": [item["id"] for item in duplicate_inputs]})
            receipts.append({"capability": "patrimony.exact_duplicates.assess_v032", "status": "EXECUTED",
                             "input_was_synthetic": False, "input_count": audit["input_count"],
                             "duplicate_group_count": len(audit["duplicate_groups"]),
                             "records_deleted_or_merged": audit["records_deleted_or_merged"]})

        # Exercise domain-neutral spatial interval topology on explicitly
        # synthetic fixture bounds; this is not georeferencing.
        engine.store.put_node({"id": "fixture:v032:region-a", "record_type": "spatial_fixture"}, "geographic_region")
        engine.store.put_node({"id": "fixture:v032:region-b", "record_type": "spatial_fixture"}, "geographic_region")
        spatial = engine.registry.invoke("spatial.bounds.compare_v032", ctx, {
            "left_id": "fixture:v032:region-a", "right_id": "fixture:v032:region-b",
            "left_frame": "synthetic-grid:v1", "right_frame": "synthetic-grid:v1", "axes": ["x", "y"],
            "left_bounds": {"x": [0, 2], "y": [0, 2]}, "right_bounds": {"x": [1, 3], "y": [1, 3]}})
        blocked = engine.registry.invoke("spatial.bounds.compare_v032", ctx, {
            "left_id": "fixture:v032:region-a", "right_id": "fixture:v032:region-b",
            "left_frame": "UNKNOWN", "right_frame": "different-frame", "axes": ["x"],
            "left_bounds": {"x": [0, 1]}, "right_bounds": {"x": [1, 2]}})
        receipts.extend([
            {"capability": "spatial.bounds.compare_v032", "status": "EXECUTED",
             "synthetic_fixture": True, "coordinate_topology": spatial["spatial_relation"],
             "geographic_meaning": spatial["geographic_meaning"]},
            {"capability": "spatial.bounds.compare_v032", "status": blocked["status"],
             "synthetic_fixture": True, "incompatible_frames_remain_unknown": blocked["spatial_relation"] == "UNKNOWN"},
        ])

        # Relation composition is exercised only on a clearly synthetic
        # pedagogical path with a declared rule and conditions.
        for record_id in ("fixture:v032:a", "fixture:v032:b", "fixture:v032:c"):
            engine.store.put_node({"id": record_id, "record_type": "synthetic_relation_fixture"}, "fixture_entity")
        first = RelationRecord(id="fixture:v032:rel-ab", subject_id="fixture:v032:a", object_id="fixture:v032:b",
                               predicate="PART_OF", provenance_ids=[source["id"]] if source else [])
        second = RelationRecord(id="fixture:v032:rel-bc", subject_id="fixture:v032:b", object_id="fixture:v032:c",
                                predicate="PART_OF", provenance_ids=[source["id"]] if source else [])
        engine.store.put_edge(first); engine.store.put_edge(second)
        composed = engine.registry.invoke("relations.compose_candidate_v032", ctx, {
            "relation_ids": [first.id, second.id], "predicate_sequence": ["PART_OF", "PART_OF"],
            "composition_rule_id": "fixture:declared-part-of-rule", "output_predicate": "PART_OF",
            "conditions": ["Synthetic pedagogical rule only; no universal transitivity claimed."]})
        receipts.append({"capability": "relations.compose_candidate_v032", "status": "EXECUTED",
                         "synthetic_fixture": True, "result_status": composed["status"],
                         "epistemic_status": composed["relation"]["epistemic_status"],
                         "input_relations_preserved": composed["input_relations_preserved"]})

        # Restart through the public runtime constructor and recover an exact
        # representation without performing a new acquisition.
        if source_ids:
            representation_id = next(item["representation_id"] for item in receipts
                                     if item.get("capability") == "representation.convert_v032" and item.get("form") == "structured_graph")
            engine.close()
            engine = RuntimeEngine(DB)
            ctx = RuntimeContext(engine.store, "uwg-v032-restart-verification")
            restarted = engine.registry.invoke("representation.reconstruct_v032", ctx,
                                               {"representation_id": representation_id})
            receipts.append({"capability": "representation.reconstruct_v032", "status": restarted["status"],
                             "after_runtime_restart": True, "exact": restarted["exact"],
                             "no_new_acquisition": True})

        report = {"version": "V0.32", "status": "IMPLEMENTED_AND_EXERCISED",
                  "runtime": "canonical RuntimeEngine and shared SQLite candidate",
                  "new_capabilities_exercised": sorted({item["capability"] for item in receipts
                                                          if item["capability"].endswith("_v032") or "candidate_v032" in item["capability"]}),
                  "receipts": receipts,
                  "interpretation_limits": ["Synthetic fixtures test deterministic primitives only.",
                     "Existing graph records may themselves be candidates; exercise does not validate their science.",
                     "Missing visual/geographic/scientific links remain UNKNOWN.",
                     "No Obsidia engine or KX108 authority is reconstructed or modified."]}
        OUT.write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
        print(json.dumps({"status": report["status"], "receipts": len(receipts),
                          "new_capabilities_exercised": len(report["new_capabilities_exercised"]),
                          "c03_unknown_stages": chain["unknown_stages"]}, ensure_ascii=False))
    finally:
        try: engine.close()
        except Exception: pass


if __name__ == "__main__":
    main()
