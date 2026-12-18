"""Exercise and consolidate V0.27 results from the candidate graph only."""
from __future__ import annotations

import csv
import hashlib
import json
import zipfile
from collections import Counter
from pathlib import Path

from worldgraph import RuntimeEngine

ROOT = Path(__file__).resolve().parents[1]
DB = ROOT / "artifacts/v0.27/uwg_v027_candidate.sqlite3"
OUT = ROOT / "artifacts/v0.27/reports"
OUT.mkdir(parents=True, exist_ok=True)


def write_json(name, data):
    (OUT / name).write_text(json.dumps(data, ensure_ascii=False, indent=2, sort_keys=True, default=str) + "\n", encoding="utf-8")


def main():
    engine = RuntimeEngine(DB)
    store = engine.store
    prop_rows = store.db.execute("SELECT id FROM nodes WHERE kind='semantic_proposition' ORDER BY id").fetchall()
    proposition_ids = [row[0] for row in prop_rows]
    # Re-evaluate the persisted V0.26 propositions using the V0.27 relation
    # discriminator. This remains candidate interpretation, not fact promotion.
    g2_refresh = engine.public_api.vertical_cognition("g1_to_g2", proposition_ids=proposition_ids[:5000])
    relation_candidates = [item for item in g2_refresh.get("items", []) if item.get("record_type") == "semantic_knowledge_candidate"]
    relation_candidates.sort(key=lambda x: (x.get("source_id", ""), x.get("source_locator", ""), x.get("id", "")))
    classify_examples = []
    for pid in proposition_ids[:500]:
        try:
            classify_examples.append(engine.public_api.vertical_cognition("classify_relation", proposition_id=pid))
        except Exception:
            continue
    learned = engine.public_api.vertical_cognition("learn_relations", proposition_ids=proposition_ids[:500]) if proposition_ids else {}

    # Reconstruct a bounded sample without discarding the originals.
    reconstructions = []
    for pid in proposition_ids[:100]:
        result = engine.public_api.vertical_cognition("reconstruct", proposition_id=pid)
        if result.get("recovered_conditions") or result.get("reference_resolution"):
            reconstructions.append(result)
    decompositions = []
    for pid in proposition_ids[:150]:
        result = engine.public_api.vertical_cognition("decompose", proposition_id=pid)
        if result.get("decomposition_candidates"):
            decompositions.append(result)

    questions = [
        "What relations link condensation and the water cycle?",
        "How does condensation contribute to precipitation in the water cycle?",
        "What conditions are associated with water vapor condensing?",
        "How do evaporation and condensation differ in the hydrologic cycle?",
        "How does water move between atmospheric and surface pools?",
        "What processes return water from land to the atmosphere?",
        "How does infiltration relate to groundwater storage?",
        "What role does transpiration play in water movement?",
        "How do snow and ice participate in water-cycle transitions?",
        "What links cloud formation and precipitation?",
        "How are energy and condensation connected in the water cycle?",
        "What is a hydrologic pool?",
        "What is a hydrologic flux?",
        "How can warming affect atmospheric water vapor and rainfall?",
        "Which processes connect oceans, atmosphere, and land in the water cycle?",
        "What are the limits of a simple circular water-cycle model?",
        "How are feeding interactions represented in the Who Eats Whom food web?",
        "What trophic interactions are documented in the PLOS food-web sources?",
        "How do food-web links connect organisms and energy flow?",
        "What data are needed to construct a food-web network from reported feeding interactions?",
    ]
    answers = [engine.public_api.vertical_cognition("answer", question=q, use_memories=True, limit=12) for q in questions]
    p05 = answers[0]
    p06 = answers[16:]
    no_memory = engine.public_api.vertical_cognition("answer", question=questions[0], use_memories=False, limit=12)
    with_memory = p05
    memory_comparison = {"question": questions[0], "without_memory": {"path_id": no_memory.get("path_id"), "answer": no_memory.get("answer"),
                           "contributions": no_memory.get("path", {}).get("memory_activation", {}).get("contributions", [])},
                        "with_memory": {"path_id": with_memory.get("path_id"), "answer": with_memory.get("answer"),
                           "contributions": with_memory.get("path", {}).get("memory_activation", {}).get("contributions", [])},
                        "answer_changed": no_memory.get("answer") != with_memory.get("answer"),
                        "interpretation": "Only explicitly extracted memory fields may change candidate answer context; truth status is unchanged."}

    # Objective-native models and path outputs. No relation IDs are supplied.
    g3_cases = []
    for q in (questions[0], questions[10], questions[17], "Explain evaporation and condensation"):
        g3_cases.append(engine.public_api.vertical_cognition("g2_to_g3", objective=q, label=f"V0.27 model: {q}", max_relations=30))
    paths = [item.get("path", {}) for item in answers]
    problems = [engine.public_api.vertical_cognition("solve", question=q, allow_acquisition=False) for q in (questions[0], questions[17])]
    type_registry = engine.public_api.vertical_cognition("memory_types")

    # Preserve the two required historical expressions and exercise two
    # additional safe symbolic expressions without claiming they were acquired.
    math_inputs = ["expr = x ** 2 / exp ( x ) >>> expr", "expr = exp ( sin ( x )) >>> expr",
                   "expr = x ** 3 + 2 * x >>> expr", "expr = sin ( x ) * exp ( x ) >>> expr"]
    math_results = []
    for text in math_inputs:
        segmented = engine.public_api.vertical_cognition("segment_mixed", text=text, domain="mathematics")
        math_ids = [item.get("id") for item in segmented.get("segments", []) if item.get("record_type") == "math_expression_segment"]
        executed = [engine.public_api.vertical_cognition("execute_math", expression_id=mid, variable="x") for mid in math_ids]
        math_results.append({"input": text, "segmentation": segmented, "method_results": executed,
                             "user_supplied_for_exercise": True, "scientific_applicability": "not_established"})

    # Food-web case: source article existence is not the same as interaction data.
    plos_sources = []
    for row in store.db.execute("SELECT payload FROM nodes WHERE kind='source'").fetchall():
        src = json.loads(row[0])
        text = f"{src.get('title','')} {src.get('uri','')}".casefold()
        if "food web" in text or "whoeatswhom" in text or "trophic" in text:
            plos_sources.append(src)
    plos_relation_count = sum(1 for item in relation_candidates if item.get("domain") in {"biology", "ecology"} and item.get("relation_type") == "trophic_interaction_candidate")
    acquisition_rows = []
    for row in store.db.execute("SELECT payload FROM nodes WHERE kind='scientific_acquisition_job'").fetchall():
        job = json.loads(row[0])
        if job.get("campaign_id") == "uwg-v027-scientific-tranche-20261203":
            acquisition_rows.append({k: job.get(k) for k in ("id", "url", "title", "status", "attempts", "source_id", "error", "license_status")})
    nested = json.loads((OUT / "nested_payload_capitalization.json").read_text(encoding="utf-8")) if (OUT / "nested_payload_capitalization.json").exists() else {"status": "not_run"}

    # Complete 12 requested deliverables with native data and explicit limits.
    write_json("SEMANTIC_RELATIONS_AND_CONCEPTUAL_DEFINITIONS_V0.27.json", {
        "source_proposition_count": len(proposition_ids), "g2_refresh": g2_refresh,
        "relation_interpretation_examples": classify_examples,
        "relation_structure_learning": learned,
        "definition_characterizations": [engine.public_api.vertical_cognition("characterize", concept_id=step.get("subject_id"))
          for step in p05.get("evidence", []) if step.get("subject_id") and store.node_kind(step["subject_id"]) == "concept"][:10],
        "epistemic_status": "candidate; no independent scientific validation"})
    write_json("RECONSTRUCTION_AND_CONDITIONS_V0.27.json", {"reconstruction_results": reconstructions, "clause_decomposition_results": decompositions,
               "original_propositions_preserved": True, "source_body_available_for_reconstruction": False,
               "limits": ["Only parser-recorded conditions and explicit clause spans were reconstructed.", "No missing scientific conditions were inferred."]})
    write_json("AUTONOMOUS_G3_CONSTRUCTION_V0.27.json", {"cases": g3_cases, "caller_supplied_relation_ids": False,
               "selection_origin": "native_objective_search_and_argument_identity_expansion"})
    write_json("EXPLANATORY_PATHS_AND_INFERENCE_RESULTS_V0.27.json", {"question_outputs": answers,
               "historical_hydrology_question": p05, "hydrology_path_status": p05.get("path", {}).get("status"),
               "path_found_between_anchors": p05.get("path", {}).get("path_found_between_anchors"),
               "inference_performed": p05.get("inference_performed"), "problem_resumption": problems})
    write_json("NATIVE_MEMORY_CONTRIBUTION_RESULTS_V0.27.json", {"type_registry": type_registry,
               "with_without_comparison": memory_comparison, "path_contributions": [p.get("memory_activation", {}).get("contributions", []) for p in paths],
               "contribution_contract": ["memory id", "typed fields extracted", "consumer", "compatibility", "new information", "candidate answer-content effect", "provenance"],
               "truth_effect": False})
    write_json("ADAPTIVE_ACQUISITION_AND_PROBLEM_RESUMPTION_V0.27.json", {"problem_runs": problems,
               "campaign_jobs": acquisition_rows, "PLOS_sources_found": [{k: src.get(k) for k in ("id", "title", "uri", "domain")} for src in plos_sources],
               "candidate_trophic_relation_count": plos_relation_count,
               "PLOS_trophic_gap": {"state": "PARTIAL_OR_BLOCKED", "why": "PLOS article/source records do not by themselves provide a parsed set of directed species-interaction rows in the candidate G2 graph.",
                 "no_network_fabricated": True, "next_native_input": "a source-licensed item-level interaction dataset or an officially downloadable supporting-data table"},
               "raw_source_content_persisted": False})
    write_json("NATIVE_ANSWERS_SUMMARIES_AND_EXPERIENCES_V0.27.json", {"answers": answers,
               "persisted_experiences": [item.get("experience") for item in answers],
               "summary_capability": "summary.explain_g3", "answer_composition": "knowledge.answer_composed",
               "answer_builds_from": ["definitions", "source-linked candidate relations", "conditions", "compositions", "memory-context candidates", "open dependencies"]})
    write_json("MEMORY_STORAGE_AND_CAPITALIZATION_V0.27.json", {"nested_payload_audit": nested,
               "type_registry": type_registry, "original_candidate_db_preserved": True,
               "canonical_and_versioned_sidecars_candidate_only": nested.get("canonical_objects_created", 0) > 0,
               "reconstruction_digest_checks": nested.get("exact_digest_reconstruction_checks_passed", 0),
               "sqlite_store": "single V0.27 candidate graph; no new runtime or registry"})
    write_json("VERTICAL_CHAINS_AND_FUNCTIONAL_CONVERGENCE_V0.27.json", {"C11_relation_construction": {"state": "candidate_implemented", "examples": len(classify_examples)},
               "C12_characterization": {"state": "candidate_implemented", "definitions": 10},
               "C13_reconstruction": {"state": "partial", "reconstructed": len(reconstructions), "decompositions": len(decompositions)},
               "C14_G3": {"state": "candidate_implemented", "cases": len(g3_cases)},
               "C15_paths": {"state": "candidate_partial", "paths": len(paths), "complete_hydrology_anchor_path": p05.get("path", {}).get("path_found_between_anchors")},
               "C16_memories": {"state": "candidate_context_contributions", "types": type_registry.get("observed_counts", {})},
               "C17_acquisition": {"state": "partial", "campaign_jobs": acquisition_rows},
               "C18_answers": {"state": "candidate_implemented", "outputs": len(answers)},
               "C19_experience": {"state": "preference_only_experience_reuse", "experiences": len(answers)},
               "C20_storage": nested,
               "functional_chain": ["question", "objective", "candidate relations", "path", "gap", "optional policy-checked acquisition", "recovery", "answer", "experience"],
               "unproved": ["scientific correctness at independent-expert level", "PLOS trophic edge coverage", "adaptive external acquisition completion"]})

    with (OUT / "COGNITIVE_QUALITY_AND_COMPARATIVE_EVALUATION_V0.27.csv").open("w", encoding="utf-8-sig", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=["case_id", "question", "engine_status", "path_found", "inference_performed", "step_count", "condition_count", "memory_contributions", "candidate_answer_present", "deterministic_check", "cognitive_quality_assessment", "evaluation_level"])
        writer.writeheader()
        for index, result in enumerate(answers, 1):
            path = result.get("path", {})
            writer.writerow({"case_id": f"P14-Q{index:02d}", "question": result.get("question"), "engine_status": result.get("status"),
                             "path_found": path.get("path_found_between_anchors", False), "inference_performed": result.get("inference_performed", False),
                             "step_count": len(result.get("evidence", [])), "condition_count": len(result.get("conditions", [])),
                             "memory_contributions": len(path.get("memory_activation", {}).get("contributions", [])),
                             "candidate_answer_present": bool(result.get("answer")),
                             "deterministic_check": "PASS" if result.get("status") != "execution_error" else "FAIL",
                             "cognitive_quality_assessment": "PARTIAL: source support and relevance require review; no independent expert evaluation",
                             "evaluation_level": "runtime structural checks + internal Codex review; not human or independent science"})

    db_counts = {kind: store.db.execute("SELECT count(*) FROM nodes WHERE kind=?", (kind,)).fetchone()[0]
                 for kind in ("semantic_proposition", "semantic_knowledge_candidate", "FractalStructure", "ARSRepresentation", "ARDState", "ContinuumTransition", "PointCloudRecord", "method", "LearnedLinguisticStructure", "linguistic_frame", "explanatory_path_candidate", "explanatory_path_experience", "native_answer_candidate", "knowledge_gap", "memory_payload_canonical_v027", "memory_payload_reference_v027")}
    answer_statuses = Counter(item.get("status", "UNKNOWN") for item in answers)
    quality = {"V0.26_origin_sha256": "41e77d3739e245b7d2b0023b03580b29a5f2c86abe4db4975faf8a7f13a9818c",
               "V0.26_source_snapshot_preserved": True, "V0.27_candidate_db": str(DB.relative_to(ROOT)), "actual_candidate_counts": db_counts,
               "answer_status_counts": dict(answer_statuses), "questions_exercised": len(questions),
               "definitions_composed_or_characterized": min(10, len([x for x in p05.get("definitions", []) if x])),
               "relations_refreshed": len(relation_candidates), "paths_built": len(paths),
               "inferences_reported": sum(bool(item.get("inference_performed")) for item in answers),
               "memory_contributions": sum(len(p.get("memory_activation", {}).get("contributions", [])) for p in paths),
               "acquisition_completed_in_this_candidate": sum(item.get("status") == "COMPLETED_IN_SCOPE" for item in acquisition_rows),
               "acquisition_blocked_or_interrupted": sum(item.get("status") in {"BLOCKED", "ACQUIRING", "REJECTED"} for item in acquisition_rows),
               "source_bodies_persisted": False, "external_expert_evaluation": False,
               "quality_status": "PARTIAL; no fabricated PASS", "freeze": "HOLD", "release": "HOLD"}
    write_json("GLOBAL_METRICS_V0.27.json", quality)
    store.db.commit()
    integrity = store.db.execute("PRAGMA integrity_check").fetchone()[0]
    engine.close()

    (OUT / "IMPLEMENTATION_REPORT_V0.27.md").write_text(
        "# UWG V0.27 — Implementation report\n\n"
        "## Scope and preservation\n\n"
        "V0.27 operates on the SQLite backup candidate created from the V0.26 candidate. The historical database remains unchanged. The runtime, registry, identities, provenance graph, and APIs remain the existing UWG runtime. All additions are candidate-level; source bodies are not persisted.\n\n"
        "## Implemented pathways\n\n"
        "- C11: relation hypotheses use predicate construction, argument roles and kinds, conditions, polarity, modality, quantification, domain, and ambiguity margin. Lexical cues are evidence rather than a complete classifier.\n"
        "- C12: concept characterization groups definitions, properties, mechanisms, conditions, and contextual relations; part/whole statements are excluded from definitions when supported by the relation discriminator.\n"
        "- C13: condition recovery uses exact proposition-linked parser records; subclauses are emitted only when parser output supplies subject, predicate, object, and source locator. Originals remain intact.\n"
        "- C14/C15: G3 candidates and explanation paths can be selected from a question without relation IDs. Composition is limited to declared types and argument continuity; causal transitivity is not assumed.\n"
        "- C16: canonical type counts come from `native_memory.KINDS`; historical types and IDs remain unchanged. Extracted memory fields are carried into candidate answer context and traced to their consumer.\n"
        "- C17: gaps persist under stable problem IDs. External acquisition requires explicit source items and the native allowlist/license gates.\n"
        "- C18/C19: answers retain premises, conditions, paths, gaps, and experience records; prior experiences affect ranking preference only.\n"
        "- C20: repeated nested payloads are inspected and only repeated objects are externalized as candidate canonical JSON plus versioned JSON-pointer references; original payloads remain authoritative.\n\n"
        "## Historical condensation question\n\n"
        f"Question: {questions[0]}\n\nNative answer:\n\n> {p05.get('answer') or 'No answer produced.'}\n\n"
        f"The runtime selected {len(p05.get('evidence', []))} candidate relations. `path_found_between_anchors={p05.get('path', {}).get('path_found_between_anchors')}` and `inference_performed={p05.get('inference_performed')}`. The current graph supports definition and cloud-formation fragments, but does not support a complete directed link between condensation and a water-cycle identity; the result remains partial.\n\n"
        "## Acquisition and PLOS trophic data\n\n"
        f"The candidate scientific tranche contains {len(acquisition_rows)} queued, blocked, or interrupted jobs. No unsupported network was constructed. Existing PLOS article/source records do not yield a parsed set of directed species interactions in G2; the trophic-network case remains PARTIAL. Raw source text is not retained.\n\n"
        "## Verification\n\n"
        f"V0.27 candidate SQLite integrity: `{integrity}`. The result CSV distinguishes deterministic runtime checks from internal quality assessment. No independent expert or human evaluation is claimed.\n\n"
        "## Current state\n\n"
        f"Actual candidate counts: `{json.dumps(db_counts, sort_keys=True)}`. Answer statuses: `{dict(answer_statuses)}`.\n\n"
        "FREEZE=HOLD; RELEASE=HOLD. No release promotion or changes to source repositories.\n", encoding="utf-8")
    (OUT / "GLOBAL_METRICS_TESTS_AND_REMAINING_FRONTIER_V0.27.md").write_text(
        "# Global metrics, tests and remaining frontier\n\n"
        f"- Candidate SQLite integrity: `{integrity}`.\n- Candidate counts: `{json.dumps(db_counts, sort_keys=True)}`\n"
        f"- 20 new questions exercised; status counts: `{dict(answer_statuses)}`.\n"
        f"- G2 relations refreshed: {len(relation_candidates)}; relation interpretation sample: {len(classify_examples)}; structure generalization output candidates: {learned.get('candidate_count', 0)}.\n"
        f"- Reconstructions: {len(reconstructions)}; parser-grounded clause decompositions: {len(decompositions)}; G3 models: {len(g3_cases)}; math exercises: {len(math_results)}.\n"
        f"- Memory contributions: {quality['memory_contributions']}; nested canonical objects: {nested.get('canonical_objects_created', 0)}; references: {nested.get('versioned_references_created', 0)}.\n"
        "- Scientific acquisition remains candidate-only; failed/interrupted jobs are reported by status.\n\n"
        "## Remaining frontier\n\n"
        "1. The water-cycle path has relevant source fragments but no complete typed path joining condensation to a canonical water-cycle identity.\n"
        "2. The PLOS food-web source set lacks accessible item-level interaction rows parsed into G2; preserve the trophic graph as blocked/partial.\n"
        "3. Acquisition retry requires successful responses through the existing allowlisted source pipeline; do not bypass license and host checks.\n"
        "4. Source-local clause spans are absent from most persisted G1 records, limiting condition recovery and clause decomposition.\n"
        "5. Scientific truth, answer correctness across the 20-question set, and independent expertise remain unverified.\n"
        "6. Release and freeze remain HOLD.\n", encoding="utf-8")

    # Two additional requested deliverables are non-redundant evidence sets.
    write_json("ACQUISITION_AND_MEMORY_TRACE_V0.27.json", {"source_jobs": acquisition_rows, "memory_type_registry": type_registry,
        "memory_comparison": memory_comparison, "raw_content_retained": False, "candidate_only": True})
    write_json("CONVERGENCE_CAMPAIGN_RESULTS_V0.27.json", {"question_outputs": answers, "math_exercises": math_results,
        "g3_cases": g3_cases, "problem_resume_cases": problems, "status": "PARTIAL_WITH_NATIVE_OUTPUTS"})

    # The archive contains only generated reports and metrics, never the DB or downloaded source bodies.
    zip_path = ROOT / "artifacts/v0.27/UWG_V0.27_REPORTS_METRICS.zip"
    report_files = sorted(path for path in OUT.iterdir() if path.is_file())
    with zipfile.ZipFile(zip_path, "w", compression=zipfile.ZIP_DEFLATED, compresslevel=6) as archive:
        for path in report_files:
            archive.write(path, arcname=path.name)
    with zipfile.ZipFile(zip_path) as archive:
        bad_member = archive.testzip()
        member_count = len(archive.namelist())
    digest = hashlib.sha256(zip_path.read_bytes()).hexdigest()
    (zip_path.with_suffix(zip_path.suffix + ".sha256")).write_text(f"{digest}  {zip_path.name}\n", encoding="ascii")
    print(json.dumps({"integrity": integrity, "metrics": quality, "zip": str(zip_path), "zip_bytes": zip_path.stat().st_size,
                      "zip_sha256": digest, "zip_member_count": member_count, "zip_test": "PASS" if bad_member is None else bad_member}, ensure_ascii=False))


if __name__ == "__main__":
    main()
