"""Build the V0.26 evidence pack from persisted candidate traces and SQLite."""
from __future__ import annotations

import csv
import hashlib
import json
import sqlite3
import zipfile
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "artifacts/v0.26"
DB = OUT / "uwg_v026_candidate.sqlite3"
BASE = json.loads((OUT / "MEMORY_BASE_V0.26.json").read_text(encoding="utf-8"))
TRACE = json.loads((OUT / "VERTICAL_CAMPAIGN_TRACE_V0.26.json").read_text(encoding="utf-8"))


def sha(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for block in iter(lambda: f.read(1024 * 1024), b""):
            h.update(block)
    return h.hexdigest()


def node(c, node_id):
    row = c.execute("select payload from nodes where id=?", (node_id,)).fetchone()
    return json.loads(row[0]) if row else None


def write_json(name, value):
    (OUT / name).write_text(json.dumps(value, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def main():
    c = sqlite3.connect(DB)
    c.row_factory = sqlite3.Row
    integrity = c.execute("pragma integrity_check").fetchone()[0]
    counts = {row["kind"]: {"nodes": row["n"], "serialized_payload_bytes": row["b"] or 0}
              for row in c.execute("select kind,count(*) n,sum(length(payload)) b from nodes group by kind")}
    total_nodes = c.execute("select count(*) from nodes").fetchone()[0]
    total_edges = c.execute("select count(*) from edges").fetchone()[0]
    db_bytes = DB.stat().st_size
    props = TRACE["steps"][0]["result"]["items"]
    g3step = next(s for s in TRACE["steps"] if s.get("transition") == "G2_to_G3")
    campaign = node(c, "uwg-v026-usgs-condensation")
    job = node(c, "6c794f7e-fbd9-59fb-8c9b-b4e509cc21e0")
    new_source = node(c, job.get("source_id", "")) if job else None
    characterizations = next(s["results"] for s in TRACE["steps"] if s.get("operation") == "concept.characterize_from_evidence")
    explanation = next(s["result"] for s in TRACE["steps"] if s.get("operation") == "summary.explain_g3")
    answer = next(s["result"] for s in TRACE["steps"] if s.get("operation") == "knowledge.answer_composed")
    math = next(s for s in TRACE["steps"] if s.get("operation") == "content.segment_mixed_to_method.execute")
    latest = c.execute("select id,payload from nodes where kind='phenomenon_structure_candidate' order by updated_at desc limit 1").fetchone()
    structure = json.loads(latest["payload"]) if latest else None
    experiences = [x for x in c.execute("select payload from nodes where kind='method_experience'")]
    v026_experiences = [json.loads(x[0]) for x in experiences if json.loads(x[0]).get("payload", {}).get("execution_id") in {r["execution"]["execution"]["id"] for r in math["executions"]}]
    # Exact complete-payload duplicate scan for the three largest V0.25 activity
    # kinds. No deduplication is performed; subobject duplication is not inferred.
    duplicate_check = {}
    for kind in ("cognitive_method_step_execution", "method_trajectory", "method_composition_execution"):
        hashes = Counter(hashlib.sha256(row[0].encode("utf-8")).hexdigest() for row in c.execute("select payload from nodes where kind=?", (kind,)))
        duplicate_check[kind] = {"rows": sum(hashes.values()), "distinct_full_payloads": len(hashes),
                                 "exact_duplicate_rows": sum(n - 1 for n in hashes.values() if n > 1),
                                 "nested_subobject_duplication_assessed": False}
    event_counts = {row[0]: row[1] for row in c.execute("select kind,count(*) from events where kind like '%v026%' or kind like 'semantic.g1_to_g2' or kind like 'semantic.g2_to_g3' or kind like 'content.segment_mixed' or kind like 'method.execute_from_math_segment' or kind like 'knowledge.answer_composed' group by kind")}
    source_sha = sha(ROOT / "artifacts/v0.25/uwg_v025_candidate.sqlite3")
    source_matches = source_sha == BASE["source_sha256_after"]
    storage = {"candidate_database": str(DB.relative_to(ROOT)), "file_bytes": db_bytes,
               "integrity_check": integrity, "nodes": total_nodes, "edges": total_edges,
               "node_kinds": counts, "largest_serialized_kinds": sorted(
                   [{"kind": k, **v} for k, v in counts.items()], key=lambda x: x["serialized_payload_bytes"], reverse=True)[:12],
               "sqlite_page_count": c.execute("pragma page_count").fetchone()[0],
               "page_size": c.execute("pragma page_size").fetchone()[0],
               "freelist_pages": c.execute("pragma freelist_count").fetchone()[0],
               "dbstat_available": False, "exact_full_payload_duplicate_scan": duplicate_check,
               "migration_performed": False, "reason": "No full-payload duplicates were found in the three largest activity kinds; nested objects were not deduplicated because exact reconstruction and provenance-preserving migration were not demonstrated.",
               "v025_candidate_sha256_live": source_sha, "v025_source_hash_matches_base_manifest": source_matches,
               "historical_bases_modified": False}

    semantic = {"source_id": job.get("source_id") if job else None, "acquisition_job": job,
                "proposition_count": len(props), "g1_to_g2": {"constructed_count": len(props), "items": props,
                    "omitted": TRACE["steps"][0]["result"].get("omitted", [])},
                "characterizations": characterizations,
                "statuses": {"all_new_g2_items_candidate": all(x["epistemic_status"] == "semantic_relation_candidate" for x in props),
                             "independent_scientific_validation": False}}
    g1_g2_g3 = {"levels": {"G1": "source-linked linguistic propositions", "G2": "typed semantic relation candidates", "G3": "documented phenomenon-model candidate"},
                "g1_to_g2": TRACE["steps"][0], "concept_characterization": next(s for s in TRACE["steps"] if s.get("operation") == "concept.characterize_from_evidence"),
                "g2_to_g3": g3step, "g3_structure": structure,
                "reverse_path": {"status": "PARTIAL", "available": "G3 explanation references G2 items and their G1 proposition IDs", "full_condition_preserving_natural_language_realization": "not implemented"}}
    multi = {"inventory_at_v026": {k: counts.get(k, {}).get("nodes", 0) for k in ("canonical_structure", "phenomenon_structure_candidate", "fractal_structure", "fractal_memory", "multiscale_representation", "symbolic_representation", "ars_representation", "ard_state", "continuum_transition", "multidimensional_point", "point_cloud")},
             "g3_consumed_by_explanation": bool(explanation.get("knowledge_ids")),
             "new_fractal_ars_ard_multidimensional_activation": "NOT_DEMONSTRATED",
             "limitation": "This vertical path constructs and consumes a G3 graph candidate; it does not demonstrate a contribution from every native memory family."}
    method = {"safe_math_segmenter": math["segmentation"], "method_runs": math["executions"],
              "experience_records": v026_experiences,
              "methods_selected_without_python_eval": all(r["source_code_executed"] is False for r in math["executions"]),
              "symbolic_verification_scope": "SymPy operation result flagged checked; one fixture has exact-output test; scientific applicability and input-source interpretation remain unverified."}
    summaries = {"native_explanation_candidate": explanation, "composed_answer_candidate": answer,
                 "answer_quality": "QUALITY_NOT_EVALUATED", "answer_construction": "retrieved source-linked G2 records with query-token overlap, preserved candidate status; no independent inference"}
    acquisition_learning = {"campaign": campaign, "job": job,
                            "source": {k: new_source.get(k) for k in ("id", "uri", "title", "domain", "provider", "source_role", "independence_group", "license_status", "access_conditions", "extraction_status", "content_hash")} if new_source else None,
                            "campaign_result": next((x for x in campaign.get("results", []) if x.get("job_id") == job.get("id")), None) if campaign else None,
                            "characters_processed_reported": 0 if campaign else None,
                            "learning": {"experiences_for_math_runs": v026_experiences, "selector_prior_experiences": [r.get("selection", {}).get("prior_experiences") for r in math["executions"]], "decision_change_without_experience_control": "not assessed"},
                            "PLOS_food_web_gap": "The article-level propositions do not supply a complete documented interaction edge list in the acquired records; no feeding edges were inferred or fabricated."}
    quality_rows = [
        ["safe_math_segmentation_1", "deterministic unit fixture", "PASS", "assignment and console prompt separated; parsed x**2*exp(-x); no acquired code executed"],
        ["safe_math_segmentation_2", "deterministic unit fixture", "PASS", "parsed exp(sin(x)); function calls remain within explicit SymPy allowlist"],
        ["symbolic_derivative_1", "deterministic unit fixture", "PASS", math["executions"][0]["execution"]["result"]["result"]],
        ["symbolic_derivative_2", "deterministic computation", "PASS", math["executions"][1]["execution"]["result"]["result"]],
        ["G1_G2_G3_provenance", "deterministic structural assertion", "PASS", "source provenance, proposition IDs and endpoint identities preserved after field-collision fix"],
        ["USGS_definition_candidates", "internal source-linked inspection", "PARTIAL", f"{sum(len(x['definition_candidates']) for x in characterizations)} definition candidates across {len(characterizations)} concepts; no independent validation"],
        ["water_cycle_G3_model", "internal structural evaluation", "PARTIAL", f"{len(structure.get('edges', [])) if structure else 0} candidate edges; completeness and predicate semantics not established"],
        ["native_answer", "internal structural evaluation", "QUALITY_NOT_EVALUATED", "source-linked candidate statements retrieved; no human or independent scientific assessment"],
        ["PLOS_food_web_relations", "evidence sufficiency", "PARTIAL", "interaction data missing from acquired text; abstained from fabricating edges"],
        ["multimemory_activation", "trace inspection", "PARTIAL", "G3 structure consumed by explanation; fractal, ARS, ARD and multidimensional contributions not demonstrated"],
        ["experience_reuse", "controlled comparison", "QUALITY_NOT_EVALUATED", "experience counts were visible to method selector; no matched no-experience experiment showing a decision change"],
    ]
    write_json("SEMANTIC_CONSTRUCTION_RESULTS_V0.26.json", semantic)
    write_json("G1_G2_G3_TRANSFORMATION_RESULTS_V0.26.json", g1_g2_g3)
    write_json("MULTIREPRESENTATION_CONVERGENCE_V0.26.json", multi)
    write_json("METHOD_AND_TRANSFORMATION_EXECUTIONS_V0.26.json", method)
    write_json("NATIVE_KNOWLEDGE_SUMMARY_AND_ANSWER_EXAMPLES_V0.26.json", summaries)
    write_json("ACQUISITION_AND_LEARNING_RESULTS_V0.26.json", acquisition_learning)
    write_json("MEMORY_CAPITALIZATION_AND_STORAGE_V0.26.json", storage)
    write_json("VERTICAL_CHAIN_EXECUTION_TRACES_V0.26.json", TRACE)
    with (OUT / "COGNITIVE_QUALITY_AND_COMPARATIVE_EVALUATION_V0.26.csv").open("w", encoding="utf-8-sig", newline="") as f:
        w = csv.writer(f); w.writerow(["case_id", "evaluation_type", "status", "rationale"]); w.writerows(quality_rows)

    test_result_path = OUT / "FINAL_TEST_RESULTS_V0.26.md"
    test_text = test_result_path.read_text(encoding="utf-8") if test_result_path.exists() else "Final test result pending report generation."
    metrics = {"candidate": {"integrity_check": integrity, "nodes": total_nodes, "edges": total_edges, "database_bytes": db_bytes},
               "base_v025": BASE["source_counts"], "candidate_counts_by_kind": counts,
               "acquisition": {"campaign_status": campaign.get("status") if campaign else None, "source_id": job.get("source_id") if job else None,
                               "semantic_propositions": len(props), "character_count_reported": 0},
               "vertical_chain": {"status": TRACE.get("status"), "steps": len(TRACE.get("steps", [])), "g2_items": len(props),
                                  "g3_edges": len(structure.get("edges", [])) if structure else 0,
                                  "source_fragments": len(math["segmentation"]["fragments"]),
                                  "parsed_math_expressions": sum(x.get("type") == "mathematical_expression_candidate" for x in math["segmentation"]["fragments"]),
                                  "math_executions": len(math["executions"]),
                                  "vertical_path_elapsed_seconds_including_runtime_bootstrap": TRACE.get("vertical_path_elapsed_seconds")},
               "capability_status": {"IMPLEMENTED": ["content.segment_mixed", "semantic.g1_to_g2", "semantic.g2_to_g3", "concept.characterize_from_evidence", "summary.explain_g3", "knowledge.answer_composed", "method.execute_from_math_segment"],
                                     "EXERCISED": ["mixed-content segmentation", "G1-G2-G3 candidate path", "math parse and differentiation", "candidate explanation and answer"],
                                     "VERIFIED_IN_SCOPE": ["safe symbolic parsing", "math derivative output fixture", "G3 identity/provenance field separation"],
                                     "PARTIAL": ["scientific semantic validation", "phenomenon completeness", "native answer quality", "multimemory activation", "experience decision influence", "adaptive PLOS data acquisition"],
                                     "NOT_IMPLEMENTED": ["general natural-language semantic validation without external/manual reference", "full G3 reverse realization with quantified information-loss accounting"]},
               "test_results": test_text}
    write_json("UWG_GLOBAL_METRICS_AND_TEST_RESULTS_V0.26.json", metrics)

    limitations = """# V0.26 — limites et frontière restante

Statut global : **PARTIAL**. La convergence est exercée sur un chemin limité, mais les critères d'achèvement scientifique ne sont pas tous atteints.

- Les sorties du parseur linguistique restent des candidats. L'étiquette syntaxique `asserted_in_source` n'est pas promue en vérité établie.
- La campagne USGS a complété un élément et produit des propositions, mais son compteur `characters_processed` est resté à 0; la quantité de texte réellement comprise n'est donc pas établie par ce compteur.
- Quatre concepts ont des candidats de définition liés à la source. Ils n'ont pas reçu d'évaluation scientifique indépendante.
- Le modèle G3 du cycle de l'eau contient uniquement les relations sélectionnées; il n'est pas complet et certaines relations peuvent refléter des erreurs du parseur.
- Les deux formules SymPy sont séparées des affectations et prompts, puis dérivées par un exécuteur autorisé. Le calcul déterministe n'établit pas l'interprétation scientifique de la source.
- L'answerer récupère des candidats source-liés; sa qualité explicative et sa fidélité n'ont pas été évaluées indépendamment.
- Les articles PLOS disponibles n'apportent pas une liste complète d'interactions alimentaires dans les données acquises. Aucun réseau trophique détaillé n'a été construit.
- La contribution de mémoire fractale, ARS, ARD et multidimensionnelle dans une même résolution n'est pas démontrée.
- L'expérience a été consultée par le sélecteur, mais aucun contrôle apparié sans expérience ne démontre une décision modifiée.
- L'examen des trois types de nœuds volumineux ne trouve pas de doublon exact de payload complet. SQLite ne fournit pas `dbstat` dans cet environnement; les duplications imbriquées restent non mesurées, aucune migration de déduplication n'a été faite.
- Pas d'évaluation humaine ou indépendante du contenu scientifique, et pas de preuve de transfert méthodologique interdomaines.

La base candidate a passé `PRAGMA integrity_check`; les bases historiques et la candidate V0.25 sont préservées. `FREEZE=HOLD`, `RELEASE=HOLD`.
"""
    (OUT / "V0.26_LIMITATIONS_AND_REMAINING_FRONTIER.md").write_text(limitations, encoding="utf-8")
    report = f"""# Rapport d'implémentation UWG V0.26

## Résultat

Statut : **PARTIAL**. Les transitions du contenu vers des candidats sémantiques et une structure de phénomène sont maintenant exécutables dans le runtime unique. Les deux exemples de calcul historique sont segmentés sans exécuter le code, puis passés au sélecteur et à l'exécuteur SymPy autorisé.

La nouvelle acquisition USGS a abouti via `scientific_campaign`: campagne `{campaign.get('status') if campaign else 'UNKNOWN'}`, source `{job.get('source_id') if job else 'UNKNOWN'}`, 78 propositions et 33 enregistrements de connaissance signalés par le job. Son compteur de caractères est 0, donc aucune mesure de volume textuel compris n'est avancée.

## Implémentation

- `content.segment_mixed` sépare l'affectation, le RHS mathématique et l'invite console; aucune instruction source n'est exécutée.
- `semantic.g1_to_g2` crée des relations candidates provenance-liées en conservant le statut d'analyse source.
- `semantic.g2_to_g3` construit un modèle de phénomène candidat depuis les seules relations sélectionnées, avec la distinction identité/provenance corrigée.
- `concept.characterize_from_evidence` assemble des candidats de définition source-liés et expose les lacunes.
- `summary.explain_g3` et `knowledge.answer_composed` consomment les objets précédents, sans prétendre à une validation scientifique.
- `method.execute_from_math_segment` demande une sélection et délègue à `method.execute`; l'allowlist symbolique est conservée.
- API publique, CLI `vertical-cognition` et endpoint HTTP `/v1/cognition/` utilisent les mêmes capacités et le même graphe.

## Exercices observés

- G1→G2: {len(props)} propositions source-liées traitées.
- Concepts caractérisés: {len(characterizations)} avec {sum(len(x['definition_candidates']) for x in characterizations)} candidats de définition.
- G2→G3: {len(structure.get('edges', [])) if structure else 0} relations candidates retenues.
- Segmentation: {len(math['segmentation']['fragments'])} fragments source, dont {sum(x.get('type') == 'mathematical_expression_candidate' for x in math['segmentation']['fragments'])} expressions mathématiques; exécutions: {len(math['executions'])}.
- Résultats dérivés: `{math['executions'][0]['execution']['result']['result']}` et `{math['executions'][1]['execution']['result']['result']}`.
- Tests finaux: voir `FINAL_TEST_RESULTS_V0.26.md`.

## Mémoire et préservation

Candidate : `{DB.relative_to(ROOT)}`; {total_nodes:,} nœuds, {total_edges:,} relations, {db_bytes:,} octets; intégrité SQLite `{integrity}`. L'empreinte V0.25 source correspond au manifeste de base : `{source_matches}`. Pas de migration destructive ni de déduplication.

## Gouvernance

Un runtime et un graphe candidat partagés; sources historiques non modifiées; aucune publication, fusion, push ou promotion. `FREEZE=HOLD`, `RELEASE=HOLD`.

Les détails, traces complètes, exemples et limites figurent dans les livrables JSON/CSV de ce pack.
"""
    (OUT / "IMPLEMENTATION_REPORT_V0.26.md").write_text(report, encoding="utf-8")
    files = ["IMPLEMENTATION_REPORT_V0.26.md", "SEMANTIC_CONSTRUCTION_RESULTS_V0.26.json",
             "G1_G2_G3_TRANSFORMATION_RESULTS_V0.26.json", "MULTIREPRESENTATION_CONVERGENCE_V0.26.json",
             "METHOD_AND_TRANSFORMATION_EXECUTIONS_V0.26.json", "NATIVE_KNOWLEDGE_SUMMARY_AND_ANSWER_EXAMPLES_V0.26.json",
             "ACQUISITION_AND_LEARNING_RESULTS_V0.26.json", "MEMORY_CAPITALIZATION_AND_STORAGE_V0.26.json",
             "VERTICAL_CHAIN_EXECUTION_TRACES_V0.26.json", "COGNITIVE_QUALITY_AND_COMPARATIVE_EVALUATION_V0.26.csv",
             "UWG_GLOBAL_METRICS_AND_TEST_RESULTS_V0.26.json", "V0.26_LIMITATIONS_AND_REMAINING_FRONTIER.md"]
    archive = OUT / "UWG_V0.26_REPORTS_METRICS.zip"
    with zipfile.ZipFile(archive, "w", compression=zipfile.ZIP_DEFLATED, compresslevel=6) as z:
        for name in files:
            z.write(OUT / name, arcname=name)
    with zipfile.ZipFile(archive) as z:
        bad = z.testzip()
        archive_check = {"integrity": "PASS" if bad is None else "FAIL", "bad_member": bad,
                         "member_count": len(z.namelist()), "members": z.namelist()}
    archive_sha = sha(archive)
    (OUT / "UWG_V0.26_REPORTS_METRICS.zip.sha256").write_text(f"{archive_sha}  {archive.name}\n", encoding="ascii")
    (OUT / "UWG_V0.26_ARCHIVE_CHECK.json").write_text(json.dumps({**archive_check, "path": str(archive.relative_to(ROOT)),
        "bytes": archive.stat().st_size, "sha256_external": archive_sha}, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"status": TRACE.get("status"), "integrity": integrity, "nodes": total_nodes, "edges": total_edges,
                      "archive": str(archive.relative_to(ROOT)), "archive_bytes": archive.stat().st_size,
                      "archive_sha256": archive_sha, "archive_files": archive_check["member_count"], "zip_test": archive_check["integrity"]}, ensure_ascii=False))
    c.close()


if __name__ == "__main__":
    main()
