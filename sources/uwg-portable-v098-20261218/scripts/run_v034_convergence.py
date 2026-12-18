import json
from pathlib import Path
from worldgraph.runtime import RuntimeEngine, RuntimeContext
from worldgraph.universal_representation_v034 import SPECS
OUT=Path('artifacts/v0.34'); DB=OUT/'uwg_v034_candidate.sqlite3'
engine=RuntimeEngine(DB); ctx=RuntimeContext(engine.store,'v034-convergence')
invoke=lambda name,p: engine.registry.invoke(name+'_v034',ctx,p)
scenarios=[]
def comp(sid, inp, steps):
 r=invoke('method.compose.execute',{'method_id':'v034-'+sid,'input':inp,'steps':steps})
 scenarios.append({'id':sid,'status':r.get('status'),'executed_steps':len(r.get('trace',[])),'result_record_id':r.get('result_record_id'),'result_summary':{k:v for k,v in r.get('result',{}).items() if k not in {'records','points','coordinates','trace'} } if isinstance(r.get('result'),dict) else r.get('result')})
 return r
# C01: observation -> ordered state changes -> measured trajectory -> temporal records -> buckets.
obs=[{'id':'obs-a','time':0,'coordinates':[0,0],'reference_system':'fixture-grid','unit':'m','time_uncertainty':{'plus_minus':0.1}}, {'id':'obs-b','time':2,'coordinates':[3,4],'reference_system':'fixture-grid','unit':'m','time_uncertainty':{'plus_minus':0.2}}, {'id':'obs-c','time':4,'coordinates':[6,8],'reference_system':'fixture-grid','unit':'m'}]
r=comp('observation_state_trajectory_time',{'items':obs},[
 {'capability':'sequence.order_v034','parameters':{'time_field':'time'},'output_path':'ordered','save_as':'ordered'},
 {'capability':'motion.state_changes_v034','input_from':'ordered','input_field':'items','save_as':'state_changes'},
 {'capability':'trajectory.measure_v034','input_from':'ordered','input_field':'items','save_as':'trajectory'},
 {'capability':'timeline.trajectory.project_v034','input_from':'ordered','input_field':'items','parameters':{'time_scale':'s','time_reference':'fixture-clock'},'output_path':'records','save_as':'temporal_records'},
 {'capability':'timeline.project_v034','input_from':'temporal_records','input_field':'records','parameters':{'bucket_width':1,'time_reference':'fixture-clock'}}])
# C02: concept hierarchy -> expansion -> zoom -> parent navigation.
nodes=[{'id':'concept-root','parents':[]},{'id':'concept-child-a','parents':['concept-root']},{'id':'concept-child-b','parents':['concept-root','concept-child-a']}]
r=comp('concept_fractal_scale',{'nodes':nodes,'ids':['concept-root'],'depth':2},[
 {'capability':'scale.children_v034','output_path':'ids','save_as':'children'},
 {'capability':'scale.zoom.concept_v034','input_from':'children','input_field':'ids','parameters':{'nodes':nodes,'depth':1},'output_path':'ids','save_as':'zoom'},
 {'capability':'scale.parents_v034','input_from':'zoom','input_field':'ids','parameters':{'nodes':nodes}}])
# C03: event -> matching temporal period -> geographic extent comparison -> multidimensional projection.
periods=[{'id':'period-a','temporal':{'start':0,'end':10,'scale':'year','frame_id':'fixture-calendar','uncertainty':{'model':'exact'}},'spatial':{'bounds':[0,0,4,4],'reference_system':'fixture-grid'},'domain':'geology','epistemic_status':'source_reported'}, {'id':'period-b','temporal':{'start':0,'end':10,'scale':'year','frame_id':'fixture-calendar'},'spatial':{'bounds':[2,2,6,6],'reference_system':'fixture-grid'},'domain':'geology','epistemic_status':'candidate'}]
r=comp('event_period_territory_cloud',{'records':periods,'event_interval':{'start':4,'end':5,'scale':'year','frame_id':'fixture-calendar'},'axes':[{'id':'domain','kind':'categorical','field':'period.domain'},{'id':'epistemic','kind':'categorical','field':'period.epistemic_status'}]},[
 {'capability':'timeline.period.members_v034','output_path':'periods','save_as':'members'},
 {'capability':'space.territories.compare_v034','input_from':'members','input_field':'territories','parameters':{'left_reference':'fixture-grid','right_reference':'fixture-grid'},'save_as':'territories'},
 {'capability':'cloud.dimension.qualify_v034','input_from':'members','input_field':'points','parameters':{'axes':[{'id':'domain','kind':'categorical','field':'period.domain'},{'id':'epistemic','kind':'categorical','field':'period.epistemic_status'}]},'output_path':'qualified','save_as':'qualified'},
 {'capability':'cloud.project_v034','input_from':'qualified','input_field':'points','parameters':{'axes':[{'id':'domain','kind':'categorical','field':'values.domain'},{'id':'epistemic','kind':'categorical','field':'values.epistemic'}],'axis_ids':['domain','epistemic']}}])
# C04: table values -> Pint unit conversion -> quantitative summary.
rows=[{'temperature':273.15,'source':'fixture'},{'temperature':274.15,'source':'fixture'}]
r=comp('table_units_science',{'items':rows,'column':'temperature'},[
 {'capability':'table.column.statistics_v034','parameters':{'items':rows,'column':'temperature','unit':'K'},'save_as':'table_values'},
 {'capability':'science.units.compatible_v034','input_from':'table_values','input_field':'measurement','parameters':{'left_unit':'kelvin','right_unit':'degree_Celsius'},'save_as':'converted'},
 {'capability':'science.statistics.describe_v034','input_from':'converted','input_bindings':{'values':{'from':'converted','path':'converted_value'}},'parameters':{'unit':'degree_Celsius'}}])
# C05: prerequisites -> bounded operator -> persistent result; explicit result gate.
r=comp('method_prerequisite_operation_capitalization',{'values':[1,2,3]},[
 {'capability':'method.requirements.check_v034','parameters':{'method':{'prerequisites':['values'],'instruments':['statistics']},'available':{'values':[1,2,3]},'available_instruments':['statistics']},'save_as':'gate'},
 {'capability':'science.statistics.describe_v034','parameters':{'values':[1,2,3]},'requires_result':{'from':'gate','path':'applicable','equals':True}}])
reuse=invoke('method.results.reuse',{'method_id':'v034-method_prerequisite_operation_capitalization','input':{'values':[1,2,3]}})
scenarios[-1]['capitalization_reused']=reuse['reused']
# C06: graph -> adjacency projection -> exact edge reconstruction -> compare -> reconstruct again.
edges=[{'source':'n1','target':'n2'},{'source':'n2','target':'n3'}]
r=comp('graph_projection_comparison_reconstruction',edges,[
 {'capability':'transform.decompose.graph_v034','input_field':'items','output_path':'adjacency','save_as':'projection'},
 {'capability':'transform.reconstruct.graph_v034','input_from':'projection','input_field':'adjacency','output_path':'edges','save_as':'reconstructed'},
 {'capability':'transform.compare_v034','input_from':'reconstructed','input_field':'after','parameters':{'before':edges},'save_as':'comparison'},
 {'capability':'transform.reconstruct.graph_v034','input_from':'projection','input_field':'adjacency','output_path':'edges'}])

# Exercise actual persisted lineage where the persisted object contains usable fields.
counts={}
for kind in ['world_event','world_period','observation','PointCloudRecord','FractalStructure','taxonomy_tree']:
 counts[kind]=engine.store.db.execute('SELECT count(*) FROM nodes WHERE kind=?',(kind,)).fetchone()[0]
get_records=lambda kind:[json.loads(x[0]) for x in engine.store.db.execute('SELECT payload FROM nodes WHERE kind=? ORDER BY rowid LIMIT 1000',(kind,)).fetchall()]
actual=[]
events=get_records('world_event'); periods_all=get_records('world_period')
actual.append({'id':'persisted_world_events_timeline','input_count':len(events),'status':'EXECUTED' if events else 'NOT_EXECUTED','result':invoke('timeline.successors',{'records':events}) if events else None})
matched=None
for ev in events:
 t=ev.get('temporal') or {}
 if t.get('start') is None or t.get('end') is None: continue
 for per in periods_all:
  q=per.get('temporal') or {}
  try: interval_valid=float(q.get('start'))<=float(q.get('end'))
  except (TypeError,ValueError): interval_valid=False
  try: interval_overlaps=max(float(t.get('start')),float(q.get('start'))) <= min(float(t.get('end')),float(q.get('end')))
  except (TypeError,ValueError): interval_overlaps=False
  if interval_valid and interval_overlaps and t.get('frame_id')==q.get('frame_id') and t.get('scale')==q.get('scale'):
   matched=(ev,per,t,q); break
 if matched: break
if matched:
 ev,per,t,q=matched
 result=invoke('timeline.period.members',{'records':[per], 'event_interval':t})
 actual.append({'id':'persisted_event_to_period','event_id':ev.get('id'),'period_id':per.get('id'),'status':'EXECUTED','result':result})
else: actual.append({'id':'persisted_event_to_period','status':'BLOCKED','reason':'no event and period share an explicit time frame and scale'})
# Project all source periods without repairing malformed bounds; mixed scales remain separate.
period_projection=invoke('timeline.project',{'records':periods_all,'bucket_width':1_000_000})
actual.append({'id':'persisted_period_timeline_projection','input_count':len(periods_all),'status':period_projection.get('status','EXECUTED'),'result':period_projection})
fracts=get_records('FractalStructure')
if fracts:
 actual.append({'id':'persisted_multiscale_payload','input_id':fracts[0].get('id'),'status':'EXECUTED','result':invoke('scale.expand.local',{'ids':[fracts[0].get('id')]})})
# Use one persisted Tree34 ID to verify the canonical registry; this validates membership IDs, it does not assert membership for world events.
trees=[x[0] for x in engine.store.db.execute("SELECT id FROM nodes WHERE kind='taxonomy_tree' ORDER BY rowid LIMIT 34").fetchall()]
actual.append({'id':'persisted_tree34_registry','registry_tree_count':len(trees),'status':'EXECUTED' if trees else 'BLOCKED','result':invoke('cloud.tree34.link',{'tree_ids':trees[:1]}) if trees else None})
# Convert actual point-cloud records to dimension-declared views; do not compare pressure to temperature as a metric.
pcs=get_records('PointCloudRecord'); viewed=[]
for item in pcs[:40]:
 pay=item.get('payload',{}); coords=pay.get('coordinates',{}); dims=pay.get('dimensions',{})
 if not coords: continue
 viewed.append({'id':item.get('id'),**coords,'source_id':pay.get('context',{}).get('source_id')})
axis_ids=sorted(set(k for row in viewed for k in row if k not in {'id','source_id'}))
axes=[]
for aid in axis_ids:
 dim=next((x.get('dimensions',{}).get(aid,{}) for x in pcs if aid in x.get('payload',{}).get('coordinates',{})),{})
 axes.append({'id':aid,'kind':'numeric','field':aid,'unit':dim.get('unit'),'dimension':dim.get('dimension'),'reference_system':dim.get('frame')})
if viewed and axes:
 try: actual.append({'id':'persisted_point_cloud_projection','input_count':len(viewed),'axes':axes,'status':'EXECUTED','result':invoke('cloud.dimension.qualify',{'points':viewed,'axes':axes})})
 except Exception as e: actual.append({'id':'persisted_point_cloud_projection','status':'TESTED_FAIL','error':type(e).__name__+': '+str(e)})

# Keep large values out of the report; persist hashes, counts and semantic statuses.
def brief(v):
 if isinstance(v,dict):
  out={}
  for k,x in v.items():
   if k in {'records','points','coordinates','ordered','source_intervals','qualified','adjacency','edges','assertions'}:
    out[k+'_count']=len(x) if isinstance(x,(list,dict)) else None
   elif isinstance(x,(str,int,float,bool)) or x is None: out[k]=x
   elif isinstance(x,list): out[k+'_count']=len(x)
  return out
 return v
for x in actual:
 if x.get('result') is not None: x['result']=brief(x['result'])
receipts={'version':'V0.34','synthetic_capability_receipts':[],'composition_scenarios':scenarios,'persisted_candidate_exercises':actual,'candidate_kind_counts_before_run':counts,'synthetic_data_separate_from_persisted':True}
# Re-run each V0.34 operator once with the already recorded fixture catalogue through the isolated smoke harness.
import subprocess,sys
p=subprocess.run([sys.executable,'scripts/exercise_v034_functional_expansion.py'],capture_output=True,text=True)
receipts['smoke_summary']=json.loads(p.stdout) if p.returncode==0 else {'status':'TESTED_FAIL','stdout':p.stdout[-2000:],'stderr':p.stderr[-2000:]}
(OUT/'UWG_V0.34_EXECUTION_RECEIPTS.json').write_text(json.dumps(receipts,ensure_ascii=False,indent=2),encoding='utf-8')
engine.close()
print(json.dumps({'registry_total':len(engine.registry.descriptors()),'compositions':[(x['id'],x['status'],x['executed_steps']) for x in scenarios],'actual_exercises':[(x['id'],x.get('status')) for x in actual],'counts':counts,'smoke':receipts['smoke_summary']},ensure_ascii=False,indent=2))
