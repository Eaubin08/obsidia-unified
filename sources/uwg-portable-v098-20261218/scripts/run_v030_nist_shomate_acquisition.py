from pathlib import Path
from urllib.parse import urlencode
import json
from worldgraph.runtime import RuntimeEngine
ROOT=Path(__file__).resolve().parents[1]; BASE=ROOT/'artifacts/v0.30'; DB=BASE/'uwg_v030_candidate.sqlite3'; CAMPAIGN='v030-nist-shomate-thermochemistry-20261208'; OUT=BASE/'nist_thermochemistry_campaign_v0.30.json'
POLICY=('NIST SRD69 thermochemical tables; contributor copyright applies; selected species pages only, preserve attribution/conditions, no bulk redistribution','https://webbook.nist.gov/chemistry/guide/','NIST Chemistry WebBook','NIST-SRD69-contributors')
species=[('water','C7732185'),('carbon dioxide','C124389'),('methane','C74828'),('ethanol','C64175')]
items=[]
for label,cas in species:
 url='https://webbook.nist.gov/cgi/cbook.cgi?'+urlencode({'ID':cas,'Table':'on','Type':'JANAFG','Units':'SI'})
 items.append({'domain':'chemistry_and_thermochemistry','title':f'NIST Shomate thermochemistry table: {label}','url':url,'acquisition_compatible':True,'ai_ingestion_restriction':False,'license_status':'identified','redistribution_status':'selected_typed_fields_only','source_policy':{'provider':POLICY[2],'independence_group':POLICY[3],'source_role':'secondary','license':POLICY[0],'terms_url':POLICY[1],'attribution':POLICY[2],'raw_source_persisted':False}})
engine=RuntimeEngine(str(DB))
try:
 engine.source_registry.register('webbook.nist.gov',domains=['chemistry_and_thermochemistry'],requests_per_minute=12,license=POLICY[0],terms_url=POLICY[1],attribution=POLICY[2],provider=POLICY[2],independence_group=POLICY[3],source_role='secondary');engine.allowed_hosts=engine.source_registry.hosts()
 prior=engine.public_api.scientific_campaign('status',campaign_id=CAMPAIGN); fresh=prior.get('status')=='NOT_FOUND'
 if fresh: engine.public_api.scientific_campaign('create',campaign_id=CAMPAIGN,items=items)
 acquisition=engine.public_api.scientific_campaign('run',campaign_id=CAMPAIGN,limit=10,max_characters=160000) if fresh else {'status':'EXISTING_CAMPAIGN_NOT_RERUN'}
 reconciliation=engine.public_api.scientific_campaign('reconcile',campaign_id=CAMPAIGN); status=engine.public_api.scientific_campaign('status',campaign_id=CAMPAIGN)
 jobs=[]
 for job in status.get('jobs',[]):
  sid=job.get('source_id') or ''; props=engine.store.db.execute("select count(*) from nodes where kind='semantic_proposition' and json_extract(payload,'$.source_id')=?",(sid,)).fetchone()[0] if sid else 0
  summaries=engine.store.db.execute("select count(*) from nodes n join edges e on e.target=n.id where e.source=? and e.predicate='SOURCE_FOR' and n.kind='knowledge_summary'",(sid,)).fetchone()[0] if sid else 0
  jobs.append({k:job.get(k) for k in ['id','title','domain','status','source_id','response_status','error','characters_processed','characters_available']}|{'g1_propositions':props,'native_summaries':summaries,'raw_source_persisted':False})
 out={'version':'V0.30','campaign_id':CAMPAIGN,'status':status.get('status'),'status_counts':status.get('status_counts',{}),'jobs':jobs,'acquisition':acquisition,'reconciliation':reconciliation,'raw_source_persisted':False,'source_copyright_respected':True,'FREEZE':'HOLD','RELEASE':'HOLD'}
 OUT.write_text(json.dumps(out,ensure_ascii=False,indent=2)+'\n',encoding='utf-8');print(json.dumps({'status':out['status'],'jobs':len(jobs),'statuses':out['status_counts'],'propositions':sum(j['g1_propositions'] for j in jobs),'result':str(OUT.relative_to(ROOT))},ensure_ascii=True))
finally:engine.close()
