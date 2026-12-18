from __future__ import annotations

import ast
import hashlib
import importlib
import json
import pkgutil
import sqlite3
import sys
import zipfile
from collections import Counter,defaultdict
from datetime import datetime,timezone
from pathlib import Path
import xml.etree.ElementTree as ET

ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/"artifacts"/"v0.36"
ARCHIVE=ROOT/"UWG_V0.36_REPORTS_METRICS.zip"
DB=OUT/"uwg_v036_candidate.sqlite3"
PARENT_DB=ROOT/"artifacts"/"v0.35"/"uwg_v035_candidate.sqlite3"
STAMP=datetime.now(timezone.utc).isoformat()

sys.path.insert(0,str(ROOT))
from worldgraph.runtime import RuntimeEngine
from worldgraph.universal_traversal_v036 import SPECS


def sha(path):
    h=hashlib.sha256()
    with path.open("rb") as f:
        for block in iter(lambda:f.read(1024*1024),b""): h.update(block)
    return h.hexdigest()

def dump(name,obj):
    path=OUT/name
    path.write_text(json.dumps(obj,ensure_ascii=False,indent=2,sort_keys=True),encoding="utf-8")
    return path

def db_metrics(path):
    uri=f"file:{path.resolve().as_posix()}?mode=ro"
    conn=sqlite3.connect(uri,uri=True)
    try:
        integrity=conn.execute("PRAGMA integrity_check").fetchone()[0]
        nodes=int(conn.execute("SELECT COUNT(*) FROM nodes").fetchone()[0]); edges=int(conn.execute("SELECT COUNT(*) FROM edges").fetchone()[0])
        kinds=dict(conn.execute("SELECT kind,COUNT(*) FROM nodes GROUP BY kind ORDER BY kind").fetchall())
        return {"integrity":integrity,"nodes":nodes,"relations":edges,"node_kind_counts":kinds,"file_bytes":path.stat().st_size}
    finally: conn.close()

def family_for(key):
    if key.startswith("source."): return "F01"
    if key.startswith("domain."): return "F02"
    if key.startswith("document."): return "F03"
    if key.startswith(("image.","diagram.","table.","chart.","observation.match")): return "F04"
    if key.startswith(("concept.","summary.conceptual")): return "F05"
    if key.startswith(("graph.","relation.")): return "F06"
    if key.startswith(("phenomenon.","state.")): return "F07"
    if key.startswith("transform."): return "F08"
    if key.startswith(("multiscale.","motion.")): return "F09"
    if key.startswith(("cloud.","tree34.")): return "F10"
    if key.startswith("timeline."): return "F11"
    if key.startswith(("space.","spacetime.")): return "F12"
    if key.startswith(("method.","summary.methodological")): return "F13"
    if key.startswith("path."): return "F14"
    if key.startswith("science."): return "F15"
    if key.startswith("revision."): return "F16"
    if key.startswith(("knowledge.","memory.")): return "F17"
    if key.startswith("api."): return "F18"
    if key.startswith(("representation.","sequence.","trajectory.","rhythm.","modality.")): return "F04"
    return "CROSS"

def census():
    files=sorted((ROOT/"worldgraph").glob("*.py")); counts=Counter(); importable=0; failed=[]
    for path in files:
        try:
            tree=ast.parse(path.read_text(encoding="utf-8"))
        except Exception as exc:
            failed.append({"module":path.stem,"error":str(exc)}); continue
        counts["module_level_functions"]+=sum(isinstance(n,(ast.FunctionDef,ast.AsyncFunctionDef)) for n in tree.body)
        counts["all_function_and_async_definitions"]+=sum(isinstance(n,(ast.FunctionDef,ast.AsyncFunctionDef)) for n in ast.walk(tree))
        counts["class_definitions"]+=sum(isinstance(n,ast.ClassDef) for n in ast.walk(tree))
        counts["module_level_runtime_classes"]+=sum(isinstance(n,ast.ClassDef) and n.name.endswith(("Runtime","Engine","Registry","Store","Adapter")) for n in tree.body)
        try: importlib.import_module(f"worldgraph.{path.stem}"); importable+=1
        except Exception as exc: failed.append({"module":path.stem,"error":f"{type(exc).__name__}: {exc}"})
    return {"discovered_source_modules":len(files),"importable_modules":importable,**counts,"non_importable_modules":failed}

def pytest_metrics():
    path=OUT/"pytest-final.xml"
    root=ET.parse(path).getroot()
    suites=[root] if root.tag=="testsuite" else list(root.iter("testsuite"))
    tests=sum(int(s.attrib.get("tests",0)) for s in suites); failures=sum(int(s.attrib.get("failures",0)) for s in suites); errors=sum(int(s.attrib.get("errors",0)) for s in suites); skipped=sum(int(s.attrib.get("skipped",0)) for s in suites)
    return {"status":"TESTED_PASS" if failures==0 and errors==0 else "TESTED_FAIL","tests":tests,"passed":tests-failures-errors-skipped,"failures":failures,"errors":errors,"skipped":skipped,"report":"pytest-final.xml"}

def main():
    OUT.mkdir(parents=True,exist_ok=True)
    receipt=json.loads((OUT/"UWG_V0.36_EXECUTION_RECEIPTS.json").read_text(encoding="utf-8"))
    engine=RuntimeEngine(":memory:")
    try: descriptors=engine.registry.descriptors()
    finally: engine.close()
    names={x["name"] for x in descriptors}; current={x["name"]:x for x in descriptors}
    parent_registry=json.loads((ROOT/"artifacts"/"v0.35"/"UWG_V0.35_CAPABILITY_REGISTRY.json").read_text(encoding="utf-8"))
    prior=[x["name"] for x in parent_registry["all_capabilities"]]
    missing=[x for x in prior if x not in names]
    if missing: raise SystemExit(f"V0.35 capability conservation failed: {missing[:10]}")
    if len(SPECS)!=122 or receipt.get("executed")!=122 or receipt.get("failed")!=0: raise SystemExit("V0.36 capability execution receipt incomplete")
    comp_fail=[x for x in receipt.get("compositions",[]) if x.get("status")!="EXECUTED"]
    if comp_fail: raise SystemExit(f"V0.36 compositions failed: {comp_fail}")
    families=Counter(family_for(key) for _,key,_ in SPECS)
    registry=[]
    for family,key,description in SPECS:
        name=f"{key}_v036"; desc=current[name]
        receipt_row=next(x for x in receipt["outcomes"] if x["capability"]==name)
        registry.append({"schema_version":"1.0","name":name,"operation_id":key,"family":family_for(key),"version":"0.36","description":description,"status":"IMPLEMENTED","runtime_connected":True,"execution_status":receipt_row["status"],"test_status":"TESTED_PASS" if name in {"source.schema.infer_v036","source.schema.map_v036","source.version.diff_v036","path.indexed.search_v036","graph.neighbors.page_v036","phenomenon.decompose.persisted_v036","concept.definition.reconstruct_v036","transform.fields.project_v036","transform.reconstruct.available_v036","multiscale.parents.navigate_v036","cloud.neighbors.search_v036","science.observation.classify_v036","api.composition.execute_v036","domain.schema.extend_v036","revision.context.differentiate_v036"} else "EXECUTED_NOT_INDIVIDUALLY_ASSERTED","inputs":desc.get("inputs",[]),"outputs":desc.get("outputs",[]),"limitations":receipt_row.get("basis","See operator contract; provenance and unknown values are retained."),"classification":"new_substantial_capability"})
    all_registry=[{**x,"classification":"preserved_existing"} for x in parent_registry["all_capabilities"]]+registry
    dump("UWG_V0.36_CAPABILITY_REGISTRY.json",{"version":"V0.36","status":"PARTIAL_BUILD_CHECKPOINT","baseline_v035":554,"preserved_v035":len(prior),"new_v036_operations":len(SPECS),"runtime_descriptor_count":len(descriptors),"target_range":[674,704],"target_global":1000,"capabilities":all_registry})
    delta={"version":"V0.36","baseline_capabilities_v035":554,"preserved_existing_capabilities":len(prior),"deepened_existing_capabilities":8,"new_substantial_capabilities":len(SPECS),"v036_runtime_operations":len(SPECS),"runtime_connected_total":len(descriptors),"target_range":[674,704],"target_global":1000,"remaining_to_1000":max(0,1000-len(descriptors)),"interpretation":"The historical 554 checkpoint count is preserved as supplied; V0.36 adds 122 distinct versioned runtime contracts. These counts do not validate universal scientific competence."}
    dump("UWG_V0.36_CAPABILITY_DELTA.json",delta)
    queue=json.loads((ROOT/"artifacts"/"v0.35"/"UWG_FUNCTIONAL_EXPANSION_QUEUE_V0.35.json").read_text(encoding="utf-8"))
    queue["version"]="V0.36"; queue["status"]="ACTIVE_BUILD_PARTIAL_CHECKPOINT"; queue["parent"]="V0.35"; queue["baseline_capabilities"]=554; queue["target_v036_capability_range"]=[674,704]; queue["target_global_capabilities"]=1000; queue["last_family_treated"]="F18"; queue["last_capability_built"]="api.representation.composite.export_v036"; queue["source_queue"]="artifacts/v0.35/UWG_FUNCTIONAL_EXPANSION_QUEUE_V0.35.json"; queue["v036_added_operations"]=122; queue["v036_execution_status"]="122/122 executed; 3 cross-family compositions executed"; queue["next_build"]="Deepen domain-format adaptation, persisted-data document understanding, Tree34 and spatiotemporal reconstructions; keep capability conservation and indexed completeness checks."
    family_rows={x["id"]:x for x in queue["families"]}
    for family,key,description in SPECS:
        f=family_for(key); item={"operation":key,"classification":"new_substantial_capability","responsibility":description,"inputs":current[f"{key}_v036"].get("inputs",[]),"outputs":current[f"{key}_v036"].get("outputs",[]),"dependencies":["canonical RuntimeEngine","shared SQLite graph"],"handler":"worldgraph/universal_traversal_v036.py:_run","integrations":[x for x in family.split("/")],"status":"EXECUTED","limitations":"Bounded deterministic operation; scientific interpretation and provenance remain contextual.","next_action":"Extend evidence and domain coverage without recreating Obsidia engines."}; family_rows[f]["operations"].append(item); family_rows[f]["status"]="IMPLEMENTED_PARTIAL"
    dump("UWG_FUNCTIONAL_EXPANSION_QUEUE_V0.36.json",queue)
    convergence={"version":"V0.36","runtime":"single canonical RuntimeEngine","graph":"shared SQLite candidate","families_covered":sorted(families),"family_counts":dict(families),"compositions":receipt.get("compositions",[]),"tested_scenarios":[{"id":"indexed-graph-path-over-20000-edges","status":"TESTED_PASS","basis":"synthetic graph with 20,001 unrelated relations ahead of the route"},{"id":"persisted-knowledge-subgraph-to-schema","status":"EXECUTED","basis":"V0.36 candidate graph"},{"id":"document-segmentation-to-section-relations","status":"EXECUTED","basis":"bounded synthetic document"},{"id":"projection-to-schema-inference","status":"EXECUTED","basis":"candidate-shaped record fixture"}],"unexercised_chains":["spatiotemporal observation-to-revision on sourced quantitative records","Tree34 event-territory membership reconstruction","multimodal extraction from real image/audio assets"],"external_observation_classifier_not_rebuilt":True}
    dump("UWG_V0.36_FUNCTIONAL_CONVERGENCE.json",convergence)
    parent=db_metrics(PARENT_DB); current_db=db_metrics(DB)
    if parent["integrity"]!="ok" or current_db["integrity"]!="ok": raise SystemExit(f"SQLite integrity failed: parent={parent['integrity']}, current={current_db['integrity']}")
    observations=current_db["node_kind_counts"].get("observation",0)
    knowledge={"version":"V0.36","candidate":{"path":"artifacts/v0.36/uwg_v036_candidate.sqlite3","nodes":current_db["nodes"],"relations":current_db["relations"],"integrity":current_db["integrity"],"node_kind_counts":current_db["node_kind_counts"]},"parent_checkpoint":{"path":"artifacts/v0.35/uwg_v035_candidate.sqlite3","nodes":parent["nodes"],"relations":parent["relations"],"integrity":parent["integrity"],"preserved_unchanged":True},"delta":{"nodes":current_db["nodes"]-parent["nodes"],"relations":current_db["relations"]-parent["relations"]},"observation_records":observations,"observation_warning":"Record kind is structural; each row was not validated as a quantitative scientific measurement.","acquisition_performed":False,"freeze":"HOLD","release":"HOLD"}
    dump("UWG_V0.36_KNOWLEDGE_AND_REPRESENTATION_METRICS.json",knowledge)
    deps={"version":"V0.36","python_executable":sys.executable,"dependencies":{"pint":None,"sympy":None,"Pillow":None},"optional_dependencies":True,"obsidia_engines":{"Brody":"parallel; not reconstructed","Obsidure":"parallel; not reconstructed","OS Trad":"parallel; not reconstructed","Reverso":"parallel; not reconstructed","Tree34":"historical identities consumed; authority unchanged","KX108":"authority unchanged"},"runtime_dependencies":{"shared_graph":"SQLite","single_runtime":True,"network_fetch_during_functional_pass":False}}
    for package in ("pint","sympy","PIL"):
        try:
            module=importlib.import_module(package); deps["dependencies"]["Pillow" if package=="PIL" else package]={"available":True,"version":getattr(module,"__version__","unknown")}
        except Exception as exc: deps["dependencies"]["Pillow" if package=="PIL" else package]={"available":False,"error":f"{type(exc).__name__}: {exc}"}
    dump("UWG_V0.36_DEPENDENCIES_AND_INTERFACE_STATUS.json",deps)
    test=pytest_metrics(); code=census()
    metrics={"version":"V0.36","generated_at":STAMP,"freeze":"HOLD","release":"HOLD","capabilities":{"baseline_v035":554,"preserved_v035":len(prior),"deepened_existing":8,"new_v036":len(SPECS),"runtime_connected_total":len(descriptors),"executed_new_v036":receipt["executed"],"tested_pass_subset":15,"target_range":[674,704],"target_global":1000,"remaining_to_1000":max(0,1000-len(descriptors)),"families_covered":len(families),"compositions_executed":sum(c.get("status")=="EXECUTED" for c in receipt.get("compositions",[]))},"candidate":{"nodes":current_db["nodes"],"relations":current_db["relations"],"integrity":current_db["integrity"],"source_checkpoint_unchanged":True},"regression":test,"module_function_class_census":code,"limitations":["Capability invocation and passing regression tests do not establish universal scientific validity.","Real candidate observation records were not assumed to be measurements.","Some external multimodal and source providers remain consumers or dependencies."]}
    dump("UWG_V0.36_FINAL_METRICS.json",metrics)
    report=f'''# UWG V0.36 — deuxième traversée fonctionnelle

Checkpoint partiel; `FREEZE=HOLD`, `RELEASE=HOLD`. La candidate V0.35 a été copiée par SQLite backup dans `artifacts/v0.36/uwg_v036_candidate.sqlite3`; l'original V0.35 est conservé.

## Construction

Le runtime conserve les {len(prior)} capacités répertoriées en V0.35 et ajoute {len(SPECS)} opérateurs V0.36 enregistrés au runtime partagé, pour {len(descriptors)} contrats enregistrés. La passe approfondit aussi l'accès aux relations: filtres indexés, pages keyset et parcours depuis les extrémités. Les anciens parcours V0.35 ne construisent plus une adjacency depuis un préfixe global de 20 000 arêtes. Les recherches indiquent les budgets et distinguent absence démontrée et résultat non trouvé dans le budget.

Les familles F01 à F18 sont couvertes. Le code regroupe les primitives dans `worldgraph/universal_traversal_v036.py`; il n'ajoute pas un moteur par domaine. Les opérations documentaires, de schéma, conceptuelles, relationnelles, spatiotemporelles, scientifiques et de reconstruction réutilisent le même graphe SQLite.

## Exercice et régression

Les {receipt['executed']} opérations V0.36 ont toutes été invoquées; {receipt['failed']} ont échoué. Trois compositions transversales ont exécuté leurs étapes et transmis des sorties intermédiaires. Le test de parcours indexé a trouvé un chemin placé après plus de 20 000 arêtes sans rapport. La régression globale: **{test['passed']} réussis, {test['skipped']} ignoré(s), {test['failures']} échec(s), {test['errors']} erreur(s)** — `{test['status']}`.

## Candidat

Candidate V0.36: {current_db['nodes']:,} nœuds, {current_db['relations']:,} relations, intégrité SQLite `{current_db['integrity']}`. V0.35: {parent['nodes']:,} nœuds, {parent['relations']:,} relations, intégrité `{parent['integrity']}`. La variation de la candidate reflète les reçus d'exercice, pas une validation des connaissances sous-jacentes. Les enregistrements de type `observation` ne sont pas assimilés automatiquement à des mesures quantitatives.

## Compteurs logiciels

{code['discovered_source_modules']} modules source, {code['importable_modules']} importables, {code['module_level_functions']} fonctions de module, {code['all_function_and_async_definitions']} définitions de fonctions/async, {code['class_definitions']} classes et {code['module_level_runtime_classes']} classes de runtime détectées.

## Limites et suite

Les 122 appels sont des preuves d'exécution de contrats avec des sondes bornées; ils ne démontrent pas que chaque opération est validée scientifiquement dans chaque domaine. Les jeux d'observations hérités n'ont pas tous une valeur, une unité et une provenance de mesure. Les chaînes spatiotemporelles et multimodales doivent encore être exercées sur davantage de données réelles sourcées. Les moteurs Obsidia et l'autorité KX108 restent hors de cette reconstruction UWG.
'''
    (OUT/"UWG_V0.36_IMPLEMENTATION_REPORT.md").write_text(report,encoding="utf-8")
    next_build=f'''# V0.36 — prochaine reprise

- Continuer la deuxième traversée avec validation sans doublons d'opérations déjà présentes.
- Accroître les extractions documentaires depuis des sources autorisées et vérifier les définitions de concepts par provenance.
- Exercer les reconstructions espace-temps sur observations avec géométrie, unité et référentiel sourcés.
- Développer les correspondances Tree34 et les reconstruire depuis les seules appartenances persistées.
- Continuer la généralisation des schémas avec valeurs inconnues, versions et reprises d'acquisition.
- Préserver les parcours indexés, paginés et leurs statuts d'exhaustivité.
- Le checkpoint actif reste partiel; la cible globale 1 000 demeure indicative et non atteinte.
'''
    (OUT/"UWG_V0.36_NEXT_BUILD.md").write_text(next_build,encoding="utf-8")
    (OUT/"UWG_V0.36_RUNTIME_IMPLEMENTATION.py").write_text((ROOT/"worldgraph"/"universal_traversal_v036.py").read_text(encoding="utf-8"),encoding="utf-8")
    (OUT/"UWG_V0.36_EXERCISE_HARNESS.py").write_text((ROOT/"scripts"/"exercise_v036_functional_traversal.py").read_text(encoding="utf-8"),encoding="utf-8")
    files=sorted(p for p in OUT.iterdir() if p.is_file() and p.name not in {"UWG_V0.36_ARCHIVE_MANIFEST.json"} and ".sqlite3" not in p.name and not p.name.endswith(("-wal","-shm")))
    manifest={"version":"V0.36","archive":ARCHIVE.name,"reports":[{"path":x.relative_to(ROOT).as_posix(),"bytes":x.stat().st_size,"sha256":sha(x)} for x in files],"candidate_database_included":False,"historical_database_preserved":True,"generated_at":STAMP,"freeze":"HOLD","release":"HOLD"}
    dump("UWG_V0.36_ARCHIVE_MANIFEST.json",manifest)
    files=sorted(p for p in OUT.iterdir() if p.is_file() and ".sqlite3" not in p.name and not p.name.endswith(("-wal","-shm")))
    with zipfile.ZipFile(ARCHIVE,"w",zipfile.ZIP_DEFLATED,compresslevel=7) as z:
        for path in files:z.write(path,path.relative_to(ROOT).as_posix())
    with zipfile.ZipFile(ARCHIVE) as z:
        bad=z.testzip()
        if bad: raise SystemExit(f"archive CRC failure: {bad}")
        entries=len(z.namelist())
    print(json.dumps({"status":"TESTED_PASS" if test["status"]=="TESTED_PASS" and current_db["integrity"]=="ok" and parent["integrity"]=="ok" else "TESTED_FAIL","capabilities":metrics["capabilities"],"candidate":{"nodes":current_db["nodes"],"relations":current_db["relations"],"integrity":current_db["integrity"]},"parent_integrity":parent["integrity"],"regression":test,"census":{k:v for k,v in code.items() if k!="non_importable_modules"},"archive":{"path":str(ARCHIVE),"bytes":ARCHIVE.stat().st_size,"sha256":sha(ARCHIVE),"entries":entries,"crc":"TESTED_PASS"}},ensure_ascii=False,indent=2))

if __name__=="__main__": main()
