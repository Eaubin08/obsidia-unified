from __future__ import annotations

import json
import sqlite3
from pathlib import Path

from worldgraph.candidate_persistence_v040 import integrity_report, logical_content_sha256
from worldgraph.runtime import RuntimeContext, RuntimeEngine

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "artifacts" / "v0.42"
DB = OUT / "uwg_v042_candidate.sqlite3"
RECEIPT = OUT / "UWG_V0.42_EXECUTION_RECEIPTS.json"
V041_MANIFEST = ROOT / "artifacts" / "v0.41" / "UWG_V0.41_FINAL_CHECKPOINT_MANIFEST.json"


def write_json(path: Path, value):
    path.write_text(json.dumps(value, ensure_ascii=False, indent=2, sort_keys=True, default=str), encoding="utf-8")


def run():
    OUT.mkdir(parents=True, exist_ok=True)
    baseline = json.loads(V041_MANIFEST.read_text(encoding="utf-8"))
    clone_manifest = json.loads((OUT / "uwg_v042_candidate.sqlite3.manifest.json").read_text(encoding="utf-8"))
    initial_integrity = integrity_report(DB)
    initial_logical = logical_content_sha256(DB)
    if initial_integrity["integrity"] != "ok" or not clone_manifest.get("logical_contents_match") or clone_manifest.get("source_logical_sha256") != baseline["checkpoint_logical_sha256"]:
        raise RuntimeError("V0.42 candidate lineage or SQLite integrity does not match its saved clone manifest")

    engine = RuntimeEngine(DB)
    ctx = RuntimeContext(engine.store, "uwg-v042-active-knowledge-connection")
    receipts = {"version": "V0.42", "candidate": str(DB), "parent_logical_sha256": clone_manifest["source_logical_sha256"],
                "v042_clone_logical_sha256": clone_manifest["checkpoint_logical_sha256"],
                "pre_exercise_logical_sha256": initial_logical,
                "executions": {}, "acquisition_policy": {"exact_host": "webbook.nist.gov", "read_only": True,
                    "authorization": "explicit source registry, no credentials", "retained_raw_body": False}}
    try:
        # Reconstruct the previously reported 100 candidates from its saved anchors.
        candidate_batch = engine.registry.invoke("connection.candidates.batch.persist_v042", ctx, {
            "anchor_ids": ["9d97fd28-6750-5fc1-9da7-bbf321969f6f", "0008f97b-d745-5388-852e-106d72de0554"],
            "depth": 2, "edge_budget": 2500, "limit": 100})
        receipts["executions"]["candidate_batch"] = candidate_batch
        if candidate_batch["discovered"] != 100 or candidate_batch["qualified"] != 100:
            receipts["executions"]["candidate_batch"]["expectation"] = "V0.41 reference count was 100; actual discovery is reported without padding."
        if candidate_batch["persisted"]:
            receipts["executions"]["candidate_revisit"] = engine.registry.invoke(
                "connection.candidate.revisit_v042", ctx,
                {"candidate_id": candidate_batch["persisted"][0], "edge_budget": 500})
        receipts["executions"]["path_composition"] = engine.registry.invoke(
            "relation.candidates.from_paths.v042", ctx, {"anchor_ids": candidate_batch["anchors"],
                "depth": 2, "edge_budget": 1200, "limit": 100, "persist": True})

        gap_before_row = engine.store.db.execute("SELECT payload FROM jobs WHERE id=?",
            ("db0569ba-871e-5df6-bcda-80525fa5ecf0",)).fetchone()
        gap_before = json.loads(gap_before_row[0]) if gap_before_row else {}
        receipts["gap_before"] = {"job_id": "db0569ba-871e-5df6-bcda-80525fa5ecf0",
            "retrieved_record_count": len(gap_before.get("retrieved_record_ids", [])),
            "missing_forms": gap_before.get("missing_forms", []), "semantic_question_resolved": False}

        # Explicit NIST host registration with source-specific attribution and terms.
        engine.source_registry.register("webbook.nist.gov", domains=["chemistry_and_thermochemistry"],
            license="NIST Chemistry WebBook / SRD 69; selected coefficient values only",
            terms_url="https://webbook.nist.gov/chemistry/guide/",
            attribution="NIST Chemistry WebBook, SRD 69; Chase (1998)",
            provider="NIST Chemistry WebBook", independence_group="NIST SRD 69", source_role="primary")
        shomate = engine.registry.invoke("science.shomate.source.extract_v042", ctx, {
            "species": "water", "cas": "7732-18-5",
            "source_url": "https://webbook.nist.gov/cgi/cbook.cgi?ID=C7732185&Mask=1#Thermo-Gas"})
        receipts["executions"]["shomate_source_extract"] = shomate
        if shomate.get("status") not in {"BUSINESS_RESULT_COMPLETE", "CACHE_REUSED"}:
            raise RuntimeError(f"NIST selected-field Shomate extraction incomplete: {shomate}")
        model_results = []
        for model_id in shomate["model_ids"]:
            validation = engine.registry.invoke("science.shomate.dataset.validate_v042", ctx, {"model_id": model_id})
            model_results.append({"model_id": model_id, "validation": validation})
        receipts["executions"]["shomate_validation"] = model_results
        model_500_1700 = next(x for x in shomate["model_ids"] if 500 <= next(y["min_k"] for y in shomate["temperature_ranges"] if y["model_id"] == x) < 1700)
        calculation = engine.registry.invoke("science.shomate.evaluate_v042", ctx, {
            "model_id": model_500_1700, "temperature_k": 1000, "persist": True})
        receipts["executions"]["shomate_calculation_1000K"] = calculation
        first_model = engine.store.get_node(shomate["model_ids"][0])
        first_coefficient_id = first_model["coefficient_ids"]["A"]
        coefficient_record = engine.store.get_node(first_coefficient_id)
        receipts["executions"]["source_relation_record"] = engine.registry.invoke(
            "relation.source.record_v042", ctx, {"subject_id": first_coefficient_id,
                "predicate": "COEFFICIENT_OF", "object_id": first_model["id"],
                "source_id": shomate["source_id"],
                "source_locator": coefficient_record["source_locator"],
                "source_claim": "The selected NIST Shomate table reports this coefficient for the stated species and temperature interval.",
                "conditions": [f"{first_model['temperature_min_k']} K <= T <= {first_model['temperature_max_k']} K"],
                "modality": "reported", "polarity": "positive"})
        receipts["executions"]["real_path_relation_candidates"] = engine.registry.invoke(
            "relation.candidates.from_paths.v042", ctx,
            {"anchor_ids": [shomate["source_id"], first_coefficient_id], "depth": 2,
             "edge_budget": 80, "limit": 20, "persist": True})
        receipts["executions"]["shomate_boundary_comparison_1700K"] = engine.registry.invoke(
            "science.shomate.interval.compare_v042", ctx, {"species": "water", "boundary_temperature_k": 1700})
        receipts["executions"]["observation_comparison"] = engine.registry.invoke(
            "science.calculation.observation.compare_v042", ctx,
            {"calculation_id": calculation["calculation_id"], "observation_id": "missing-compatible-measurement"})

        coefficient_ids = []
        for model_id in shomate["model_ids"]:
            model = engine.store.get_node(model_id)
            coefficient_ids.extend(model["coefficient_ids"].values())
        receipts["executions"]["gap_reactivation"] = engine.registry.invoke(
            "knowledge.gap.reactivate_v042", ctx, {"job_id": "db0569ba-871e-5df6-bcda-80525fa5ecf0",
                "new_record_ids": [*shomate["model_ids"], *coefficient_ids, calculation["calculation_id"]],
                "page_size": 150})

        receipts["executions"]["concept_explanation"] = engine.registry.invoke(
            "concept.explanation.compose.v042", ctx, {"concept_id": "9d97fd28-6750-5fc1-9da7-bbf321969f6f", "depth": 2, "edge_budget": 1000})
        receipts["executions"]["phenomenon_g3"] = engine.registry.invoke(
            "phenomenon.g3.assemble.v042", ctx, {"phenomenon_id": "0008f97b-d745-5388-852e-106d72de0554", "depth": 2, "edge_budget": 1800})
        receipts["executions"]["g123_crosswalk"] = engine.registry.invoke(
            "representation.g123.crosswalk.v042", ctx, {"record_id": "0008f97b-d745-5388-852e-106d72de0554", "depth": 2, "edge_budget": 1200})

        event_row = engine.store.db.execute("SELECT n.id FROM nodes n LEFT JOIN edge_participants ep ON ep.participant_id=n.id WHERE n.kind='world_event' GROUP BY n.id ORDER BY COUNT(ep.edge_id) DESC,n.id LIMIT 1").fetchone()
        if event_row:
            receipts["executions"]["historical_context"] = engine.registry.invoke(
                "history.event.context.resolve_v042", ctx, {"event_id": event_row[0], "depth": 2, "edge_budget": 1200})

        # The same generic domain operator is exercised on established verticals
        # and a deliberately non-anticipated domain; no domain-specific engines.
        verticals = [
            ("hydrology", "water cycle", ["0008f97b-d745-5388-852e-106d72de0554"]),
            ("thermochemistry", "Shomate water", [*shomate["model_ids"], *coefficient_ids]),
            ("biology", "evolution", []),
            ("human_history", "writing civilization", []),
            ("music theory", "rhythm", []),
        ]
        for domain, query, record_ids in verticals:
            if not record_ids:
                record_ids = [str(x["id"]) for x in engine.store.search(query, limit=8)]
            receipts["executions"][f"vertical_{domain}"] = engine.registry.invoke(
                "domain.vertical.exploit_v042", ctx, {"domain": domain, "query": query,
                    "record_ids": record_ids, "limit": 40, "edge_budget": 400})

        receipts["runtime_registry"] = {"version_baseline": 1020,
            "runtime_contracts": len(engine.registry.descriptors()),
            "new_v042_contracts": len([x for x in engine.registry.descriptors() if x["version"] == "0.42"]),
            "v042_operations": [x["name"] for x in engine.registry.descriptors() if x["version"] == "0.42"]}
        receipts["candidate_counts"] = {
            "nodes": engine.store.db.execute("SELECT COUNT(*) FROM nodes").fetchone()[0],
            "relations": engine.store.db.execute("SELECT COUNT(*) FROM edges").fetchone()[0],
            "events": engine.store.db.execute("SELECT COUNT(*) FROM events").fetchone()[0],
            "jobs": engine.store.db.execute("SELECT COUNT(*) FROM jobs").fetchone()[0],
            "v042_connection_candidates": engine.store.db.execute("SELECT COUNT(*) FROM nodes WHERE kind='knowledge_connection_candidate_v042'").fetchone()[0],
            "v042_path_candidates": engine.store.db.execute("SELECT COUNT(*) FROM nodes WHERE kind='path_relation_candidate_v042'").fetchone()[0],
            "v042_parameters": engine.store.db.execute("SELECT COUNT(*) FROM nodes WHERE kind='scientific_parameter'").fetchone()[0],
            "v042_calculations": engine.store.db.execute("SELECT COUNT(*) FROM nodes WHERE kind='scientific_calculation_v042'").fetchone()[0]}
        gap_after_row = engine.store.db.execute("SELECT payload FROM jobs WHERE id=?",
            ("db0569ba-871e-5df6-bcda-80525fa5ecf0",)).fetchone()
        gap_after = json.loads(gap_after_row[0]) if gap_after_row else {}
        receipts["gap_after"] = {"job_id": "db0569ba-871e-5df6-bcda-80525fa5ecf0",
            "retrieved_record_count": len(gap_after.get("retrieved_record_ids", [])),
            "missing_forms": gap_after.get("missing_forms", []), "cursor": gap_after.get("cursor", {}),
            "semantic_question_resolved": False}
        receipts["final_integrity"] = integrity_report(DB)
        receipts["final_logical_sha256"] = logical_content_sha256(DB)
        receipts["candidate_counts"]["node_delta_from_v041"] = receipts["candidate_counts"]["nodes"] - baseline["checkpoint_metrics"]["nodes"]
        receipts["candidate_counts"]["relation_delta_from_v041"] = receipts["candidate_counts"]["relations"] - baseline["checkpoint_metrics"]["relations"]
        if receipts["final_integrity"]["integrity"] != "ok":
            raise RuntimeError("Candidate SQLite integrity failed after functional campaign")
    finally:
        engine.close()
    write_json(RECEIPT, receipts)
    print(json.dumps({"receipt": str(RECEIPT), "contracts": receipts["runtime_registry"],
                      "counts": receipts["candidate_counts"], "logical_sha256": receipts["final_logical_sha256"]}, ensure_ascii=True))


if __name__ == "__main__":
    run()


