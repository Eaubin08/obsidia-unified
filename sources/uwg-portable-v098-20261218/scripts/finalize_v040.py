from __future__ import annotations

import ast
import hashlib
import importlib
import json
import shutil
import sys
import zipfile
from collections import Counter,defaultdict
from pathlib import Path
import xml.etree.ElementTree as ET

ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/"artifacts"/"v0.40"
ARCHIVE=ROOT/"UWG_V0.40_REPORTS_METRICS.zip"
ACTIVE=OUT/"uwg_v040_candidate.sqlite3"
V039=ROOT/"artifacts"/"v0.39"
sys.path.insert(0,str(ROOT))
from worldgraph.runtime import RuntimeEngine
from worldgraph.universal_convergence_v040 import SPECS,FIELDS
from worldgraph.candidate_persistence_v040 import integrity_report,logical_content_sha256

def sha(path):
    h=hashlib.sha256()
    with path.open("rb") as f:
        for block in iter(lambda:f.read(1024*1024),b""): h.update(block)
    return h.hexdigest()

def dump(name,obj):
    path=OUT/name
    path.write_text(json.dumps(obj,ensure_ascii=False,indent=2,sort_keys=True),encoding="utf-8")
    return path

def regression():
    path=OUT/"pytest-final-v040.xml"; root=ET.parse(path).getroot(); suites=[root] if root.tag=="testsuite" else list(root.iter("testsuite"))
    tests=sum(int(s.attrib.get("tests",0)) for s in suites); failures=sum(int(s.attrib.get("failures",0)) for s in suites); errors=sum(int(s.attrib.get("errors",0)) for s in suites); skipped=sum(int(s.attrib.get("skipped",0)) for s in suites)
    return {"status":"TESTED_PASS" if failures==0 and errors==0 else "TESTED_FAIL","tests":tests,"passed":tests-failures-errors-skipped,"failures":failures,"errors":errors,"skipped":skipped,"report":path.name}

def code_census():
    paths=sorted((ROOT/"worldgraph").glob("*.py")); counts=Counter(); errors=[]; imports=0
    for path in paths:
        try:
            tree=ast.parse(path.read_text(encoding="utf-8")); counts["module_level_functions"]+=sum(isinstance(n,(ast.FunctionDef,ast.AsyncFunctionDef)) for n in tree.body); counts["all_function_and_async_definitions"]+=sum(isinstance(n,(ast.FunctionDef,ast.AsyncFunctionDef)) for n in ast.walk(tree)); counts["class_definitions"]+=sum(isinstance(n,ast.ClassDef) for n in ast.walk(tree)); counts["module_level_runtime_classes"]+=sum(isinstance(n,ast.ClassDef) and n.name.endswith(("Runtime","Engine","Registry","Store","Adapter")) for n in tree.body)
        except Exception as exc: errors.append({"module":path.stem,"error":str(exc)}); continue
        try: importlib.import_module(f"worldgraph.{path.stem}"); imports+=1
        except Exception as exc: errors.append({"module":path.stem,"error":f"{type(exc).__name__}: {exc}"})
    return {"source_modules":len(paths),"importable_modules":imports,**counts,"import_errors":errors}

def main():
    OUT.mkdir(parents=True,exist_ok=True)
    if not ACTIVE.is_file(): raise SystemExit("V0.40 persisted candidate is missing")
    prior=json.loads((V039/"UWG_V0.39_CAPABILITY_REGISTRY.json").read_text(encoding="utf-8")); previous=prior["capabilities"]; prior_names={x["name"] for x in previous}
    engine=RuntimeEngine(":memory:")
    try: descriptors=engine.registry.descriptors()
    finally: engine.close()
    current={x["name"]:x for x in descriptors}; current_names=set(current); new_names={f"{key}_v040" for _,key,_ in SPECS}
    if len(prior_names)!=1000 or not prior_names<=current_names: raise SystemExit("V0.39 1000-contract baseline was not preserved")
    if len(SPECS)!=14 or len(new_names)!=14 or not new_names<=current_names or len(current_names)!=1014: raise SystemExit(f"Unexpected V0.40 runtime inventory: {len(current_names)}")

    by_family=defaultdict(list)
    for row in previous:
        family=row.get("family") or "UNCLASSIFIED"
        by_family[family].append({**row,"classification":"preserved_v039_contract","preserved_in_v040":True})
    additions=[]
    for family,key,description in SPECS:
        fields=FIELDS[key]; desc=current[f"{key}_v040"]
        row={"schema_version":"1.0","name":f"{key}_v040","operation_id":key,"family":family,"version":"0.40","description":description,"status":"IMPLEMENTED","runtime_connected":True,"inputs":fields[0],"outputs":fields[1],"runtime_inputs":desc.get("inputs",[]),"runtime_outputs":desc.get("outputs",[]),"classification":"new_substantial_capability","execution_status":"see persisted and isolated execution receipts","limitations":"Graph-derived views are bounded; search hits are candidates; relation integration preserves reviewed_candidate and does not modify KX108 authority."}
        additions.append(row); by_family[family].append(row)
    cumulative=[*previous,*additions]
    dump("UWG_V0.40_CAPABILITY_REGISTRY.json",{"version":"V0.40","status":"PARTIAL_BUILD_CHECKPOINT","baseline_v039_contracts":len(prior_names),"preserved_v039_contracts":len(prior_names),"new_v040_substantial_operations":len(additions),"deepened_existing_v039_responsibilities":0,"runtime_descriptor_count":len(descriptors),"new_responsibility_count":len(additions),"global_expansion_remains_open":True,"capabilities":cumulative})

    queue=json.loads((V039/"UWG_FUNCTIONAL_EXPANSION_QUEUE_V0.39.json").read_text(encoding="utf-8")); queue["version"]="V0.40"; queue["checkpoint_status"]="PARTIAL_BUILD_CHECKPOINT"; queue["baseline_contracts_v039"]=1000; queue["preserved_contracts_v039"]=len(prior_names); queue["new_v040_operations"]=len(additions); queue["runtime_descriptors_v040"]=len(descriptors); queue["mission"]= "UNIVERSAL_WORLD_CONVERGENCE"; queue["universal_completion_claimed"]=False
    for item in queue.get("families",[]):
        fid=item.get("id"); item["v040_operations"]=[x for x in additions if x["family"]==fid]; item["v040_next_action"]="Continue converging the existing family operators over persisted knowledge; resolve source-backed missing links where possible, maintain partial and uncertainty states, and retain persistence checkpoint lineage."
    queue["v040_continuation"]={"families_with_new_v040_operators":sorted({x["family"] for x in additions}),"new_operators":len(additions),"next_action":"Continue using and deepening all 18 families, prioritize verified knowledge connections and genuinely resolved gaps, then extend operator coverage where concrete needs remain.","previous_queue":"artifacts/v0.39/UWG_FUNCTIONAL_EXPANSION_QUEUE_V0.39.json"}
    dump("UWG_FUNCTIONAL_EXPANSION_QUEUE_V0.40.json",queue)

    receipts=json.loads((OUT/"UWG_V0.40_PERSISTED_EXECUTION_RECEIPTS.json").read_text(encoding="utf-8")); initial=json.loads((OUT/"UWG_V0.40_PERSISTED_EXECUTION_RECEIPTS_INITIAL.json").read_text(encoding="utf-8"))
    persistence=json.loads((OUT/"UWG_V0.40_PERSISTENCE_MANIFEST.json").read_text(encoding="utf-8")); checkpoint=json.loads((OUT/"UWG_V0.40_FINAL_CHECKPOINT_MANIFEST.json").read_text(encoding="utf-8"))
    candidate=integrity_report(ACTIVE); baseline=initial["candidate_metrics_before"]; checkpoint_metrics=checkpoint["checkpoint_metrics"]
    active_logical=logical_content_sha256(ACTIVE); checkpoint_logical=logical_content_sha256(OUT/"checkpoints"/"uwg_v040_after_convergence_block_001.sqlite3")
    if active_logical!=checkpoint_logical: raise SystemExit("Active V0.40 and final checkpoint logical content differ")
    checkpoint.update({"source_logical_sha256":active_logical,"checkpoint_logical_sha256":checkpoint_logical,"logical_contents_match":True})
    (OUT/"UWG_V0.40_FINAL_CHECKPOINT_MANIFEST.json").write_text(json.dumps(checkpoint,ensure_ascii=False,indent=2,sort_keys=True),encoding="utf-8")
    same={k:candidate[k]==checkpoint_metrics[k] for k in ("integrity","nodes","relations","events","revisions","jobs")}
    if not all(same.values()): raise SystemExit(f"Active candidate differs from the final coherent checkpoint: {same}")
    source_after=persistence["source_metrics_after"]
    if source_after!=persistence["source_metrics_before"]: raise SystemExit("V0.38 source changed during initial candidate creation")

    reg=regression(); census=code_census()
    all_family_ids=[f"F{i:02d}" for i in range(1,19)]
    family_map=[]
    for fid in all_family_ids:
        rows=by_family.get(fid,[]); new=[x for x in rows if x.get("version")=="0.40"]
        family_map.append({"family":fid,"contract_count_current":len(rows),"v040_new_operations":len(new),"v040_operation_ids":[x["operation_id"] for x in new],"status":"historical contracts preserved; V0.40 adds operators only where selected for this phase","universal_family_completion_claimed":False})
    dump("UWG_V0.40_FAMILY_COVERAGE.json",{"version":"V0.40","families":family_map,"family_count":18,"families_with_new_operators":len({x["family"] for x in additions}),"scope":"synthetic runtime tests plus bounded persisted candidate exercises; not a universal domain-completeness proof"})
    dump("UWG_V0.40_FUNCTIONAL_DELTA.json",{"version":"V0.40","baseline_contracts":len(prior_names),"preserved_contracts":len(prior_names),"new_substantial_capabilities":len(additions),"deepened_existing_responsibilities":0,"runtime_descriptors":len(descriptors),"new_capability_coverage_families":len({x["family"] for x in additions}),"four_knowledge_forms_connected":4,"persisted_exercise_invocations":receipts["invocations_executed"],"persisted_business_complete":receipts["business_complete"],"persisted_partial_or_missing":receipts["partial_or_missing"],"persisted_blocked":receipts["blocked"],"candidate_new_nodes":candidate["nodes"]-baseline["nodes"],"candidate_new_edges":candidate["relations"]-baseline["relations"],"candidate_new_events":candidate["events"]-baseline["events"],"remaining_unresolved_gaps":receipts["partial_or_missing"],"mission_status":"PARTIAL_BUILD_CHECKPOINT"})
    dump("UWG_V0.40_KNOWLEDGE_CONNECTIONS.json",{"version":"V0.40","four_form_contract":{"world":"phenomena, events, states, observations and entities linked in the candidate","conceptual":"concepts, definitions, properties, mechanisms, laws and representations","methodological":"methods, prerequisites, instruments, domains and application records","paths":"sources, evidence, locators, access routes and exploitation methods"},"operators":[x["operation_id"] for x in additions],"persisted_candidate_effects":{"derived_bundle_nodes":candidate["nodes"]-baseline["nodes"],"structural_synthesis_nodes":candidate["node_kind_counts"].get("knowledge_synthesis_v040",0),"derived_view_relations":candidate["relations"]-baseline["relations"],"new_fact_assertions":0,"reviewed_relation_candidates_added_by_exercise":0},"relation_policy":"Only existing graph links are reported as facts. New candidates require explicit endpoint, evidence, provenance and human review; persisted derived views do not assert new world facts."})
    gap_rows=[x for x in receipts["persisted_exercise_receipts"] if x.get("operation") in {"knowledge.gap.triage.local","knowledge.gap.workflow.start","knowledge.gap.workflow.resume"}]
    dump("UWG_V0.40_GAP_RESOLUTION.json",{"version":"V0.40","gap_related_execution_receipts":gap_rows,"gap_related_invocations":len(gap_rows),"complete_knowledge_gaps":0,"form_coverage_results_requiring_review":sum(x.get("status")=="FORMS_PRESENT_REVIEW_REQUIRED" for x in gap_rows),"gaps_with_missing_forms":sum(bool(x.get("missing_parts")) for x in gap_rows),"blocked":sum(x.get("status")=="BLOCKED" for x in gap_rows),"closure_semantics":"Local lexical hits and complete form coverage do not establish that a natural-language question has been answered. Knowledge gaps remain open until evidence-bearing business results resolve the declared need."})
    dump("UWG_V0.40_REPRESENTATION_CONNECTIONS.json",{"version":"V0.40","supported_views":["canonical graph neighborhood","four knowledge forms","chronological projection from typed time records","hierarchy projection from typed membership predicates","G1 propositions","G2 concepts","G3 linked world structures"],"identity_policy":"record IDs are preserved through projections; no merges performed","loss_policy":"unsupported or absent views are listed as missing; no generated coordinates, semantic equivalences, or weights","obsidia_engines":"not reconstructed"})
    dump("UWG_V0.40_PERSISTENCE_STATUS.json",{"version":"V0.40","active_candidate":"artifacts/v0.40/uwg_v040_candidate.sqlite3","baseline_checkpoint":"artifacts/v0.40/checkpoints/uwg_v040_baseline_from_v038.sqlite3","post_convergence_checkpoint":"artifacts/v0.40/checkpoints/uwg_v040_after_convergence_block_001.sqlite3","candidate_integrity":candidate["integrity"],"candidate_metrics":{k:candidate[k] for k in ("nodes","relations","events","revisions","jobs","bytes")},"candidate_sha256":candidate["sha256"],"candidate_logical_content_sha256":active_logical,"checkpoint_metrics_match":same,"post_checkpoint_sha256":checkpoint_metrics["sha256"],"post_checkpoint_logical_content_sha256":checkpoint_logical,"logical_contents_match":active_logical==checkpoint_logical,"physical_database_hashes_may_differ_after_sqlite_backup":persistence["active_sha256"]!=checkpoint_metrics["sha256"],"v038_source_read_only":True,"v038_source_unchanged":source_after==persistence["source_metrics_before"],"coherent_backup_method":"SQLite online backup API; checkpoint is a distinct, integrity-checked file with physical and logical SHA-256 values","restore_mechanism":"restore_to_new_path verifies integrity, physical hash, logical content hash and record counts, refuses overwrites and never promotes over the active candidate","restore_helper_tested_on_isolated_sqlite_fixture":True,"free_bytes_at_creation":persistence["available_bytes_before"],"source_bytes":persistence["source_metrics_before"].get("bytes",1642274816),"original_v039_candidate":"not created in V0.39; V0.40 candidate was bootstrapped by coherent read-only backup from V0.38 while preserving 1000 V0.39 software contracts"})
    dump("UWG_V0.40_DEPENDENCIES_AND_BOUNDARIES.json",{"python_environment":".venv","network_acquisition":"none implicit; all gap searches local","external_cloud_services":"none required","obsidia_engines":"parallel evolution; no reconstruction or runtime dependency","kx108_authority":"UNCHANGED","runtime":"single canonical registry and one candidate graph","public_repo":"no secrets or private components added","freeze":"HOLD","release":"HOLD"})
    metrics={"version":"V0.40","status":"PARTIAL_BUILD_CHECKPOINT","baseline_tests_reported":312,"candidate":{"database":"artifacts/v0.40/uwg_v040_candidate.sqlite3","nodes":candidate["nodes"],"relations":candidate["relations"],"events":candidate["events"],"revisions":candidate["revisions"],"jobs":candidate["jobs"],"integrity":candidate["integrity"],"sha256":candidate["sha256"],"logical_content_sha256":active_logical,"matches_final_checkpoint":same,"logical_content_matches_final_checkpoint":active_logical==checkpoint_logical},"capabilities":{"baseline_contracts_v039":1000,"preserved_contracts":len(prior_names),"new_v040_substantial":len(additions),"deepened_existing_v039":0,"runtime_descriptors":len(descriptors),"runtime_total_is_maturity_claim":False,"four_forms_connected":4,"new_fact_relations_claimed":0,"derived_view_relations":candidate["relations"]-baseline["relations"],"families_with_new_v040_operators":len({x["family"] for x in additions}),"all_historical_families_carried_forward":18},"connections":{"persisted_invocations":receipts["invocations_executed"],"business_complete":receipts["business_complete"],"partial_or_missing":receipts["partial_or_missing"],"blocked":receipts["blocked"],"resolved_gaps":0,"new_derived_records":candidate["nodes"]-baseline["nodes"],"network_acquisitions":0},"regression":reg,"module_function_class_census":census,"freeze":"HOLD","release":"HOLD","universal_completion_claimed":False}
    dump("UWG_V0.40_FINAL_METRICS.json",metrics)
    report=("# UWG V0.40 — checkpoint partiel de convergence\n\n"
      "V0.40 reprend les 1 000 contrats logiciels V0.39 et sa continuité d’implémentation. Le volume C: permet désormais une candidate persistée : elle a été créée par l’API de sauvegarde cohérente SQLite depuis la base V0.38 en lecture seule. La candidate et ses checkpoints versionnés restent distincts des bases historiques. Le jalon de 1 000 descripteurs demeure un compteur logiciel, pas un plafond ni une certification de maturité universelle.\n\n"
      "## Construction\n\n"
      f"Quatorze capacités substantielles V0.40 sont raccordées au runtime unique. Elles construisent des ponts quatre-formes, des explications conceptuelles, des contextes méthodologiques, des chemins vers les ressources, des représentations G1/G2/G3, le triage et la reprise de lacunes, la découverte de connexions indirectes, l’intégration examinée de relations candidates, des synthèses structurelles, des projections natives, des chaînes scientifiques et la comparaison de structures.\n\n"
      "Les vues et synthèses persistées référencent le graphe existant et portent le statut `derived_structure`; elles n’ajoutent pas de faits mondiaux. Le travail de cette passe a écrit deux objets dérivés et un lien de représentation. Il n’a pas résolu automatiquement les liens sémantiques manquants. Les intégrations de relations exigent un évaluateur explicite et restent `reviewed_candidate`; aucune autorité KX108 n’est modifiée.\n\n"
      "## Exploitation et régression\n\n"
      f"La candidate persistée a exécuté {receipts['invocations_executed']} opérations sur des enregistrements historiques. Résultats complets de lacunes : 0; résultats partiels ou prérequis manquants parmi l’ensemble des opérations : {receipts['partial_or_missing']}; blocages : {receipts['blocked']}. Les recherches sont locales et bornées; aucun accès réseau n’a été déclenché. Aucun résultat n’est présenté comme validation scientifique.\n\n"
      f"Régression globale : {reg['status']} — {reg['passed']} réussis, {reg['skipped']} ignoré, {reg['failures']} échec, {reg['errors']} erreur.\n\n"
      "## Persistance\n\n"
      f"La candidate active compte {candidate['nodes']} nœuds, {candidate['relations']} relations, {candidate['events']} événements, {candidate['revisions']} révisions et {candidate['jobs']} opérations reprenables. Son intégrité SQLite est `{candidate['integrity']}`. Le checkpoint post-convergence a les mêmes comptes logiques et sa propre empreinte SHA-256; le checkpoint de base V0.40 est conservé séparément. La restauration vérifiée vers un nouveau chemin est implémentée et testée sur un SQLite isolé; elle refuse d’écraser une candidate existante. V0.38 est restée en lecture seule.\n\n"
      "Aucune donnée historique n’a été supprimée. Aucun reset, nettoyage Git, merge ou push n’a été effectué. `FREEZE=HOLD`, `RELEASE=HOLD`. La phase de convergence reste inachevée.\n")
    (OUT/"UWG_V0.40_IMPLEMENTATION_REPORT.md").write_text(report,encoding="utf-8")
    (OUT/"UWG_V0.40_NEXT_BUILD.md").write_text("# UWG V0.40 — suite de construction\n\nCheckpoint partiel. Poursuivre la convergence à partir du candidat persistant et de la file V0.40. Priorités : examiner les lacunes restantes avec des sources autorisées; relier concepts, phénomènes, méthodes et chemins par preuve; produire davantage de résultats métier substantiels sur le patrimoine réel; valider les parcours reprenables après fermeture/redémarrage; relier les lois et expressions aux conditions, unités et observations; étendre les vues seulement quand les données et référentiels sont compatibles. Ne pas appeler une lacune résolue sur la seule couverture de formes. Préserver les checkpoints V0.38 et V0.40.\n",encoding="utf-8")
    (OUT/"UWG_V0.40_RUNTIME_IMPLEMENTATION.py").write_text((ROOT/"worldgraph"/"universal_convergence_v040.py").read_text(encoding="utf-8"),encoding="utf-8")
    (OUT/"UWG_V0.40_PERSISTENCE_IMPLEMENTATION.py").write_text((ROOT/"worldgraph"/"candidate_persistence_v040.py").read_text(encoding="utf-8"),encoding="utf-8")
    (OUT/"UWG_V0.40_TESTS.py").write_text((ROOT/"tests"/"test_universal_convergence_v040.py").read_text(encoding="utf-8"),encoding="utf-8")
    (OUT/"UWG_V0.40_EXERCISE_SCRIPT.py").write_text((ROOT/"scripts"/"exercise_v040.py").read_text(encoding="utf-8"),encoding="utf-8")
    include=[]
    for path in OUT.rglob("*"):
        if not path.is_file(): continue
        rel=path.relative_to(OUT)
        if path.name.lower().endswith((".sqlite3",".sqlite3-wal",".sqlite3-shm",".sqlite3-journal",".incoming",".incoming-wal",".incoming-shm")): continue
        include.append(path)
    with zipfile.ZipFile(ARCHIVE,"w",compression=zipfile.ZIP_DEFLATED,compresslevel=7) as zf:
        for path in sorted(include): zf.write(path,path.relative_to(ROOT).as_posix())
    with zipfile.ZipFile(ARCHIVE) as zf:
        bad=zf.testzip()
        if bad: raise SystemExit(f"ZIP integrity failure at {bad}")
    print(json.dumps({"archive":str(ARCHIVE.relative_to(ROOT)),"bytes":ARCHIVE.stat().st_size,"sha256":sha(ARCHIVE),"files":len(include),"runtime_descriptors":len(descriptors),"new_capabilities":len(additions),"candidate":{"nodes":candidate["nodes"],"relations":candidate["relations"],"integrity":candidate["integrity"],"sha256":candidate["sha256"]},"regression":reg},ensure_ascii=True,indent=2))

if __name__=="__main__": main()
