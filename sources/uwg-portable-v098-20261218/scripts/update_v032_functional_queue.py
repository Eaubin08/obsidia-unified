from __future__ import annotations

import json
from pathlib import Path

OUT = Path("artifacts/v0.32/UWG_FUNCTIONAL_EXPANSION_QUEUE_V0.32.json")
CAPS = [
    ("F02", "domain.schema.register_v032", "Register a typed, versioned schema for a domain without a dedicated engine", ["domain", "version", "properties", "relations"], ["persisted open-domain schema"], [], "worldgraph/representation_generalization_v032.py:install_representation_generalization_v032.schema_register", ["F05", "F06", "F07", "F13", "F15"], "TESTED_PASS", "Schema scaffolding does not validate domain facts."),
    ("F02", "domain.schema.extend_v032", "Create a non-destructive schema version and retain its parent", ["schema_id", "version", "properties", "relations", "reason"], ["new schema version", "parent reference"], ["domain.schema.register_v032"], "worldgraph/representation_generalization_v032.py:install_representation_generalization_v032.schema_extend", ["F05", "F06", "F13"], "TESTED_PASS", "Conflicting property names require an explicit new name."),
    ("F02", "domain.schema.compare_v032", "Compare same-domain or cross-domain schema structure without automatic mappings", ["left_schema_id", "right_schema_id"], ["shared, changed, and version-specific schema fields"], ["domain.schema.register_v032"], "worldgraph/representation_generalization_v032.py:install_representation_generalization_v032.schema_compare", ["F05", "F06", "F15"], "TESTED_PASS", "Structural overlap is not semantic compatibility."),
    ("F04", "multimodal.science_chain_v032", "Connect explicitly supplied visual, object, concept, phenomenon, spatial, and model records", ["stage record IDs", "explicit evidence-bound links"], ["persisted chain assessment and unknown stages"], ["vision.perceive", "world.query", "scientific.model.register_v031"], "worldgraph/representation_generalization_v032.py:install_representation_generalization_v032.multimodal_chain", ["F05", "F07", "F12", "F15", "F17"], "PARTIAL", "No image recognition performed; unknown identities and links stay UNKNOWN."),
    ("F05", "multimodal.science_chain_v032", "Carry an explicitly identified concept through multimodal chain stages", ["concept_id", "adjacent stage IDs"], ["typed stage status with provenance references"], ["concept records", "explicit source links"], "worldgraph/representation_generalization_v032.py:install_representation_generalization_v032.multimodal_chain", ["F04", "F06", "F07"], "PARTIAL", "No concept is inferred from lexical similarity."),
    ("F06", "relations.compose_candidate_v032", "Compose a connected relation path under a named, conditioned rule", ["relation_ids", "predicate_sequence", "rule ID", "conditions"], ["candidate relation with provenance and evidence"], ["persisted relations", "declared composition rule"], "worldgraph/representation_generalization_v032.py:install_representation_generalization_v032.compose_relation", ["F05", "F07", "F16", "F17"], "TESTED_PASS", "No universal transitivity, causality, or truth promotion."),
    ("F07", "representation.convert_v032", "Project persisted world records into reusable graph and scientific structures", ["record_ids", "representation_type"], ["versioned shared-graph representation with exact source snapshot"], ["shared graph"], "worldgraph/representation_generalization_v032.py:install_representation_generalization_v032.convert", ["F05", "F06", "F08", "F17"], "TESTED_PASS", "Representation does not validate its claims."),
    ("F08", "representation.convert_v032", "Transform one persisted record set to structured graph, adjacency, table, timeline, or scientific bundle", ["record_ids", "representation_type"], ["rendered representation, source snapshot, loss declaration"], ["shared graph"], "worldgraph/representation_generalization_v032.py:install_representation_generalization_v032.convert", ["F03", "F04", "F07", "F09", "F10", "F11", "F12", "F15", "F17"], "TESTED_PASS", "Five format families in one capability; they are not counted as five new capabilities."),
    ("F08", "representation.reconstruct_v032", "Reconstruct exact retained source snapshot and verify its hash", ["representation_id"], ["exactness and extant-source report"], ["representation.convert_v032"], "worldgraph/representation_generalization_v032.py:install_representation_generalization_v032.reconstruct", ["F17"], "TESTED_PASS", "Exactness is relative to the snapshot captured at conversion time."),
    ("F08", "representation.compare_v032", "Compare representation snapshots by record identity and content hash", ["left_representation_id", "right_representation_id"], ["unchanged, changed, and one-sided record IDs"], ["representation.convert_v032"], "worldgraph/representation_generalization_v032.py:install_representation_generalization_v032.compare_representations", ["F06", "F16", "F17"], "TESTED_PASS", "Semantic equivalence stays UNKNOWN."),
    ("F09", "representation.convert_v032", "Retain graph hierarchy and external targets in adjacency projection", ["record_ids", "representation_type=adjacency"], ["adjacency mapping retaining external targets"], ["shared graph"], "worldgraph/representation_generalization_v032.py:install_representation_generalization_v032.convert", ["F05", "F06", "F07", "F10", "F17"], "TESTED_PASS", "No fractality claim is produced."),
    ("F10", "representation.convert_v032", "Provide a graph-linked projection reusable for downstream multidimensional work", ["record_ids", "representation_type=structured_graph"], ["nodes and typed relation edges"], ["shared graph"], "worldgraph/representation_generalization_v032.py:install_representation_generalization_v032.convert", ["F06", "F08", "F09", "F11", "F12"], "TESTED_PASS", "No distance or projection coordinates are fabricated."),
    ("F11", "representation.convert_v032", "Project explicit time fields while retaining unknown date roles and uncertain records", ["record_ids", "representation_type=timeline_table"], ["temporal rows and unresolved records"], ["persisted timeline records"], "worldgraph/representation_generalization_v032.py:install_representation_generalization_v032.convert", ["F05", "F06", "F08", "F12", "F17"], "TESTED_PASS", "Acquisition date, observation date, and event date remain distinct."),
    ("F12", "spatial.bounds.compare_v032", "Compare axis-aligned bounds only within an explicitly shared frame", ["record IDs", "bounds", "frame IDs", "axes"], ["frame-relative topology or UNKNOWN"], ["compatible explicit spatial frame"], "worldgraph/representation_generalization_v032.py:install_representation_generalization_v032.spatial_compare", ["F04", "F06", "F07", "F08", "F10", "F11", "F15"], "TESTED_PASS", "No geocoding, metric distance, or geographic identity is inferred."),
    ("F01", "sources.cache.reuse_v032", "Reuse a permitted cached source and its graph links without fetching; report persisted freshness", ["source ID or URI", "TTL"], ["reuse, freshness, permission and linked-record status"], ["persisted source record", "explicit retention/reuse policy"], "worldgraph/representation_generalization_v032.py:install_representation_generalization_v032.reuse_cached_source", ["F03", "F14", "F16", "F17"], "TESTED_PASS", "No live freshness check or distribution right is inferred; no network request is performed."),
    ("F15", "scientific.model.readiness_v032", "Check equation symbols, variables, parameters, units, conditions, source and parse gaps", ["model_id"], ["persisted readiness report with missing requirements"], ["source-linked persisted model and component records"], "worldgraph/representation_generalization_v032.py:install_representation_generalization_v032.model_readiness", ["F05", "F07", "F16", "F17"], "TESTED_PASS", "Readiness is not scientific validation or execution."),
    ("F15", "scientific.result.compare_observation_v032", "Compare a persisted calculated value with a distinct numeric observation using compatible Pint units", ["calculation_id", "observation_id"], ["unit-normalized residual or explicit UNKNOWN/BLOCKED"], ["persisted calculation", "persisted sourced observation", "Pint"], "worldgraph/representation_generalization_v032.py:install_representation_generalization_v032.compare_calculation_observation", ["F07", "F12", "F16", "F17"], "PARTIAL", "Time and condition alignment remain UNKNOWN; simulation/model outputs cannot be promoted to observation."),
    ("F16", "revision.impact.discover_v032", "Find bounded graph dependencies that may be affected by a proposed revision", ["record_id", "max_depth"], ["candidate dependent records and edges"], ["shared graph"], "worldgraph/representation_generalization_v032.py:install_representation_generalization_v032.revision_impact", ["F05", "F06", "F07", "F08", "F17"], "TESTED_PASS", "Adjacency is a possible-impact map, not semantic dependence or automatic propagation."),
    ("F17", "patrimony.exact_duplicates.assess_v032", "Find exact content duplicates in an explicit bounded set without deletion or merge", ["record_ids"], ["hash groups excluding identity only"], ["persisted records"], "worldgraph/representation_generalization_v032.py:install_representation_generalization_v032.exact_duplicate_assessment", ["F06", "F08", "F16", "F17", "F18"], "TESTED_PASS", "No semantic similarity or safe-to-delete claim is made."),
]


def main():
    queue = json.loads(OUT.read_text(encoding="utf-8"))
    by_id = {item["id"]: item for item in queue["families"]}
    for family in by_id.values():
        family["operations"] = []
        family["status"] = "PLANNED"
        family["existing_reuse"] = []
        family["next_action"] = "Implement the next non-duplicative runtime capability; first inspect existing operations and contracts."
    statuses = {
        "F02": ("IMPLEMENTED", "Add open schema compatibility and data-preserving reinterpretation using versioned contracts."),
        "F04": ("PARTIAL", "Connect a real, authorized image perception output and its evidence to a concept or phenomenon; keep absent tools blocked."),
        "F05": ("PARTIAL", "Build contextual properties, definitions, variants, and relations on top of current typed concepts."),
        "F06": ("IMPLEMENTED", "Add domain-specific composition declarations and contradiction-aware composition checks."),
        "F07": ("PARTIAL", "Add explicit state/property/transform representations without assuming semantic validity."),
        "F08": ("IMPLEMENTED", "Extend reversible source-backed transforms and typed conversion coverage."),
        "F09": ("EXISTING_REUSED", "Connect the existing multiscale representation primitives to exact reconstruction and nested relations."),
        "F10": ("EXISTING_REUSED", "Connect the existing point-cloud and projection primitives to the representation snapshots."),
        "F11": ("EXISTING_REUSED", "Connect current temporal frames/events to multidimensional representations while preserving unknown times."),
        "F12": ("PARTIAL", "Add sourced geospatial reference adapters, uncertainty, temporal scope, and compatible metric conversions."),
        "F03": ("EXISTING_REUSED", "Deepen document structure, chapter/passage references and inverse retrieval without duplicating summarization."),
        "F13": ("EXISTING_REUSED", "Extend existing method contracts, applicability checks and transfer evaluations with observed execution results."),
        "F14": ("EXISTING_REUSED", "Extend existing source selection, path ranking and feedback to preserve lawful access constraints."),
        "F18": ("EXISTING_REUSED", "Extend existing bounded method composition into explicitly typed public Python/CLI/HTTP compositions."),
        "F01": ("PARTIAL", "Extend lawful source discovery and format/schema adaptation; cached reuse itself never performs a fetch."),
        "F15": ("PARTIAL", "Extend uncertainty, equations/systems and validated domain-specific calculation under explicit assumptions."),
        "F16": ("PARTIAL", "Add contradiction-aware impact interpretation and revision checks with no automatic propagation."),
        "F17": ("PARTIAL", "Connect exact snapshot recovery, reuse packets and duplicate review to canonical consumers."),
    }
    for family_id, operation, responsibility, inputs, outputs, dependencies, handler, integrations, status, limitations in CAPS:
        by_id[family_id]["operations"].append({"operation": operation, "classification": "new_substantial_capability" if operation not in {"representation.convert_v032"} or family_id == "F07" else "shared_multi_family_capability",
            "responsibility": responsibility, "inputs": inputs, "outputs": outputs,
            "dependencies": dependencies, "handler": handler, "integrations": integrations,
            "status": status, "limitations": limitations,
            "next_action": statuses.get(family_id, ("PLANNED", ""))[1]})
    for family_id, (status, next_action) in statuses.items():
        by_id[family_id]["status"] = status
        by_id[family_id]["next_action"] = next_action
    by_id["F03"]["existing_reuse"] = ["summary.compose", "summary.retrieve", "source_interpreters"]
    by_id["F13"]["existing_reuse"] = ["methods.compatibility", "methods.evaluate_transfer", "method.execute", "method.compose"]
    by_id["F14"]["existing_reuse"] = ["sources.select", "paths.rank", "paths.feedback", "exploration.open_paths"]
    by_id["F18"]["existing_reuse"] = ["method.compose", "canonical RuntimeEngine registry"]
    queue.update({"status": "ACTIVE_BUILD_PARTIAL", "last_family_treated": "F02-F12 transversal block",
                  "last_capability_built": "patrimony.exact_duplicates.assess_v032",
                  "new_runtime_capabilities": sorted({row[1] for row in CAPS}),
                  "capability_count_addition": 14,
                  "capability_classification_note": "Multiple representation forms and family raccordements use shared capability IDs and are not double-counted.",
                  "next_build": [
                      "F01 source discovery, format qualification, and schema adaptation using permitted providers.",
                      "F03 document structure and reverse concept-to-passage retrieval.",
                      "F04 real authorized image input and evidence-qualified visual links; external vision stays an explicit dependency.",
                      "F05 concept properties, context, variants, and substantive definitions.",
                      "F07 world states, properties, and transformations.",
                      "F11/F12 sourced chronological-geographic links and reference conversions.",
                      "F13/F14 method and path retrieval, applicability, and lawful acquisition routing.",
                      "F15 model-observation confrontation, uncertainty and numerical methods.",
                      "F16 revision-impact discovery and dependency checking.",
                      "F17 canonical reuse and consumers; F18 shared Python/CLI/HTTP operation contracts."]})
    OUT.write_text(json.dumps(queue, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps({"status": queue["status"], "families": len(queue["families"]),
                      "new_capabilities": queue["capability_count_addition"], "operations": sum(len(f["operations"]) for f in queue["families"])}))


if __name__ == "__main__":
    main()
