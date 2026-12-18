import pytest
from worldgraph.runtime import RuntimeEngine, RuntimeContext
from worldgraph.universal_representation_v034 import SPECS
from worldgraph.universal_exploitation_v035 import SPECS as SPECS_V035

@pytest.fixture
def runtime():
    engine=RuntimeEngine(':memory:')
    yield engine, RuntimeContext(engine.store,'v034-test')
    engine.close()

def call(runtime,name,payload):
    engine,ctx=runtime
    return engine.registry.invoke(name+'_v034',ctx,payload)

def test_all_v034_capabilities_are_registered(runtime):
    engine,_=runtime
    registered={x['name'] for x in engine.registry.descriptors()}
    assert len(SPECS)==120
    assert all(key+'_v034' in registered for _,key,*_ in SPECS)
    # Preserve the complete V0.34 contract set while later versions extend runtime.
    assert all(key+'_v035' in registered for _,key,_,_ in SPECS_V035)

def test_image_extraction_is_local_and_distinguished_from_supplied(runtime):
    from PIL import Image
    import io
    b=io.BytesIO(); Image.new('RGB',(2,1),(255,0,0)).save(b,format='PNG')
    out=call(runtime,'image.inspect',{'image_bytes':b.getvalue()})
    assert (out['width'],out['height'])==(2,1)
    assert out['extraction'].startswith('Pillow')
    supplied=call(runtime,'image.region.centroid',{'items':[[0,0],[2,2]]})
    assert supplied['source']=='consumer-supplied coordinates'

def test_transform_reconstruction_uses_only_transformed_representation(runtime):
    out=call(runtime,'transform.reconstruct.fields',{'records':[{'id':'x','a':1}],'requested_fields':['a','b']})
    assert out['available_fields']==['a','id']
    assert out['unavailable_fields']==['b']
    assert out['original_snapshot_fallback'] is False

def test_composed_graph_projection_comparison_and_reconstruction(runtime):
    edges=[{'source':'a','target':'b'},{'source':'b','target':'c'}]
    result=call(runtime,'method.compose.execute',{'method_id':'graph-roundtrip','input':edges,'steps':[
        {'capability':'transform.decompose.graph_v034','input_field':'items','output_path':'adjacency','save_as':'projected'},
        {'capability':'transform.reconstruct.graph_v034','input_from':'projected','input_field':'adjacency','output_path':'edges','save_as':'reconstructed'},
        {'capability':'transform.compare_v034','input_from':'reconstructed','input_field':'after','parameters':{'before':edges},'save_as':'comparison'},
        {'capability':'transform.reconstruct.graph_v034','input_from':'projected','input_field':'adjacency','output_path':'edges'}]})
    assert result['status']=='EXECUTED'
    assert len(result['result'])==2
    assert len(result['trace'])==4

def test_observation_trajectory_temporal_projection_composition(runtime):
    obs=[{'id':'o1','time':0,'coordinates':[0,0],'reference_system':'local-grid','unit':'m','time_uncertainty':{'plus_minus':0.1}}, {'id':'o2','time':2,'coordinates':[3,4],'reference_system':'local-grid','unit':'m'}]
    result=call(runtime,'method.compose.execute',{'method_id':'observation-to-time','input':{'items':obs},'steps':[
        {'capability':'sequence.order_v034','parameters':{'time_field':'time'},'output_path':'ordered','save_as':'ordered'},
        {'capability':'motion.state_changes_v034','input_from':'ordered','input_field':'items','save_as':'states'},
        {'capability':'trajectory.measure_v034','input_from':'ordered','input_field':'items','save_as':'trajectory'},
        {'capability':'timeline.trajectory.project_v034','input_from':'ordered','input_field':'items','parameters':{'time_scale':'s','time_reference':'fixture-clock'},'output_path':'records','save_as':'temporal'},
        {'capability':'timeline.project_v034','input_from':'temporal','input_field':'records','parameters':{'bucket_width':1,'time_reference':'fixture-clock'}}]})
    assert result['status']=='EXECUTED'
    assert result['trace'][-1]['status']=='EXECUTED'
    assert result['result']['source_intervals'][0]['uncertainty']=={'plus_minus':0.1}

def test_method_gate_and_result_capitalization_are_executed(runtime):
    engine,ctx=runtime
    original={'values':[1,2,3]}
    result=engine.registry.invoke('method.compose.execute_v034',ctx,{'method_id':'stats-method','input':original,'steps':[
        {'capability':'method.requirements.check_v034','parameters':{'method':{'prerequisites':['values']},'available':{'values':original['values']}},'save_as':'gate'},
        {'capability':'science.statistics.describe_v034','parameters':{'values':[1,2,3]},'requires_result':{'from':'gate','path':'applicable','equals':True}}]})
    assert result['status']=='EXECUTED' and result['result_record_id']
    reused=engine.registry.invoke('method.results.reuse_v034',ctx,{'method_id':'stats-method','input':original})
    assert reused['reused'] is True
    blocked=engine.registry.invoke('method.compose.execute_v034',ctx,{'method_id':'blocked','input':{},'steps':[{'capability':'science.statistics.describe_v034','parameters':{'values':[1]},'requires_result':{'from':'missing','path':'ok','equals':True}}]})
    assert blocked['status']=='RESULT_CONDITION_BLOCKED'

def test_ma_intervals_preserve_uncertainty_and_chronological_orientation(runtime):
    out=call(runtime,'timeline.interval.compare',{'left':{'start':'10','end':'8','scale':'Ma','uncertainty':{'lower':0.5,'upper':1}},'right':{'start':'5','end':'3','scale':'Ma','uncertainty':{'model':'unquantified'}}})
    assert out['relation']=='before'
    assert out['uncertainty']['left']=={'lower':0.5,'upper':1}
    assert out['causality'] is False
    assert call(runtime,'timeline.causal.guard',{'succession':{'a':'older','b':'younger'}})['status']=='REFUSED_INFERENCE'

def test_spatial_reference_is_required_and_web_mercator_is_explicit(runtime):
    d=call(runtime,'space.distance',{'left':{'coordinates':[0,0],'crs':'EPSG:4326','unit':'degrees'},'right':{'coordinates':[1,0],'crs':'EPSG:4326','unit':'degrees'}})
    assert 111000<d['distance']<112000 and d['unit']=='m'
    projected=call(runtime,'space.project.affine',{'points':[{'id':'p','coordinates':[1,0],'crs':'EPSG:4326','unit':'degrees','uncertainty':{'lon':0.1}}],'source_reference':'EPSG:4326','target_reference':'EPSG:3857','projection':'web_mercator'})
    assert projected['records'][0]['uncertainty']=={'lon':0.1}
    with pytest.raises(ValueError):
        call(runtime,'space.contains',{'point':{'coordinates':[0,0],'crs':'EPSG:4326','unit':'degrees'},'bounds':[-1,-1,1,1],'reference_system':'local-grid'})

def test_units_symbolics_and_dimensionally_invalid_cloud_distance(runtime):
    unit=call(runtime,'science.units.compatible',{'left_unit':'meter','right_unit':'centimeter','value':2})
    assert unit['compatible'] and unit['converted_value']==pytest.approx(200)
    expr=call(runtime,'science.symbolic.transform',{'expression':'x**2+2*x+1','symbols':['x'],'operation':'differentiate','variable':'x'})
    assert expr['expression']=='2*x + 2'
    with pytest.raises(ValueError): call(runtime,'science.symbolic.transform',{'expression':"__import__('os')",'symbols':[],'operation':'simplify'})
    with pytest.raises(ValueError):
        call(runtime,'cloud.neighbors',{'axes':[{'id':'x','kind':'numeric','unit':'m'},{'id':'t','kind':'numeric','unit':'s'}],'axis_ids':['x','t'],'metric':'euclidean','point':{'id':'a','x':0,'t':0},'points':[]})

def test_tree34_links_use_persisted_registry_without_weights(runtime):
    engine,ctx=runtime
    ids=[r[0] for r in engine.store.db.execute("SELECT id FROM nodes WHERE kind='taxonomy_tree' LIMIT 3").fetchall()]
    result=engine.registry.invoke('cloud.tree34.link_v034',ctx,{'tree_ids':ids})
    assert result['links']==ids
    assert result['weights_added'] is False
