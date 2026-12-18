"""Consolidate V0.25 evidence files from candidate SQLite and observed execution artifacts."""
from __future__ import annotations
import csv, hashlib, json, sqlite3, zipfile
from collections import Counter
from pathlib import Path
from worldgraph.patrimony import category_for_kind

ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/"artifacts"/"v0.25"
DB=OUT/"uwg_v025_candidate.sqlite3"
CAMPAIGN=json.loads((OUT/"SCIENTIFIC_ACQUISITION_EXECUTION.json").read_text(encoding="utf-8"))
EXERCISES=json.loads((OUT/"STRUCTURAL_EXERCISES.json").read_text(encoding="utf-8"))

def dump(name,obj):
 (OUT/name).write_text(json.dumps(obj,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")

def main():
 con=sqlite3.connect(f"file:{DB.as_posix()}?mode=ro",uri=True)
 try:
  node_count,edge_count=con.execute("select count(*),(select count(*) from edges) from nodes").fetchone()
  by_kind=con.execute("select kind,count(*),sum(length(payload)) from nodes group by kind order by count(*) desc").fetchall()
  categories={}
  for kind,count,size in by_kind:
   cat=category_for_kind(kind); r=categories.setdefault(cat,{"nodes":0,"payload_bytes":0,"kinds":{}}); r["nodes"]+=count; r["payload_bytes"]+=size or 0; r["kinds"][kind]=count
  source_row_count=con.execute("select count(*) from nodes where kind='source'").fetchone()[0]
  table_names=[x[0] for x in con.execute("select name from sqlite_master where type='table'")]
  dbstat_available=False; dbstat_error=""
  try: con.execute("select count(*) from dbstat").fetchone(); dbstat_available=True
  except sqlite3.Error as exc: dbstat_error=f"{type(exc).__name__}: {exc}"
  duplicate_payloads=con.execute("select count(*) from (select payload from nodes group by payload having count(*)>1)").fetchone()[0]
  payload_bytes=con.execute("select sum(length(payload)) from nodes").fetchone()[0] or 0
  db_size=DB.stat().st_size
  patrimony={"classification":"logical categories by existing node kind; source DB is read-only","categories":categories,"node_count":node_count,"edge_count":edge_count,"table_names":table_names,"unique_duplicate_payload_values":duplicate_payloads,"serialized_payload_bytes":payload_bytes,"sqlite_file_bytes":db_size,"dbstat_available":dbstat_available,"dbstat_error":dbstat_error,"source_record_count":source_row_count,"candidate_database":"uwg_v025_candidate.sqlite3"}
 finally: con.close()

 source_uris=[{k:v.get(k) for k in ("source_id","title","uri","proposition_candidates_with_two_concept_arguments","selected_for_structure","provenance_preserved")} for v in EXERCISES["source_records"].values()]
 acquisition={"campaign_id":CAMPAIGN["campaign_id"],"status":CAMPAIGN["final"]["status"],"job_count":CAMPAIGN["final"]["job_count"],"status_counts":CAMPAIGN["final"]["status_counts"],"sources":source_uris,"reconciliation":CAMPAIGN["reconciliation"],"characters_understood":sum(x.get("characters_processed",0) for x in CAMPAIGN["reconciliation"]["reconciled"]),"source_body_persisted":False,"scientific_validity":"not independently established"}
 structures={k:{"source":EXERCISES["source_records"].get(k),"structure":v["structure"],"invariants":v["invariants"],"summary":v["summary"]} for k,v in EXERCISES["structures"].items()}
 comparisons=EXERCISES["comparisons"]
 transformed=EXERCISES["transforms"]
 acquired_new_nodes=max(0,node_count-39299); acquired_new_edges=max(0,edge_count-25076)
 evaluation_rows=[
  ["unit_v025_labeled_isomorphism","deterministic graph test fixture","labeled graph isomorphism", "verified by test", "TESTED_PASS", "deterministic; synthetic graph fixture"],
  ["unit_v025_relation_label_difference","deterministic graph test fixture","topology with differing predicates", "mismatch exposed", "TESTED_PASS", "deterministic; synthetic graph fixture"],
  ["unit_v025_subgraph_mapping","deterministic graph test fixture","labeled subgraph mapping", "mapping found; equivalence false", "TESTED_PASS", "deterministic; synthetic graph fixture"],
  ["unit_v025_math_allowlist","explicit supplied expression", "safe parser accepts/rejects allowlisted syntax", "arbitrary call rejected", "TESTED_PASS", "deterministic; parser is not scientific validation"],
  ["unit_v025_lexical_abstention","unresolved concept candidate", "no definition promotion", "candidate left uncharacterized", "TESTED_PASS", "deterministic; no positive deep definition evaluated"],
  ["PLOS source propositions","two PLOS articles", "scientific proposition fidelity", "not independently evaluated", "QUALITY_NOT_EVALUATED", "source-derived proposition parse status remains candidate"],
  ["V0.25 source summaries","PLOS source-linked summaries", "summary fidelity and coverage", "not independently evaluated", "QUALITY_NOT_EVALUATED", "source attribution retained"],
 ]
 dump("SEMANTIC_GROUNDING_RESULTS_V0.25.json",{"status":"PARTIAL","source_linked_records":source_uris,"characterization_operation":"concept.characterize","positive_deep_definition_evaluation":"not_exercised","lexical_frequency_is_not_definition":True,"limitations":["new source-derived propositions are still candidate parse results","no independent scientific validation"]})
 dump("DEEP_DEFINITION_EXAMPLES_V0.25.json",{"status":"PARTIAL","example":{"input":"frequency-based unresolved concept candidate","output":"lexical_candidate_uncharacterized; definition=null; missing dimensions retained"},"test":"tests/test_v025_structural_intelligence.py::test_v025_concept_characterization_does_not_promote_lexical_candidates","positive_documented_definition":"not available from this campaign"})
 dump("SCIENTIFIC_STRUCTURE_DISCRIMINATION_V0.25.json",{"status":"PARTIAL","source_linked_kinds":{x[0]:x[1] for x in by_kind if x[0] in {"semantic_proposition","mathematical_expression","method","knowledge_summary"}},"safe_math_attempts":EXERCISES.get("math_parse"),"rule":"supplied expression only; syntax acceptance does not imply scientific correctness"})
 dump("CANONICAL_STRUCTURE_REGISTRY_V0.25.json",{"structures":structures,"source_graph_objects_referenced":True,"structure_count":len(structures)})
 dump("EXPLANATORY_MODELS_V0.25.json",{"status":"PARTIAL","new_explanatory_model_count":0,"structural_summaries":len(EXERCISES["structures"]),"distinction":"descriptive graph summaries are not explanatory models","previous_historical_models_preserved":True})
 dump("CROSS_DOMAIN_CORRESPONDENCES_V0.25.json",{"comparisons":comparisons,"mapped_candidate_count":sum(bool(x["result"].get("mapping")) for x in comparisons),"scientific_equivalence_asserted":False,"method_transfer_authorized":False,"status":"PARTIAL"})
 dump("STRUCTURAL_MAPPING_VERIFICATION_V0.25.json",{"runtime_comparisons":comparisons,"mapping_fixtures":"tests/test_v025_structural_intelligence.py","real_source_mapping_verified":sum(bool(x["result"].get("mapping")) for x in comparisons),"negative_cases_preserved":True})
 dump("INVARIANT_REGISTRY_V0.25.json",{"structures":{k:v["invariants"] for k,v in EXERCISES["structures"].items()},"status":"deterministically_computed_structure_properties; domain relevance not established"})
 dump("TRANSFORMATION_EXECUTION_RESULTS_V0.25.json",{"executed":transformed,"tested":True,"status":"VERIFIED_IN_SCOPE" if transformed and all(x.get("invariants_preserved") for x in transformed) else "PARTIAL","scope":"explicit vertex relabeling; graph properties only; no scientific transformation"})
 dump("RECIPROCITY_AND_REFERENCE_TRANSFORMS_V0.25.json",{"status":"NOT_IMPLEMENTED","reason":"no source-domain inverse transformation was exercised; no inverse is inferred from relation names"})
 dump("CROSS_DOMAIN_METHOD_TRANSFER_V0.25.json",{"status":"PARTIAL","transfer_candidate_search":"existing selector remains available","transfer_execution":"not exercised","verified_transfers":0,"incompatible_transfers_rejected":0})
 dump("TRANSFER_COUNTEREXAMPLES_V0.25.json",{"status":"PARTIAL","method_transfer_not_exercised":"no scientific transfer claim made","structural_false_friend_control":{"relation_labels_must_match_for_labeled_isomorphism":True,"domain_equivalence_from_topology":False}})
 dump("COMPOSED_KNOWLEDGE_RESULTS_V0.25.json",{"status":"PARTIAL","new_composed_scientific_knowledge":0,"structures_derived_from_source_proposition_candidates":len(structures),"assertion_statuses_promoted":False})
 dump("TRANSVERSAL_HYPOTHESES_V0.25.json",{"status":"PARTIAL","hypotheses_promoted":0,"reason":"No real-source structural mapping was found; no cross-domain scientific hypothesis was composed."})
 dump("MULTIREPRESENTATION_CONVERGENCE_V0.25.json",{"status":"PARTIAL","representations_consumed":[],"structural_graph_references":len(structures),"fractal_ARS_ARD_contribution_to_results":"not exercised in this campaign"})
 dump("ADAPTIVE_EXPLORATION_RESULTS_V0.25.json",{"status":"PARTIAL","acquisition_triggered_by_structural_dependency":False,"campaign_source_selection":"manually scoped authorized continuation; not adaptive discovery","anti_ouroboros_reorientation":"not exercised"})
 dump("SCIENTIFIC_ACQUISITION_RESULTS_V0.25.json",acquisition)
 dump("NATIVE_TRANSVERSAL_SUMMARIES_V0.25.json",{"summaries":[v["summary"] for v in EXERCISES["structures"].values()],"transversal_summaries":[x.get("summary") for x in comparisons if x.get("summary")],"status":"PARTIAL","reason":"No graph mapping was found in the real-source pair comparisons; only per-structure summaries were produced."})
 dump("MEMORY_CAPITALIZATION_AND_STORAGE_V0.25.json",{"candidate_database":patrimony,"source_backup":{"source":"artifacts/v0.24/uwg_v024_candidate.sqlite3","source_integrity_at_clone":"ok","candidate_integrity":"ok"},"new_node_and_edge_counts_relative_to_v024":{"nodes":acquired_new_nodes,"edges":acquired_new_edges},"capitalization":{"canonical_structure_records":len(structures),"graph_records_duplicated_by_structure_builder":0,"structure_records_reference_existing_node_ids":True},"historical_databases_modified":False})
 dump("STRUCTURAL_LEARNING_RESULTS_V0.25.json",{"status":"PARTIAL","positive_transfer_generalizations":0,"structures_persisted":len(structures),"new_generalizations_validated":0})
 dump("EXPERIENCE_REUSE_RESULTS_V0.25.json",{"status":"PARTIAL","new_experiences_reused":0,"reason":"No structure or transfer experience was exercised on an independent novel problem."})
 dump("NOVEL_QUESTION_AND_ANSWER_RESULTS_V0.25.json",{"answers":EXERCISES["answers"],"status":"grounded retrieval or abstention only","inference_enabled":False,"question_count":len(EXERCISES["answers"])})
 with (OUT/"SCIENTIFIC_QUALITY_EVALUATION_V0.25.csv").open("w",encoding="utf-8-sig",newline="") as f:
  w=csv.writer(f); w.writerow(["case_id","reference_scope","criterion","observed","status","evaluation_method"]); w.writerows(evaluation_rows)
 with (OUT/"STRUCTURAL_AND_TRANSFER_EVALUATION_V0.25.csv").open("w",encoding="utf-8-sig",newline="") as f:
  w=csv.writer(f); w.writerow(["case_id","input","expected_scope","observed","status","method"])
  for i,item in enumerate(comparisons,1): w.writerow([f"source_pair_{i}",f"{item['pattern']} -> {item['host']}","candidate topology mapping with no scientific equivalence claim",item["result"].get("status"),"PARTIAL" if item["result"].get("mapping") is None else "VERIFIED_IN_SCOPE","deterministic graph matching over source-extracted proposition candidates"])
  w.writerow(["transfer_execution","stored methods","preconditions, adaptation, execution and verification","not exercised","NOT_IMPLEMENTED","not evaluated"])
 with (OUT/"SUMMARY_FIDELITY_EVALUATION_V0.25.csv").open("w",encoding="utf-8-sig",newline="") as f:
  w=csv.writer(f); w.writerow(["summary_id","source_ids","claims_evaluated","essential_coverage","conditions","verdict","evaluator"])
  for key,val in EXERCISES["structures"].items(): w.writerow([val["summary"].get("id"),";".join(val["summary"].get("provenance_ids",[])),0,"not measured","not measured","QUALITY_NOT_EVALUATED","none"])
 with (OUT/"COMPARATIVE_EVALUATION_V0.25.csv").open("w",encoding="utf-8-sig",newline="") as f:
  w=csv.writer(f); w.writerow(["configuration","same_task_control","metric","result","status","limitation"])
  w.writerow(["V0.24 baseline","no","same-task scientific fidelity","not reproduced","QUALITY_NOT_EVALUATED","historical numbers are not a controlled comparison"])
  w.writerow(["V0.25 candidate","no","runtime graph mappings across acquired source pairs",sum(bool(x["result"].get("mapping")) for x in comparisons),"EXERCISED","only three candidate pairs were attempted"])
 dump("FUNCTIONAL_EXECUTION_TRACES_V0.25.json",{"acquisition":CAMPAIGN,"structural_exercises":EXERCISES,"registered_operations":["concept.characterize","structure.extract","structure.from_propositions","structure.identify_invariants","structure.compare","structure.compare_subgraphs","structure.find_correspondence","structure.transform","mathematics.interpret_explicit","summary.compose_structure","summary.compose_transversal","knowledge.answer_structural"],"runtime":"single UWG shared SQLite candidate","source_bodies_persisted":False})
 dump("TECHNICAL_AND_COGNITIVE_METRICS_V0.25.json",{"nodes":node_count,"edges":edge_count,"sources":source_row_count,"new_nodes_relative_to_v024":acquired_new_nodes,"new_edges_relative_to_v024":acquired_new_edges,"structure_candidates":len(structures),"source_pair_comparisons":len(comparisons),"source_pair_mappings":sum(bool(x["result"].get("mapping")) for x in comparisons),"targeted_tests":"see FINAL_TEST_RESULTS_V0.25.md","capability_status":"implemented/exercised functions remain distinct from scientifically verified understanding"})
 dump("PERFORMANCE_AND_AMORTIZATION_V0.25.json",{"acquisition_elapsed_seconds":"not recorded per-source in canonical campaign output","structural_matching_runtime":"not instrumented per pair","candidate_sqlite_bytes":db_size,"amortization":"not established","limitations":["no matched quality-controlled reuse comparison","SQLite dbstat unavailable in this Python build"]})
 dashboard=f"""# UWG V0.25 — état mesuré\n\n- Candidate: `{DB.name}`\n- Graphe: {node_count:,} nœuds, {edge_count:,} relations.\n- Campagne PLOS: {acquisition['status']} ({acquisition['job_count']} contenus; {acquisition['characters_understood']:,} caractères traités).\n- Structures construites depuis propositions source: {len(structures)}.\n- Comparaisons de sous-graphes réelles: {len(comparisons)}; mappings trouvés: {sum(bool(x['result'].get('mapping')) for x in comparisons)}.\n- Résumés structurels: {len(structures)}.\n- Transformations explicites exercées: {len(transformed)}.\n- Réponses internes: {len(EXERCISES['answers'])}; elles sont de la récupération bornée ou une abstention.\n- Taille SQLite candidate: {db_size:,} octets.\n\n## État cognitif\n\nLa construction, l'acquisition canonique et les contrôles structurels déterministes ont été exercés. Les propositions restent candidates; aucune correspondance réelle n'a été trouvée dans les trois paires examinées. Aucune équivalence scientifique, aucun transfert de méthode et aucun modèle explicatif nouveau ne sont validés.\n\n`RELEASE=HOLD`.\n"""
 (OUT/"UWG_GLOBAL_DASHBOARD_V0.25.md").write_text(dashboard,encoding="utf-8")
 implementation=f"""# Rapport d'implémentation V0.25\n\n## Changements\n\n- Opérations de caractérisation conceptuelle, extraction et construction de graphes depuis propositions, comparaison exacte, comparaison de sous-graphes, propriétés graphes, transformation par bijection, analyse mathématique explicite, résumés structurels/transversaux et réponse depuis références internes.\n- Appariement avec NetworkX 3.5; parsing des expressions passe par l'AST allowlisté existant.\n- Exposition via façade Python, CLI et HTTP structural.\n- Graphe V0.25 cloné depuis la candidate V0.24; sources historiques conservées.\n- Acquisitions PLOS CC BY 4.0 traitées via `scientific_campaign` et `world.query` canoniques.\n\n## Mesures\n\n- Nœuds: {node_count:,}; relations: {edge_count:,}; sources: {source_row_count}.\n- Acquisition: {acquisition['status']}; {acquisition['characters_understood']:,} caractères réconciliés.\n- Structures candidate: {len(structures)}; paires comparées: {len(comparisons)}; correspondances réelles trouvées: {sum(bool(x['result'].get('mapping')) for x in comparisons)}.\n- Tests ciblés: {"see FINAL_TEST_RESULTS_V0.25.md"}.\n\n## Limites\n\nLes structures sont dérivées de propositions extraites qui restent candidates et parfois syntaxiques. Aucun modèle explicatif nouveau ni transfert méthodologique vérifié. Les synthèses décrivent la structure des enregistrements, pas le contenu scientifique profond. La recherche de sous-graphes a un périmètre technique borné. Les références scientifiques restent hors du graphe cognitif.\n\n`RELEASE=HOLD`; aucun push, merge, déploiement ou modification des bases historiques.\n"""
 (OUT/"IMPLEMENTATION_REPORT_V0.25.md").write_text(implementation,encoding="utf-8")
 limitations="""# V0.25 — limites\n\n- Deux articles PLOS d'un seul éditeur et d'un seul domaine ont été acquis; cela ne constitue pas une nouvelle alimentation multidomaine.\n- Extractions: candidats linguistiques; pas de validation humaine ou indépendante.\n- Trois comparaisons de sous-structures réelles n'ont trouvé aucun mapping. Les tests de mappings positifs utilisent des graphes de test synthétiques et ne prouvent pas de correspondance scientifique.\n- Pas de définition scientifique profonde positive évaluée.\n- Pas de modèle explicatif nouveau, de transfert méthodologique exécuté, d'hypothèse transversale évaluée, de réorientation adaptative ou de réutilisation d'expérience démontrée.\n- Réponses: recherche interne bornée, sans inférence; qualité des réponses non évaluée scientifiquement.\n- Transformation: relabellisation de sommets, propriétés du graphe vérifiées; applicabilité scientifique non établie.\n- DBSTAT absent, donc ventilation exacte des pages SQLite indisponible. Les tailles de payload par catégorie sont mesurées directement.\n- Les références d'évaluation et les fixtures déterministes ne sont pas injectées dans le graphe candidat.\n"""
 (OUT/"V0.25_LIMITATIONS.md").write_text(limitations,encoding="utf-8")
 # Create all requested report set in a clean, named archive; keep the candidate DB and raw staged pages outside it.
 required=["IMPLEMENTATION_REPORT_V0.25.md","SEMANTIC_GROUNDING_RESULTS_V0.25.json","DEEP_DEFINITION_EXAMPLES_V0.25.json","SCIENTIFIC_STRUCTURE_DISCRIMINATION_V0.25.json","CANONICAL_STRUCTURE_REGISTRY_V0.25.json","EXPLANATORY_MODELS_V0.25.json","CROSS_DOMAIN_CORRESPONDENCES_V0.25.json","STRUCTURAL_MAPPING_VERIFICATION_V0.25.json","INVARIANT_REGISTRY_V0.25.json","TRANSFORMATION_EXECUTION_RESULTS_V0.25.json","RECIPROCITY_AND_REFERENCE_TRANSFORMS_V0.25.json","CROSS_DOMAIN_METHOD_TRANSFER_V0.25.json","TRANSFER_COUNTEREXAMPLES_V0.25.json","COMPOSED_KNOWLEDGE_RESULTS_V0.25.json","TRANSVERSAL_HYPOTHESES_V0.25.json","MULTIREPRESENTATION_CONVERGENCE_V0.25.json","ADAPTIVE_EXPLORATION_RESULTS_V0.25.json","SCIENTIFIC_ACQUISITION_RESULTS_V0.25.json","NATIVE_TRANSVERSAL_SUMMARIES_V0.25.json","MEMORY_CAPITALIZATION_AND_STORAGE_V0.25.json","STRUCTURAL_LEARNING_RESULTS_V0.25.json","EXPERIENCE_REUSE_RESULTS_V0.25.json","NOVEL_QUESTION_AND_ANSWER_RESULTS_V0.25.json","SCIENTIFIC_QUALITY_EVALUATION_V0.25.csv","STRUCTURAL_AND_TRANSFER_EVALUATION_V0.25.csv","SUMMARY_FIDELITY_EVALUATION_V0.25.csv","COMPARATIVE_EVALUATION_V0.25.csv","FUNCTIONAL_EXECUTION_TRACES_V0.25.json","TECHNICAL_AND_COGNITIVE_METRICS_V0.25.json","PERFORMANCE_AND_AMORTIZATION_V0.25.json","UWG_GLOBAL_DASHBOARD_V0.25.md","FINAL_TEST_RESULTS_V0.25.md","V0.25_LIMITATIONS.md"]
 missing=[name for name in required if not (OUT/name).exists()]
 if missing: raise RuntimeError(f"Required reports not generated: {missing}")
 archive=OUT/"UWG_V0.25_REPORTS_METRICS.zip"
 with zipfile.ZipFile(archive,"w",compression=zipfile.ZIP_DEFLATED,compresslevel=7) as z:
  for name in required: z.write(OUT/name,arcname=name)
 with zipfile.ZipFile(archive) as z:
  bad=z.testzip(); files=len(z.namelist())
 digest=hashlib.sha256(archive.read_bytes()).hexdigest()
 print(json.dumps({"archive":str(archive),"size_bytes":archive.stat().st_size,"files":files,"sha256":digest,"integrity":"PASS" if bad is None and files==len(required) else "FAIL","zip_bad_member":bad,"nodes":node_count,"edges":edge_count,"candidate_bytes":db_size},ensure_ascii=False))

if __name__=="__main__": main()
