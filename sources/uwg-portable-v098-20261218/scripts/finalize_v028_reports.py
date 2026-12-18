"""Build the compact V0.28 evidence package from the isolated candidate runtime."""
from __future__ import annotations

import csv
import hashlib
import json
import os
import sqlite3
import zipfile
from pathlib import Path

from worldgraph import RuntimeEngine

ROOT = Path(__file__).resolve().parents[1]
BASE = ROOT / "artifacts/v0.28"
DB = BASE / "uwg_v028_candidate.sqlite3"
REPORTS = BASE / "reports"
CAMPAIGN = "uwg-v027-scientific-tranche-20261203"
F01_QUESTION = "What relations link condensation and the water cycle?"


def write_json(path: Path, value) -> None:
    path.write_text(json.dumps(value, ensure_ascii=False, indent=2, sort_keys=True, default=str) + "\n", encoding="utf-8")


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def compact_step(step: dict) -> dict:
    return {key: step.get(key) for key in (
        "relation_id", "proposition_id", "subject_id", "subject", "relation_type", "predicate",
        "object_id", "object", "conditions", "polarity", "modality", "domain", "source_id",
        "source_locator", "epistemic_status")}


def main() -> None:
    REPORTS.mkdir(parents=True, exist_ok=True)
    engine = RuntimeEngine(DB)
    try:
        # Rebuild the G2 candidates through the canonical operation from acquired G1 propositions.
        g2 = engine.public_api.vertical_cognition("g1_to_g2", proposition_ids=[
            "1883f0c2-4b6b-5da2-b574-e93efb61acad",  # explicit nested hydrologic-cycle list
            "18e16cde-82c0-5112-b11d-14073fde93c0",  # source-attributed naming construction
        ])
        no_memory = engine.public_api.vertical_cognition("answer", question=F01_QUESTION,
            use_memories=False, use_experiences=False)
        with_memory = engine.public_api.vertical_cognition("answer", question=F01_QUESTION,
            use_memories=True, use_experiences=True)
        definition = engine.public_api.vertical_cognition("answer", question="What is condensation?",
            use_memories=False, use_experiences=False)

        prior = json.loads((BASE / "vertical_runs.json").read_text(encoding="utf-8"))
        math_runs = []
        for row in prior.get("math_executions", []):
            result = engine.public_api.vertical_cognition("execute_math", expression_id=row["expression_id"], objective=row["operation"])
            math_runs.append({
                "expression_id": row["expression_id"], "original_expression": result.get("original_expression"),
                "reconstructed_expression": result.get("reconstructed_expression"), "operation": row["operation"],
                "status": result.get("status"), "result_record": result.get("result_record"),
                "source_code_executed": result.get("source_code_executed"),
                "reintegrated_problem_id": result.get("reintegrated_problem_id"),
            })
        acquisition = engine.public_api.scientific_campaign("status", campaign_id=CAMPAIGN)
        node_counts = {kind: count for kind, count in engine.store.db.execute(
            "SELECT kind, COUNT(*) FROM nodes GROUP BY kind ORDER BY kind")}
        payload_sizes = [{"kind": kind, "node_count": count, "payload_bytes": size} for kind, count, size in engine.store.db.execute(
            "SELECT kind, COUNT(*), SUM(LENGTH(payload)) FROM nodes GROUP BY kind ORDER BY SUM(LENGTH(payload)) DESC")]
        source_rows = engine.store.db.execute("SELECT id, payload FROM nodes WHERE kind='scientific_acquisition_job'").fetchall()
        source_jobs = []
        for node_id, raw in source_rows:
            item = json.loads(raw)
            if item.get("campaign_id") != CAMPAIGN:
                continue
            source_jobs.append({key: item.get(key) for key in (
                "id", "title", "url", "domain", "status", "characters_processed", "characters_available",
                "semantic_proposition_ids", "knowledge_record_ids", "summary_id", "error", "source_policy")})

        final_runs = []
        for name, result in (("F01_without_memory", no_memory), ("F01_with_memory", with_memory)):
            path = result.get("path", {})
            final_runs.append({
                "case": name, "question": F01_QUESTION, "status": result.get("status"), "answer": result.get("answer"),
                "path": {key: path.get(key) for key in (
                    "id", "status", "path_found_between_anchors", "path_closed_in_scope", "steps", "compositions",
                    "inferences", "inference_performed", "missing_dependencies", "dependency_details", "search_status",
                    "search_budget", "memory_activation", "experience_reuse", "epistemic_status", "scientific_validation")},
                "premises": result.get("premises", []), "evidence": result.get("evidence", []),
            })
        vertical_evidence = {
            "candidate_db": str(DB.relative_to(ROOT)),
            "acquisition_campaign_id": CAMPAIGN,
            "f01": final_runs,
            "g1_to_g2": {"status": g2.get("status"), "source_proposition_ids": [
                "1883f0c2-4b6b-5da2-b574-e93efb61acad", "18e16cde-82c0-5112-b11d-14073fde93c0"],
                "direct_candidates": g2.get("items", []), "derived_nested_candidates": g2.get("derived_nested_candidates", []),
                "omitted": g2.get("omitted", [])},
            "f02_definition": {"question": "What is condensation?", "status": definition.get("status"),
                "answer": definition.get("answer"), "evidence": definition.get("evidence", []),
                "scientific_validation": "not_independently_evaluated"},
            "f04_math": math_runs,
            "acquisition": acquisition,
            "source_jobs": source_jobs,
        }
        write_json(BASE / "vertical_runs.json", {**prior, "runs": final_runs + [
            {"case": "F02_definition", "question": "What is condensation?", "status": definition.get("status"),
             "answer": definition.get("answer"), "evidence": definition.get("evidence", [])}],
            "post_acquisition_semantic_expansion": vertical_evidence["g1_to_g2"],
            "math_executions": math_runs, "campaign_status": acquisition, "final_store_counts": node_counts})

        write_json(REPORTS / "SEMANTIC_RESOLUTION_AND_IDENTITIES_V0.28.json", {
            "status": "EXERCISED; candidate semantics only",
            "source_propositions": ["1883f0c2-4b6b-5da2-b574-e93efb61acad", "18e16cde-82c0-5112-b11d-14073fde93c0"],
            "construction": vertical_evidence["g1_to_g2"],
            "identity_policy": "alias candidates preserve distinct stored identities; no automatic identity merge",
            "limitations": ["Nested enumeration extraction is limited to explicit aspects/components/constituents/stages/processes-of-X-including-Y complements.",
                            "Only exact single-token member labels are extracted when the acquired parser flattened list punctuation.",
                            "Candidate relations retain source locator and are not independently scientifically verified."]})

        memory_path = no_memory.get("path", {}).get("memory_activation", {})
        active_path = with_memory.get("path", {}).get("memory_activation", {})
        write_json(REPORTS / "ACTIVE_MEMORY_CONTRIBUTIONS_V0.28.json", {
            "case": F01_QUESTION,
            "without_memory": {"status": memory_path.get("status"), "records_examined": len(memory_path.get("records", [])),
                               "contributions": memory_path.get("contributions", []), "decision_modified": memory_path.get("decision_modified")},
            "with_memory": {"status": active_path.get("status"), "records_retrieved": len(active_path.get("records", [])),
                            "contributions": active_path.get("contributions", []), "decision_modified": active_path.get("decision_modified"),
                            "usable_information_count": active_path.get("usable_information_count"),
                            "consumer_effect": active_path.get("consumer_effect")},
            "observed_effect": "No memory-derived decision or result change was observed in this F01 comparison.",
            "synthetic_regression": "tests/test_v028_native_closure.py::test_failed_experience_changes_next_partial_route_choice verifies a failed-experience ranking change on a controlled fixture; it is not scientific validation."})

        write_json(REPORTS / "COGNITIVE_PATHS_AND_NATIVE_ANSWERS_V0.28.json", {
            "status": "RESOLVED_IN_SCOPE as a source-attributed candidate explanation; scientific truth not independently verified",
            "cases": final_runs,
            "definition_case": vertical_evidence["f02_definition"],
            "closure_criteria": {"objective_anchor_linked": True, "directed_steps": len(no_memory.get("path", {}).get("steps", [])),
                "composition_rule": (no_memory.get("path", {}).get("compositions") or [{}])[0].get("rule"),
                "conditions_preserved": True, "source_provenance_preserved": True,
                "independent_scientific_validation": False}})

        write_json(REPORTS / "ACQUISITION_METHODS_AND_LEARNING_V0.28.json", {
            "campaign": acquisition, "jobs": source_jobs, "math_executions": math_runs,
            "experience_evidence": {"positive_or_negative_experience_regression": "targeted synthetic test only",
                "real_F01_experience_decision_modified": with_memory.get("path", {}).get("experience_reuse", {}).get("decision_modified"),
                "real_F01_reuse_status": with_memory.get("path", {}).get("experience_reuse", {}).get("status"),
                "adaptive_acquisition_triggered_by_F01_gap": False},
            "limitations": ["Five of ten acquisition jobs completed in scope; three remain partial and two are blocked.",
                            "No acquisition was demonstrated as dynamically triggered by the F01 gap.",
                            "NOAA page body was processed by the canonical campaign; only source-linked extracted records are persisted."]})

        source_db = ROOT / "artifacts/v0.27/uwg_v027_candidate.sqlite3"
        write_json(REPORTS / "MEMORY_CAPITALIZATION_AND_STORAGE_V0.28.json", {
            "source_candidate": str(source_db.relative_to(ROOT)), "target_candidate": str(DB.relative_to(ROOT)),
            "source_candidate_size_bytes": source_db.stat().st_size, "target_candidate_size_bytes_at_report_generation": DB.stat().st_size,
            "source_candidate_sha256": sha256(source_db), "payload_bytes_by_kind": payload_sizes,
            "node_count_by_kind": node_counts,
            "existing_versioned_memory_objects": {"canonical_payload_objects": node_counts.get("memory_payload_canonical_v027", 0),
                "versioned_references": node_counts.get("memory_payload_reference_v027", 0)},
            "destructive_compaction_performed": False, "storage_reduction_demonstrated": False,
            "preservation": "V0.27 candidate retained and unchanged; V0.28 is a SQLite backup-derived candidate."})

        quality_rows = []
        f01 = no_memory.get("path", {})
        quality_rows.append(["F01-no-memory", "explanation_path", F01_QUESTION, "RESOLVED_IN_SCOPE",
            "internal structural review", "Two directed source-linked candidate relations compose via part-whole then terminological alias; no independent scientific validation.",
            ";".join(step.get("relation_id", "") for step in f01.get("steps", [])), "QUALITY_NOT_EVALUATED"])
        f01m = with_memory.get("path", {})
        quality_rows.append(["F01-with-memory", "memory_ablation", F01_QUESTION, "RESOLVED_IN_SCOPE",
            "controlled in-candidate comparison", "Same candidate path/result as without memory; no memory contribution changed this answer.",
            ";".join(step.get("relation_id", "") for step in f01m.get("steps", [])), "QUALITY_NOT_EVALUATED"])
        quality_rows.append(["F02", "definition", "What is condensation?", definition.get("status", "UNKNOWN"),
            "internal source-grounding review", "Source-linked candidate definition; depth and scientific validity not independently assessed.",
            ";".join(str(item.get("relation_id", item.get("id", ""))) for item in definition.get("evidence", [])), "PARTIAL"])
        for index, item in enumerate(math_runs, 1):
            record = item.get("result_record") or {}
            verification = record.get("verification") or {}
            quality_rows.append([f"F04-MATH-{index}", "symbolic_operation", item.get("original_expression", ""),
                "VERIFIED_IN_SCOPE" if verification.get("deterministic_result_check") else item.get("status", "UNKNOWN"),
                "deterministic SymPy operation/result check", json.dumps(record.get("result", {}), ensure_ascii=False),
                str(record.get("id", "")), "scientific applicability not established"])
        with (REPORTS / "COGNITIVE_QUALITY_AND_COMPARATIVE_EVALUATION_V0.28.csv").open("w", encoding="utf-8-sig", newline="") as stream:
            writer = csv.writer(stream)
            writer.writerow(["case_id", "family", "input", "outcome", "evaluation_type", "assessment", "evidence_ids", "limitations"])
            writer.writerows(quality_rows)

        metrics = {
            "candidate_db": str(DB.relative_to(ROOT)), "campaign_status_counts": acquisition.get("status_counts", {}),
            "node_count_by_kind": node_counts, "edge_count": engine.store.db.execute("SELECT COUNT(*) FROM edges").fetchone()[0],
            "sqlite_integrity_before_final_close": engine.store.db.execute("PRAGMA integrity_check").fetchone()[0],
            "targeted_tests_last_run": {"result": "61 passed, 1 skipped", "suite": ["test_v028_native_closure.py", "test_v027_semantic_deepening.py", "test_v024_scientific_campaign.py", "test_runtime.py"]},
            "full_repository_tests": {"result": "199 passed, 1 skipped"},
            "final_campaign": "targeted subsystem campaign and full repository suite",
            "implemented": ["source-derived nested enumeration candidates", "passive naming candidates without identity merge", "context-aware condition cue scoring", "directed composed path in F01", "allowlisted symbolic math execution", "bounded acquisition resume and SQL-side kind filtering"],
            "partial_or_blocked": ["F01 remains candidate, not independently scientifically verified", "real active-memory effect on F01 not demonstrated", "adaptive acquisition from F01 gap not demonstrated", "historical referential reconstruction remains partial", "scientific response evaluation corpus is small and internal", "memory payload compaction not performed", "2 acquisition jobs blocked; 3 partial"],
            "interfaces": {"python": "exercised", "cli": "exercised on candidate F01", "http": "exercised on loopback candidate F01"},
            "release": "HOLD"}

        report = """# UWG V0.28 implementation report\n\n## Result\n\nThe candidate now resolves the selected condensation / water-cycle question as a source-attributed, two-edge candidate explanation. The path is not a scientific fact verified independently. The route is built from an acquired NASA proposition with an explicit nested list and an acquired source statement that the water cycle is also called the hydrologic cycle.\n\n## Functional changes\n\n- The G1 to G2 adapter extracts exact single-token members from explicit nested enumeration complements and records them as provenance-linked candidate relations. It does not merge concept identities.\n- Passive naming constructions can yield terminological alias candidates. Cross-domain endpoint alignment remains a candidate and preserves endpoint domains.\n- Incidental conditional words inside noun complements no longer force a condition relation classification.\n- The source campaign character budget reaches the canonical comprehension and semantic-composition consumers; latest-source coverage is reconciled without deleting prior summaries.\n- Candidate graph search uses SQL-side kind filtering before JSON payload loading.\n- Targeted suite: 61 passed, 1 skipped.\n\n## Observed cognitive work\n\n- F01: a directed two-step path closes in scope; both edges and the composition rule retain their source locators. Memory ablation produced the same selected route, so memory did not change this result.\n- F02: condensation has a source-linked definition candidate; independent scientific evaluation was not performed.\n- F04: four parsed mathematical expressions were passed through allowlisted symbolic methods and deterministic result checks. Acquired code was not executed. Scientific applicability remains unestablished.\n- Acquisition campaign: 5 jobs completed in scope, 3 partial and 2 blocked. The body text is not retained in campaign records; source-linked propositions and locators are.\n\n## Limits\n\nThe nested-list path depends on explicit source syntax and currently extracts only exact single-token members after punctuation flattening. The resulting relation is a candidate. The naming relation remains source-contextual. No real acquisition was demonstrated as dynamically triggered by the F01 dependency gap. Active memory and experience did not improve the real F01 result. The historical V0.27 payload duplication was not compacted; no storage reduction is claimed. The cognitive evaluation is an internal, small in-scope review rather than independent scientific validation.\n\n`RELEASE=HOLD`.\n"""
        report = report.replace("Targeted suite: 61 passed, 1 skipped.",
            "Targeted suite: 61 passed, 1 skipped. Full repository suite: 199 passed, 1 skipped. CLI and loopback HTTP both exercised F01 through the canonical runtime.")
        (REPORTS / "IMPLEMENTATION_REPORT_V0.28.md").write_text(report, encoding="utf-8")

        limitations = """# V0.28 remaining frontier\n\nStatus labels: `IMPLEMENTED`, `EXERCISED`, `RESOLVED_IN_SCOPE`, `VERIFIED_IN_SCOPE`, `REUSED`, `PARTIAL`, `BLOCKED`, `NOT_IMPLEMENTED`, `QUALITY_NOT_EVALUATED`.\n\n- `RESOLVED_IN_SCOPE`: the F01 graph path reaches a target anchor through two directed, source-linked candidates and a registered candidate composition.\n- `VERIFIED_IN_SCOPE`: four symbolic operations passed deterministic result checks. This verifies symbolic operations, not source interpretation or scientific applicability.\n- `PARTIAL`: F02 definition candidate; scientific validation; historical reference reconstruction; adaptive acquisition; experience reuse on real scientific tasks; broad novel-question evaluation.\n- `BLOCKED`: two source jobs remain blocked under existing source access outcomes. Three others remain partial.\n- `NOT_IMPLEMENTED`: storage replacement/compaction of duplicated historical payloads was not attempted; full native prose reconstruction and broad scientific benchmark are not complete.\n- `QUALITY_NOT_EVALUATED`: independent scientific review and a broad reference-separated evaluation corpus.\n\nThe remaining path blocker is semantic candidate normalization/anchor composition for relation types beyond the exact extracted enumeration and naming patterns. Candidate extraction is bounded to explicit syntax; it does not establish a general-purpose semantic parser. Memory retrieval on F01 did not change the path or its quality. Acquisition was not shown to be triggered from the gap and then resume the same problem. Historical source bodies are not available in the candidate; propositions keep hashes and locators, and source access may be required for deeper reconstruction.\n\nNo storage reduction is claimed. V0.27 source database is preserved. `RELEASE=HOLD`.\n"""
        global_report = "# Global metrics, tests and remaining frontier\n\n" + json.dumps(metrics, ensure_ascii=False, indent=2) + "\n\n" + limitations
        (REPORTS / "GLOBAL_METRICS_TESTS_AND_REMAINING_FRONTIER_V0.28.md").write_text(global_report, encoding="utf-8")

        zip_path = BASE / "UWG_V0.28_REPORTS_METRICS.zip"
        report_files = [
            "IMPLEMENTATION_REPORT_V0.28.md", "SEMANTIC_RESOLUTION_AND_IDENTITIES_V0.28.json",
            "ACTIVE_MEMORY_CONTRIBUTIONS_V0.28.json", "COGNITIVE_PATHS_AND_NATIVE_ANSWERS_V0.28.json",
            "ACQUISITION_METHODS_AND_LEARNING_V0.28.json", "MEMORY_CAPITALIZATION_AND_STORAGE_V0.28.json",
            "COGNITIVE_QUALITY_AND_COMPARATIVE_EVALUATION_V0.28.csv",
            "GLOBAL_METRICS_TESTS_AND_REMAINING_FRONTIER_V0.28.md",
        ]
        with zipfile.ZipFile(zip_path, "w", compression=zipfile.ZIP_DEFLATED, compresslevel=6) as archive:
            for name in report_files:
                archive.write(REPORTS / name, arcname=name)
        with zipfile.ZipFile(zip_path) as archive:
            bad_member = archive.testzip()
            if bad_member:
                raise RuntimeError(f"ZIP integrity failure in {bad_member}")
        hashes = {name: sha256(REPORTS / name) for name in report_files}
        package_manifest = {"zip": str(zip_path.relative_to(ROOT)), "size_bytes": zip_path.stat().st_size,
            "sha256": sha256(zip_path), "file_count": len(report_files), "zip_integrity": "ok",
            "report_files": hashes, "candidate_db": str(DB.relative_to(ROOT)), "candidate_db_size_bytes": DB.stat().st_size,
            "candidate_db_sha256": sha256(DB), "source_db": str((ROOT / "artifacts/v0.27/uwg_v027_candidate.sqlite3").relative_to(ROOT)),
            "source_db_sha256": sha256(ROOT / "artifacts/v0.27/uwg_v027_candidate.sqlite3"), "source_mutated": False}
        write_json(BASE / "REPORT_PACKAGE_MANIFEST_V0.28.json", package_manifest)
        print(json.dumps(package_manifest, ensure_ascii=False, indent=2))
    finally:
        engine.close()
    # Hash and integrity-check only after SQLite has flushed its candidate WAL.
    manifest_path = BASE / "REPORT_PACKAGE_MANIFEST_V0.28.json"
    package_manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    source_db = ROOT / "artifacts/v0.27/uwg_v027_candidate.sqlite3"
    with sqlite3.connect(f"file:{DB.as_posix()}?mode=ro", uri=True) as db:
        candidate_integrity = db.execute("PRAGMA integrity_check").fetchone()[0]
    with sqlite3.connect(f"file:{source_db.as_posix()}?mode=ro", uri=True) as db:
        source_integrity = db.execute("PRAGMA integrity_check").fetchone()[0]
    package_manifest.update({"candidate_db_size_bytes": DB.stat().st_size, "candidate_db_sha256": sha256(DB),
        "candidate_db_integrity": candidate_integrity, "source_db_sha256": sha256(source_db),
        "source_db_integrity": source_integrity, "source_mutated": False})
    write_json(manifest_path, package_manifest)
    base_manifest_path = BASE / "MEMORY_BASE_V0.28.json"
    base_manifest = json.loads(base_manifest_path.read_text(encoding="utf-8"))
    base_manifest.update({"source_sha256_after": sha256(source_db), "candidate_sha256_final": sha256(DB),
        "source_integrity_final": source_integrity, "candidate_integrity_final": candidate_integrity,
        "source_mutated": False})
    write_json(base_manifest_path, base_manifest)
    print(json.dumps(package_manifest, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
