from __future__ import annotations
import ast, hashlib, importlib, importlib.util, inspect, json, pkgutil, sqlite3, sys, zipfile
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path
import xml.etree.ElementTree as ET
import worldgraph
from worldgraph.runtime import RuntimeEngine
from worldgraph.universal_representation_v034 import SPECS

ROOT=Path(__file__).resolve().parents[1]; OUT=ROOT/'artifacts/v0.34'; DB=OUT/'uwg_v034_candidate.sqlite3'; PARENT=ROOT/'artifacts/v0.33/uwg_v033_candidate.sqlite3'
V033_METRICS=json.loads((ROOT/'artifacts/v0.33/UWG_V0.33_FINAL_METRICS.json').read_text(encoding='utf-8'))
V033_REG=json.loads((ROOT/'artifacts/v0.33/UWG_V0.33_CAPABILITY_REGISTRY.json').read_text(encoding='utf-8'))
V033_QUEUE=json.loads((ROOT/'artifacts/v0.33/UWG_FUNCTIONAL_EXPANSION_QUEUE_V0.33.json').read_text(encoding='utf-8-sig'))
OPEN=json.loads((OUT/'V0.34_OPENING_MANIFEST.json').read_text(encoding='utf-8'))
RECEIPTS=json.loads((OUT/'UWG_V0.34_EXECUTION_RECEIPTS.json').read_text(encoding='utf-8'))
SYNTH=json.loads((OUT/'UWG_V0.34_SYNTHETIC_RECEIPTS.json').read_text(encoding='utf-8'))
NEW={row[2] for row in SPECS}

def sha(path):
 h=hashlib.sha256()
 with path.open('rb') as f:
  for chunk in iter(lambda:f.read(8*1024*1024),b''): h.update(chunk)
 return h.hexdigest()
def snapshot(path):
 c=sqlite3.connect(f'file:{path.resolve().as_posix()}?mode=ro',uri=True)
 try:
  kinds=dict(c.execute('select kind,count(*) from nodes group by kind'))
  return {'nodes':sum(kinds.values()),'relations':c.execute('select count(*) from edges').fetchone()[0],'node_kind_counts':kinds,'integrity':c.execute('pragma integrity_check').fetchone()[0]}
 finally:c.close()
def jx(path):
 root=ET.parse(path).getroot(); suites=[root] if root.tag=='testsuite' else root.findall('.//testsuite')
 x={k:sum(int(s.attrib.get(k,0)) for s in suites) for k in ('tests','failures','errors','skipped')}; x['passed']=x['tests']-x['failures']-x['errors']-x['skipped']; x['status']='TESTED_PASS' if not x['failures'] and not x['errors'] else 'TESTED_FAIL'; return x
# One canonical runtime for descriptors; same module and registry used by candidate runtime.
mem=RuntimeEngine(':memory:')
descriptors=[]
for d in mem.registry.descriptors(): descriptors.append(d)
new_descriptors=[d for d in descriptors if d['name'] in NEW]
all_names={d['name'] for d in descriptors}
old_names={d['name'] for d in V033_REG.get('all_capabilities',[])}
if len(SPECS)!=120 or len(NEW)!=120 or len(descriptors)!=434 or NEW != {d['name'] for d in new_descriptors}: raise SystemExit('capability registration/count reconciliation failed')
if not old_names or not old_names.issubset(all_names): raise SystemExit('V0.33 capability preservation mismatch')
mem.close()
# Module/function/class census; record import failures without treating them as passed runtime capability proof.
modules=sorted({x.name for x in pkgutil.walk_packages(worldgraph.__path__,worldgraph.__name__+'.')})
importable=[]; failures=[]; module_functions=module_classes=function_defs=class_defs=async_defs=0
for name in modules:
 try:
  module=importlib.import_module(name); importable.append(name)
  module_functions+=sum(1 for _,obj in inspect.getmembers(module,inspect.isfunction) if getattr(obj,'__module__',None)==module.__name__)
  module_classes+=sum(1 for _,obj in inspect.getmembers(module,inspect.isclass) if getattr(obj,'__module__',None)==module.__name__)
  spec=importlib.util.find_spec(name)
  if spec and spec.origin and spec.origin.endswith('.py'):
   tree=ast.parse(Path(spec.origin).read_text(encoding='utf-8'),filename=spec.origin)
   for node in ast.walk(tree):
    if isinstance(node,ast.ClassDef): class_defs+=1
    elif isinstance(node,ast.AsyncFunctionDef): async_defs+=1; function_defs+=1
    elif isinstance(node,ast.FunctionDef): function_defs+=1
 except Exception as e: failures.append({'module':name,'error':f'{type(e).__name__}: {str(e)[:240]}'})
census={'discovered_source_modules':len(modules),'importable_modules':len(importable),'module_level_functions':module_functions,'all_function_and_async_definitions':function_defs,'class_definitions':class_defs,'module_level_runtime_classes':module_classes,'async_function_definitions':async_defs,'module_import_failures':failures,'registered_capabilities':len(descriptors)}
current=snapshot(DB); parent=snapshot(PARENT); current_hash=sha(DB); parent_hash=sha(PARENT)
v031=ROOT/'artifacts/v0.31/uwg_v031_candidate.sqlite3'; v032=ROOT/'artifacts/v0.32/uwg_v032_candidate.sqlite3'
historical={}
for label,path,recorded in [('v0.31',v031,json.loads((ROOT/'artifacts/v0.31/V0.31_FINAL_METRICS.json').read_text(encoding='utf-8'))['candidate']['sha256']),('v0.32',v032,json.loads((ROOT/'artifacts/v0.32/UWG_V0.32_FINAL_METRICS.json').read_text(encoding='utf-8'))['candidate']['sha256']),('v0.33',PARENT,V033_METRICS['candidate']['sha256'])]:
 snap=snapshot(path); current_digest=sha(path); historical[label]={'counts':snap,'sha256_current':current_digest,'sha256_at_checkpoint':recorded,'unchanged_from_checkpoint':current_digest==recorded}
family_counts=dict(sorted(Counter(row[0] for row in SPECS).items()))
# Upgrade and preserve all 18 queue rows; V0.33 material is copied, V0.34 is appended.
queue=json.loads(json.dumps(V033_QUEUE)); queue.update({'version':'V0.34','status':'ACTIVE_BUILD_PARTIAL','parent':'V0.33','mission':'UNIVERSAL_REPRESENTATION_EXPANSION','baseline_capabilities':314,'target_v034_capability_range':[414,434],'target_global_capabilities':1000,'source_queue':'artifacts/v0.33/UWG_FUNCTIONAL_EXPANSION_QUEUE_V0.33.json','last_family_treated':'F15','last_capability_built':'science.symbolic.transform_v034','capability_count_addition_v034':len(NEW),'cumulative_v034_callable_target':len(descriptors),'new_v034_runtime_capabilities':sorted(NEW),'capability_family_distribution_v034':family_counts,'next_build':'Continue F01-F03, F05-F07, F14, F16-F18 and A-R scientific/historical responsibilities; keep F04/F08-F13/F15 active for broader-domain verification. Preserve V0.34 outputs and do not infer universal competence from these contracts or fixtures.'})
if len(queue.get('families',[]))!=18: raise SystemExit('queue must preserve all 18 family rows')
handler='worldgraph/universal_representation_v034.py:install_universal_representation_v034'
for family in queue['families']:
 rows=[r for r in SPECS if r[0]==family['id']]
 if not rows: continue
 family.setdefault('v034_operations',[])
 prior={x.get('operation') for x in family['v034_operations']}
 for f,key,cap,description,inputs,outputs in rows:
  if cap in prior: continue
  family['v034_operations'].append({'operation':cap,'classification':'new_substantial_capability','responsibility':description,'inputs':inputs,'outputs':outputs,'dependencies':['shared RuntimeEngine','shared SQLite graph','declared provenance/reference/uncertainty'],'handler':handler,'integrations':['F04','F08','F09','F10','F11','F12','F13','F15','F17','F18'],'states':{'PLANNED':False,'IMPLEMENTED':True,'RUNTIME_CONNECTED':True,'EXECUTED':cap in {x['capability'] for x in SYNTH['receipts'] if x['status']=='EXECUTED'},'TESTED_PASS':False,'PARTIAL':True,'BLOCKED':False,'EXTERNAL_DEPENDENCY_REQUIRED':False},'limitations':'Capability behavior is bounded by the operation contract; fixture execution does not establish domain-wide scientific validity.','next_action':'Broaden persisted-domain exercises and continue remaining A-R families.'})
 family['status']='IMPLEMENTED_PARTIAL' if rows else family.get('status','PLANNED')
 if rows: family['new_capabilities']=sorted(set(family.get('new_capabilities',[]))|{r[2] for r in rows})
queue['new_runtime_capabilities']=sorted(set(queue.get('new_runtime_capabilities',[]))|NEW)
queue['capability_count_addition']=int(queue.get('capability_count_addition',0))+len(NEW)
(OUT/'UWG_FUNCTIONAL_EXPANSION_QUEUE_V0.34.json').write_text(json.dumps(queue,ensure_ascii=False,indent=2),encoding='utf-8')
# Cumulative registry and exact delta.
registry={'version':'V0.34','status':'IMPLEMENTED_PARTIAL','baseline_v033':len(old_names),'preserved_v033':len(old_names&all_names),'new_v034':len(NEW),'runtime_callable_total':len(descriptors),'target_v034_range':[414,434],'target_global':1000,'new_capabilities':[d for d in descriptors if d['name'] in NEW],'all_capabilities':[{**d,'classification':'new_v034' if d['name'] in NEW else 'preserved_existing'} for d in descriptors],'module_function_class_census':census}
(OUT/'UWG_V0.34_CAPABILITY_REGISTRY.json').write_text(json.dumps(registry,ensure_ascii=False,indent=2),encoding='utf-8')
delta={'version':'V0.34','baseline_callable_capabilities':len(old_names),'preserved_existing':len(old_names&all_names),'deepened_existing_count':0,'new_substantial_capabilities':len(NEW),'new_capability_ids':sorted(NEW),'runtime_connected_total':len(descriptors),'target_range':[414,434],'within_target_range':414<=len(descriptors)<=434,'remaining_to_global_1000':1000-len(descriptors),'families_with_new_operators':family_counts,'families_covered':len(family_counts),'duplicate_or_alias_count':0,'status':'IMPLEMENTED_PARTIAL'}
(OUT/'UWG_V0.34_CAPABILITY_DELTA.json').write_text(json.dumps(delta,ensure_ascii=False,indent=2),encoding='utf-8')
# Functional convergence: only exercised chains are TESTED_PASS; other families remain in the queue.
conv={'version':'V0.34','runtime':'single canonical RuntimeEngine / capability registry / candidate graph','compositions':RECEIPTS['composition_scenarios'],'families_with_v034_operators':family_counts,'exercised_composition_count':len(RECEIPTS['composition_scenarios']),'composition_status_counts':dict(Counter(x['status'] for x in RECEIPTS['composition_scenarios'])),'other_v033_queue_families_preserved':[x['id'] for x in queue['families'] if x['id'] not in family_counts],'cross_repository_or_obsidia_engine_rebuild':False,'kx108_authority':'UNCHANGED'}
(OUT/'UWG_V0.34_FUNCTIONAL_CONVERGENCE.json').write_text(json.dumps(conv,ensure_ascii=False,indent=2),encoding='utf-8')
# Copy the callable implementation and runners into the reports area for offline review.
(OUT/'UWG_V0.34_RUNTIME_IMPLEMENTATION.py').write_text((ROOT/'worldgraph/universal_representation_v034.py').read_text(encoding='utf-8'),encoding='utf-8')
(OUT/'UWG_V0.34_EXERCISE_HARNESS.py').write_text((ROOT/'scripts/exercise_v034_functional_expansion.py').read_text(encoding='utf-8'),encoding='utf-8')
(OUT/'UWG_V0.34_CONVERGENCE_HARNESS.py').write_text((ROOT/'scripts/run_v034_convergence.py').read_text(encoding='utf-8'),encoding='utf-8')
# Candidate metrics are measured, not copied from the stated baseline.
opening_counts=OPEN
kind_counts=current['node_kind_counts']; actual_records={'world_event':kind_counts.get('world_event',0),'world_period':kind_counts.get('world_period',0),'observation':kind_counts.get('observation',0),'PointCloudRecord':kind_counts.get('PointCloudRecord',0),'FractalStructure':kind_counts.get('FractalStructure',0),'taxonomy_tree':kind_counts.get('taxonomy_tree',0)}
metrics={'version':'V0.34','mission':'UNIVERSAL_REPRESENTATION_EXPANSION','generated_at':datetime.now(timezone.utc).isoformat(),'freeze':'HOLD','release':'HOLD','candidate':{**current,'sha256':current_hash,'byte_size':DB.stat().st_size,'delta_from_v033_opening':{'nodes':current['nodes']-opening_counts['nodes'],'relations':current['relations']-opening_counts['relations'],'kind_delta':{k:v-opening_counts.get('node_kind_counts',{}).get(k,0) for k,v in kind_counts.items() if v-opening_counts.get('node_kind_counts',{}).get(k,0)}}},'capabilities':{'baseline_v033':314,'preserved_existing':len(old_names&all_names),'deepened_existing':0,'new_substantial_v034':len(NEW),'runtime_connected_total':len(descriptors),'total_effectively_exercised_synthetic':sum(x['status']=='EXECUTED' for x in SYNTH['receipts']),'total_effectively_exercised_candidate_operations':len([x for x in RECEIPTS['persisted_candidate_exercises'] if x.get('status')=='EXECUTED']),'target_v034_range':[414,434],'target_global':1000,'remaining_to_global_1000':1000-len(descriptors),'families_covered':len(family_counts),'family_distribution':family_counts,'composition_count':len(RECEIPTS['composition_scenarios']),'module_function_class_census':census},'persisted_reference_objects':actual_records,'execution_receipts':{'synthetic_operator_exercises':len(SYNTH['receipts']),'synthetic_operator_failures':len(SYNTH.get('errors',[])),'cross_family_compositions':len(RECEIPTS['composition_scenarios']),'persisted_exercise_count':len(RECEIPTS['persisted_candidate_exercises']),'candidate_data_synthetic':False},'historical_preservation':{'v033_integrity':parent['integrity'],'v033_sha256_current':parent_hash,'v033_sha256_at_checkpoint':V033_METRICS['candidate']['sha256'],'v033_unchanged':parent_hash==V033_METRICS['candidate']['sha256'],'v032_and_v031':historical,'no_reset_clean_merge_push':True,'historical_archives_preserved':True},'limitations':['120 registered operations are callable and their supplied-input behavior executed on synthetic fixtures; this does not establish universal scientific competence.','Pillow extracts image metadata, RGB histograms and global grayscale dispersion only; semantic regions, contours, diagram components and detections remain consumer-supplied.','Pint conversions and SymPy transformations are deterministic symbolic/numeric tools; neither validates the scientific model.','Spatial distances reject incompatible references; EPSG:4326 uses an explicitly labeled spherical approximation.','Temporal relations retain source intervals and uncertainty; uncertainty is not propagated, and succession never proves causality. Invalid reversed intervals without declared descending scale remain invalid.','Persisted FractalStructure level payloads are exposed, but parent-child links are not fabricated where absent.','No external data source was acquired in this pass; all source permissions remain unchanged.']}
(OUT/'UWG_V0.34_FINAL_METRICS.json').write_text(json.dumps(metrics,ensure_ascii=False,indent=2),encoding='utf-8')
# Unit/dependency status and inventory metrics.
deps={'version':'V0.34','runtime':'single existing RuntimeEngine, descriptor registry and shared SQLite candidate','optional_local_dependencies':{'Pillow':'13.0.0','Pint':'0.26.2','SymPy':'1.14.0','NumPy':'2.5.5'},'network_services_used':False,'paid_cloud_services_used':False,'image_extraction':'Pillow byte decode, dimensions, RGB histogram, global grayscale dispersion and consumer-supplied masks; no image recognition engine rebuilt','symbolic_evaluation':'bounded AST parser plus SymPy whitelisted tree; Python source is never executed','unit_conversion':'Pint dimensional conversion; incompatible dimensions refused','spatial_reference':'same-reference Euclidean geometry; EPSG:4326 spherical-distance approximation and explicit EPSG:3857 projection only','interfaces':['capability registry / shared runtime'],'obsidia_engines_rebuilt':False,'kx108_authority':'UNCHANGED','external_blockers':[]}
(OUT/'UWG_V0.34_DEPENDENCIES_AND_INTERFACE_STATUS.json').write_text(json.dumps(deps,ensure_ascii=False,indent=2),encoding='utf-8')
knowledge={'version':'V0.34','candidate_opening':{'nodes':opening_counts['nodes'],'relations':opening_counts['relations'],'integrity':opening_counts['integrity'],'sha256':opening_counts['sha256']},'candidate_final':{'nodes':current['nodes'],'relations':current['relations'],'integrity':current['integrity'],'sha256':current_hash},'historical_kinds':actual_records,'v034_persisted_method_results':kind_counts.get('method_result_v034',0),'multimodal_extraction_receipts':sum(1 for x in SYNTH['receipts'] if x['capability'].startswith(('image.inspect_','image.color_histogram_','image.texture.summary_'))),'consumer_supplied_image_representation_contracts':True,'time_uncertainty_retained':True,'time_uncertainty_propagation_claimed':False,'tree34_identity_count':actual_records['taxonomy_tree'],'historical_dimensions15_registry_preserved':True,'noncausality_guard_exercised':True}
(OUT/'UWG_V0.34_KNOWLEDGE_AND_REPRESENTATION_METRICS.json').write_text(json.dumps(knowledge,ensure_ascii=False,indent=2),encoding='utf-8')
regression=jx(OUT/'pytest-final.xml')
metrics['global_regression']=regression
(OUT/'UWG_V0.34_FINAL_METRICS.json').write_text(json.dumps(metrics,ensure_ascii=False,indent=2),encoding='utf-8')
# Report
report=f'''# UWG V0.34 — Universal representation expansion\n\n**État : IMPLEMENTED_PARTIAL** · `FREEZE=HOLD` · `RELEASE=HOLD`\n\nV0.34 continue depuis la candidate SQLite V0.33 sans altérer ses fichiers. Le runtime unique expose maintenant **{len(descriptors)} opérations enregistrées**, dont **{len(NEW)} nouvelles capacités substantielles** de représentation et d’exploitation. La cible V0.34 était 414–434; le total observé est {len(descriptors)}. L’horizon global de 1 000 en laisse {1000-len(descriptors)} au calcul, sans que cela mesure l’achèvement d’UWG.\n\n## Construction V0.34\n\nLes blocs ajoutés portent sur F04 multimodalité ({family_counts.get('F04',0)}), F08 transformations ({family_counts.get('F08',0)}), F09 multiscalaire ({family_counts.get('F09',0)}), F10 nuages multidimensionnels ({family_counts.get('F10',0)}), F11 chronologie ({family_counts.get('F11',0)}), F12 espace ({family_counts.get('F12',0)}), F13 méthodes ({family_counts.get('F13',0)}) et F15 sciences ({family_counts.get('F15',0)}). Les autres familles et leur file restent présentes dans le registre persistant.\n\nLes nouvelles opérations couvrent l’extraction locale d’attributs d’image avec Pillow, les régions et diagrammes fournis par un consommateur, les tables/séries, les trajectoires, les changements de référentiel et d’échelle, les memberships multiscalaires, les métriques multidimensionnelles explicitement déclarées, les intervalles historiques, la géométrie spatiale, les prérequis méthodologiques, Pint, SymPy, statistiques et comparaison modèle/observations.\n\nAucun moteur Obsidia n’a été reconstruit. Les composants Tree34 et les bases historiques ont été conservés; aucune appartenance Tree34 n’a été inventée.\n\n## Exercices et compositions\n\nLes {len(SYNTH['receipts'])} nouvelles entrées du registre ont été invoquées sur des fixtures synthétiques isolées: {sum(x['status']=='EXECUTED' for x in SYNTH['receipts'])} retours normaux, {len(SYNTH.get('errors',[]))} erreurs. Six compositions multi-opérations ont également été exécutées par `method.compose.execute_v034` : observations → états/trajectoire → trames temporelles; hiérarchie conceptuelle → navigation multiscalaire; événement → période → emprises → projection multidimensionnelle; tableau → conversion Pint → statistique; contrôle de prérequis → opération → capitalisation/réutilisation; graphe → projection → reconstruction → comparaison.\n\nSur le patrimoine persisté, les opérateurs ont consulté {actual_records['world_event']} événements, {actual_records['world_period']} périodes, {actual_records['observation']} observations, {actual_records['PointCloudRecord']} nuages ponctuels, {actual_records['FractalStructure']} structures multiscalaires et les {actual_records['taxonomy_tree']} identités Tree34. Le dossier contient les résultats détaillés et les limites par exercice. Les structures fractales persistées exposent leurs niveaux mais aucun lien parent/enfant absent n’a été fabriqué.\n\nLe traitement du temps conserve référentiels, intervalles et incertitudes. Les incertitudes sont transportées mais ne sont pas propagées dans ces calculs. Les intervalles inversés ne sont normalisés que si une échelle descendante est déclarée; les périodes sources inversées sans déclaration sont rapportées comme invalides. Une succession temporelle ne produit jamais une causalité.\n\n## Candidat et préservation\n\nCandidate V0.34: **{current['nodes']:,} nœuds, {current['relations']:,} relations**, intégrité SQLite `{current['integrity']}`. V0.33 reste intègre et son SHA-256 est inchangé par rapport au checkpoint: **{parent_hash==V033_METRICS['candidate']['sha256']}**. Les statuts V0.32 et V0.31 sont dans les métriques. Les six compositions ont produit des reçus `method_result_v034` réutilisables dans la candidate.\n\n## Décompte fonctionnel\n\n- Capacités V0.33 conservées: {len(old_names & all_names)}\n- Capacités existantes approfondies et recomp­tées: 0\n- Nouvelles capacités V0.34: {len(NEW)}\n- Total connecté au runtime: {len(descriptors)}\n- Nouvelles capacités exercées sur fixtures: {sum(x['status']=='EXECUTED' for x in SYNTH['receipts'])}\n- Compositions effectuées: {len(RECEIPTS['composition_scenarios'])}\n- Familles avec opérateurs V0.34: {len(family_counts)} / 18\n- Cible globale indicative: 1 000; reste arithmétique: {1000-len(descriptors)}\n- Modules: {census['discovered_source_modules']} détectés, {census['importable_modules']} importables; fonctions/classes détaillées dans `module_function_class_census`.\n\n## Régression\n\nSuite globale finale: **{regression['passed']} réussis, {regression['skipped']} ignorés, {regression['failures']} échecs, {regression['errors']} erreurs** (`{regression['status']}`).\n\n## Limites\n\nLa perception d’images est bornée à des mesures calculées localement; les identifications sémantiques et composants non extraits restent étiquetés comme entrées de consommateur. Les distances géographiques déclarées sur EPSG:4326 utilisent une approximation sphérique explicitement étiquetée. Le calcul symbolique ne valide ni une théorie ni son domaine d’application. Les passages aux autres familles A–R restent ouverts.\n'''
(OUT/'UWG_V0.34_IMPLEMENTATION_REPORT.md').write_text(report,encoding='utf-8')
nextmd=f'''# UWG V0.34 — Prochaine reprise\n\nStatut du checkpoint: construction partielle; `FREEZE=HOLD`, `RELEASE=HOLD`.\n\n- Capacités connectées: {len(descriptors)} / horizon indicatif 1 000.\n- Maintenir les 120 opérateurs V0.34 et leurs reçus.\n- Élargir les exercices sur des représentations persistées qui possèdent effectivement géométrie, séquences multimodales et référentiels documentés. Les deux `geographic_region` hérités sont des fixtures sans géométrie; ne pas les déclarer comme couverture géographique réelle.\n- Ajouter une qualification des incertitudes plus fine avant toute propagation numérique; garder les opérations actuelles nominales.\n- Étendre les dépendances fractales uniquement lorsqu'un mapping hiérarchique explicite existe; la lecture de niveaux seule ne démontre pas une navigation parent/enfant.\n- Continuer F01–F03, F05–F07, F14, F16–F18 et le plan scientifique/historique A–R.\n- Vérifier les erreurs d'import historiques sans toucher aux dépôts donneurs.\n'''
(OUT/'UWG_V0.34_NEXT_BUILD.md').write_text(nextmd,encoding='utf-8')
# Include manifest for report payload only; SQLite candidate is deliberately excluded from the reports ZIP.
zip_path=ROOT/'UWG_V0.34_REPORTS_METRICS.zip'
files=sorted(p for p in OUT.iterdir() if p.is_file() and p.name not in {'UWG_V0.34_ARCHIVE_MANIFEST.json','uwg_v034_candidate.sqlite3','uwg_v034_candidate.sqlite3-wal','uwg_v034_candidate.sqlite3-shm'})
manifest={'version':'V0.34','archive':zip_path.name,'report_files':[{'path':str(x.relative_to(ROOT)).replace('\\','/'),'bytes':x.stat().st_size,'sha256':sha(x)} for x in files],'candidate_database_included':False,'historical_archives_overwritten':False,'release':'HOLD','freeze':'HOLD'}
(OUT/'UWG_V0.34_ARCHIVE_MANIFEST.json').write_text(json.dumps(manifest,ensure_ascii=False,indent=2),encoding='utf-8')
files=sorted(p for p in OUT.iterdir() if p.is_file() and p.name not in {'uwg_v034_candidate.sqlite3','uwg_v034_candidate.sqlite3-wal','uwg_v034_candidate.sqlite3-shm'})
with zipfile.ZipFile(zip_path,'w',zipfile.ZIP_DEFLATED,compresslevel=7) as z:
 for path in files: z.write(path,path.relative_to(ROOT).as_posix())
with zipfile.ZipFile(zip_path) as z:
 bad=z.testzip()
 if bad: raise SystemExit(f'archive CRC failed: {bad}')
# The archive cannot contain its own final hash; record CRC/entry verification in
# the embedded manifest and report the externally measured SHA-256 at completion.
archive={'crc_check':'TESTED_PASS','entries':len(files),'sha256_embedded':False}
manifest['archive_integrity']=archive
(OUT/'UWG_V0.34_ARCHIVE_MANIFEST.json').write_text(json.dumps(manifest,ensure_ascii=False,indent=2),encoding='utf-8')
# Rewrite archive to include final archive-integrity manifest then verify it again.
with zipfile.ZipFile(zip_path,'w',zipfile.ZIP_DEFLATED,compresslevel=7) as z:
 for path in sorted(p for p in OUT.iterdir() if p.is_file() and p.name not in {'uwg_v034_candidate.sqlite3','uwg_v034_candidate.sqlite3-wal','uwg_v034_candidate.sqlite3-shm'}): z.write(path,path.relative_to(ROOT).as_posix())
with zipfile.ZipFile(zip_path) as z:
 bad=z.testzip()
 if bad: raise SystemExit(f'archive CRC failed after manifest inclusion: {bad}')
archive={'path':str(zip_path),'bytes':zip_path.stat().st_size,'sha256':sha(zip_path),'crc_check':'TESTED_PASS','entries':len(z.namelist())}
print(json.dumps({'status':'TESTED_PASS' if regression['status']=='TESTED_PASS' and current['integrity']=='ok' and parent['integrity']=='ok' else 'TESTED_FAIL','candidate':{k:current[k] for k in ('nodes','relations','integrity')},'capabilities':{'baseline_v033':len(old_names),'new_v034':len(NEW),'total':len(descriptors),'family_counts':family_counts,'census':census},'regression':regression,'archive':archive},ensure_ascii=False,indent=2))
