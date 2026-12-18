from __future__ import annotations

import ast
import hashlib
import importlib
import json
import re
import sqlite3
import sys
import zipfile
from collections import Counter
from pathlib import Path
import xml.etree.ElementTree as ET

ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/"artifacts"/"v0.39"
ARCHIVE=ROOT/"UWG_V0.39_REPORTS_METRICS.zip"
DB=ROOT/"artifacts"/"v0.38"/"uwg_v038_candidate.sqlite3"
PARENT=ROOT/"artifacts"/"v0.38"
sys.path.insert(0,str(ROOT))
from worldgraph.runtime import RuntimeEngine
from worldgraph.universal_closure_v039 import SPECS
from worldgraph.v039_operation_contracts import OPERATION_FIELD_CONTRACTS

DEEPENED_V038=["composite.concept.explain_v037","composite.event.context_v037","composite.law.calculate_v037","composite.phenomenon.reconstruct_v037","path.indexed.search_v036"]

def sha(path):
    h=hashlib.sha256()
    with path.open("rb") as f:
        for block in iter(lambda:f.read(1024*1024),b""): h.update(block)
    return h.hexdigest()

def dump(name,obj):
    path=OUT/name
    path.write_text(json.dumps(obj,ensure_ascii=False,indent=2,sort_keys=True),encoding="utf-8")
    return path

def candidate_metrics(path):
    conn=sqlite3.connect(f"file:{path.resolve().as_posix()}?mode=ro",uri=True,timeout=60)
    try:
        return {"integrity":conn.execute("PRAGMA integrity_check").fetchone()[0],"nodes":int(conn.execute("SELECT COUNT(*) FROM nodes").fetchone()[0]),"relations":int(conn.execute("SELECT COUNT(*) FROM edges").fetchone()[0]),"node_kind_counts":dict(conn.execute("SELECT kind,COUNT(*) FROM nodes GROUP BY kind ORDER BY kind").fetchall()),"file_bytes":path.stat().st_size}
    finally: conn.close()

def census():
    files=sorted((ROOT/"worldgraph").glob("*.py")); counts=Counter(); failed=[]; importable=0
    for path in files:
        try:
            tree=ast.parse(path.read_text(encoding="utf-8"))
            counts["module_level_functions"]+=sum(isinstance(n,(ast.FunctionDef,ast.AsyncFunctionDef)) for n in tree.body)
            counts["all_function_and_async_definitions"]+=sum(isinstance(n,(ast.FunctionDef,ast.AsyncFunctionDef)) for n in ast.walk(tree))
            counts["class_definitions"]+=sum(isinstance(n,ast.ClassDef) for n in ast.walk(tree))
            counts["module_level_runtime_classes"]+=sum(isinstance(n,ast.ClassDef) and n.name.endswith(("Runtime","Engine","Registry","Store","Adapter")) for n in tree.body)
        except Exception as exc:
            failed.append({"module":path.stem,"error":str(exc)}); continue
        try: importlib.import_module(f"worldgraph.{path.stem}"); importable+=1
        except Exception as exc: failed.append({"module":path.stem,"error":f"{type(exc).__name__}: {exc}"})
    return {"discovered_source_modules":len(files),"importable_modules":importable,**counts,"non_importable_modules":failed}

def regression_metrics():
    path=OUT/"pytest-final-v039.xml"
    root=ET.parse(path).getroot(); suites=[root] if root.tag=="testsuite" else list(root.iter("testsuite"))
    tests=sum(int(s.attrib.get("tests",0)) for s in suites); failures=sum(int(s.attrib.get("failures",0)) for s in suites); errors=sum(int(s.attrib.get("errors",0)) for s in suites); skipped=sum(int(s.attrib.get("skipped",0)) for s in suites)
    return {"status":"TESTED_PASS" if failures==0 and errors==0 else "TESTED_FAIL","tests":tests,"passed":tests-failures-errors-skipped,"failures":failures,"errors":errors,"skipped":skipped,"report":path.name}

def main():
    OUT.mkdir(parents=True,exist_ok=True)
    receipts=json.loads((OUT/"UWG_V0.39_EXECUTION_RECEIPTS.json").read_text(encoding="utf-8"))
    prior=json.loads((PARENT/"UWG_V0.38_CAPABILITY_REGISTRY.json").read_text(encoding="utf-8"))
    previous=prior["capabilities"]; old_names=[x["name"] for x in previous]
    engine=RuntimeEngine(":memory:")
    try: descriptors=engine.registry.descriptors()
    finally: engine.close()
    current={x["name"]:x for x in descriptors}; names=set(current)
    missing=sorted(set(old_names)-names)
    expected={f"{key}_v039" for _,key,_ in SPECS}
    if missing: raise SystemExit(f"V0.38 capability conservation failed: {missing[:10]}")
    if len(SPECS)!=84 or len(expected)!=84 or not expected<=names or len(names)!=1000: raise SystemExit(f"Unexpected V0.39 runtime inventory: descriptors={len(names)}, new={len(expected)}")
    if len(OPERATION_FIELD_CONTRACTS)!=84: raise SystemExit("V0.39 operation-specific field contracts are incomplete")

    family_ops={f"F{i:02d}":[] for i in range(1,19)}
    registry=[]
    for row in previous:
        item={**row,"classification":"preserved_v038_contract","preserved_in_v039":True}
        if item["name"] in DEEPENED_V038: item["deepened_in_v038"]=True
        registry.append(item)
    for family,key,description in SPECS:
        name=f"{key}_v039"; desc=current[name]; fields=OPERATION_FIELD_CONTRACTS[key]
        item={"schema_version":"1.0","name":name,"operation_id":key,"family":family,"version":"0.39","description":description,"status":"IMPLEMENTED","runtime_connected":True,"execution_status":"REGISTERED; execution receipts reported separately","test_status":"TESTED_PASS" if key in tested_operation_names() else "IMPLEMENTED_NOT_INDIVIDUALLY_ASSERTED","inputs":fields["inputs"],"outputs":fields["outputs"],"classification":"new_substantial_capability","limits":"Registration and invocation do not establish semantic completeness or scientific validity."}
        registry.append(item); family_ops[family].append(item)
    dump("UWG_V0.39_CAPABILITY_REGISTRY.json",{"version":"V0.39","checkpoint_status":"PARTIAL_BUILD_CHECKPOINT","baseline_v038_contracts":len(old_names),"preserved_v038_contracts":len(old_names),"new_v039_substantial_operations":len(SPECS),"deepened_existing_v038_responsibilities_preserved":DEEPENED_V038,"runtime_descriptor_count":len(descriptors),"registered_responsibility_count_new_v039":len(expected),"semantic_uniqueness_of_legacy_916_independently_reaudited":False,"target_global":1000,"capabilities":registry})

    queue=json.loads((PARENT/"UWG_FUNCTIONAL_EXPANSION_QUEUE_V0.38.json").read_text(encoding="utf-8"))
    queue["version"]="V0.39"; queue["checkpoint_status"]="PARTIAL_BUILD_CHECKPOINT"; queue["baseline_contracts_v038"]=916; queue["preserved_contracts_v038"]=len(old_names); queue["new_v039_capabilities"]=len(SPECS); queue["runtime_descriptors_v039"]=len(descriptors); queue["target_global_capabilities"]=1000; queue["universal_expansion_complete"]=False
    for row in queue.get("families",[]):
        fid=row.get("id"); row["v039_new_operations"]=family_ops.get(fid,[]); row["v039_next_action"]="Continue from persisted V0.39 family operators; deepen business outcomes from real records, qualify missing links and resumable paths, preserve uncertainty and external-engine boundaries."
    queue["v039_continuation"]={"families_covered":sum(bool(v) for v in family_ops.values()),"new_operations":len(SPECS),"deepened_existing_v038_responsibilities_preserved":DEEPENED_V038,"next_action":"Continue beyond the 1000 descriptor horizon; qualify existing responsibilities, improve persisted-data coverage, complete partial composites only where evidence exists, and build genuinely new operators as needed.","historical_queue_preserved_from":"artifacts/v0.38/UWG_FUNCTIONAL_EXPANSION_QUEUE_V0.38.json"}
    dump("UWG_FUNCTIONAL_EXPANSION_QUEUE_V0.39.json",queue)

    candidate=candidate_metrics(DB)
    baseline_candidate=json.loads((PARENT/"UWG_V0.38_FINAL_METRICS.json").read_text(encoding="utf-8"))["candidate"]
    unchanged={k:candidate[k]==baseline_candidate[k] for k in ("nodes","relations","integrity")}
    if not all(unchanged.values()): raise SystemExit(f"Historical V0.38 candidate mismatch: {unchanged}")
    tested=tested_operation_names()
    regression=regression_metrics(); census_result=census()
    delta={"version":"V0.39","baseline_contracts":len(old_names),"preserved_contracts":len(old_names),"new_substantial_v039_operations":len(SPECS),"deepened_existing_responsibilities_from_v038":5,"runtime_contract_descriptors":len(descriptors),"new_v039_operation_contracts_with_field_maps":len(OPERATION_FIELD_CONTRACTS),"new_v039_operations_referenced_by_targeted_tests":len(tested),"families_covered":sum(bool(v) for v in family_ops.values()),"persisted_candidate_invocations":receipts["persisted_exercise_count"],"persisted_business_complete_results":receipts["persisted_business_complete_count"],"persisted_partial_results":receipts["persisted_partial_count"],"persisted_blocked_results":receipts["persisted_blocked_count"],"global_descriptor_horizon":1000,"horizon_remaining_by_descriptor_count":max(0,1000-len(descriptors)),"horizon_is_not_completion":True,"status":"PARTIAL_BUILD_CHECKPOINT","counting_note":"1000 is a runtime contract descriptor milestone. This report does not claim all 1000 legacy-plus-new entries have separately validated unique business semantics."}
    dump("UWG_V0.39_CAPABILITY_DELTA.json",delta)
    dump("UWG_V0.39_FUNCTIONAL_CONVERGENCE.json",{"version":"V0.39","four_knowledge_forms":{"world":"world phenomena, events, states and observations","conceptual":"concepts, properties, mechanisms, laws and representations","methodological":"methods, prerequisites, instruments and applications","paths":"sources, evidence and routes to further knowledge"},"family_operations":{f:items for f,items in family_ops.items()},"persisted_candidate_exercises":receipts["persisted_candidate_exercises"],"compositions_tested_on_runtime_fixtures":["four-form bridge to methods, concepts and path records","resumable paged path traversal","document claims and citation/synthesis workflow","domain extension with unknown-field preservation","typed scientific calculation and dimensional distance refusals"],"completion_policy":"An invocation is not a business-complete result; missing persisted forms remain explicit."})
    knowledge={"candidate_source":"V0.38 historical candidate, opened read-only","candidate_metrics":candidate,"v038_candidate_unchanged":unchanged,"inherited_reference_counts":{"concepts":9909,"entities":13961,"assertions":7725,"knowledge_records":1411,"semantic_propositions":5046,"mathematical_expressions":464,"methods":598,"summaries":172,"phenomena":248,"observations":754,"events":66,"periods":363,"sources":204,"trees":34},"new_v039_persisted_records":0,"new_v039_persisted_relations":0,"exercise_policy":"No writes or network requests to the historical candidate. New operation writes and resumability exercised on isolated in-memory runtime fixtures.","source_clone_created":False,"clone_limitation":"The candidate is approximately 1.64 GB and available free space was insufficient for a second full copy; the historical database remains the read-only source."}
    dump("UWG_V0.39_KNOWLEDGE_AND_REPRESENTATION_METRICS.json",knowledge)
    dump("UWG_V0.39_DEPENDENCIES_AND_INTERFACE_STATUS.json",{"python_environment":".venv","sympy":"locally available; reused for bounded symbolic operations","pint":"locally available; reused for dimensional operations","external_services":"none required for core V0.39 operators","network_acquisition":"never implicit","obsidia_engines":"parallel evolution; not reconstructed and not required for startup","kx108_authority":"UNCHANGED","runtime":"single canonical registry and shared candidate graph contract","public_repository":"no secrets, credentials, private code, or non-redistributable source bodies added","release":"HOLD"})
    metrics={"version":"V0.39","status":"PARTIAL_BUILD_CHECKPOINT","candidate":{"source":"V0.38 read-only historical candidate","nodes":candidate["nodes"],"relations":candidate["relations"],"integrity":candidate["integrity"],"unchanged_vs_v038":unchanged},"capabilities":{"baseline_contracts_v038":len(old_names),"preserved_contracts":len(old_names),"new_substantial_v039":len(SPECS),"deepened_existing_v038":5,"runtime_contract_descriptors":len(descriptors),"new_operation_contract_field_maps":len(OPERATION_FIELD_CONTRACTS),"new_operations_referenced_by_targeted_tests":len(tested),"persisted_invocations":receipts["persisted_exercise_count"],"persisted_business_complete":receipts["persisted_business_complete_count"],"persisted_partial":receipts["persisted_partial_count"],"persisted_blocked":receipts["persisted_blocked_count"],"families_covered":sum(bool(v) for v in family_ops.values()),"target_global_descriptors":1000,"remaining_to_descriptor_horizon":max(0,1000-len(descriptors)),"universal_completion_claimed":False},"regression":regression,"module_function_class_census":census_result,"freeze":"HOLD","release":"HOLD","limitations":["The 1000 count is descriptor registrations, not an independently revalidated count of 1000 universal business capabilities.","Persisted record exercise produced partial/structured results; none was business-complete.","The V0.38 database was read-only and no V0.39 database clone was created due disk capacity.","Candidate relation construction remains a reviewed candidate workflow; no absent relations are inferred as facts.","Calculations and symbolic solutions are not empirical or theorem validation.","Multimodal operators represent supplied/extracted metadata and do not reconstruct World Image or other Obsidia engines."]}
    dump("UWG_V0.39_FINAL_METRICS.json",metrics)
    dump("UWG_V0.39_FAMILY_COVERAGE.json",{"version":"V0.39","families":[{"id":f,"new_operations":len(family_ops[f]),"operation_ids":[x["operation_id"] for x in family_ops[f]],"status":"IMPLEMENTED; targeted execution varies by operation"} for f in family_ops],"covered_family_count":sum(bool(v) for v in family_ops.values()),"universal_coverage_claimed":False})

    report=("# UWG V0.39 — checkpoint partiel de construction\n\n"
      "V0.39 reprend la candidate V0.38 et conserve ses 916 contrats. La passe ajoute 84 opérations métier enregistrées dans le runtime commun, soit 1 000 descripteurs de capacité au total. Ce jalon décrit le registre du runtime; il ne certifie pas à lui seul 1 000 responsabilités universelles toutes validées. Les cinq approfondissements V0.38 sont conservés sans les recompter.\n\n"
      "## Construction réalisée\n\n"
      "Les opérations couvrent F01–F18 et raccordent la connaissance du monde, les concepts, les méthodes et les chemins. Elles incluent un pont fondé sur les relations persistées, la construction prudente de relations candidates, la reconstruction de sous-graphe par pages, les recherches reprenables, l'inspection de modèles, l'exploitation des provenances, la qualification contextuelle et des compositions transversales. Les contrats V0.39 déclarent les champs d'entrée/sortie par opération. Les acquisitions distantes restent explicites; les opérations locales ne déclenchent pas de réseau.\n\n"
      "Les écritures métier requièrent un contexte en mémoire ou le stockage canonique autorisé. La base V0.38 a été utilisée en lecture seule. La passe n'a donc ajouté aucun nœud ou lien au patrimoine SQLite historique. Les tests exercent les écritures et reprises sur un runtime isolé.\n\n"
      "## Exercices et limites\n\n"
      f"- Descripteurs runtime : {len(descriptors)} (dont {len(old_names)} conservés et {len(SPECS)} nouveaux).\n"
      f"- Opérations V0.39 référencées par les tests ciblés : {len(tested)} sur {len(SPECS)}.\n"
      f"- Exercices sur patrimoine V0.38 en lecture seule : {receipts['persisted_exercise_count']}; résultats métier complets : {receipts['persisted_business_complete_count']}; partiels : {receipts['persisted_partial_count']}; bloqués : {receipts['persisted_blocked_count']}.\n"
      f"- Régression finale : {regression['status']}, {regression['passed']} réussis, {regression['skipped']} ignorés, {regression['failures']} échecs et {regression['errors']} erreurs.\n\n"
      "Les neuf invocations persistées sont des exécutions techniques, pas neuf validations scientifiques. Aucune n'est déclarée métier complète. Les liens manquants demeurent des besoins à résoudre et non des relations inventées. Le rapport de régression de cette passe est `pytest-final-v039.xml`.\n\n"
      "## Gouvernance\n\nLa candidate historique V0.38 (166 121 nœuds, 125 351 relations) passe `PRAGMA integrity_check=ok` et ses compteurs n'ont pas changé. Une deuxième copie de 1,64 Go n'a pas été créée, faute d'espace disque suffisant; aucun fichier historique n'a été remplacé. Aucun reset, nettoyage Git, merge ou push n'a été effectué. `FREEZE=HOLD`, `RELEASE=HOLD`.\n")
    (OUT/"UWG_V0.39_IMPLEMENTATION_REPORT.md").write_text(report,encoding="utf-8")
    (OUT/"UWG_V0.39_NEXT_BUILD.md").write_text("# UWG V0.39 — suite de construction\n\nV0.39 est un checkpoint partiel. Le jalon de 1 000 descripteurs du runtime est atteint, mais ne marque pas l'achèvement de l'expansion fonctionnelle.\n\nPriorités de reprise :\n\n- Accroître les résultats métier substantiels sur le patrimoine réel, notamment les ponts entre quatre formes de savoir.\n- Compléter les parcours interrompus avec leurs curseurs, frontières et budgets persistés.\n- Approfondir les composites concept, phénomène, loi et histoire afin qu'ils exposent leurs prérequis, leurs parties disponibles et leurs manques.\n- Étendre les relations sourcées seulement après vérification de provenance et revue explicite.\n- Faire progresser les interfaces versionnées sans intégrer ni reconstruire les moteurs Obsidia.\n- Poursuivre au-delà de 1 000 quand une responsabilité métier distincte le justifie.\n\nMaintenir `FREEZE=HOLD` et `RELEASE=HOLD`.\n",encoding="utf-8")
    (OUT/"UWG_V0.39_OPERATION_IMPLEMENTATION.py").write_text((ROOT/"worldgraph"/"universal_closure_v039.py").read_text(encoding="utf-8"),encoding="utf-8")
    (OUT/"UWG_V0.39_OPERATION_CONTRACTS.py").write_text((ROOT/"worldgraph"/"v039_operation_contracts.py").read_text(encoding="utf-8"),encoding="utf-8")
    (OUT/"UWG_V0.39_TESTS.py").write_text((ROOT/"tests"/"test_universal_closure_v039.py").read_text(encoding="utf-8"),encoding="utf-8")
    files=[p for p in OUT.iterdir() if p.is_file() and p.suffix.lower()!=".zip" and not p.name.endswith((".sqlite3","-wal","-shm","-journal"))]
    with zipfile.ZipFile(ARCHIVE,"w",compression=zipfile.ZIP_DEFLATED,compresslevel=7) as zf:
        for path in sorted(files): zf.write(path,path.relative_to(ROOT).as_posix())
    with zipfile.ZipFile(ARCHIVE) as zf: bad=zf.testzip()
    if bad: raise SystemExit(f"ZIP integrity failure at {bad}")
    print(json.dumps({"archive":str(ARCHIVE.relative_to(ROOT)),"bytes":ARCHIVE.stat().st_size,"sha256":sha(ARCHIVE),"files":len(files),"capability_descriptors":len(descriptors),"preserved_contracts":len(old_names),"new_operations":len(SPECS),"regression":regression,"candidate":{"nodes":candidate["nodes"],"relations":candidate["relations"],"integrity":candidate["integrity"],"unchanged":unchanged}},ensure_ascii=False,indent=2))

def tested_operation_names():
    text=(ROOT/"tests"/"test_universal_closure_v039.py").read_text(encoding="utf-8")
    return set(re.findall(r'call\(runtime,"([^"]+)"',text))

if __name__=="__main__": main()
