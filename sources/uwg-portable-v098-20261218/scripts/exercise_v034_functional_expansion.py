import io, json, math, sys
from pathlib import Path
from PIL import Image
from worldgraph.runtime import RuntimeEngine, RuntimeContext
from worldgraph.universal_representation_v034 import SPECS

buf=io.BytesIO(); Image.new('RGB',(3,2),(40,120,200)).save(buf,format='PNG'); PNG=buf.getvalue()
P=[{'id':'p1','coordinates':[0.,0.],'time':0.,'crs':'local-grid','unit':'m','x':0,'y':0,'value':1.0},{'id':'p2','coordinates':[3.,4.],'time':2.,'crs':'local-grid','unit':'m','x':1,'y':1,'value':3.0},{'id':'p3','coordinates':[6.,8.],'time':4.,'crs':'local-grid','unit':'m','x':2,'y':2,'value':5.0}]
R=[{'id':'a','x':0.,'y':0.,'value':1.0,'coordinates':[0.,0.]},{'id':'b','x':2.,'y':1.,'value':3.0,'coordinates':[2.,1.]},{'id':'c','x':4.,'y':2.,'value':5.0,'coordinates':[4.,2.]}]
axes=[{'id':'x','field':'x','kind':'numeric','unit':'m','reference_system':'local-grid'},{'id':'y','field':'y','kind':'numeric','unit':'m','reference_system':'local-grid'},{'id':'value','kind':'numeric','unit':'K'}]

def fixture(key):
    p={'items':R,'records':R,'points':R,'axes':axes,'ids':['a'],'nodes':[{'id':'a','parents':[]},{'id':'b','parents':['a']},{'id':'c','parents':['b','a']}], 'depth':2}
    if key in {'image.inspect','image.color_histogram','image.texture.summary'}: p={'image_bytes':PNG}
    if key=='image.mask.components': p={'mask':[[1,1,0],[0,1,1],[0,0,1]]}
    if key in {'image.region.bounds','image.contour.measure','image.shape.descriptor'}: p={'items':[[0,0],[2,0],[2,2],[0,2]],'closed':True}
    if key=='image.region.area': p={'polygon':[[0,0],[2,0],[2,2],[0,2]]}
    if key=='image.spatial.relate': p={'left':[0,0,2,2],'right':[1,1,3,3]}
    if key=='diagram.components.validate': p={'items':[{'id':'n1'},{'id':'n2'}]}
    if key in {'diagram.connections.build','diagram.components.connected'}: p={'components':[{'id':'n1'},{'id':'n2'},{'id':'n3'}],'items':[{'source':'n1','target':'n2'},{'source':'n2','target':'n3'}]}
    if key=='table.structure.profile': p={'headers':['x','y'],'items':[[1,2],[2,None]]}
    if key=='table.column.statistics': p={'column':'v','items':[{'v':1},{'v':3},{'v':5}]}
    if key=='table.rows.filter': p={'field':'value','operator':'gt','value':2,'items':R}
    if key=='chart.axes.validate': p={'axes':axes[:2]}
    if key=='chart.series.statistics': p={'items':[{'id':'s','y':[1,2,4],'unit':'K'}]}
    if key=='chart.series.align': p={'items':[{'id':'s','x':[0,1,2],'y':[1,2,3]},{'id':'t','x':[1,2,3],'y':[4,5,6]}]}
    if key=='sequence.order': p={'items':[{'id':'a','time':2},{'id':'b','time':1},{'id':'c'}]}
    if key=='sequence.correspond': p={'frames':[[{'id':'a','x':1},{'id':'b'}],[{'id':'a','x':2},{'id':'c'}]]}
    if key in {'trajectory.measure','trajectory.resample','motion.state_changes'}: p={'items':P,'times':[1,3]}
    if key=='rhythm.periods': p={'items':[0,0.5,1.25,2.0],'unit':'s'}
    if key=='modality.link': p={'source_id':'img1','target_id':'obs1','source_modality':'image','target_modality':'observation','provenance':'fixture','uncertainty':0.2}
    if key=='identity.uncertainty': p={'items':[{'id':'x','label':'oak','basis':'consumer'},{'id':'y','label':'maple','basis':'consumer'}]}
    if key=='representation.field.provenance': p={'record':{'a':1,'b':2},'field_origins':{'a':'runtime_extracted'}}
    if key=='transform.select_fields': p={'records':R,'fields':['id','value']}
    if key in {'transform.aggregate','transform.aggregate.spatial','transform.aggregate.temporal'}: p={'records':R,'group_by':[],'value_field':'value','cell_size':2,'bin_width':2,'time_field':'value'}
    if key in {'transform.decompose','transform.decompose.graph'}: p={'records':R,'items':[{'source':'a','target':'b'},{'source':'b','target':'c'}]}
    if key in {'transform.coordinate_affine','transform.orientation.change'}: p={'records':R,'matrix':[[1,0],[0,1]],'offset':[0,0],'origin':[0,0],'angle_radians':0,'reference_system':'local-grid'}
    if key=='transform.scale': p={'records':R,'origin':[0,0],'factor':2}
    if key=='transform.rotate_2d': p={'records':R,'origin':[0,0],'angle':90,'angle_unit':'degree'}
    if key=='transform.granularity.bucket': p={'records':R,'field':'value','edges':[0,2,4,6]}
    if key in {'transform.compare','transform.invariants','transform.loss.assess'}: p={'before':R,'after':[dict(x,value=x['value']+1) for x in R],'fields':['id','x']}
    if key=='transform.reconstruct.fields': p={'records':[{'id':'a','x':1}],'requested_fields':['x','secret']}
    if key=='transform.compose': p={'records':R,'steps':[{'operation':'transform.select_fields_v034','input_field':'records','parameters':{'fields':['id','coordinates']}},{'operation':'transform.scale_v034','input_field':'records','parameters':{'origin':[0,0],'factor':2}}]}
    if key=='transform.project.pca': p={'records':R,'fields':['x','y'],'components':2}
    if key.startswith('scale.'):
        p={'nodes':[{'id':'a','parents':[],'properties':{'v':1}},{'id':'b','parents':['a'],'properties':{'v':1}},{'id':'c','parents':['a','b'],'properties':{'v':1}}], 'ids':['a','b'],'depth':2,'left_ids':['a'],'right_ids':['b','c'],'left_records':R[:1],'right_records':R[1:],'before':R[:1],'after':R[:1],'fields':['id'],'parent_id':'root','target_id':'c'}
    if key=='cloud.axes.declare': p={'axes':axes}
    if key=='cloud.dimension.qualify': p={'axes':axes,'points':R}
    if key=='cloud.coordinates.compatible': p={'axes':axes,'points':[{'axes':axes},{'axes':axes}]}
    if key in {'cloud.project','cloud.normalize'}: p={'axes':axes,'points':R,'axis_ids':['x','y'],'bounds':{'x':[0,4],'y':[0,2]},'method':'minmax'}
    if key in {'cloud.neighbors','cloud.axis.distance'}: p={'axes':axes,'axis_ids':['x','y'],'metric':'euclidean','point':R[0],'left':R[0],'right':R[-1],'limit':5}
    if key=='cloud.differences': p={'left':R[:2],'right':[dict(R[0],value=2),dict(R[1],value=4)]}
    if key=='cloud.profiles.compare': p={'axis_ids':['value'],'left':R[:2],'right':R[1:]}
    if key=='cloud.density.grid': p={'axis_ids':['x','y'],'cell_widths':[2,2],'points':R}
    if key=='cloud.cluster.radius': p={'axis_ids':['x','y'],'axes':axes,'metric':'euclidean','radius':2.3,'points':R}
    if key=='cloud.outliers.iqr': p={'axis_id':'value','axes':axes,'points':R+[{'id':'z','value':100}]}
    if key=='cloud.compare': p={'left_axes':axes,'right_axes':axes,'left':R[:2],'right':R[1:]}
    if key=='cloud.coordinates.transform': p={'axes':axes,'axis_transforms':{'x':{'source_unit':'m','factor':100,'target_unit':'cm'}},'points':R}
    if key=='cloud.memberships': p={'points':[{'id':'a','memberships':['tree1','tree2']}]}
    if key=='cloud.projections.relate': p={'left':[{'id':'a'},{'id':'b'}],'right':[{'id':'b'},{'id':'c'}]}
    if key=='cloud.tree34.link': p={'tree_ids':['t1','t2'],'known_tree_ids':['t1'],'categories':['natural']}
    if key=='cloud.dimensions15.link': p={'dimensions':[{'dimension_index':1},{'dimension_index':16}]}
    if key.startswith('timeline.'):
        p={'records':[{'id':'a','interval':{'start':0,'end':10},'date':1,'parent_id':'p','valid_time':{'start':0,'end':10}},{'id':'b','interval':{'start':5,'end':15},'date':2,'parent_id':'a','valid_time':{'start':5,'end':15}}], 'left':{'start':0,'end':10},'right':{'start':5,'end':15},'interval':{'start':3,'end':8},'event_interval':{'start':4,'end':6},'time_reference':'unix_s','bucket_width':5,'coarse':[],'fine':[],'coarse_interval':{'start':0,'end':10},'fine_interval':{'start':2,'end':4},'record_ids':[],'time':6,'succession':{'earlier':'a','later':'b'}}
    if key=='timeline.observation.roles': p={'record':{'phenomenon_time':'t0','observation_time':'t1','record_time':'t2','acquisition_time':'t3','valid_time':'t0'}}
    if key=='timeline.causal.guard': p={'succession':{'a':1,'b':2}}
    if key in {'timeline.state.reconstruct','timeline.entity.evolution','timeline.concept.evolution','timeline.knowledge.evolution','timeline.navigate'}: p={'records':R,'record_ids':[],'time':'1970-01-01T00:00:06+00:00'}
    if key=='space.coordinate.validate': p={'points':P}
    if key=='space.distance' or key=='space.orientation': p={'left':P[0],'right':P[1]}
    if key=='space.extent': p={'points':P}
    if key=='space.contains': p={'point':P[1],'bounds':[0,0,4,5],'reference_system':'local-grid'}
    if key=='space.intersection': p={'left':[0,0,4,4],'right':[2,2,6,6],'left_reference':'local-grid','right_reference':'local-grid'}
    if key=='space.neighbors': p={'center':P[0],'points':P,'radius':6}
    if key=='space.aggregate': p={'points':P,'cell_size':3}
    if key=='space.project.affine': p={'points':P,'matrix':[[1,0],[0,1]],'offset':[1,1],'source_reference':'local-grid','target_reference':'local-grid2'}
    if key=='space.spacetime.relate': p={'left':P[0],'right':P[1],'left_time':{'start':0,'end':2},'right_time':{'start':1,'end':3},'time_reference':'unix_s'}
    if key=='space.territories.compare': p={'left_bounds':[0,0,4,4],'right_bounds':[2,2,6,6],'left_reference':'local-grid','right_reference':'local-grid'}
    if key=='space.evolution': p={'before':R[:1],'after':R[1:2]}
    if key=='method.requirements.check': p={'method':{'prerequisites':['x'],'instruments':['i']},'available':{'x':1},'available_instruments':['i']}
    if key=='method.compatibility.compare': p={'left':{'outputs':['number'],'domain':'math'},'right':{'inputs':['number'],'domain':'math'}}
    if key=='method.dependencies.order': p={'methods':[{'id':'a'},{'id':'b','depends_on':['a']},{'id':'c','depends_on':['b']}]}
    if key=='method.compose.execute': p={'method_id':'fixture-compose','input':{'records':R},'steps':[{'capability':'transform.select_fields_v034','parameters':{'fields':['id','value']}}]}
    if key=='method.results.reuse': p={'method_id':'fixture-compose','input':{'records':R}}
    if key=='science.units.compatible': p={'left_unit':'meter','right_unit':'centimeter','value':1}
    if key=='science.interval.calculate': p={'left':[1,2],'right':[3,4],'operator':'mul'}
    if key=='science.statistics.describe': p={'values':[1,2,3,4],'unit':'m'}
    if key=='science.interpolate.linear': p={'observations':[[0,0],[2,4]],'x':1}
    if key in {'science.models.compare','science.residuals.analyze'}: p={'observed':[1,2,3],'predicted':[1.1,1.8,3.2],'unit':'m'}
    if key=='science.sensitivity.finite_difference': p={'evaluations':[{'x':0,'output':0},{'x':1,'output':2},{'x':2,'output':4}], 'parameter':'x','step':1,'at':1}
    if key=='science.symbolic.transform': p={'expression':'x**2 + 2*x + 1','symbols':['x'],'operation':'differentiate','variable':'x'}
    return p

engine=RuntimeEngine(':memory:')
ctx=RuntimeContext(engine.store,'v034-synthetic')
registered={d['name'] for d in engine.registry.descriptors()}
errors=[]; receipts=[]
for family,key,suffix,description,inputs,outputs in SPECS:
    name=key+'_v034'
    try:
        result=engine.registry.invoke(name,ctx,fixture(key))
        receipts.append({'family':family,'capability':name,'status':'EXECUTED','result_type':type(result).__name__,'result_keys':sorted(result) if isinstance(result,dict) else None})
    except Exception as e:
        errors.append({'capability':name,'error':type(e).__name__+': '+str(e)})
        receipts.append({'family':family,'capability':name,'status':'TESTED_FAIL','error':type(e).__name__+': '+str(e)})
print(json.dumps({'registry_total':len(registered),'expected_new':len(SPECS),'registered_new':sum(k+'_v034' in registered for _,k,*_ in SPECS),'executed':sum(r['status']=='EXECUTED' for r in receipts),'errors':errors},indent=2))
Path('artifacts/v0.34/UWG_V0.34_SYNTHETIC_RECEIPTS.json').write_text(json.dumps({'version':'V0.34','registry_total':len(registered),'receipts':receipts,'errors':errors,'synthetic_fixture_only':True},ensure_ascii=False,indent=2),encoding='utf-8')
engine.close()
