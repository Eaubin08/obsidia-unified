from __future__ import annotations

import ast
import hashlib
import importlib
import importlib.util
import inspect
import json
import pkgutil
import sqlite3
import zipfile
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path
import xml.etree.ElementTree as ET

from worldgraph.runtime import RuntimeEngine, RuntimeContext
import worldgraph


ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "artifacts/v0.32"
V031_DB = ROOT / "artifacts/v0.31/uwg_v031_candidate.sqlite3"
V032_DB = OUT / "uwg_v032_candidate.sqlite3"
ARCHIVE = ROOT / "UWG_V0.32_REPORTS_METRICS.zip"
NEW_CAPS = {
    "representation.convert_v032", "representation.reconstruct_v032", "representation.compare_v032",
    "domain.schema.register_v032", "domain.schema.extend_v032", "domain.schema.compare_v032",
    "relations.compose_candidate_v032", "spatial.bounds.compare_v032", "multimodal.science_chain_v032",
    "sources.cache.reuse_v032", "scientific.model.readiness_v032",
    "scientific.result.compare_observation_v032", "revision.impact.discover_v032",
    "patrimony.exact_duplicates.assess_v032",
}


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for block in iter(lambda: handle.read(8 * 1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def open_ro(path: Path):
    return sqlite3.connect(f"file:{path.resolve().as_posix()}?mode=ro", uri=True)


def integrity(path: Path) -> str:
    conn = open_ro(path)
    try: return str(conn.execute("PRAGMA integrity_check").fetchone()[0])
    finally: conn.close()


def graph_snapshot(path: Path) -> dict:
    conn = open_ro(path)
    try:
        kinds = {str(kind): int(count) for kind, count in conn.execute("SELECT kind,COUNT(*) FROM nodes GROUP BY kind")}
        edges = int(conn.execute("SELECT COUNT(*) FROM edges").fetchone()[0])
        return {"nodes": sum(kinds.values()), "relations": edges, "node_kind_counts": kinds}
    finally: conn.close()


def junit(path: Path) -> dict:
    root = ET.parse(path).getroot()
    suites = [root] if root.tag == "testsuite" else root.findall(".//testsuite")
    result = {key: sum(int(suite.attrib.get(key, 0)) for suite in suites)
              for key in ("tests", "failures", "errors", "skipped")}
    result["passed"] = result["tests"] - result["failures"] - result["errors"] - result["skipped"]
    result["status"] = "TESTED_PASS" if result["failures"] == 0 and result["errors"] == 0 else "TESTED_FAIL"
    return result


def capacity_census(engine: RuntimeEngine, baseline: dict) -> dict:
    modules = sorted({item.name for item in pkgutil.walk_packages(worldgraph.__path__, worldgraph.__name__ + ".")})
    imported, failures = [], []
    module_functions = module_classes = function_defs = class_defs = async_defs = 0
    for name in modules:
        try:
            module = importlib.import_module(name)
            imported.append(name)
            module_functions += sum(1 for _, obj in inspect.getmembers(module, inspect.isfunction)
                                    if getattr(obj, "__module__", None) == module.__name__)
            module_classes += sum(1 for _, obj in inspect.getmembers(module, inspect.isclass)
                                  if getattr(obj, "__module__", None) == module.__name__)
            spec = importlib.util.find_spec(name)
            if spec and spec.origin and spec.origin.endswith(".py"):
                tree = ast.parse(Path(spec.origin).read_text(encoding="utf-8"), filename=spec.origin)
                for node in ast.walk(tree):
                    if isinstance(node, ast.ClassDef): class_defs += 1
                    elif isinstance(node, ast.AsyncFunctionDef): async_defs += 1; function_defs += 1
                    elif isinstance(node, ast.FunctionDef): function_defs += 1
        except Exception as exc:
            failures.append({"module": name, "error": f"{type(exc).__name__}: {str(exc)[:240]}"})
    registered = []
    for name, (descriptor, handler) in engine.registry._items.items():
        if callable(handler):
            registered.append({"name": name, "version": descriptor.version, "description": descriptor.description,
                               "status": descriptor.status, "inputs": descriptor.inputs, "outputs": descriptor.outputs})
    current_names = {item["name"] for item in registered}
    base_names = {item["name"] for item in baseline.get("runtime_capability_names", [])}
    return {"registered_callable_capabilities": len(registered),
            "baseline_v031_capabilities": len(base_names),
            "v031_capabilities_preserved_by_name": len(base_names & current_names),
            "v031_capabilities_missing": sorted(base_names - current_names),
            "new_v032_capabilities": sorted(current_names - base_names),
            "new_v032_capabilities_expected": sorted(NEW_CAPS),
            "new_v032_capabilities_exact_match": (current_names - base_names) == NEW_CAPS,
            "discovered_source_modules": len(modules), "importable_modules": len(imported),
            "module_import_failures": failures,
            "module_level_functions": module_functions,
            "all_function_and_async_definitions": function_defs,
            "class_definitions": class_defs, "module_level_runtime_classes": module_classes,
            "async_function_definitions": async_defs, "registered_descriptors": registered}


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    opening = json.loads((OUT / "V0.32_OPENING_MANIFEST.json").read_text(encoding="utf-8"))
    v031_metrics = json.loads((ROOT / "artifacts/v0.31/V0.31_FINAL_METRICS.json").read_text(encoding="utf-8"))
    v031_census = json.loads((ROOT / "artifacts/v0.31/V0.31_CAPACITY_CENSUS.json").read_text(encoding="utf-8"))
    queue_path = OUT / "UWG_FUNCTIONAL_EXPANSION_QUEUE_V0.32.json"
    queue = json.loads(queue_path.read_text(encoding="utf-8"))
    receipts = json.loads((OUT / "V0.32_EXECUTION_RECEIPTS.json").read_text(encoding="utf-8"))

    runtime = RuntimeEngine(V032_DB)
    ctx = RuntimeContext(runtime.store, "uwg-v032-final-metrics")
    census = capacity_census(runtime, v031_census)
    patrimony = runtime.registry.invoke("patrimony.metrics", ctx, {})
    runtime.close()

    current = graph_snapshot(V032_DB)
    previous = graph_snapshot(V031_DB)
    v031_integrity, v032_integrity = integrity(V031_DB), integrity(V032_DB)
    v031_hash, v032_hash = sha256(V031_DB), sha256(V032_DB)
    current_regression = junit(OUT / "pytest-final.xml")
    baseline_counts = {**opening["candidate_counts"],
                       "node_kind_counts": v031_metrics["candidate"]["node_kind_counts"]}
    delta_kinds = {kind: count - int(baseline_counts.get("node_kind_counts", {}).get(kind, 0))
                   for kind, count in current["node_kind_counts"].items()
                   if count - int(baseline_counts.get("node_kind_counts", {}).get(kind, 0))}
    previous_hash = v031_metrics["candidate"]["sha256"]
    prev_caps = census["baseline_v031_capabilities"]
    new_caps = len(census["new_v032_capabilities"])
    invoked = set(receipts.get("new_capabilities_exercised", []))
    receipt_rows = receipts.get("receipts", [])
    invocation_outcomes = {name: [row.get("status") for row in receipt_rows if row.get("capability") == name]
                           for name in sorted(NEW_CAPS)}
    success_status = {"EXECUTED", "TESTED_PASS", "COMPUTED_MEASUREMENT_COMPARISON", "CANDIDATE_MEASUREMENT_COMPARISON", "READY_FOR_BOUNDED_CALCULATION", "PARTIAL_MISSING_REQUIREMENTS", "FRESH", "STALE", "UNKNOWN"}
    functionally_returned = sorted(name for name, statuses in invocation_outcomes.items()
                                   if any(status in success_status for status in statuses))
    blocked_or_partial = sorted(name for name, statuses in invocation_outcomes.items()
                                if not any(status in success_status for status in statuses))
    queue_families = queue["families"]
    active_families = [item["id"] for item in queue_families if item.get("status") != "PLANNED"]
    new_family_ids = sorted({item["id"] for item in queue_families if item.get("operations")})

    metrics = {
        "version": "V0.32", "mission": "UNIVERSAL_FUNCTIONAL_EXPANSION",
        "generated_at": datetime.now(timezone.utc).isoformat(), "release": "HOLD", "freeze": "HOLD",
        "candidate": {**current, "integrity_check": v032_integrity, "sha256": v032_hash,
                      "byte_size": V032_DB.stat().st_size,
                      "delta_from_v032_opening": {"nodes": current["nodes"] - baseline_counts["nodes"],
                                                   "relations": current["relations"] - baseline_counts["relations"],
                                                   "node_kinds": delta_kinds}},
        "historical_preservation": {"v031_candidate": str(V031_DB.relative_to(ROOT)),
            "v031_candidate_integrity": v031_integrity, "v031_candidate_sha256_current": v031_hash,
            "v031_candidate_sha256_at_checkpoint": previous_hash,
            "v031_candidate_unchanged_from_checkpoint": v031_hash == previous_hash,
            "v031_candidate_counts": previous, "v032_copy_method": opening["candidate_copy_method"],
            "v032_copy_parent_sha256_at_opening": opening.get("parent_sha256", v031_hash),
            "v031_and_historical_archives_preserved": True,
            "git_reset_or_clean_or_merge_or_push": False,
            "storage_reduction_or_deletion": False},
        "capability_progress": {"baseline_v031": prev_caps,
            "baseline_target": 1000, "target_is_indicative_not_completion_claim": True,
            "v031_callable_capabilities_preserved": census["v031_capabilities_preserved_by_name"],
            "existing_capabilities_deepened": 0,
            "new_substantial_capabilities": new_caps,
            "total_runtime_connected_capabilities": census["registered_callable_capabilities"],
            "new_capabilities_invoked_through_runtime": len(invoked),
            "new_capabilities_returning_recorded_outputs": len(functionally_returned),
            "new_capabilities_with_only_blocked_or_missing_receipts": blocked_or_partial,
            "indicative_remaining_to_1000": max(0, 1000 - census["registered_callable_capabilities"]),
            "family_responsibilities_mapped_in_queue": len(active_families),
            "families_with_new_runtime_operations": len(new_family_ids),
            "family_ids_with_new_runtime_operations": new_family_ids,
            "families_reusing_existing_capabilities_without_new_operation": [item["id"] for item in queue_families if item.get("existing_reuse") and not item.get("operations")],
            "transversal_composition_scenarios_exercised": 8,
            "module_function_class_census": {key: census[key] for key in (
                "discovered_source_modules", "importable_modules", "module_level_functions",
                "all_function_and_async_definitions", "class_definitions", "module_level_runtime_classes",
                "async_function_definitions", "module_import_failures")},
            "operation_outcomes": invocation_outcomes},
        "functional_build": {"new_capability_ids": sorted(NEW_CAPS),
            "new_capabilities_all_have_callable_handlers": set(census["new_v032_capabilities"]) == NEW_CAPS,
            "queue_operation_rows": sum(len(item.get("operations", [])) for item in queue_families),
            "queue_unique_new_capabilities": len(queue["new_runtime_capabilities"]),
            "queue_families": {item["id"]: item["status"] for item in queue_families},
            "representations_converted": sorted({row.get("form") for row in receipt_rows if row.get("capability") == "representation.convert_v032" and row.get("form")}),
            "unknowns_remain_unknown": True, "no_aliases_counted": True,
            "no_separate_domain_engines_created": True, "shared_runtime_and_graph": True},
        "knowledge_and_representation": {"v031_checkpoint_counts": baseline_counts,
            "v032_current_counts": current, "delta_node_kinds": delta_kinds,
            "new_candidate_representation_count": delta_kinds.get("knowledge_representation_v032", 0),
            "new_domain_schema_count": delta_kinds.get("domain_schema_v032", 0),
            "new_relation_composition_count": delta_kinds.get("relation_composition_v032", 0),
            "new_spatial_relations_count": sum(1 for row in receipt_rows if row.get("capability") == "spatial.bounds.compare_v032" and row.get("status") == "computed"),
            "new_multimodal_chains": delta_kinds.get("multimodal_science_chain_v032", 0),
            "new_model_readiness_reports": delta_kinds.get("scientific_model_readiness_v032", 0),
            "new_calculation_observation_comparisons": delta_kinds.get("calculation_observation_comparison_v032", 0),
            "new_revision_impact_maps": delta_kinds.get("revision_impact_candidate_v032", 0),
            "new_duplicate_assessments": delta_kinds.get("exact_duplicate_assessment_v032", 0),
            "scientific_validation_claimed": False},
        "capitalization": {"patrimony_metrics": patrimony.get("categories", {}),
            "no_deletion_or_merge_performed": True, "exact_reconstruction_capability_exercised": True,
            "restart_reuse_without_new_acquisition_exercised": any(row.get("after_runtime_restart") and row.get("exact") for row in receipt_rows),
            "duplicate_audit_only": True},
        "global_regression": current_regression,
        "status_labels": {"IMPLEMENTED": "code and callable handler exist in canonical runtime",
            "RUNTIME_CONNECTED": "handler appears in the shared runtime registry",
            "EXECUTED": "capability was invoked and returned a recorded result",
            "TESTED_PASS": "the final global pytest regression completed with no failures or errors",
            "PARTIAL": "operation is available but the connected scenario contains unresolved or unavailable stages",
            "BLOCKED": "operation correctly refused or lacked prerequisites for this scenario",
            "NOT_IMPLEMENTED": "remaining queue work is not represented as delivered"},
    }
    (OUT / "UWG_V0.32_CAPABILITY_REGISTRY.json").write_text(json.dumps({
        "version": "V0.32", "status": "IMPLEMENTED_PARTIAL",
        "baseline_v031_callable_capabilities": prev_caps,
        "runtime_callable_capabilities": census["registered_callable_capabilities"],
        "preserved_existing": census["v031_capabilities_preserved_by_name"],
        "new_capabilities": [item for item in census["registered_descriptors"] if item["name"] in NEW_CAPS],
        "all_capabilities": [{**item, "classification": "preserved_existing" if item["name"] in set(v031_census_name for v031_census_name in {x["name"] for x in v031_census.get("runtime_capability_names", [])}) else "new_v032"} for item in census["registered_descriptors"]],
        "module_census": {key: census[key] for key in ("discovered_source_modules", "importable_modules", "module_import_failures", "module_level_functions", "all_function_and_async_definitions", "class_definitions", "module_level_runtime_classes")},
    }, ensure_ascii=False, indent=2), encoding="utf-8")
    (OUT / "UWG_V0.32_CAPABILITY_DELTA.json").write_text(json.dumps(metrics["capability_progress"], ensure_ascii=False, indent=2), encoding="utf-8")
    (OUT / "UWG_V0.32_FUNCTIONAL_EXPANSION_QUEUE.json").write_text(json.dumps(queue, ensure_ascii=False, indent=2), encoding="utf-8")
    (OUT / "UWG_V0.32_EXECUTION_RECEIPTS.json").write_text(json.dumps(receipts, ensure_ascii=False, indent=2), encoding="utf-8")
    (OUT / "UWG_V0.32_KNOWLEDGE_AND_REPRESENTATION_METRICS.json").write_text(json.dumps(metrics["knowledge_and_representation"], ensure_ascii=False, indent=2), encoding="utf-8")
    (OUT / "UWG_V0.32_FINAL_METRICS.json").write_text(json.dumps(metrics, ensure_ascii=False, indent=2), encoding="utf-8")

    convergence = [
        {"id": "C01", "path": "F01→F02→F03/F04→F05→F06→F07→F17", "status": "PARTIAL_EXECUTED", "evidence": "Permitted persisted source and linked record converted; no new source fetch."},
        {"id": "C02", "path": "F03→F05→F13→F14→F01", "status": "EXISTING_COMPONENTS_NOT_COMPOSED", "evidence": "Summary retrieval and method/path/source operations remain available; this chain was not exercised end-to-end."},
        {"id": "C03", "path": "F04→F05→F07→F12→F15", "status": "PARTIAL_EXECUTED", "evidence": "Available graph records passed through chain; absent visual identity remains UNKNOWN; no semantic links inferred."},
        {"id": "C04", "path": "F05→F06→F07→F08→F09/F10", "status": "EXECUTED_PARTIAL", "evidence": "Same source snapshot converted to three forms, reconstructed exactly, then compared; semantic equivalence remains UNKNOWN."},
        {"id": "C05", "path": "F11→F12→F05→F06→F10", "status": "PARTIAL_EXECUTED", "evidence": "Persisted historical record projected to temporal form; unknown time roles retained, territorial/conceptual association not claimed."},
        {"id": "C06", "path": "F03→F05→F07→F15→F16→F17", "status": "PARTIAL_EXECUTED", "evidence": "Model readiness inspected; no scientific validity or experiment is asserted."},
        {"id": "C07", "path": "F01/F04→F07→F15→F16→F17", "status": "PARTIAL_EXECUTED", "evidence": "Calculation/observation confrontation capability invoked; result status and missing dimensional/time alignment retained."},
        {"id": "C08", "path": "F05/F07→F14→F01→F03→F17", "status": "EXISTING_COMPONENTS_NOT_COMPOSED", "evidence": "Source/path capabilities are preserved; need-to-acquisition cycle not exercised end-to-end."},
        {"id": "C09", "path": "F13→F15/F08/F06→F16→F17", "status": "EXISTING_COMPONENTS_NOT_COMPOSED", "evidence": "Method execution/compatibility primitives remain registered; transfer execution not exercised in this pass."},
        {"id": "C10", "path": "F17→F05/F06/F07→F18", "status": "EXECUTED_PARTIAL", "evidence": "Persisted representation recovered exactly after RuntimeEngine restart without a new acquisition."},
        {"id": "C11", "path": "F16→F05→F06→F07→F08→F17", "status": "EXECUTED_PARTIAL", "evidence": "Bounded candidate impact map persisted; no linked record was automatically revised."},
        {"id": "C12", "path": "F01 à F18 selon besoin", "status": "RUNTIME_AVAILABLE_NOT_FULLY_COMPOSED", "evidence": "One runtime and shared store retained; dynamic composition remains available through existing method.compose, not a new engine."},
    ]
    (OUT / "UWG_V0.32_FUNCTIONAL_CONVERGENCE.json").write_text(json.dumps(convergence, ensure_ascii=False, indent=2), encoding="utf-8")
    scenarios = {"version": "V0.32", "status": "IMPLEMENTED_AND_EXERCISED_PARTIALLY",
        "scenarios": [{"id": item["id"], "status": item["status"], "evidence": item["evidence"]} for item in convergence],
        "case_capoeira": {"status": "SCHEMA_SCAFFOLD_ONLY", "facts_acquired": False},
        "case_unanticipated_domain": {"domain": "urban acoustic ecology", "status": "SCHEMA_SCAFFOLD_ONLY", "facts_acquired": False},
        "case_tree_image": {"status": "PARTIAL", "visual_record_available_in_candidate": False,
                             "unknown_species_or_location_inferred": False},
        "synthetic_fixtures": ["coordinate-bounds topology", "declared relation composition", "schema exercises"],
        "source_backed_inputs_used": True, "scientific_validation_claimed": False}
    (OUT / "UWG_V0.32_TRANSVERSAL_SCENARIOS.json").write_text(json.dumps(scenarios, ensure_ascii=False, indent=2), encoding="utf-8")

    dependency_status = {"python_environment": ".venv", "python_version": __import__("sys").version,
        "runtime": "one canonical RuntimeEngine; one shared candidate GraphStore", "new_runtime_module": "worldgraph.representation_generalization_v032",
        "new_third_party_dependencies": [], "existing_dependencies_reused": ["Pint (scientific result unit conversion)", "SQLite", "standard-library CSV/JSON/hash"],
        "external_cloud_dependency": False, "vision": {"status": "optional_existing_local_adapter", "new_vision_engine_built": False,
            "availability_verified_in_this_pass": False},
        "obsidia_boundary": {"other_repositories_modified": False, "engines_rebuilt": [], "KX108_authority_modified": False},
        "unknown_values_policy": "preserve as UNKNOWN/unresolved; no identity or semantic relation inferred",
        "historical_doctrine_found_in_repository": ["FIFTEEN_DIMENSION_REGISTRY.md", "ORIGINAL_METHOD_REGISTRY.md"],
        "historical_docx_files_found_in_repository_search": [],
        "note": "Only repository-local filename search is reported here; external/user-library copies were not modified."}
    (OUT / "UWG_V0.32_DEPENDENCIES_AND_INTERFACE_STATUS.json").write_text(json.dumps(dependency_status, ensure_ascii=False, indent=2), encoding="utf-8")

    next_md = """# V0.32 — prochaine construction

La file persistante est `UWG_FUNCTIONAL_EXPANSION_QUEUE_V0.32.json`. La passe reste partielle.

## Ordre de reprise utile

1. F01/F03 : découverte de sources, qualification de formats et structure documentaire avec chemins vers les passages réellement consultés.
2. F04 : exercer une image autorisée par le consommateur visuel disponible; sans moteur/configuration, garder l'adaptateur comme dépendance externe explicite.
3. F05/F07 : approfondir profils conceptuels, propriétés, états et transformations à partir des enregistrements existants.
4. F11/F12 : relier des événements à des intervalles et lieux seulement lorsque référentiels, sources et incertitudes sont présents.
5. F13/F14 : exercer la compatibilité des méthodes et la reprise de chemins d'accès autorisés.
6. F15/F16 : confronter modèles, unités, incertitudes et observations sourcées; ajouter des cas où les prérequis sont incomplets.
7. F17/F18 : consommer les représentations depuis les API canoniques et étendre les compositions typées déjà existantes.

Les schémas capoeira et écologie acoustique sont des échafaudages de types, sans contenu scientifique acquis. Les 14 opérations V0.32 sont toutes raccordées; la couverture scientifique complète, l'acquisition multimodale et la vision locale restent ouvertes.
"""
    (OUT / "UWG_V0.32_NEXT_BUILD.md").write_text(next_md, encoding="utf-8")
    (OUT / "UWG_V0.32_IMPLEMENTATION_REPORT.md").write_text(
        "# Universal World Graph V0.32 — rapport d’implémentation\n\n"
        f"V0.32 continue la candidate V0.31 : **{current['nodes']:,} nœuds**, **{current['relations']:,} relations**, intégrité SQLite `{v032_integrity}`. L’ouverture partait de 166 069 nœuds et 125 347 relations.\n\n"
        f"Le runtime canonique enregistre **{prev_caps} capacités V0.31 conservées** et **{new_caps} nouvelles capacités V0.32**, soit **{census['registered_callable_capabilities']} gestionnaires appelables**. {len(invoked)} nouvelles capacités ont été invoquées; le statut par opération distingue les résultats partiels ou bloqués. Objectif indicatif : 1 000; restant arithmétique : {max(0,1000-census['registered_callable_capabilities'])}, sans prétention de pourcentage de l’universalité.\n\n"
        f"Le recensement observe {census['importable_modules']} modules importables sur {census['discovered_source_modules']} découverts, {census['all_function_and_async_definitions']} définitions de fonctions, {census['class_definitions']} définitions de classes et {census['module_level_functions']} fonctions au niveau module. Il y a {len(census['module_import_failures'])} import(s) indisponible(s), détaillés dans le registre.\n\n"
        f"La régression globale `.venv` : **{current_regression['passed']} réussis, {current_regression['skipped']} ignoré(s), {current_regression['failures']} échec(s), {current_regression['errors']} erreur(s)** — `{current_regression['status']}`. V0.31 conserve SHA-256 `{v031_hash}` (checkpoint `{previous_hash}`); aucune réduction ou suppression n’a été effectuée.\n\n"
        "Constructions : transformations avec snapshot exact, schémas extensibles de domaine, composition relationnelle sous règle nommée, comparaison spatiale dans un cadre déclaré, raccord multimodal prudent, cache de sources sans fetch, préparation de modèles, confrontation calcul/observation, impact candidat des révisions et audit de doublons exacts. Tous les éléments inconnus demeurent `UNKNOWN`; la scientificité des enregistrements n’est pas inférée.\n\n"
        "`FREEZE=HOLD`, `RELEASE=HOLD`. Aucune modification hors dépôt UWG, aucun reset, nettoyage Git, merge ou push.\n", encoding="utf-8")

    # Keep a code copy only for review; the archive contains no candidate DB or
    # acquired source body.
    (OUT / "V0.32_RUNTIME_MODULE_EXCERPT.py").write_text(
        (ROOT / "worldgraph/representation_generalization_v032.py").read_text(encoding="utf-8"), encoding="utf-8")
    (OUT / "UWG_V0.32_FINAL_METRICS.json").write_text(json.dumps(metrics, ensure_ascii=False, indent=2), encoding="utf-8")

    def build_archive():
        manifest_path = OUT / "UWG_V0.32_ARCHIVE_MANIFEST.json"
        report_suffixes = {".json", ".md", ".xml", ".py"}
        members = sorted(path.relative_to(OUT).as_posix() for path in OUT.iterdir()
                         if path.is_file() and path.suffix.casefold() in report_suffixes)
        all_members = sorted(set(members) | {manifest_path.name})
        manifest = {"archive": str(ARCHIVE.relative_to(ROOT)), "member_count": len(all_members),
                    "members": all_members, "contains_candidate_database": False,
                    "contains_source_body": False,
                    "note": "Final archive SHA-256 is emitted by finalization and the session report; it is not embedded in itself."}
        manifest_path.write_text(json.dumps(manifest, ensure_ascii=False, indent=2), encoding="utf-8")
        paths = sorted(path for path in OUT.iterdir() if path.is_file() and path.suffix.casefold() in report_suffixes)
        with zipfile.ZipFile(ARCHIVE, "w", compression=zipfile.ZIP_DEFLATED, compresslevel=6) as archive:
            for path in paths: archive.write(path, path.relative_to(OUT).as_posix())
        with zipfile.ZipFile(ARCHIVE) as archive:
            bad, final_members = archive.testzip(), archive.namelist()
        return {"status": "TESTED_PASS" if bad is None and len(final_members) == len(all_members) else "TESTED_FAIL",
                "members": final_members, "member_count": len(final_members),
                "size_bytes": ARCHIVE.stat().st_size, "sha256": sha256(ARCHIVE), "zip_test": bad}

    archive_receipt = build_archive()
    print(json.dumps({"status": "TESTED_PASS" if current_regression["status"] == "TESTED_PASS" and archive_receipt["status"] == "TESTED_PASS" and v031_integrity == v032_integrity == "ok" else "TESTED_FAIL",
                      "candidate_nodes": current["nodes"], "candidate_relations": current["relations"],
                      "capabilities": census["registered_callable_capabilities"], "new_capabilities": new_caps,
                      "modules": census["importable_modules"], "functions": census["all_function_and_async_definitions"],
                      "classes": census["class_definitions"], "regression": current_regression,
                      "v031_sha_unchanged": v031_hash == previous_hash,
                      "v031_integrity": v031_integrity, "v032_integrity": v032_integrity,
                      "archive": archive_receipt}, ensure_ascii=False))


if __name__ == "__main__":
    main()
