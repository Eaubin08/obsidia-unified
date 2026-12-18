from pathlib import Path
import json
from worldgraph.runtime import RuntimeEngine
ROOT=Path(__file__).resolve().parents[1]; BASE=ROOT/'artifacts/v0.30'; DB=BASE/'uwg_v030_candidate.sqlite3'
report=json.loads((BASE/'followup_campaign_v0.30.json').read_text(encoding='utf-8'))
job=next(x for x in report['jobs'] if 'Wikidata claims' in x.get('title',''))
engine=RuntimeEngine(str(DB))
try:
 engine.source_registry.register('www.wikidata.org',domains=['world_history'],requests_per_minute=12,license='Wikidata structured data CC0; community-edited source assertions remain attributed and unvalidated',terms_url='https://www.wikidata.org/wiki/Wikidata:Licensing',attribution='Wikidata',provider='Wikidata',independence_group='Wikidata-CC0',source_role='secondary');engine.allowed_hosts=engine.source_registry.hosts()
 acquisition=engine.public_api.scientific_campaign('run',campaign_id=report['campaign_id'],job_ids=[job['id']],limit=1,max_characters=160000)
 reconcile=engine.public_api.scientific_campaign('reconcile',campaign_id=report['campaign_id']);status=engine.public_api.scientific_campaign('status',campaign_id=report['campaign_id'])
 current=next(x for x in status.get('jobs',[]) if x.get('id')==job['id']); sid=current.get('source_id') or ''
 interp=engine.store.db.execute("select payload from nodes where kind='source_interpretation' and json_extract(payload,'$.source_id')=?",(sid,)).fetchone() if sid else None
 counts={}
 if sid:
  for kind in ['entity','assertion','observation','evidence','origin']:
   counts[kind]=engine.store.db.execute("select count(*) from edges e join nodes n on n.id=e.target where e.source=? and e.predicate='SOURCE_INTERPRETS_AS' and n.kind=?",(sid,kind)).fetchone()[0]
 result={'campaign_id':report['campaign_id'],'job':current,'acquisition':acquisition,'reconciliation':reconcile,'source_interpretation':json.loads(interp[0]) if interp else None,'typed_records_by_kind':counts,'raw_source_persisted':False,'self_relations_omitted_but_assertions_preserved':True}
 out=BASE/'wikidata_claim_retry_v0.30.json';out.write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
 print(json.dumps({'status':current.get('status'),'source_id':sid,'interpretation_counts':(json.loads(interp[0]).get('counts') if interp else {}),'typed_records':counts,'report':str(out.relative_to(ROOT))},ensure_ascii=True))
finally:engine.close()
