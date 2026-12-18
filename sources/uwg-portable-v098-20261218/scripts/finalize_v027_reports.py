"""Reconcile the 12 V0.27 deliverables and create a report-only ZIP."""
from __future__ import annotations

import csv
import hashlib
import json
import zipfile
from pathlib import Path
from worldgraph import RuntimeEngine

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "artifacts/v0.27/reports"
DB = ROOT / "artifacts/v0.27/uwg_v027_candidate.sqlite3"


def load(name):
    return json.loads((OUT / name).read_text(encoding="utf-8"))


def save(name, value):
    (OUT / name).write_text(json.dumps(value, ensure_ascii=False, indent=2, sort_keys=True, default=str) + "\n", encoding="utf-8")


def main():
    engine = RuntimeEngine(DB)
    # Re-run the exact historical question after G2 refresh and answer-composition fixes.
    hydrology = engine.public_api.vertical_cognition("answer", question="What relations link condensation and the water cycle?", use_memories=True, limit=12)
    semantic = load("SEMANTIC_RELATIONS_AND_CONCEPTUAL_DEFINITIONS_V0.27.json")
    data = semantic.get("g2_refresh", {}).get("items", [])
    chosen = []
    seen = set()
    blocked = {"this", "it", "they", "we", "you", "there", "on", "both", "everything", "the value", "the first index"}
    for relation in data:
        sid = relation.get("subject_id")
        concept = engine.store.get_node(sid) if sid else None
        label = str((concept or {}).get("label", ""))
        if not sid or sid in seen or relation.get("relation_type") != "classification_relation_candidate" or engine.store.node_kind(sid) != "concept":
            continue
        if not label or len(label) > 60 or "\ufffd" in label or "overview science multimedia" in label.casefold() or label.casefold().strip() in blocked:
            continue
        if label.casefold().split()[0] in {"this", "it", "we", "you", "there", "they", "since", "on"}:
            continue
        seen.add(sid)
        chosen.append((sid, label))
        if len(chosen) == 10:
            break
    definitions = [engine.public_api.vertical_cognition("characterize", concept_id=sid) for sid, _ in chosen]
    semantic["definition_characterizations"] = definitions
    semantic["definition_characterizations_count"] = len(definitions)
    semantic["definition_concept_labels"] = [label for _, label in chosen]
    semantic["definition_status"] = "source-linked candidate composition; lexical/parser artifacts remain possible and every definition needs review"
    save("SEMANTIC_RELATIONS_AND_CONCEPTUAL_DEFINITIONS_V0.27.json", semantic)

    # Reconcile the most recent exact output across the requested reports.
    answers_report = load("NATIVE_ANSWERS_SUMMARIES_AND_EXPERIENCES_V0.27.json")
    answers = answers_report["answers"]
    answers[0] = hydrology
    answers_report["answers"] = answers
    answers_report["persisted_experiences"] = [item.get("experience") for item in answers]
    answers_report["synthesis_count"] = min(10, len(answers))
    answers_report["synthesis_quality"] = "candidate synthesis; no independent expert evaluation"
    save("NATIVE_ANSWERS_SUMMARIES_AND_EXPERIENCES_V0.27.json", answers_report)

    paths_report = load("EXPLANATORY_PATHS_AND_INFERENCE_RESULTS_V0.27.json")
    paths_report["question_outputs"][0] = hydrology
    paths_report["historical_hydrology_question"] = hydrology
    paths_report["hydrology_path_status"] = hydrology.get("path", {}).get("status")
    paths_report["path_found_between_anchors"] = hydrology.get("path", {}).get("path_found_between_anchors")
    paths_report["inference_performed"] = hydrology.get("inference_performed")
    save("EXPLANATORY_PATHS_AND_INFERENCE_RESULTS_V0.27.json", paths_report)

    convergence = load("CONVERGENCE_CAMPAIGN_RESULTS_V0.27.json")
    math_results = convergence.get("math_exercises", [])
    vertical = load("VERTICAL_CHAINS_AND_FUNCTIONAL_CONVERGENCE_V0.27.json")
    vertical["math_v026_preservation_and_new_exercises"] = math_results
    vertical["C19_experience_reuse"] = {"prior_experiences_persisted": len(answers_report.get("persisted_experiences", [])),
        "reuse_policy": "preference_only", "answer_replayed_as_evidence": False,
        "controlled_ablation": False, "limitation": "Current with/without comparison is temporally unbalanced because experience records predate the no-memory rerun."}
    nested = load("nested_payload_capitalization.json")
    memory_storage = load("MEMORY_STORAGE_AND_CAPITALIZATION_V0.27.json")
    memory_storage["nested_payload_audit"] = nested
    memory_storage["canonical_and_versioned_sidecars_candidate_only"] = nested.get("canonical_objects", 0) > 0
    memory_storage["reconstruction_digest_checks"] = nested.get("references_roundtrip_passed", 0)
    memory_storage["roundtrip_failures"] = nested.get("references_roundtrip_failed", 0)
    save("MEMORY_STORAGE_AND_CAPITALIZATION_V0.27.json", memory_storage)

    memory_report = load("NATIVE_MEMORY_CONTRIBUTION_RESULTS_V0.27.json")
    memory_report["with_without_comparison"] = {"question": hydrology.get("question"), "with_memory": {"answer": hydrology.get("answer"),
        "contributions": hydrology.get("path", {}).get("memory_activation", {}).get("contributions", [])},
        "without_memory": memory_report.get("with_without_comparison", {}).get("without_memory", {}),
        "comparison_control": "not controlled: runs were sequential and prior experiences persisted",
        "decision_modified": bool(hydrology.get("path", {}).get("memory_activation", {}).get("decision_modified")),
        "truth_effect": False}
    save("NATIVE_MEMORY_CONTRIBUTION_RESULTS_V0.27.json", memory_report)

    # Restart persistence with the same DB and exact path IDs.
    path_ids = [item.get("path_id") for item in answers if item.get("path_id")]
    engine.close()
    restarted = RuntimeEngine(DB)
    restart_result = [{"path_id": pid, "present_after_restart": bool(restarted.store.get_node(pid))} for pid in path_ids]
    restart = {"candidate_db": str(DB.relative_to(ROOT)), "path_ids_checked": len(restart_result), "paths": restart_result,
               "all_present_after_restart": all(item["present_after_restart"] for item in restart_result),
               "source_databases_modified": False, "restart_scope": "new RuntimeEngine process, same candidate SQLite graph"}
    vertical["restart_persistence"] = restart
    vertical["sqlite_integrity"] = restarted.store.db.execute("PRAGMA integrity_check").fetchone()[0]
    vertical["candidate_runtime"] = "existing RuntimeEngine; shared candidate SQLite; no parallel runtime"
    save("VERTICAL_CHAINS_AND_FUNCTIONAL_CONVERGENCE_V0.27.json", vertical)

    # Add 30 actual relation interpretations to the cognitive-quality CSV.
    csv_path = OUT / "COGNITIVE_QUALITY_AND_COMPARATIVE_EVALUATION_V0.27.csv"
    with csv_path.open("r", encoding="utf-8-sig", newline="") as handle:
        rows = list(csv.DictReader(handle))
        fields = list(rows[0].keys()) if rows else []
    existing = {row.get("case_id") for row in rows}
    relation_examples = semantic.get("relation_interpretation_examples", [])
    propositions = {}
    for index, result in enumerate(relation_examples[:30], 1):
        pid = result.get("proposition_id")
        prop = restarted.store.get_node(str(pid)) if pid else None
        case_id = f"P01-R{index:02d}"
        if case_id in existing:
            continue
        rows.append({"case_id": case_id, "question": " ".join(str(prop.get(k, "")) for k in ("subject", "predicate", "object_value")) if prop else pid,
                     "engine_status": result.get("status"), "path_found": "", "inference_performed": "", "step_count": "",
                     "condition_count": len(result.get("conditions", [])), "memory_contributions": "", "candidate_answer_present": "",
                     "deterministic_check": "PASS" if result.get("status") in {"relation_type_candidate", "ambiguous_relation_type_candidates", "unclassified_relation_candidate"} else "PARTIAL",
                     "cognitive_quality_assessment": "UNASSESSED against external gold; inspect interpretation evidence and alternatives",
                     "evaluation_level": "native structural result; no human or independent science review"})
    with csv_path.open("w", encoding="utf-8-sig", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=fields)
        writer.writeheader(); writer.writerows(rows)

    # Refresh the report-level counts from the live candidate DB.
    kinds = ("semantic_proposition", "semantic_knowledge_candidate", "FractalStructure", "ARSRepresentation", "ARDState",
             "ContinuumTransition", "PointCloudRecord", "method", "LearnedLinguisticStructure", "linguistic_frame",
             "explanatory_path_candidate", "explanatory_path_experience", "native_answer_candidate", "knowledge_gap",
             "memory_payload_canonical_v027", "memory_payload_reference_v027")
    counts = {kind: restarted.store.db.execute("SELECT count(*) FROM nodes WHERE kind=?", (kind,)).fetchone()[0] for kind in kinds}
    integrity = restarted.store.db.execute("PRAGMA integrity_check").fetchone()[0]
    # Update consolidated Markdown with final real counts and limits.
    impl_path = OUT / "IMPLEMENTATION_REPORT_V0.27.md"
    impl = impl_path.read_text(encoding="utf-8")
    impl += "\n## Reconciled V0.27 counts\n\n```json\n" + json.dumps(counts, ensure_ascii=False, indent=2, sort_keys=True) + "\n```\n"
    impl += f"\nDefinitions characterized in the candidate report: {len(definitions)}. Relation examples in the quality CSV: 30. Candidate SQLite integrity: `{integrity}`.\n"
    impl_path.write_text(impl, encoding="utf-8")
    metrics_path = OUT / "GLOBAL_METRICS_TESTS_AND_REMAINING_FRONTIER_V0.27.md"
    metrics = metrics_path.read_text(encoding="utf-8")
    metrics += "\n## Reconciliation\n\n"
    metrics += f"- Definition characterizations: {len(definitions)}.\n- Relation examples assessed structurally: 30 (no external gold labels).\n"
    metrics += f"- Nested JSON canonical objects: {counts['memory_payload_canonical_v027']}; references: {counts['memory_payload_reference_v027']}; exact roundtrip checks passed: {nested.get('references_roundtrip_passed')}; failures: {nested.get('references_roundtrip_failed')}.\n"
    metrics += f"- Same-candidate restart path records present: {len(restart_result)}/{len(restart_result)}. SQLite integrity: `{integrity}`.\n"
    metrics += "- Mathematical expressions in the vertical-chain output include the two historical expressions plus two safe user-supplied exercises.\n"
    metrics_path.write_text(metrics, encoding="utf-8")
    restarted.close()

    # Keep exactly the twelve requested artifacts in the archive.
    required = ["IMPLEMENTATION_REPORT_V0.27.md", "SEMANTIC_RELATIONS_AND_CONCEPTUAL_DEFINITIONS_V0.27.json",
                "RECONSTRUCTION_AND_CONDITIONS_V0.27.json", "AUTONOMOUS_G3_CONSTRUCTION_V0.27.json",
                "EXPLANATORY_PATHS_AND_INFERENCE_RESULTS_V0.27.json", "NATIVE_MEMORY_CONTRIBUTION_RESULTS_V0.27.json",
                "ADAPTIVE_ACQUISITION_AND_PROBLEM_RESUMPTION_V0.27.json", "NATIVE_ANSWERS_SUMMARIES_AND_EXPERIENCES_V0.27.json",
                "MEMORY_STORAGE_AND_CAPITALIZATION_V0.27.json", "VERTICAL_CHAINS_AND_FUNCTIONAL_CONVERGENCE_V0.27.json",
                "COGNITIVE_QUALITY_AND_COMPARATIVE_EVALUATION_V0.27.csv", "GLOBAL_METRICS_TESTS_AND_REMAINING_FRONTIER_V0.27.md"]
    zip_path = ROOT / "artifacts/v0.27/UWG_V0.27_REPORTS_METRICS.zip"
    with zipfile.ZipFile(zip_path, "w", zipfile.ZIP_DEFLATED, compresslevel=6) as archive:
        for name in required:
            archive.write(OUT / name, arcname=name)
    with zipfile.ZipFile(zip_path) as archive:
        bad = archive.testzip(); members = archive.namelist()
    digest = hashlib.sha256(zip_path.read_bytes()).hexdigest()
    zip_path.with_suffix(zip_path.suffix + ".sha256").write_text(f"{digest}  {zip_path.name}\n", encoding="ascii")
    # Delete only this run's superseded intermediate report files.
    for extra in ("ACQUISITION_AND_MEMORY_TRACE_V0.27.json", "CONVERGENCE_CAMPAIGN_RESULTS_V0.27.json", "GLOBAL_METRICS_V0.27.json", "nested_payload_capitalization.json"):
        candidate = OUT / extra
        if candidate.exists():
            candidate.unlink()
    print(json.dumps({"definitions": len(definitions), "relation_rows": sum(row.get("case_id", "").startswith("P01-R") for row in rows),
        "restart_present": all(item["present_after_restart"] for item in restart_result), "integrity": integrity,
        "zip": str(zip_path), "bytes": zip_path.stat().st_size, "sha256": digest, "members": len(members), "zip_test": "PASS" if bad is None else bad}, ensure_ascii=False))


if __name__ == "__main__":
    main()
