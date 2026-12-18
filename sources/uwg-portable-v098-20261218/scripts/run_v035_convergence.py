import json
from pathlib import Path
from worldgraph.runtime import RuntimeEngine, RuntimeContext

OUT=Path('artifacts/v0.35'); DB=OUT/'uwg_v035_candidate.sqlite3'
engine=RuntimeEngine(DB); ctx=RuntimeContext(engine.store,'v035-convergence')
def call(name,p): return engine.registry.invoke(name,ctx,p)
def execute_chain(cid,fixture_kind,steps,limits=None):
    trace=[]; values={}; failed=False
    for label,cap,payload in steps:
        try:
            result=call(cap,payload); values[label]=result
            trace.append({'label':label,'capability':cap,'status':'EXECUTED','result_keys':sorted(result) if isinstance(result,dict) else [],'result_status':result.get('status') if isinstance(result,dict) else None})
        except Exception as exc:
            trace.append({'label':label,'capability':cap,'status':'TESTED_FAIL','error':type(exc).__name__+': '+str(exc)[:240]}); failed=True; break
    row={'chain_id':cid,'fixture_kind':fixture_kind,'status':'TESTED_FAIL' if failed else 'EXECUTED','steps':trace,'step_count':len(trace),'limits':limits or []}
    row['receipt']=engine.store.put_node({'id':f'v035-chain-{cid}','chain_id':cid,'status':row['status'],'fixture_kind':fixture_kind,'trace':trace,'limits':row['limits']},'functional_composition_v035')
    return row

# Real records selected from the inherited graph. The records remain labeled by their persisted epistemic status.
source=next(iter(engine.store.list_nodes('source',1)),{})
knowledge=next(iter(engine.store.list_nodes('knowledge',1)),{})
neighbors=engine.store.search_relations(participants=[source.get('id','')],limit=3) if source else []
neighbor=(neighbors[0].get('object_id') if neighbors and neighbors[0].get('subject_id')==source.get('id') else neighbors[0].get('subject_id') if neighbors else None)
chain_a=execute_chain('A_knowledge_need_path_source_knowledge_representation_capitalization','persisted_with_path_fixture_steps',[
 ('need_search','api.search.unified_v035',{'query':knowledge.get('label','evolution'),'limit':5}),
 ('path','path.direct.search_v035',{'start_id':source.get('id'),'goal_id':neighbor,'max_depth':1}),
 ('source','memory.persisted.retrieve_v035',{'record_id':source.get('id')}),
 ('knowledge','memory.persisted.retrieve_v035',{'record_id':knowledge.get('id')}),
 ('representation','api.representation.export_v035',{'record_id':knowledge.get('id')}),
 ('capitalized_reference','memory.reference.create_v035',{'record_id':knowledge.get('id'),'version':'current'}),
 ('associated_path','path.knowledge.associate_v035',{'path_id':source.get('id'),'target_ids':[knowledge.get('id')],'provenance_ids':source.get('provenance_ids',[])})],['Search and retrieval use persisted records; a discovered path does not grant remote access.'])

method=next(iter(engine.store.list_nodes('method',1)),{})
chain_b=execute_chain('B_concept_method_conditions_operation_result_confrontation','synthetic-operation_with_persisted-method-contract',[
 ('method_contract','method.procedure.decompose_v035',{'method':method}),
 ('conditions','method.conditions.assess_v035',{'method':{'conditions':[{'path':'domain','equals':'fixture'}],'domain':'fixture'},'available':{'domain':'fixture'}}),
 ('operation','method.compose.execute_v034',{'method_id':'v035-chain-B-gated-method','input':{'values':[1,2,3]},'steps':[{'capability':'method.requirements.check_v034','parameters':{'method':{'prerequisites':['values']},'available':{'values':[1,2,3]}},'save_as':'gate'},{'capability':'science.statistics.describe_v034','parameters':{'values':[1,2,3]},'requires_result':{'from':'gate','path':'applicable','equals':True}}]}),
 ('result_confrontation','revision.models.compare_v035',{'left':{'result':{'mean_difference':-1},'unit':'m'},'right':{'result':{'mean_difference':-1},'unit':'m'}}),
 ('experience','method.experience.record_v035',{'method_id':method.get('id'),'inputs':{'fixture':'synthetic'},'result':{'computed':True},'conditions':{'domain':'fixture'},'provenance_ids':method.get('provenance_ids',[])})],['The scientific operation uses synthetic measurements; the method record comes from the inherited candidate.'])

observations=call('science.observations.search_v035',{'limit':754})
obs_rows=observations.get('observations',[])
chain_c=execute_chain('C_observation_state_model_calculation_comparison_residual','synthetic_chain_plus_persisted-observation-query',[
 ('persisted_observations','science.observations.compatible_v035',{'observations':obs_rows,'variables':[]}),
 ('state','method.procedure.replay_v035',{'values_map':{'x':2},'steps':[{'capability':'science.calculation.record_v035','bindings':{},'save_as':'state_receipt'}]}),
 ('model_domain','science.domain.check_v035',{'expression':'k*x','symbols':['k','x'],'conditions':['synthetic model only']}),
 ('calculation','science.solve.bisect_v035',{'expression':'x**2-2','symbols':['x'],'variable':'x','bracket':[1,2],'tolerance':1e-8}),
 ('comparison','science.residuals.compare_v035',{'observed':[1,2,3],'predicted':[.9,2.1,2.8],'unit':'fixture-unit','conditions_match':True}),
 ('residual','science.error.estimate_v035',{'reference':1,'approximation':.9,'unit':'fixture-unit'})],['Inherited observation records are searched as stored; the numerical model/calculation steps use explicit synthetic fixtures and do not validate those observations.'])

hierarchy=[{'id':'world','parents':[]},{'id':'water-cycle','parents':['world']},{'id':'evaporation','parents':['water-cycle']},{'id':'vapor-pressure','parents':['evaporation']}]
chain_d=execute_chain('D_knowledge_fractal_projection_granularity_reconstruction','synthetic-hierarchy_and-representation',[
 ('expand','scale.children_v034',{'nodes':hierarchy,'ids':['world'],'depth':3}),
 ('navigate','cross.fractal.navigate_v035',{'parents':{'water-cycle':['world'],'evaporation':['water-cycle'],'vapor-pressure':['evaporation']},'node_id':'water-cycle','direction':'children'}),
 ('project','cloud.dimension.qualify_v034',{'points':[{'id':'water-cycle','domain':'hydrology','period':1},{'id':'evaporation','domain':'hydrology','period':2}],'axes':[{'id':'domain','kind':'categorical','field':'domain'},{'id':'period','kind':'numeric','field':'period','unit':'year'}]}),
 ('granularity','transform.select_fields_v034',{'records':hierarchy,'fields':['id','parents']}),
 ('reconstruct','transform.reconstruct.fields_v034',{'records':[{'id':x['id'],'parents':x['parents']} for x in hierarchy],'requested_fields':['id','parents']})],['The hierarchy and projection use a synthetic domain fixture; no scientific fractality is asserted.'])

events=engine.store.list_nodes('world_event',500); periods=engine.store.list_nodes('world_period',500)
matching=None
for ev in events:
    t=ev.get('temporal') or {}
    if t.get('start') is None or t.get('end') is None:continue
    for per in periods:
        q=per.get('temporal') or {}
        try: overlap=max(float(t['start']),float(q['start']))<=min(float(t['end']),float(q['end']))
        except (KeyError,TypeError,ValueError):overlap=False
        if overlap and t.get('scale')==q.get('scale') and t.get('frame_id')==q.get('frame_id'):
            matching=(ev,per);break
    if matching:break
ev,per=matching if matching else ({}, {})
regions=engine.store.list_nodes('geographic_region',10)
trees=[r[0] for r in engine.store.db.execute("SELECT id FROM nodes WHERE kind='taxonomy_tree' ORDER BY rowid LIMIT 34")]
chain_e=execute_chain('E_event_period_territory_concepts_relations_tree34','persisted-event-period-tree-registry_plus-synthetic-spatial-fixture',[
 ('event','memory.persisted.retrieve_v035',{'record_id':ev.get('id')}),
 ('period','timeline.period.members_v034',{'records':[per] if per else [],'event_interval':ev.get('temporal',{})}),
 ('territory','space.territories.compare_v034',{'territories':[{'bounds':[0,0,1,1],'reference_system':'synthetic-grid'},{'bounds':[.5,.5,2,2],'reference_system':'synthetic-grid'}],'left_reference':'synthetic-grid','right_reference':'synthetic-grid'}),
 ('concepts','api.search.unified_v035',{'query':ev.get('label','writing'),'limit':5}),
 ('relations','api.relations.consult_v035',{'record_ids':[ev.get('id')] if ev else []}),
 ('tree_registry','cloud.tree34.link_v034',{'tree_ids':trees[:1]})],['No inherited event-to-territory geometry or justified Tree34 membership was asserted; territory comparison is a separate synthetic fixture, and Tree34 step consults an identity only.'])

assertions=engine.store.list_nodes('assertion',5)
a=assertions[0] if assertions else {}; b=assertions[1] if len(assertions)>1 else {}
chain_f=execute_chain('F_contradiction_dependencies_revision_impact_plan','persisted-assertions_plus-unapplied-revision-candidate',[
 ('classification','revision.contradictions.classify_v035',{'left':a,'right':b}),
 ('dependencies','revision.dependencies.trace_v035',{'record_ids':[a.get('id','')],'records':[{'id':'a','depends_on':['b']},{'id':'b','depends_on':[]}]}),
 ('revision','revision.candidate.propose_v035',{'target_id':a.get('id'),'replacement':{'candidate_value':'unresolved'},'rationale':'V0.35 candidate only','evidence_ids':a.get('evidence_ids',[])}),
 ('impact','revision.impact.identify_v035',{'target_id':a.get('id'),'depth':2}),
 ('rebuild_plan','revision.representations.rebuild_plan_v035',{'target_id':a.get('id'),'depth':1})],['Revision remains unapplied; impacts are graph reachability candidates, not an automatic rewrite.'])

query=knowledge.get('label','universal world graph')
search=call('api.search.unified_v035',{'query':query,'limit':5}); ids=[r.get('id') for r in search.get('results',[]) if r.get('id')][:5]
if not ids and knowledge.get('id'):ids=[knowledge['id']]
chain_g=execute_chain('G_patrimony_search_subgraph_export_consumer_interface','persisted-candidate',[
 ('search','api.search.unified_v035',{'query':query,'limit':5}),
 ('subgraph','api.subgraph.export_v035',{'record_ids':ids}),
 ('representation','api.representation.export_v035',{'record_id':ids[0] if ids else None}),
 ('capability_contracts','api.capabilities.discover_v035',{'query':'memory.subgraph','family':'memory'}),
 ('consumer_contract','api.contracts.compatible_v035',{'producer':{'outputs':['str','list']},'consumer':{'inputs':['str']}})],['The exported subgraph is bounded and contains only persisted records; consumer contract checks compare declared descriptor strings.'])

chains=[chain_a,chain_b,chain_c,chain_d,chain_e,chain_f,chain_g]
for row in chains:
    receipt=engine.store.get_node(row['receipt']); row['receipt_persisted_before_close']=receipt is not None
engine.close()
# Second runtime proves the composition receipts can be reused after process-level re-open.
reopened=RuntimeEngine(DB); ctx2=RuntimeContext(reopened.store,'v035-reopen'); replay=[]
for row in chains:
    got=reopened.store.get_node(row['receipt']); replay.append({'id':row['chain_id'],'found_after_reopen':got is not None,'status':got.get('status') if got else None})
reopened.close()
counts={}
import sqlite3
c=sqlite3.connect(DB); counts=dict(c.execute('select kind,count(*) from nodes where kind in ("observation","PointCloudRecord","FractalStructure","world_event","world_period","taxonomy_tree","functional_composition_v035","revision_candidate_v035","method_experience_v035") group by kind')); c.close()
payload={'version':'V0.35','synthetic_compositions':chains,'process_reopen_reuse':replay,'persisted_kind_counts_after':counts,'persisted_data_exercise':{'observation_records_searched':observations.get('searched_count',0),'observation_records_returned':len(obs_rows),'events':len(events),'periods':len(periods),'geographic_region_records':len(regions),'regions_with_geometry':sum(bool(x.get('geometry') or x.get('bounds') or x.get('coordinates')) for x in regions),'tree34_ids':len(trees),'matched_event_period':{'event_id':ev.get('id'),'period_id':per.get('id')} if matching else None},'claims_limited_to_executed_paths':True}
(OUT/'UWG_V0.35_CONVERGENCE_RECEIPTS.json').write_text(json.dumps(payload,ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps({'chains':[(x['chain_id'],x['status'],x['step_count']) for x in chains],'reopen':replay,'persisted':payload['persisted_data_exercise'],'kind_counts':counts},ensure_ascii=False,indent=2))
