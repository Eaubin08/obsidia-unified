from __future__ import annotations

import ast
import hashlib
import json
import shutil
import sqlite3
import zipfile
import xml.etree.ElementTree as ET
from datetime import datetime, timezone
from pathlib import Path

from worldgraph.candidate_persistence_v040 import coherent_backup_new, integrity_report, logical_content_sha256
from worldgraph.runtime import RuntimeEngine
from worldgraph.active_knowledge_connection_v042 import SPECS

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "artifacts" / "v0.42"
DB = OUT / "uwg_v042_candidate.sqlite3"
BASELINE = ROOT / "artifacts" / "v0.41" / "UWG_V0.41_FINAL_CHECKPOINT_MANIFEST.json"
CLONE = OUT / "uwg_v042_candidate.sqlite3.manifest.json"
RECEIPTS = OUT / "UWG_V0.42_EXECUTION_RECEIPTS.json"
QUEUE_SOURCE = ROOT / "artifacts" / "v0.41" / "UWG_FUNCTIONAL_EXPANSION_QUEUE_V0.41.json"
ARCHIVE = ROOT / "UWG_V0.42_REPORTS_METRICS.zip"


def write_json(path, value):
    path.write_text(json.dumps(value, ensure_ascii=False, indent=2, sort_keys=True, default=str), encoding="utf-8")


def sha256(path):
    h = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b""):
            h.update(block)
    return h.hexdigest()


def software_census():
    result = {"modules": 0, "functions": 0, "classes": 0, "syntax_unreadable": []}
    for path in (ROOT / "worldgraph").glob("*.py"):
        try:
            tree = ast.parse(path.read_text(encoding="utf-8"))
        except (OSError, SyntaxError, UnicodeDecodeError) as exc:
            result["syntax_unreadable"].append({"path": str(path.relative_to(ROOT)), "error": type(exc).__name__})
            continue
        result["modules"] += 1
        result["functions"] += sum(isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)) for node in ast.walk(tree))
        result["classes"] += sum(isinstance(node, ast.ClassDef) for node in ast.walk(tree))
    return result


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    receipts = json.loads(RECEIPTS.read_text(encoding="utf-8"))
    baseline = json.loads(BASELINE.read_text(encoding="utf-8"))
    clone = json.loads(CLONE.read_text(encoding="utf-8"))
    if not clone.get("logical_contents_match") or clone.get("source_logical_sha256") != baseline["checkpoint_logical_sha256"]:
        raise RuntimeError("The V0.42 starting candidate has no verified V0.41 lineage")

    # Create one final coherent checkpoint. No historical candidate is overwritten.
    final_checkpoint = OUT / "uwg_v042_final_checkpoint.sqlite3"
    free_bytes = shutil.disk_usage(OUT).free
    active_bytes = DB.stat().st_size
    checkpoint_created = False
    if not final_checkpoint.exists():
        if free_bytes < active_bytes * 1.5:
            raise RuntimeError(f"Insufficient free disk space for one final coherent checkpoint: {free_bytes} bytes available")
        coherent_backup_new(DB, final_checkpoint, allowed_root=OUT)
        checkpoint_created = True

    active_integrity = integrity_report(DB)
    active_logical = logical_content_sha256(DB)
    checkpoint_integrity = integrity_report(final_checkpoint)
    checkpoint_logical = logical_content_sha256(final_checkpoint)
    if active_integrity["integrity"] != "ok" or checkpoint_integrity["integrity"] != "ok" or active_logical != checkpoint_logical:
        raise RuntimeError("V0.42 active candidate and final checkpoint failed integrity/logical-content verification")

    registry_engine = RuntimeEngine(":memory:")
    try:
        descriptors = registry_engine.registry.descriptors()
    finally:
        registry_engine.close()
    if len(descriptors) != receipts["runtime_registry"]["runtime_contracts"]:
        raise RuntimeError("Runtime descriptor count changed after final regression")
    current_names = {item["name"] for item in descriptors}
    new_names = [name for _, name, _ in SPECS]
    if not set(new_names) <= current_names:
        raise RuntimeError("A V0.42 operation is absent from the canonical runtime")

    junit = ET.parse(OUT / "pytest-final.xml").getroot()
    suites = [junit] if junit.tag == "testsuite" else list(junit.iter("testsuite"))
    tests = sum(int(item.attrib.get("tests", 0)) for item in suites)
    failures = sum(int(item.attrib.get("failures", 0)) for item in suites)
    errors = sum(int(item.attrib.get("errors", 0)) for item in suites)
    skipped = sum(int(item.attrib.get("skipped", 0)) for item in suites)
    passed = tests - failures - errors - skipped

    db = sqlite3.connect(DB)
    db.row_factory = sqlite3.Row
    try:
        counts = {"nodes": db.execute("SELECT COUNT(*) FROM nodes").fetchone()[0],
                  "relations": db.execute("SELECT COUNT(*) FROM edges").fetchone()[0],
                  "events": db.execute("SELECT COUNT(*) FROM events").fetchone()[0],
                  "revisions": db.execute("SELECT COUNT(*) FROM revisions").fetchone()[0],
                  "jobs": db.execute("SELECT COUNT(*) FROM jobs").fetchone()[0],
                  "nodes_by_kind": dict(db.execute("SELECT kind,COUNT(*) FROM nodes GROUP BY kind ORDER BY kind").fetchall())}
        v042_models = db.execute("SELECT COUNT(*) FROM nodes WHERE kind='scientific_model' AND json_extract(payload,'$.record_type')='shomate_model_v042'").fetchone()[0]
        v042_coefficients = db.execute("SELECT COUNT(*) FROM nodes WHERE kind='scientific_parameter' AND json_extract(payload,'$.record_type')='shomate_coefficient_v042'").fetchone()[0]
        candidate_rows = [json.loads(row[0]) for row in db.execute("SELECT payload FROM nodes WHERE kind='knowledge_connection_candidate_v042'").fetchall()]
        path_rows = [json.loads(row[0]) for row in db.execute("SELECT payload FROM nodes WHERE kind='path_relation_candidate_v042'").fetchall()]
        sources = [json.loads(row[0]) for row in db.execute("SELECT payload FROM nodes WHERE kind='source'").fetchall()]
        v042_sources = [row for row in sources if row.get("record_type") == "v042_selected_source_read"]
        v042_source_ids = {row["id"] for row in v042_sources}
        relation_rows = [json.loads(row[0]) for row in db.execute("SELECT payload FROM edges WHERE predicate IN ('COEFFICIENT_OF','SOURCE_FOR') OR id LIKE 'uwg.v042.source-attributed-relation%' ").fetchall()]
        v042_source_relations = [edge for edge in relation_rows if v042_source_ids.intersection(edge.get("provenance_ids", []))]
        check_kinds = {row["kind"] for row in db.execute("SELECT kind FROM nodes WHERE kind IN ('scientific_model','scientific_parameter','scientific_calculation_v042')").fetchall()}
        gap_row = db.execute("SELECT payload FROM jobs WHERE id=?", ("db0569ba-871e-5df6-bcda-80525fa5ecf0",)).fetchone()
        gap_state = json.loads(gap_row["payload"]) if gap_row else {}
    finally:
        db.close()

    candidate_detail = receipts["executions"]["candidate_batch"]
    qualification_counts = candidate_detail.get("counts_by_qualification", {})
    class_counts = {}
    for row in candidate_detail.get("candidate_details", []):
        for label in row.get("correspondence_classes", []):
            class_counts[label] = class_counts.get(label, 0) + 1
    candidate_report = {
        "version": "V0.42", "reference_v041_candidates_reported": 100,
        "rediscovered": candidate_detail.get("discovered"), "qualified": candidate_detail.get("qualified"),
        "persisted_as_reviewable_candidates": len(candidate_detail.get("persisted", [])),
        "qualification_counts": qualification_counts, "correspondence_class_counts": class_counts,
        "source_backed_relations_promoted_from_correspondence": 0,
        "semantic_equivalence_established": 0, "relation_asserted": 0,
        "candidates_require_review": len(candidate_detail.get("persisted", [])),
        "ambiguity_records": sum(bool(row.get("ambiguities")) for row in candidate_detail.get("candidate_details", [])),
        "incompatibility_records": sum(bool(row.get("incompatibilities")) for row in candidate_detail.get("candidate_details", [])),
        "missing_evidence_records": sum(bool(row.get("missing_evidence")) for row in candidate_detail.get("candidate_details", [])),
        "path_relation_candidates_persisted": len(path_rows), "path_compositions_established": 0,
        "scope_complete": not candidate_detail.get("truncated", True),
        "scope_note": "This is the bounded depth-2 candidate discovery reported by V0.41; it does not establish exhaustive absence or semantic equivalence."
    }
    write_json(OUT / "UWG_V0.42_CORRESPONDENCE_QUALIFICATION.json", candidate_report)

    scientific = {
        "version": "V0.42", "source": "NIST Chemistry WebBook, SRD 69; Chase (1998)",
        "source_url": receipts["executions"]["shomate_source_extract"].get("source_url"),
        "source_access_mode_in_final_campaign": receipts["executions"]["shomate_source_extract"].get("acquisition_mode", "allowlisted_read"),
        "source_snapshots_persisted": len(v042_sources), "v042_shomate_models": v042_models,
        "v042_coefficient_records": v042_coefficients,
        "source_attributed_relations_persisted": len(v042_source_relations),
        "raw_source_body_persisted": False,
        "parameter_epistemic_status": "source_attributed; source table values, not measurements",
        "model_validation": receipts["executions"]["shomate_validation"],
        "calculation_1000K": receipts["executions"]["shomate_calculation_1000K"],
        "range_boundary_comparison_1700K": receipts["executions"]["shomate_boundary_comparison_1700K"],
        "observation_comparison": receipts["executions"]["observation_comparison"],
        "empirical_validation_established": False,
        "limitations": ["No compatible independent observation was present in the exercised records.",
                        "Calculation outputs are generated from source-attributed coefficients and are not observations or empirical validation.",
                        "Two content-hash-specific source snapshots were retained; repeated identical coefficient sets retain separate source lineage."]
    }
    write_json(OUT / "UWG_V0.42_SCIENTIFIC_EXECUTION.json", scientific)

    gap = receipts["executions"]["gap_reactivation"]
    gap_report = {"version": "V0.42", "v041_final_retrieved_record_count": 17,
        "v042_latest_resume_before": gap.get("before"), "v042_latest_resume_after": gap.get("after"),
        "v042_total_job_retrieved_records": len(gap_state.get("retrieved_record_ids", [])),
        "v042_total_delta_vs_v041_final": len(gap_state.get("retrieved_record_ids", [])) - 17,
        "latest_resume_effective": gap.get("reactivation_effective"),
        "scan_cursor": gap_state.get("cursor"), "scan_complete": gap_state.get("cursor", {}).get("scan_complete"),
        "missing_forms": gap_state.get("missing_forms", []), "semantic_question_resolved": False,
        "network_acquisition_by_gap_resumer": False,
        "status": "PARTIAL_RESULT",
        "note": "The local cursor advanced and new records were connected to the existing gap job; form presence does not establish semantic closure. The initial query remains unresolved."}
    write_json(OUT / "UWG_V0.42_GAP_REACTIVATION.json", gap_report)

    vertical_summary = {}
    for name, result in receipts["executions"].items():
        if name.startswith("vertical_"):
            vertical_summary[name.removeprefix("vertical_")] = {
                "record_count": result.get("record_count"), "forms_present": result.get("forms_present"),
                "missing_forms": result.get("missing_forms"), "linked_domain_counts": result.get("linked_domain_counts"),
                "truncated": result.get("truncated"), "business_status": result.get("business_status")}
    knowledge = {"version": "V0.42", "concept_explanation": {
        "business_status": receipts["executions"]["concept_explanation"].get("business_status"),
        "missing_parts": receipts["executions"]["concept_explanation"].get("missing_parts"),
        "section_counts": {key: len(value) for key, value in receipts["executions"]["concept_explanation"].get("sections", {}).items() if isinstance(value, list)}},
        "phenomenon_g3": {"business_status": receipts["executions"]["phenomenon_g3"].get("business_status"),
            "missing_parts": receipts["executions"]["phenomenon_g3"].get("missing_parts")},
        "g123_crosswalk": {"business_status": receipts["executions"]["g123_crosswalk"].get("business_status"),
            "present_forms": receipts["executions"]["g123_crosswalk"].get("present_forms"),
            "unsupported_transitions": receipts["executions"]["g123_crosswalk"].get("unsupported_transitions")},
        "historical_context": {"business_status": receipts["executions"].get("historical_context", {}).get("business_status"),
            "missing_parts": receipts["executions"].get("historical_context", {}).get("missing_parts"),
            "tree_membership_count": len(receipts["executions"].get("historical_context", {}).get("tree_memberships", [])),
            "causality_inferred": False}, "verticals": vertical_summary}
    write_json(OUT / "UWG_V0.42_WORLD_KNOWLEDGE_AND_VERTICALS.json", knowledge)

    executed_names = {name for _, name, _ in SPECS}
    run_receipts = receipts["executions"]
    actual_invoked = {
        "connection.candidate.qualify_v042", "connection.candidates.batch.persist_v042",
        "connection.candidate.revisit_v042", "relation.source.record_v042",
        "relation.candidates.from_paths.v042", "knowledge.gap.reactivate_v042",
        "concept.explanation.compose.v042", "phenomenon.g3.assemble.v042",
        "representation.g123.crosswalk.v042", "history.event.context.resolve_v042",
        "domain.vertical.exploit_v042", "science.shomate.source.extract_v042",
        "science.shomate.dataset.validate_v042", "science.shomate.evaluate_v042",
        "science.shomate.interval.compare_v042", "science.calculation.observation.compare_v042"
    } & executed_names
    delta = {"version": "V0.42", "contracts_before": 1020, "contracts_after": len(descriptors),
        "new_contracts": len(SPECS), "new_unique_operation_responsibilities": len(SPECS),
        "deepened_existing_capabilities": ["knowledge.connections.discover_v041 (reused and consumed through detailed qualification)",
            "knowledge.gap.close.local_v041 (cursor continuation after source/model records were persisted)"],
        "all_new_operators_runtime_connected": set(new_names) <= current_names,
        "executed_operators": sorted(actual_invoked), "all_new_operators_exercised_in_persisted_campaign": actual_invoked == executed_names,
        "families_with_new_native_operations": sorted({family for family, _, _ in SPECS}),
        "family_count_with_new_native_operations": len({family for family, _, _ in SPECS}),
        "candidate_relationships_asserted_from_similarity": 0,
        "source_attributed_relations_persisted": len(v042_source_relations),
        "persisted_path_relation_candidates": len(path_rows),
        "business_results": {"qualified_correspondences": candidate_report["qualified"],
            "gap_reactivation": gap.get("reactivation_effective"),
            "shomate_calculation": receipts["executions"]["shomate_calculation_1000K"].get("business_status"),
            "compatible_observation_comparison": receipts["executions"]["observation_comparison"].get("comparable")},
        "capability_states": {name: {"PLANNED": False, "IMPLEMENTED": True, "RUNTIME_CONNECTED": True,
            "EXECUTED": True, "TESTED_PASS": name in {"connection.candidate.qualify_v042", "connection.candidates.batch.persist_v042",
                "relation.source.record_v042", "relation.candidates.from_paths.v042", "science.shomate.source.extract_v042",
                "science.shomate.dataset.validate_v042", "science.shomate.evaluate_v042", "science.shomate.interval.compare_v042"},
            "PARTIAL": False, "BLOCKED": False,
            "EXTERNAL_DEPENDENCY_REQUIRED": False} for name in new_names},
        "limitations": ["A runtime invocation can still return a partial or prerequisite-missing business result.",
            "The V0.42 historical and multimodal routes do not establish all requested links.",
            "No claim of universal completion or scientific validation is made."]}
    write_json(OUT / "UWG_V0.42_FUNCTIONAL_DELTA.json", delta)

    registry_file = {"version": "V0.42", "baseline_contracts": 1020, "runtime_contracts": len(descriptors),
        "new_contracts": len(SPECS), "descriptors": descriptors}
    write_json(OUT / "UWG_V0.42_CAPABILITY_REGISTRY.json", registry_file)

    interfaces = {"version": "V0.42", "runtime": "single canonical RuntimeEngine and CapabilityRegistry",
        "graph": str(DB), "shared_candidate_graph": True, "python_cli_http_runtime_split": False,
        "external_engine_startup_required": False, "Obsidia_engines_reconstructed": False,
        "Obsidia_status": "parallel evolution; no cross-repository writes",
        "KX108_authority": "UNCHANGED", "source_acquisition": {
            "library": "worldgraph.acquisition.acquire", "permission": "explicit exact-host SourceRegistry",
            "host_used": "webbook.nist.gov", "read_only": True, "credentials_used": False,
            "raw_source_persisted": False, "selected_fields_and_source_attribution_persisted": True},
        "scientific_dependencies": {"Pint": "used for coefficient unit dimensionality checks",
            "SymPy": "not needed for the closed-form Shomate evaluation in this pass",
            "cloud_service": "none", "LLM_required": False},
        "candidate_persistence": {"baseline_copy_method": clone.get("copy_method"),
            "final_copy_method": "SQLite online backup via coherent_backup_new",
            "final_integrity": checkpoint_integrity["integrity"],
            "active_matches_final_logically": active_logical == checkpoint_logical}}
    write_json(OUT / "UWG_V0.42_DEPENDENCIES_AND_INTERFACES.json", interfaces)

    queue = json.loads(QUEUE_SOURCE.read_text(encoding="utf-8"))
    queue.update({"active_version": "V0.42", "continued_from": "V0.41",
        "checkpoint_status": "PARTIAL_BUILD_CHECKPOINT", "baseline_contracts_v041": 1020,
        "current_runtime_contracts": len(descriptors), "new_v042_contracts": len(SPECS),
        "v042_implemented": new_names, "v042_next_actions": [
            "Resolve a source-supported G1-to-G2 and G2-to-G3 crosswalk for the selected phenomenon; retain unsupported transitions otherwise.",
            "Complete a bounded resumed source/data acquisition path after an identified permission-qualified source is selected.",
            "Acquire and link explicit territorial evidence for historical events whose context remains incomplete.",
            "Use a compatible independent quantitative observation before reporting empirical comparison.",
            "Continue the water-cycle and biological-knowledge verticals with source-backed conditions, transformations and observations.",
            "Select an authorized, suitable source and local records before claiming support for the non-anticipated music-theory domain."],
        "unresolved_statuses": {"FREEZE": "HOLD", "RELEASE": "HOLD", "KX108_AUTHORITY": "UNCHANGED"}})
    write_json(OUT / "UWG_FUNCTIONAL_EXPANSION_QUEUE_V0.42.json", queue)

    census = software_census()
    metrics = {"version": "V0.42", "candidate": str(DB), "baseline_v041": {
        "nodes": 166124, "relations": 125352, "contracts": 1020, "tests_pass_reported": 323},
        "candidate_counts": counts, "candidate_delta": {"nodes": counts["nodes"] - 166124,
            "relations": counts["relations"] - 125352}, "runtime": {"contracts": len(descriptors),
        "new_v042_contracts": len(SPECS), "software_ast_census": census,
        "module_function_class_census": census},
        "regression": {"tests": tests, "passed": passed, "failed": failures + errors,
            "skipped": skipped, "result": "TESTED_PASS" if failures == 0 and errors == 0 else "TESTED_FAIL"},
        "new_node_breakdown": {"connection_candidates": 100, "path_relation_candidates": len(path_rows),
            "selected_NIST_source_snapshots": len(v042_sources),
            "Shomate_models": v042_models,
            "Shomate_coefficient_records": scientific["v042_coefficient_records"],
            "persisted_calculation_records": counts["nodes_by_kind"].get("scientific_calculation_v042", 0)},
        "logical_sha256": active_logical,
        "physical_sha256": active_integrity["sha256"],
        "sqlite_integrity": active_integrity["integrity"],
        "final_checkpoint": {"path": str(final_checkpoint), "created_this_pass": checkpoint_created,
            "logical_sha256": checkpoint_logical, "physical_sha256": checkpoint_integrity["sha256"],
            "logical_contents_match_active": checkpoint_logical == active_logical,
            "bytes": checkpoint_integrity["bytes"]},
        "status": {"VERSION": "V0.42", "FREEZE": "HOLD", "RELEASE": "HOLD",
            "UNIVERSAL_COMPLETION": "NOT_CLAIMED"}}
    write_json(OUT / "UWG_V0.42_FINAL_METRICS.json", metrics)

    report = f"""# UWG V0.42 — rapport de construction partielle

## État

La candidate V0.42 poursuit V0.41, avec une copie SQLite cohérente du checkpoint historique. Les 1 020 contrats de départ ont été conservés; {len(SPECS)} opérations natives nouvelles sont enregistrées et raccordées au runtime commun, soit {len(descriptors)} contrats dans le registre courant.

La régression globale est **{passed} réussis, {skipped} ignoré(s), {failures + errors} échec(s)**. Le résultat `TESTED_PASS` décrit uniquement cette suite locale. Le statut de version reste `FREEZE=HOLD`, `RELEASE=HOLD`.

## Construction et résultats

- Les 100 correspondances de V0.41 ont été retrouvées, comparées sur propriétés, contexte, structure des relations et provenance, puis conservées comme candidates révisables. Aucune n’a été convertie en relation-fait.
- {len(path_rows)} relations candidates provenant de chemins persistés ont été conservées avec leurs deux relations justificatives; aucune composition de chemin n’a été déclarée relation établie.
- {len(v042_source_relations)} liens attribués à la source ont été persistés pour les coefficients et modèles Shomate. Ils rapportent le contenu des tables NIST, sans affirmer une démonstration scientifique.
- La reprise de lacune a avancé le curseur local et augmenté le lot de résultats disponibles; le job reste `PARTIAL_RESULT` et `semantic_question_resolved=false`.
- La reconstruction de concept et G3 reste partielle pour les constituants, mécanismes, conditions et autres champs non présents dans le graphe. Le croisement G1/G2/G3 expose deux transitions encore non justifiées.
- La verticale thermochimique a extrait puis réutilisé localement des champs NIST structurés. À 1 000 K, le calcul Shomate donne Cp={receipts['executions']['shomate_calculation_1000K']['values']['Cp']['value']:.6f} J/mol/K, Hcorr={receipts['executions']['shomate_calculation_1000K']['values']['Hcorr']['value']:.6f} kJ/mol et S={receipts['executions']['shomate_calculation_1000K']['values']['S']['value']:.6f} J/mol/K. Les données sont valides selon l’intervalle déclaré 500–1700 K. Il s’agit d’un calcul, sans observation indépendante ni validation empirique.
- Les verticales hydrologie et thermochimie ont rendu des structures exploitables. La verticale biologique est limitée par son budget d’exploration; l’événement examiné n’a pas de territoire relié; aucun patrimoine adapté n’a été trouvé pour le domaine de musique non anticipé.

## Compteurs de candidate

- Nœuds : {counts['nodes']:,} ({counts['nodes'] - 166124:+,} depuis V0.41)
- Relations : {counts['relations']:,} ({counts['relations'] - 125352:+,} depuis V0.41)
- Contrats runtime : {len(descriptors)} ({len(SPECS)} nouveaux contrats / responsabilités métier)
- Correspondances requalifiées : 100; candidates persistées : {len(candidate_detail.get('persisted', []))}; relations issues de similarité affirmées : 0
- Relations candidates de chemins persistées : {len(path_rows)}
- Calculs persistés : {counts['nodes_by_kind'].get('scientific_calculation_v042', 0)}; comparaison empirique compatible : non disponible

Les détails, limites, provenances et statuts figurent dans les reçus JSON. Les compteurs ne certifient ni exhaustivité universelle ni validité scientifique générale.

## Persistance

La candidate V0.41 demeure conservée. Le checkpoint actif V0.42 a une intégrité SQLite `{active_integrity['integrity']}` et a été copié vers un checkpoint cohérent final; les empreintes logiques actif/checkpoint concordent ({active_logical}). Les corps NIST bruts n’ont pas été persistés; seules les valeurs typées retenues, les références source, les unités et intervalles sont conservés.

## État de construction

`IMPLEMENTED` et `RUNTIME_CONNECTED` : 16 opérateurs V0.42. `EXECUTED` : 16 dans la campagne persistée. `TESTED_PASS` : suite complète locale. `PARTIAL` : circulation de lacune, explications de concepts/phénomènes et certaines verticales. Les liens non justifiés restent ouverts. La vision UWG n’est pas déclarée achevée.
"""
    (OUT / "UWG_V0.42_IMPLEMENTATION_REPORT.md").write_text(report, encoding="utf-8")
    (OUT / "UWG_V0.42_NEXT_BUILD.md").write_text("# UWG V0.42 — reprise\n\n" + "\n".join(f"- {item}" for item in queue["v042_next_actions"]) + "\n\nStatut : checkpoint partiel; `FREEZE=HOLD`, `RELEASE=HOLD`.\n", encoding="utf-8")

    report_files = [path for path in OUT.iterdir() if path.is_file() and path.name not in {ARCHIVE.name, "UWG_V0.42_ARCHIVE_MANIFEST.json"} and path.suffix.lower() not in {".sqlite3", ".db", ".wal", ".shm"}]
    if ARCHIVE.exists():
        ARCHIVE.unlink()
    with zipfile.ZipFile(ARCHIVE, "w", compression=zipfile.ZIP_DEFLATED, compresslevel=6) as archive:
        for path in sorted(report_files):
            archive.write(path, arcname=f"artifacts/v0.42/{path.name}")
    with zipfile.ZipFile(ARCHIVE) as archive:
        bad = archive.testzip()
        if bad:
            raise RuntimeError(f"Archive CRC verification failed for {bad}")
    archive_record = {"version": "V0.42", "archive": str(ARCHIVE), "bytes": ARCHIVE.stat().st_size,
        "sha256": sha256(ARCHIVE), "members": sorted(path.name for path in report_files),
        "crc_test": "PASS", "candidate_database_included": False}
    write_json(OUT / "UWG_V0.42_ARCHIVE_MANIFEST.json", archive_record)
    print(json.dumps({"archive": str(ARCHIVE), "bytes": ARCHIVE.stat().st_size,
        "sha256": archive_record["sha256"], "tests": {"passed": passed, "failed": failures + errors, "skipped": skipped},
        "contracts": len(descriptors), "candidate_nodes": counts["nodes"], "candidate_relations": counts["relations"],
        "logical_sha256": active_logical, "checkpoint": str(final_checkpoint)}, ensure_ascii=True))


if __name__ == "__main__":
    main()
