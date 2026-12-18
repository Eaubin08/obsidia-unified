import json
from pathlib import Path
from worldgraph.runtime import RuntimeEngine,RuntimeContext
ROOT=Path(__file__).resolve().parents[1]; DB=ROOT/'artifacts/v0.29/uwg_v029_candidate.sqlite3'; OUT=ROOT/'artifacts/v0.29/tree34_civilization_memberships_2026-12-08.json'
engine=RuntimeEngine(str(DB)); ctx=RuntimeContext(engine.store,'v029-tree34-civilizations-20261208')
try:
 job=engine.store.db.execute("select payload from nodes where kind='scientific_acquisition_job' and json_extract(payload,'$.campaign_id')='v029-civilization-entity-claims-20261208'").fetchone()
 if not job: raise RuntimeError('civilization claims campaign missing')
 job=json.loads(job[0]); source_id=job.get('source_id')
 tree_id='uwg.tree34.identity:canonical-documentary:25'
 # Discover the pinned canonical tree by its ID prefix; do not infer alternate registries.
 tree_row=engine.store.db.execute("select id from nodes where kind='taxonomy_tree' and json_extract(payload,'$.tree_id')='25' limit 1").fetchone()
 if not tree_row:
  tree_row=engine.store.db.execute("select id from nodes where kind='taxonomy_tree' and json_extract(payload,'$.tree_id')=25 limit 1").fetchone()
 if not tree_row: raise RuntimeError('canonical Tree34 T25 identity is not present')
 tree_id=tree_row[0]
 claims=[]
 for row, in engine.store.db.execute("select payload from edges where source=? and predicate='SOURCE_INTERPRETS_AS'",(source_id,)):
  edge=json.loads(row); entity=engine.store.get_node(edge.get('object_id'))
  if entity and engine.store.node_kind(entity.get('id'))=='entity':
   qid=entity.get('context',{}).get('external_id','')
   # Filter to named civilizational search identities, excluding referenced QID nodes.
   if entity.get('domain')=='world_history' and entity.get('entity_type')=='wikidata_entity_candidate' and qid and entity.get('label','') not in ('Wikidata entity '+qid,):
    if not any(x['object_id']==entity['id'] for x in claims): claims.append({'object_id':entity['id'],'label':entity.get('label'),'qid':qid})
 out=[]
 for item in claims:
  res=engine.registry.invoke('taxonomy.tree_membership.record',ctx,{'object_id':item['object_id'],'tree_id':'25','justification':'Wikidata search result selected and included in the world-history civilization claim batch; candidate association with the documentary History tree only.','source_ids':[source_id],'membership_context':{'source_title':job.get('title'),'external_id':item['qid'],'candidate_mapping_only':True,'aggregator_assertion_not_historical_validation':True,'intensity':None},'membership_status':'candidate'})
  out.append({**item,'relation_id':res.get('relation_id'),'status':res.get('epistemic_status')})
 report={'tree_id':'25','tree_identity_node_id':tree_id,'candidate_membership_count':len(out),'memberships':out,'intensity_or_weight_assigned':False,'decision_authority':'KX108_ONLY','epistemic_scope':'candidate descriptive mapping; does not certify historical facts'}
 OUT.write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n',encoding='utf-8');print(json.dumps({'count':len(out),'tree_id':'25','result':str(OUT.relative_to(ROOT))},ensure_ascii=True))
finally:engine.close()
