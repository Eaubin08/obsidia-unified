from pathlib import Path
from urllib.parse import urlencode
import json,sqlite3
from worldgraph.runtime import RuntimeEngine
ROOT=Path(__file__).resolve().parents[1]; DB=ROOT/'artifacts/v0.29/uwg_v029_candidate.sqlite3'; OUT=ROOT/'artifacts/v0.29/civilization_claims_build_2026-12-08.json'; CAMPAIGN='v029-civilization-entity-claims-20261208'
terms=['ancient egypt','indus valley civilization','maya civilization','inca empire','olmec','shang dynasty','achaemenid empire','mali empire','khmer empire','great zimbabwe','majapahit','mughal empire']
c=sqlite3.connect(DB); ids=[]; selected=[]
for row, in c.execute("select payload from nodes where kind='entity' and json_extract(payload,'$.domain')='world_history'"):
 d=json.loads(row); label=d.get('label','').casefold(); term=next((x for x in terms if label==x),None)
 if term and term not in selected:
  qid=d.get('context',{}).get('external_id','')
  if qid.startswith('Q') and qid[1:].isdigit(): selected.append(term); ids.append(qid)
c.close()
url='https://www.wikidata.org/w/api.php?'+urlencode({'action':'wbgetentities','ids':'|'.join(ids),'props':'labels|descriptions|aliases|claims','languages':'en','format':'json'},safe='|')
policy=('Wikidata structured data CC0; community-edited aggregator assertions remain source-attributed','https://www.wikidata.org/wiki/Wikidata:Licensing')
engine=RuntimeEngine(str(DB))
try:
 engine.source_registry.register('www.wikidata.org',domains=['world_history'],requests_per_minute=12,license=policy[0],terms_url=policy[1],attribution='Wikidata',provider='Wikidata',independence_group='Wikidata-CC0',source_role='secondary'); engine.allowed_hosts=engine.source_registry.hosts()
 status=engine.public_api.scientific_campaign('status',campaign_id=CAMPAIGN)
 is_new=status.get('status')=='NOT_FOUND'
 if is_new:
  item={'domain':'world_history','title':'Wikidata civilization entity claims: '+'; '.join(selected),'url':url,'acquisition_compatible':True,'ai_ingestion_restriction':False,'license_status':'identified','redistribution_status':'selected_typed_assertions_only','source_policy':{'provider':'Wikidata','independence_group':'Wikidata-CC0','source_role':'secondary','license':'CC0 structured data; community-edited aggregator assertions','terms_url':policy[1],'attribution':'Wikidata','raw_source_persisted':False}}
  engine.public_api.scientific_campaign('create',campaign_id=CAMPAIGN,items=[item])
 acquired=engine.public_api.scientific_campaign('run',campaign_id=CAMPAIGN,limit=1,max_characters=120000) if is_new else {'status':'NOT_RERUN_EXISTING_CAMPAIGN','reason':'Existing partial job left untouched.'}
 reconciled=engine.public_api.scientific_campaign('reconcile',campaign_id=CAMPAIGN); final=engine.public_api.scientific_campaign('status',campaign_id=CAMPAIGN)
 job=final.get('jobs',[{}])[0]; sid=job.get('source_id',''); counts={}
 if sid:
  for kind in ['entity','assertion','observation','evidence']:
   counts[kind]=engine.store.db.execute("select count(*) from edges e join nodes n on n.id=e.target where e.source=? and e.predicate='SOURCE_INTERPRETS_AS' and n.kind=?",(sid,kind)).fetchone()[0]
  counts['unique_entities']=len(set(ids))
 out={'campaign_id':CAMPAIGN,'status':final.get('status'),'job':job,'selected_civilizations':selected,'selected_qids':ids,'source_interpreter_counts':counts,'acquisition':acquired,'reconciliation':reconciled,'scope':'Structured claims materialized as source-attributed assertions; descriptions and claims are aggregator records, not independent historical validation.','raw_source_persisted':False,'FREEZE':'HOLD','RELEASE':'HOLD'}
 OUT.write_text(json.dumps(out,ensure_ascii=False,indent=2)+'\n',encoding='utf-8'); print(json.dumps({'status':out['status'],'selected':len(ids),'counts':counts,'output':str(OUT.relative_to(ROOT))},ensure_ascii=True))
finally: engine.close()

