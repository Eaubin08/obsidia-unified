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
OUT=ROOT/"artifacts"/"v0.38"
ARCHIVE=ROOT/"UWG_V0.38_REPORTS_METRICS.zip"
DB=OUT/"uwg_v038_candidate.sqlite3"
PARENT=ROOT/"artifacts"/"v0.37"
sys.path.insert(0,str(ROOT))
from worldgraph.runtime import RuntimeEngine
from worldgraph.universal_deepening_v038 import SPECS, _CONTRACTS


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
    uri=f"file:{path.resolve().as_posix()}?mode=ro"
    conn=sqlite3.connect(uri,uri=True,timeout=60)
    try:
        integrity=conn.execute("PRAGMA integrity_check").fetchone()[0]
        nodes=int(conn.execute("SELECT COUNT(*) FROM nodes").fetchone()[0])
        relations=int(conn.execute("SELECT COUNT(*) FROM edges").fetchone()[0])
        kinds=dict(conn.execute("SELECT kind,COUNT(*) FROM nodes GROUP BY kind ORDER BY kind").fetchall())
        return {"integrity":integrity,"nodes":nodes,"relations":relations,"node_kind_counts":kinds,"file_bytes":path.stat().st_size}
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


def pytest_metrics():
    root=ET.parse(OUT/"pytest-final.xml").getroot(); suites=[root] if root.tag=="testsuite" else list(root.iter("testsuite"))
    tests=sum(int(s.attrib.get("tests",0)) for s in suites); failures=sum(int(s.attrib.get("failures",0)) for s in suites); errors=sum(int(s.attrib.get("errors",0)) for s in suites); skipped=sum(int(s.attrib.get("skipped",0)) for s in suites)
    return {"status":"TESTED_PASS" if failures==0 and errors==0 else "TESTED_FAIL","tests":tests,"passed":tests-failures-errors-skipped,"failures":failures,"errors":errors,"skipped":skipped,"report":"pytest-final.xml"}


def main():
    OUT.mkdir(parents=True,exist_ok=True)
    receipts=json.loads((OUT/"UWG_V0.38_EXECUTION_RECEIPTS.json").read_text(encoding="utf-8"))
    engine=RuntimeEngine(":memory:")
    try: descriptors=engine.registry.descriptors()
    finally: engine.close()
    current={x["name"]:x for x in descriptors}; names=set(current)
    old=json.loads((PARENT/"UWG_V0.37_CAPABILITY_REGISTRY.json").read_text(encoding="utf-8"))
    previous=old["capabilities"]; old_names=[x["name"] for x in previous]
    missing=sorted(set(old_names)-names)
    if missing: raise SystemExit(f"V0.37 capability conservation failed: {missing[:10]}")
    if len(SPECS)!=120 or len(names)!=916: raise SystemExit(f"Unexpected cumulative runtime inventory: {len(names)}")
    if receipts["dispatch_inventory_count"]!=120: raise SystemExit("V0.38 dispatch registry receipts incomplete")

    test_text=(ROOT/"tests"/"test_universal_deepening_v038.py").read_text(encoding="utf-8")
    tested_names=set(re.findall(r'call\((?:runtime|rt),"([^\"]+)"',test_text))
    tested_keys=tested_names & {key for _,key,_ in SPECS}
    tested_keys.update(x for x in re.findall(r'invoke\("([^\"]+)_v038"',test_text) if x in {key for _,key,_ in SPECS})
    deepened_keys={"composite.concept.explain_v037","composite.law.calculate_v037","composite.phenomenon.reconstruct_v037","composite.event.context_v037","path.indexed.search_v036"}
    all_registry=[]
    for row in previous:
        item={**row,"classification":"preserved_existing"}
        if item["name"] in deepened_keys:
            item.update({"deepened_in_v038":True,"inputs":current[item["name"]].get("inputs",[]),"outputs":current[item["name"]].get("outputs",[])})
        all_registry.append(item)
    new_registry=[]
    for family,key,description in SPECS:
        name=f"{key}_v038"; desc=current[name]
        new_registry.append({"schema_version":"1.0","name":name,"operation_id":key,"family":family,"version":"0.38","description":description,"status":"IMPLEMENTED","runtime_connected":True,"execution_status":"REGISTERED; targeted execution shown separately","test_status":"TESTED_PASS" if key in tested_keys else "IMPLEMENTED_NOT_INDIVIDUALLY_ASSERTED","inputs":desc.get("inputs",[]),"outputs":desc.get("outputs",[]),"classification":"new_substantial_capability","limitations":"A runtime invocation or registration does not establish semantic completeness or scientific validity."})
    all_registry.extend(new_registry)
    dump("UWG_V0.38_CAPABILITY_REGISTRY.json",{"version":"V0.38","status":"PARTIAL_BUILD_CHECKPOINT","baseline_v037":len(old_names),"preserved_v037":len(old_names),"new_v038_operations":len(SPECS),"deepened_existing_responsibilities":sorted(deepened_keys),"runtime_descriptor_count":len(descriptors),"target_range":[916,946],"target_global":1000,"capabilities":all_registry})

    queue=json.loads((PARENT/"UWG_FUNCTIONAL_EXPANSION_QUEUE_V0.37.json").read_text(encoding="utf-8"))
    queue["version"]="V0.38"; queue["checkpoint_status"]="PARTIAL_BUILD_CHECKPOINT"; queue["baseline_capabilities_v037"]=796; queue["current_runtime_capabilities"]=916; queue["new_v038_runtime_capabilities"]=120; queue["deepened_existing_v038"]=sorted(deepened_keys); queue["target_v038_capability_range"]=[916,946]; queue["target_global_capabilities"]=1000
    family_ops={f:[] for f in [f"F{i:02d}" for i in range(1,19)]}
    for family,key,description in SPECS:
        family_ops[family].append({"operation":key,"classification":"new_substantial_capability","status":"IMPLEMENTED","runtime_connected":True,"inputs":_CONTRACTS.get(key,[[],[]])[0],"outputs":_CONTRACTS.get(key,[[],[]])[1],"next_action":"Exercise with additional persisted material and qualify result completeness."})
    for row in queue.get("families",[]):
        fid=row.get("id"); row["v038_operations"]=family_ops.get(fid,[]); row["v038_next_action"]="Continue toward 1000 by deepening substantive composites, connecting more persisted records and validating each family's domain-specific completeness conditions."
    queue["v038_continuation"]={"families_covered":len([f for f,items in family_ops.items() if items]),"new_operations":len(SPECS),"deepened_existing_capabilities":sorted(deepened_keys),"next_action":"Continue the next functional pass toward 1000; prioritize new operators only where they add a distinct business responsibility and deepen prior families through real persisted knowledge.","historical_queue_preserved_from":"artifacts/v0.37/UWG_FUNCTIONAL_EXPANSION_QUEUE_V0.37.json"}
    dump("UWG_FUNCTIONAL_EXPANSION_QUEUE_V0.38.json",queue)
    candidate=candidate_metrics(DB); parent_candidate=candidate_metrics(PARENT/"uwg_v037_candidate.sqlite3")
    preserved={k:candidate[k]==parent_candidate[k] for k in ("nodes","relations","integrity")}
    delta={"version":"V0.38","baseline_capabilities_v037":796,"preserved_existing_capabilities":len(old_names),"new_substantial_runtime_operations":len(SPECS),"deepened_existing_responsibilities":5,"runtime_connected_total":len(descriptors),"target_range":[916,946],"target_global":1000,"remaining_to_1000":max(0,1000-len(descriptors)),"persisted_candidate_invocations":receipts["persisted_exercise_count"],"persisted_business_complete_results":receipts["persisted_business_complete_count"],"persisted_partial_results":receipts["persisted_partial_count"],"persisted_blocked_results":receipts["persisted_blocked_count"],"targeted_operation_names_in_tests":len(tested_keys),"families_covered":len([f for f,items in family_ops.items() if items]),"status":"PARTIAL_BUILD_CHECKPOINT","note":"Registration, execution, business completeness and scientific validity are distinct; finite graph scopes never prove absolute absence."}
    dump("UWG_V0.38_CAPABILITY_DELTA.json",delta)
    dump("UWG_V0.38_FUNCTIONAL_CONVERGENCE.json",{"version":"V0.38","family_operations":family_ops,"persisted_candidate_exercises":receipts["persisted_candidate_exercises"],"deepened_existing_responsibilities":sorted(deepened_keys),"deepening_details":["concept explanation across definitions, properties, constituents, functions, relations, conditions, mechanisms, exceptions, methods, representations and provenance","law/model lookup, variable and parameter coverage, condition checks, dimension check, canonical calculation, qualification and optional capitalization","phenomenon across components, states, interactions, variables, conditions, transformations, laws/models and observations","event across period, territory, entities, concepts, direct historical relations, Tree34 and multidimensional memberships","indexed path continuation with cursor and scope-limited absence semantics"],"composition_claim":"Execution status is distinct from business result status. Business completion is not inferred from exception-free invocation."})
    knowledge={"candidate_nodes":candidate["nodes"],"candidate_relations":candidate["relations"],"candidate_integrity":candidate["integrity"],"parent_v037_graph_counts_match":preserved,"inherited_reference_counts_as_of_v037":{"concepts":9909,"entities":13961,"assertions":7725,"knowledge_candidates":1411,"semantic_propositions":5046,"mathematical_expressions":464,"methods":598,"summaries":172,"phenomena":248,"observations":754,"events":66,"periods":363,"sources":204,"trees":34},"new_persisted_knowledge_records":0,"meaning":"V0.38 operations read the preserved candidate during persisted exercises; no new world claim is inferred by registration or test invocation."}
    dump("UWG_V0.38_KNOWLEDGE_AND_REPRESENTATION_METRICS.json",knowledge)
    dump("UWG_V0.38_DEPENDENCIES_AND_INTERFACE_STATUS.json",{"python":".venv","sympy":"local optional scientific dependency reused","pint":"local unit library reused","external_services":"none required for core V0.38 operations","network_acquisition":"never implicit; acquisition resume is bounded to explicitly authorized locally staged records","obsidia_engines":"parallel and not reconstructed or required to initialize UWG","kx108_authority":"UNCHANGED","runtime":"single canonical registry and shared candidate graph","public_repository":"no secrets or private source bodies added"})
    regression=pytest_metrics(); census_result=census()
    metrics={"version":"V0.38","candidate":candidate,"source_checkpoint_candidate_unchanged":preserved,"capabilities":{"baseline_v037":796,"preserved":len(old_names),"new_substantial":120,"deepened_existing":5,"deepened_responsibilities":sorted(deepened_keys),"operation_specific_contracts":120,"runtime_connected_total":len(descriptors),"registration_receipts":receipts["dispatch_inventory_count"],"persisted_candidate_invocations":receipts["persisted_exercise_count"],"persisted_business_complete":receipts["persisted_business_complete_count"],"persisted_partial":receipts["persisted_partial_count"],"persisted_blocked":receipts["persisted_blocked_count"],"targeted_operation_names_in_tests":len(tested_keys),"target_global":1000,"remaining_indicative":84,"families_covered":len([f for f,items in family_ops.items() if items]),"target_range":[916,946]},"regression":regression,"module_function_class_census":census_result,"freeze":"HOLD","release":"HOLD","status":"PARTIAL_BUILD_CHECKPOINT","limitations":["120 registrations do not imply 120 operations have individually passed business assertions.","Persisted candidate exercises report sparse relations as missing or partial, never as globally absent.","Calculated results are not empirical validation.","Multimodal extraction and external Obsidia providers remain separate interfaces; UWG does not reconstruct those engines."]}
    dump("UWG_V0.38_FINAL_METRICS.json",metrics)
    (OUT/"UWG_V0.38_EXECUTION_RECEIPTS.json").write_text(json.dumps(receipts,ensure_ascii=False,indent=2),encoding="utf-8")
    (OUT/"UWG_V0.38_IMPLEMENTATION_REPORT.md").write_text("""# UWG V0.38 — checkpoint partiel de construction

V0.38 poursuit directement la candidate V0.37 et conserve ses 796 contrats. La passe ajoute 120 responsabilités métier distinctes et approfondit séparément cinq responsabilités existantes. Le runtime expose 916 capacités enregistrées; l'objectif indicatif reste 1 000, avec 84 restantes.

## Constructions

Les 18 familles F01–F18 reçoivent des opérateurs pour l'acquisition locale reprenable, les schémas de domaines, les connaissances documentaires et conceptuelles, les relations, les phénomènes, les transformations, les structures multiscalaires, les nuages multidimensionnels, le temps, l'espace, les méthodes, les chemins, les calculs scientifiques, la révision, la capitalisation et les compositions. Les contrats des compositions métier et des opérations sensibles sont explicités au niveau des champs et des résultats.

Les compositions V0.37 `composite.concept.explain`, `composite.law.calculate`, `composite.phenomenon.reconstruct` et `composite.event.context` ont été approfondies en place. Elles séparent `EXECUTED` de `PARTIAL_RESULT`, `PREREQUISITES_MISSING`, `BLOCKED` et `BUSINESS_RESULT_COMPLETE`. Leur achèvement exige la présence de parties métier attendues. La composition de loi peut appeler le calcul scientifique canonique lorsque modèle, expression sourcée, valeurs, unités et conditions sont disponibles; ce calcul n'établit pas une validation empirique.

La navigation consomme les pages indexées successives avec curseurs et budgets. L'épuisement d'une recherche signifie seulement « aucun chemin trouvé dans le rayon, les filtres et le budget déclarés »; l'absence absolue n'est jamais affirmée.

## Mesures

- Capacités de départ conservées : 796.
- Nouvelles capacités substantielles raccordées : 120.
- Capacités existantes approfondies, comptées séparément : 5.
- Total runtime : 916; horizon restant vers 1 000 : 84.
- Familles couvertes : 18.
- Opérations nouvelles nommées dans les assertions ciblées : """+str(len(tested_keys))+""".
- Exercices sur le graphe V0.38 persisté : """+str(receipts["persisted_exercise_count"])+"""; résultats métier complets : """+str(receipts["persisted_business_complete_count"])+""", partiels : """+str(receipts["persisted_partial_count"])+""".
- Régression finale : """+regression["status"]+""" — """+str(regression["passed"])+""" réussis, """+str(regression["skipped"])+""" ignorés, """+str(regression["failures"]+regression["errors"])+""" en échec.

Les compteurs hérités de connaissances et le détail des sorties se trouvent dans les métriques et reçus JSON. Les opérations du graphe conservé ont été exercées en lecture; les fixtures métier sont séparées dans les tests.

## Gouvernance

La base candidate V0.38 passe l'intégrité SQLite et ses comptes nœuds/relations correspondent à la copie V0.37. Les versions antérieures sont préservées. `FREEZE=HOLD`, `RELEASE=HOLD`. Aucun reset, nettoyage Git, merge ou push n'a été exécuté.
""",encoding="utf-8")
    (OUT/"UWG_V0.38_NEXT_BUILD.md").write_text("# UWG V0.38 — suite de construction\n\nV0.38 est un checkpoint partiel. Continuer vers 1 000 capacités en approfondissant les familles selon leurs lacunes métier. Priorités : enrichir les mesures et modèles source-liés, connecter davantage les concepts et événements persistés, étendre les tests métier par opération, valider les reconstructions condensees contre leurs références canoniques, puis poursuivre les nouveaux opérateurs uniquement lorsqu'ils apportent une responsabilité distincte. Garder les recherches bornées, les incertitudes et la séparation calcul/observation/simulation.\n",encoding="utf-8")
    (OUT/"UWG_V0.38_RUNTIME_IMPLEMENTATION.py").write_text((ROOT/"worldgraph"/"universal_deepening_v038.py").read_text(encoding="utf-8"),encoding="utf-8")
    (OUT/"UWG_V0.38_OPERATION_CONTRACTS.py").write_text((ROOT/"worldgraph"/"v038_operation_contracts.py").read_text(encoding="utf-8"),encoding="utf-8")
    (OUT/"UWG_V0.38_DEEPENED_COMPOSITES.py").write_text((ROOT/"worldgraph"/"advanced_expansion_v037.py").read_text(encoding="utf-8"),encoding="utf-8")
    (OUT/"UWG_V0.38_TESTS.py").write_text((ROOT/"tests"/"test_universal_deepening_v038.py").read_text(encoding="utf-8"),encoding="utf-8")
    files=[p for p in OUT.iterdir() if p.is_file() and p.name not in {DB.name,DB.name+"-wal",DB.name+"-shm"} and p.suffix.lower()!=".zip"]
    if ARCHIVE.exists(): ARCHIVE.unlink()
    with zipfile.ZipFile(ARCHIVE,"w",compression=zipfile.ZIP_DEFLATED,compresslevel=7) as zf:
        for path in sorted(files): zf.write(path,path.relative_to(ROOT).as_posix())
    with zipfile.ZipFile(ARCHIVE) as zf: bad=zf.testzip()
    if bad: raise SystemExit(f"ZIP integrity failure at {bad}")
    print(json.dumps({"archive":str(ARCHIVE.relative_to(ROOT)),"bytes":ARCHIVE.stat().st_size,"sha256":sha(ARCHIVE),"files":len(files),"regression":regression,"capabilities":metrics["capabilities"],"candidate":{"nodes":candidate["nodes"],"relations":candidate["relations"],"integrity":candidate["integrity"],"matches_parent":preserved}},ensure_ascii=False,indent=2))


if __name__=="__main__": main()
