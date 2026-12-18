import json
from pathlib import Path
from worldgraph.runtime import RuntimeEngine, RuntimeContext
from worldgraph.universal_exploitation_v035 import SPECS

OUT=Path('artifacts/v0.35')
engine=RuntimeEngine(':memory:'); ctx=RuntimeContext(engine.store,'v035-synthetic')
for i in range(3): engine.store.put_node({'id':f'n{i}','kind':'fixture','label':f'node {i}','domain':'fixture','definition':f'definition {i}'},'fixture')
for i in range(2): engine.store.db.execute('INSERT INTO edges(id,source,predicate,target,dimensions,payload) VALUES(?,?,?,?,?,?)',(f'e{i}',f'n{i}','LINKS',f'n{i+1}','{}',json.dumps({'id':f'e{i}','subject_id':f'n{i}','object_id':f'n{i+1}','predicate':'LINKS','semantic':{'domain':'fixture'},'epistemic_status':'reported'})))
engine.store.db.commit()
base={
 'method':{'id':'m1','domain':'fixture','steps':[{'id':'s1','operation':'x','inputs':['a'],'outputs':['b']}],'prerequisites':['x'],'conditions':['safe'],'input_types':{'a':'int'},'output_types':{'b':'int'},'limitations':['fixture-only'],'valid_domains':['fixture'],'transfer_conditions':[{'path':'domain','equals':'fixture'}]},
 'left':{'id':'a','domain':'fixture','definition':'alpha','properties':['x'],'conditions':['safe'],'unit':'m','dimension':'length','subject':'s','predicate':'p','object_value':1,'time_frame':'t','hypothesis':'h1','assumptions':['a'],'variables':['x'],'outputs':['b'],'input_types':{'a':'int'}},
 'right':{'id':'b','domain':'fixture','definition':'beta','properties':['x','y'],'conditions':['safe'],'unit':'cm','dimension':'length','subject':'s','predicate':'p','object_value':2,'time_frame':'t','hypothesis':'h2','assumptions':['b'],'variables':['x'],'outputs':['c'],'input_types':{'a':'str'}},
 'target':{'domain':'fixture'},'available':{'x':True,'a':2},'available_instruments':['x'],'inputs':{'a':2},'outputs':{'b':2},
 'values_map':{'sample':{'left':[1,2,3],'right':[2,3,4]}},'steps':[{'id':'s1','depends_on':[],'inputs':['a'],'outputs':['b'],'capability':'science.statistics.compare_v035','bindings':{'left':'sample.left','right':'sample.right'}}],
 'sample':{'left':[1,2,3],'right':[2,3,4]},'methods':[{'id':'m1','provides':['x'],'phenomenon_types':['fixture']}], 'requirements':['x'],
 'left_order':[['a','b']], 'right_order':[['b','c']], 'available_outputs':['a'],
 'phenomenon':{'id':'ph1','type':'fixture','components':[{'id':'n1'}],'interactions':[]},'inputs_map':{},
 'start_id':'n0','goal_id':'n2','max_depth':3,'intermediate_kinds':['fixture'],'domains':['fixture'],'paths':[{'id':'p','nodes':['n0','n1'],'relations':[{'id':'e0'}],'provenance_ids':['src'],'restrictions':[]}],
 'conditions':{'domain':'fixture'},'condition_records':[{'variable':'x','value':1,'unit':'m'}],'required_ids':['n0','missing'],'available_ids':['n0'],'left_path':{},'right_path':{},'constraints':{'a':1},'costs':{'time':1},
 'path':{'id':'p','steps':[{'x':1},{'x':2}],'nodes':['n0','n1'],'relations':[{'id':'e0'}],'provenance_ids':['src'],'restrictions':['none']},'cursor':1,
 'segments':[{'nodes':['n0','n1']},{'nodes':['n1','n2']}],'path_id':'p','target_ids':['n1'],'provenance_ids':['src'],
 'equation':'x**2=4','symbols':['x'],'equations':['x=1'],'expression':'x**2-2','variable':'x','at':1.0,'order':3,'bracket':[0,2],
 'conditions_list':[{'variable':'x','value':1,'unit':'m'}],'variables':{'x':{'unit':'m'}},'boundary_conditions':[],
 'units':['m','cm'],'measurements':[{'id':'q1','value':100,'unit':'cm','uncertainty':1},{'id':'q2','value':2,'unit':'m'}],'source_unit':'cm','target_unit':'m',
 'left_interval':[1,2],'right_interval':[3,4],'left_values':[1,2,3],'right_values':[2,3,4],'operator':'add','values':[1,2,3],'standard_uncertainties':[.1,.1,.1],'derivatives':[1,1,1],'nominal_value':6,'reference':1,'approx_value':0.9,
 'points':[[0,0],[1,1],[2,4]],'points_data':[{'coordinates':[0,0]}],'tolerance':1e-6,'max_iterations':100,'iterates':[1,.5,.1,.01],
 'baseline':1,'perturbations':[{'input_delta':.1,'output_delta':.2}],'observed':[1,2,3],'predicted':[.9,2.1,2.8],'unit':'m','observed_unit':'m','predicted_unit':'m','conditions_match':True,
 'observations':[{'id':'o1','variables':['x'],'unit':'m','conditions':{'site':'a'},'observed_values':{'x':2},'provenance_ids':['src']}], 'variable':'x','domain':'fixture',
 'record_ids':['n0','n1'],'record_id':'n0','records':[{'id':'n0','depends_on':['n1']},{'id':'n1','depends_on':[]}], 'target_id':'n0','replacement':{'label':'updated'},'rationale':'fixture','evidence_ids':['e0'],
 'source_ids':['n0'],'references':[{'id':'n0','version':'current'}],'version':'current','record':{'id':'temporary','temporary':True,'expires_at':'2027-01-01'},'source':{'id':'n0','label':'n0'},'summary':{'id':'s','label':'n0'},'reconstructed':{'id':'n0','label':'n0'},'reference_points':[{'coordinates':[1,2],'reference_system':'A'}],
 'claims':[{'subject':'s','predicate':'p','object_value':1,'provenance_ids':['src']},{'subject':'s','predicate':'p','object_value':1,'provenance_ids':['src2']}], 'levels':[1,2],
 'query':'node','limit':10,'axes':['domain'],'producer':{'outputs':['str','float']},'consumer':{'inputs':['str']},'text':'Alpha is a concept. Beta is related.',
 'records_for_export':['n0','n1'],'kind':'fixture','matrix':[[1,0],[0,1]],'offset':[0,0],'source_reference':'A','target_reference':'B','now':'2026-12-01',
 'fields':['label'],'factor':2,'representations':[{'x':1,'y':2},{'x':1,'y':3}], 'composition':{'steps':[]},'method_id':'m1','result':{'value':1},'result_ids':['n2'],
 'temporal':{'start':0,'end':2,'scale':'year','frame_id':'calendar'},'dependencies':['n1']
}
receipts=[]; errors=[]
for family,key,cap,description in SPECS:
 try:
  result=engine.registry.invoke(cap,ctx,dict(base))
  receipts.append({'family':family,'capability':cap,'status':'EXECUTED','result_type':type(result).__name__,'result_keys':sorted(result) if isinstance(result,dict) else [],'result_status':result.get('status') if isinstance(result,dict) else None})
 except Exception as exc:
  errors.append({'family':family,'capability':cap,'error':type(exc).__name__+': '+str(exc)[:300]})
summary={'version':'V0.35','expected_new':120,'registered_new':len(SPECS),'runtime_total':len(engine.registry.descriptors()),'executed':len(receipts),'errors':errors,'receipts':receipts,'fixture_kind':'synthetic','source_acquisition_performed':False}
(OUT/'UWG_V0.35_SYNTHETIC_RECEIPTS.json').write_text(json.dumps(summary,ensure_ascii=False,indent=2),encoding='utf-8')
engine.close(); print(json.dumps({k:summary[k] for k in ['expected_new','registered_new','runtime_total','executed','errors']},ensure_ascii=False,indent=2))
