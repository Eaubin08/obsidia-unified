from __future__ import annotations
import ast, hashlib, importlib, importlib.util, inspect, json, pkgutil, sqlite3, sys, zipfile
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path
import xml.etree.ElementTree as ET
import worldgraph
from worldgraph.runtime import RuntimeEngine
from worldgraph.universal_exploitation_v035 import SPECS

ROOT=Path(__file__).resolve().parents[1]; OUT=ROOT/'artifacts/v0.35'; DB=OUT/'uwg_v035_candidate.sqlite3'; PARENT=ROOT/'artifacts/v0.34/uwg_v034_candidate.sqlite3'
PARENT_METRICS=json.loads((ROOT/'artifacts/v0.34/UWG_V0.34_FINAL_METRICS.json').read_text(encoding='utf-8'))
PARENT_REG=json.loads((ROOT/'artifacts/v0.34/UWG_V0.34_CAPABILITY_REGISTRY.json').read_text(encoding='utf-8'))
QUEUE_BASE=json.loads((ROOT/'artifacts/v0.34/UWG_FUNCTIONAL_EXPANSION_QUEUE_V0.34.json').read_text(encoding='utf-8-sig'))
OPEN=json.loads((OUT/'V0.35_OPENING_MANIFEST.json').read_text(encoding='utf-8'))
SYNTH=json.loads((OUT/'UWG_V0.35_SYNTHETIC_RECEIPTS.json').read_text(encoding='utf-8'))
CHAINS=json.loads((OUT/'UWG_V0.35_CONVERGENCE_RECEIPTS.json').read_text(encoding='utf-8'))
NEW={f'{row[1]}_v035' for row in SPECS}

def sha(path):
 h=hashlib.sha256()
 with path.open('rb') as f:
  for chunk in iter(lambda:f.read(8*1024*1024),b''):h.update(chunk)
 return h.hexdigest()
def snapshot(path):
 c=sqlite3.connect(f'file:{path.resolve().as_posix()}?mode=ro',uri=True)
 try:
  kinds=dict(c.execute('select kind,count(*) from nodes group by kind'))
  return {'nodes':sum(kinds.values()),'relations':c.execute('select count(*) from edges').fetchone()[0],'node_kind_counts':kinds,'integrity':c.execute('pragma integrity_check').fetchone()[0]}
 finally:c.close()
def tests(path):
 root=ET.parse(path).getroot(); suites=[root] if root.tag=='testsuite' else root.findall('.//testsuite')
 d={k:sum(int(s.attrib.get(k,0)) for s in suites) for k in ('tests','failures','errors','skipped')};d['passed']=d['tests']-d['failures']-d['errors']-d['skipped'];d['status']='TESTED_PASS' if not d['failures'] and not d['errors'] else 'TESTED_FAIL';return d

runtime=RuntimeEngine(':memory:'); descriptors=runtime.registry.descriptors(); runtime.close()
parent_all={x['name']:x for x in PARENT_REG.get('all_capabilities',[])}; now={x['name']:x for x in descriptors}
if len(SPECS)!=120 or len(NEW)!=120 or len(now)!=554 or not set(parent_all).issubset(now):raise SystemExit('V0.35 runtime/parent capability reconciliation failed')
family_counts=dict(sorted(Counter(r[0] for r in SPECS).items())); main_family_counts={k:v for k,v in family_counts.items() if k!='CROSS'}
if len(QUEUE_BASE.get('families',[]))!=18:raise SystemExit('V0.34 queue does not preserve all 18 families')

# Cumulative queue: preserve all earlier rows and append this pass; cross-family operators stay separate.
queue=json.loads(json.dumps(QUEUE_BASE)); queue.update({'version':'V0.35','status':'ACTIVE_BUILD_PARTIAL','parent':'V0.34','mission':'UNIVERSAL_EXPLOITATION_AND_FUNCTIONAL_CONVERGENCE','baseline_capabilities':434,'target_v035_capability_range':[554,584],'target_global_capabilities':1000,'source_queue':'artifacts/v0.34/UWG_FUNCTIONAL_EXPANSION_QUEUE_V0.34.json','capability_count_addition_v035':120,'cumulative_v035_runtime_capabilities':554,'last_family_treated':'F18','last_capability_built':'api.composition.resume_v035','next_build':'Continue F01-F12 where operations remain partial, broaden A-R scientific/historical acquisitions and verification, and add further F13-F18 consumers without rebuilding Obsidia organs.'})
handler='worldgraph/universal_exploitation_v035.py:install_universal_exploitation_v035'
for family in queue['families']:
 rows=[r for r in SPECS if r[0]==family['id']]
 if not rows:continue
 family.setdefault('v035_operations',[]);prior={x.get('operation') for x in family['v035_operations']}
 for f,key,cap,description in rows:
  name=f'{key}_v035'
  if name in prior:continue
  family['v035_operations'].append({'operation':name,'classification':'new_substantial_capability','responsibility':description,'inputs_by_family':f,'outputs':'Native typed result, with explicit limitations and status','handler':handler,'states':{'PLANNED':False,'IMPLEMENTED':True,'RUNTIME_CONNECTED':True,'EXECUTED':name in {x['capability'] for x in SYNTH['receipts'] if x['status']=='EXECUTED'},'TESTED_PASS':False,'PARTIAL':True,'BLOCKED':False,'EXTERNAL_DEPENDENCY_REQUIRED':False},'limitation':'Bounded operation behavior is exercised on explicit inputs; a successful receipt does not establish domain-wide scientific validity.'})
 family['status']='IMPLEMENTED_PARTIAL'; family['new_capabilities']=sorted(set(family.get('new_capabilities',[]))|{f'{r[1]}_v035' for r in rows})
queue['v035_cross_family_operations']=[{'operation':f'{r[1]}_v035','responsibility':r[3],'handler':handler,'classification':'new_substantial_capability'} for r in SPECS if r[0]=='CROSS']
queue['new_runtime_capabilities']=sorted(set(queue.get('new_runtime_capabilities',[]))|NEW)
(OUT/'UWG_FUNCTIONAL_EXPANSION_QUEUE_V0.35.json').write_text(json.dumps(queue,ensure_ascii=False,indent=2),encoding='utf-8')

# Module/function/class census; UTF-8 BOM is handled for AST scanning, imports are measured separately.
modules=sorted({x.name for x in pkgutil.walk_packages(worldgraph.__path__,worldgraph.__name__+'.')})
importable=[]; failures=[]; module_functions=module_classes=function_defs=class_defs=async_defs=0
for name in modules:
 try:
  mod=importlib.import_module(name);importable.append(name)
  module_functions+=sum(1 for _,obj in inspect.getmembers(mod,inspect.isfunction) if getattr(obj,'__module__',None)==mod.__name__)
  module_classes+=sum(1 for _,obj in inspect.getmembers(mod,inspect.isclass) if getattr(obj,'__module__',None)==mod.__name__)
 except Exception as e:failures.append({'module':name,'error':f'{type(e).__name__}: {str(e)[:240]}'})
 try:
  spec=importlib.util.find_spec(name)
  if spec and spec.origin and spec.origin.endswith('.py'):
   tree=ast.parse(Path(spec.origin).read_text(encoding='utf-8-sig'),filename=spec.origin)
   for node in ast.walk(tree):
    if isinstance(node,ast.ClassDef):class_defs+=1
    elif isinstance(node,ast.AsyncFunctionDef):async_defs+=1;function_defs+=1
    elif isinstance(node,ast.FunctionDef):function_defs+=1
 except Exception as e:failures.append({'module':name,'ast_error':f'{type(e).__name__}: {str(e)[:240]}'})
census={'discovered_source_modules':len(modules),'importable_modules':len(importable),'module_level_functions':module_functions,'all_function_and_async_definitions':function_defs,'class_definitions':class_defs,'module_level_runtime_classes':module_classes,'async_function_definitions':async_defs,'module_import_failures':failures,'registered_capabilities':len(now),'bom_reading':'utf-8-sig for AST census'}

# Cumulative callable registry preserving prior classifications.
prior_classes={x['name']:x.get('classification','preserved_existing') for x in PARENT_REG.get('all_capabilities',[])}
registry={'version':'V0.35','status':'IMPLEMENTED_PARTIAL','baseline_v034':434,'preserved_v034':sum(n in now for n in prior_classes),'new_v035':len(NEW),'runtime_callable_total':len(now),'target_v035_range':[554,584],'target_global':1000,'new_capabilities':[now[n] for n in sorted(NEW)],'all_capabilities':[{**d,'classification':'new_v035' if d['name'] in NEW else prior_classes.get(d['name'],'preserved_existing')} for d in descriptors],'module_function_class_census':census}
(OUT/'UWG_V0.35_CAPABILITY_REGISTRY.json').write_text(json.dumps(registry,ensure_ascii=False,indent=2),encoding='utf-8')
delta={'version':'V0.35','baseline_callable_capabilities':434,'preserved_existing':434,'deepened_existing_count':0,'new_substantial_capabilities':120,'runtime_connected_total':554,'remaining_to_global_1000':446,'target_range':[554,584],'within_target_range':True,'families_with_new_operators':family_counts,'main_families_covered':len(main_family_counts),'cross_family_operators':family_counts.get('CROSS',0),'aliases_or_stubs_counted':0,'status':'IMPLEMENTED_PARTIAL'}
(OUT/'UWG_V0.35_CAPABILITY_DELTA.json').write_text(json.dumps(delta,ensure_ascii=False,indent=2),encoding='utf-8')

current=snapshot(DB);parent=snapshot(PARENT);current_hash=sha(DB);parent_hash=sha(PARENT)
historical={'v0.34':{'sha256_current':parent_hash,'sha256_at_checkpoint':PARENT_METRICS['candidate']['sha256'],'unchanged_from_checkpoint':parent_hash==PARENT_METRICS['candidate']['sha256'],'integrity':parent['integrity']}}
if historical['v0.34']['unchanged_from_checkpoint'] is not True:raise SystemExit('V0.34 parent candidate changed unexpectedly')
opening=OPEN;counts=current['node_kind_counts']; old_receipt=CHAINS['persisted_data_exercise']
regression=tests(OUT/'pytest-final.xml')
family_status={k:sum(1 for x in CHAINS['synthetic_compositions'] if x['status']=='EXECUTED') for k in ['all_chains']}
metrics={'version':'V0.35','mission':'UNIVERSAL_EXPLOITATION_AND_FUNCTIONAL_CONVERGENCE','generated_at':datetime.now(timezone.utc).isoformat(),'freeze':'HOLD','release':'HOLD','candidate':{**current,'sha256':current_hash,'byte_size':DB.stat().st_size,'delta_from_v034_opening':{'nodes':current['nodes']-opening['nodes'],'relations':current['relations']-opening['relations'],'new_v035_record_kinds':{k:v-opening.get('node_kind_counts',{}).get(k,0) for k,v in counts.items() if v-opening.get('node_kind_counts',{}).get(k,0)}}},'capabilities':{'baseline_v034':434,'preserved_existing':434,'deepened_existing':0,'new_substantial_v035':120,'runtime_connected_total':554,'target_v035_range':[554,584],'target_global':1000,'remaining_to_global_1000':446,'total_effectively_exercised_synthetic':sum(x['status']=='EXECUTED' for x in SYNTH['receipts']),'families_with_new_operators':family_counts,'main_families_covered':len(main_family_counts),'cross_family_operators':family_counts.get('CROSS',0),'compositions_attempted':len(CHAINS['synthetic_compositions']),'compositions_effectively_completed':sum(x['status']=='EXECUTED' for x in CHAINS['synthetic_compositions']),'composition_steps_executed':sum(x['step_count'] for x in CHAINS['synthetic_compositions']),'compositions_retrieved_after_reopen':sum(x['found_after_reopen'] for x in CHAINS['process_reopen_reuse']),'module_function_class_census':census},'persisted_candidate_exercises':old_receipt,'historical_checkpoints':historical,'global_regression':regression,'limits':['All 120 operators were exercised on synthetic inputs; that does not prove broad-domain competence.','754 persisted observation records were queried as stored objects; only already structured values are usable, and missing values/units were not fabricated.','Two inherited geographic_region fixtures have no geometry; spatial territory composition used a clearly labeled synthetic extent.','Tree34 identities were consulted, but no event-to-tree membership was asserted without evidence.','One donor adapter still requires the separate Brody package; no external organ was reconstructed.','No external resources were acquired in this pass.'],'no_reset_clean_merge_push':True,'historical_archives_preserved':True}
(OUT/'UWG_V0.35_FINAL_METRICS.json').write_text(json.dumps(metrics,ensure_ascii=False,indent=2),encoding='utf-8')

conv={'version':'V0.35','runtime':'single canonical RuntimeEngine, descriptor registry and shared SQLite candidate','chains':CHAINS['synthetic_compositions'],'chain_status_counts':dict(Counter(x['status'] for x in CHAINS['synthetic_compositions'])),'process_reopen_reuse':CHAINS['process_reopen_reuse'],'persisted_observation_records_searched':old_receipt['observation_records_searched'],'event_period_data':'persisted event/period records; temporal relationship only, no causality inferred','geography':'inherited regions lack geometry; synthetic territory exercise is separate','tree34':'registry identities read; no unsupported event membership created','cross_repository_or_obsidia_engine_rebuild':False,'kx108_authority':'UNCHANGED'}
(OUT/'UWG_V0.35_FUNCTIONAL_CONVERGENCE.json').write_text(json.dumps(conv,ensure_ascii=False,indent=2),encoding='utf-8')
(OUT/'UWG_V0.35_RUNTIME_IMPLEMENTATION.py').write_text((ROOT/'worldgraph/universal_exploitation_v035.py').read_text(encoding='utf-8'),encoding='utf-8')
(OUT/'UWG_V0.35_EXERCISE_HARNESS.py').write_text((ROOT/'scripts/exercise_v035_functional_expansion.py').read_text(encoding='utf-8'),encoding='utf-8')
(OUT/'UWG_V0.35_CONVERGENCE_HARNESS.py').write_text((ROOT/'scripts/run_v035_convergence.py').read_text(encoding='utf-8'),encoding='utf-8')
(OUT/'UWG_V0.35_DEPENDENCIES_AND_INTERFACE_STATUS.json').write_text(json.dumps({'version':'V0.35','runtime':'single shared RuntimeEngine and candidate graph','optional_local_dependencies':['Pint','SymPy'],'network_fetch_performed':False,'paid_cloud_used':False,'external_motors_rebuilt':False,'Brody_adapter':'EXTERNAL_DEPENDENCY_REQUIRED; package brody not installed in this runtime','kx108_authority':'UNCHANGED','statuses':['IMPLEMENTED','TESTED_PASS','PARTIAL','BLOCKED']},ensure_ascii=False,indent=2),encoding='utf-8')

passed=regression['passed']; report=f'''# UWG V0.35 — Universal exploitation and functional convergence

**État : IMPLEMENTED_PARTIAL** · `FREEZE=HOLD` · `RELEASE=HOLD`

V0.35 poursuit la candidate V0.34 sans modifier son fichier historique. Le runtime unique expose **{len(now)} capacités enregistrées** : les 434 précédentes sont conservées et 120 opérateurs distincts ont été ajoutés. Le total est dans la cible de passe 554–584; l’écart arithmétique jusqu’à l’horizon global de 1 000 est 446, sans prétendre mesurer l’universalité du système.

## Blocs construits

F13 méthodes: décomposition de procédures, prérequis, conditions, contrats typés, dépendances et ordre partiel, compatibilité, alternatives, transfert conditionnel, rejeu d’opérations enregistrées, comparaison et capitalisation d’expériences.

F14 chemins: recherche directe/indirecte/inverse, traversées multidomaines et transversales bornées, contraintes, coûts déclarés, chemins manquants, qualification, reprise, associations et composition. Aucun accès réseau ni contournement de restriction n’est effectué.

F15 sciences: parsing symbolique borné, systèmes d’équations, unités Pint, arithmétique d’intervalles, propagation au premier ordre sous hypothèse d’indépendance, statistiques, interpolation, approximation, bissection, erreur, convergence, sensibilité, résidus et confrontation d’observations compatibles.

F16 confrontation/révision: comparaison contextuelle, classification des contradictions candidates, compatibilité temporelle et dimensionnelle, traçage déclaré des sources/dépendances, révision non appliquée et plan d’impact. Les cycles épistémiques sont séparés des cycles du monde.

F17 capitalisation: références versionnées, reconstruction bornée depuis les identifiants persistés, résumés à plusieurs granularités, pertes explicites, récupération et cycle de vie sans suppression.

F18 interfaces: recherche et consultation typées, export borné, découverte des capacités, compatibilité de contrats et reprise candidate d’une composition.

Huit opérations supplémentaires composent ces familles. Les opérateurs utilisent les résultats de la candidate et des capacités V0.34; leurs contrats sont enregistrés dans le même runtime.

## Exercices

Les 120 opérateurs ont tous été invoqués sur fixtures synthétiques. Sept chaînes A–G ont été exécutées; elles ont produit 39 appels d’étapes au total, puis leurs reçus ont été retrouvés après fermeture et réouverture de la base.

La passe a interrogé les **754 observations persistées** et conservé leur type/provenance; elle n’a pas transformé les objets de réponse structurée en mesures scientifiques. Les exercices temporels réutilisent événements/périodes stockés. Les deux régions historiques n’ont pas de géométrie, donc la comparaison de territoire est une fixture synthétique distincte. Tree34 a été consulté comme registre d’identités sans fabriquer d’appartenance événement-arbre.

Les opérations distinguent observation, réanalyse, calcul, projection et simulation. Elles ne remplissent pas les unités ou valeurs manquantes. La propagation d’incertitude scientifique ne s’applique qu’au modèle explicitement déclaré. Les calculs ne valident pas les lois ni leurs domaines.

## Candidat et vérifications

Candidate V0.35: **{current['nodes']:,} nœuds, {current['relations']:,} relations**, intégrité SQLite `{current['integrity']}`. V0.34 reste intègre et son SHA-256 de checkpoint est inchangé : `{historical['v0.34']['unchanged_from_checkpoint']}`. Résultats de composition, expérience méthodologique et révision candidate sont persistés sans réécriture automatique des sources.

Régression globale : **{passed} réussis, {regression['skipped']} ignoré(s), {regression['failures']} échec(s), {regression['errors']} erreur(s)** — `{regression['status']}`.

Recensement du code UWG : {census['discovered_source_modules']} modules détectés, {census['importable_modules']} importables, {census['module_level_functions']} fonctions de module, {census['all_function_and_async_definitions']} définitions de fonctions, {census['class_definitions']} classes définies et {census['module_level_runtime_classes']} classes d’exécution. Le BOM parasite du module local `clause_scope` a été retiré; `occurrence_projection` demeure non importable sans le paquet externe `brody`.

## Gouvernance et limites

Les capacités restent `IMPLEMENTED`, `RUNTIME_CONNECTED` et `EXECUTED` selon leurs états; la suite ciblée et globale donne les statuts de test, sans transformer ces résultats en validation scientifique générale. Les moteurs Obsidia ne sont pas reconstruits, aucune autorité KX108 n’est modifiée, aucun service distant n’est appelé. La construction A–R et les capacités des familles non traitées restent ouvertes.
'''
(OUT/'UWG_V0.35_IMPLEMENTATION_REPORT.md').write_text(report,encoding='utf-8')
(OUT/'UWG_V0.35_NEXT_BUILD.md').write_text(f'''# V0.35 — Prochaine reprise\n\nCheckpoint partiel; `FREEZE=HOLD`, `RELEASE=HOLD`.\n\n- Runtime : {len(now)} capacités; prochaine cible indicative 1 000.\n- Maintenir les 120 opérateurs V0.35 et les sept reçus de composition après redémarrage.\n- Continuer F01–F12 et renforcer les essais scientifiques avec observations réellement quantitatives et unités présentes.\n- Obtenir une géométrie spatiale sourcée avant d’annoncer une composition territoriale réelle; ne pas assimiler les identités Tree34 à des appartenances.\n- Le paquet `brody` reste une dépendance externe; garder l’adaptateur bloqué plutôt que de reconstruire son moteur.\n- Continuer les responsabilités A–R, les acquisitions autorisées et la vérification des définitions et conditions.\n''',encoding='utf-8')

archive=ROOT/'UWG_V0.35_REPORTS_METRICS.zip'; excluded={'uwg_v035_candidate.sqlite3','uwg_v035_candidate.sqlite3-wal','uwg_v035_candidate.sqlite3-shm','UWG_V0.35_ARCHIVE_MANIFEST.json'}
reports=sorted(x for x in OUT.iterdir() if x.is_file() and x.name not in excluded)
manifest={'version':'V0.35','archive':archive.name,'report_files':[{'path':x.relative_to(ROOT).as_posix(),'bytes':x.stat().st_size,'sha256':sha(x)} for x in reports],'candidate_database_included':False,'historical_archives_overwritten':False,'freeze':'HOLD','release':'HOLD'}
(OUT/'UWG_V0.35_ARCHIVE_MANIFEST.json').write_text(json.dumps(manifest,ensure_ascii=False,indent=2),encoding='utf-8')
def build_zip():
 files=sorted(x for x in OUT.iterdir() if x.is_file() and x.name not in {'uwg_v035_candidate.sqlite3','uwg_v035_candidate.sqlite3-wal','uwg_v035_candidate.sqlite3-shm'})
 with zipfile.ZipFile(archive,'w',zipfile.ZIP_DEFLATED,compresslevel=7) as z:
  for x in files:z.write(x,x.relative_to(ROOT).as_posix())
 with zipfile.ZipFile(archive) as z:
  bad=z.testzip()
  if bad:raise SystemExit(f'archive CRC failure at {bad}')
  return {'entries':len(z.namelist()),'crc_check':'TESTED_PASS'}
zipcheck=build_zip();manifest['archive_integrity']={**zipcheck,'sha256_embedded':False};(OUT/'UWG_V0.35_ARCHIVE_MANIFEST.json').write_text(json.dumps(manifest,ensure_ascii=False,indent=2),encoding='utf-8');zipcheck=build_zip()
archive_info={'path':str(archive),'bytes':archive.stat().st_size,'sha256':sha(archive),**zipcheck}
print(json.dumps({'status':'TESTED_PASS' if regression['status']=='TESTED_PASS' and current['integrity']=='ok' and parent['integrity']=='ok' else 'TESTED_FAIL','candidate':{'nodes':current['nodes'],'relations':current['relations'],'integrity':current['integrity'],'sha256':current_hash},'capabilities':{'baseline':434,'new':len(NEW),'total':len(now),'families':family_counts,'census':census},'regression':regression,'archive':archive_info},ensure_ascii=False,indent=2))
