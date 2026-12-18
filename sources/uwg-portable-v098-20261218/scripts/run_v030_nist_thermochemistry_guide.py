from pathlib import Path
import json
from worldgraph.runtime import RuntimeEngine
ROOT=Path(__file__).resolve().parents[1]; BASE=ROOT/'artifacts/v0.30'; DB=BASE/'uwg_v030_candidate.sqlite3'; CAMPAIGN='v030-nist-thermochemistry-guide-20261208'; OUT=BASE/'nist_guide_campaign_v0.30.json'
engine=RuntimeEngine(str(DB))
try:
 host='webbook.nist.gov'; lic='NIST SRD69 guide; contributors and Standard Reference Data copyright apply; source used for equation definitions, selected page only.';terms='https://webbook.nist.gov/chemistry/guide/'
 engine.source_registry.register(host,domains=['chemistry_and_thermochemistry'],requests_per_minute=12,license=lic,terms_url=terms,attribution='NIST Chemistry WebBook',provider='NIST Chemistry WebBook',independence_group='NIST-SRD69-contributors',source_role='secondary');engine.allowed_hosts=engine.source_registry.hosts()
 prior=engine.public_api.scientific_campaign('status',campaign_id=CAMPAIGN);fresh=prior.get('status')=='NOT_FOUND'
 if fresh:
  item={'domain':'chemistry_and_thermochemistry','title':'NIST Chemistry WebBook guide: Shomate equations and thermochemical units','url':'https://webbook.nist.gov/chemistry/guide/','acquisition_compatible':True,'ai_ingestion_restriction':False,'license_status':'identified','redistribution_status':'selected_typed_fields_only','source_policy':{'provider':'NIST Chemistry WebBook','independence_group':'NIST-SRD69-contributors','source_role':'secondary','license':lic,'terms_url':terms,'attribution':'NIST Chemistry WebBook','raw_source_persisted':False}}
  engine.public_api.scientific_campaign('create',campaign_id=CAMPAIGN,items=[item])
 acquisition=engine.public_api.scientific_campaign('run',campaign_id=CAMPAIGN,limit=1,max_characters=160000) if fresh else {'status':'EXISTING_CAMPAIGN_NOT_RERUN'}
 reconciliation=engine.public_api.scientific_campaign('reconcile',campaign_id=CAMPAIGN);status=engine.public_api.scientific_campaign('status',campaign_id=CAMPAIGN);job=status.get('jobs',[{}])[0]
 result={'version':'V0.30','campaign_id':CAMPAIGN,'status':status.get('status'),'job':job,'acquisition':acquisition,'reconciliation':reconciliation,'raw_source_persisted':False,'FREEZE':'HOLD','RELEASE':'HOLD'}
 OUT.write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n',encoding='utf-8');print(json.dumps({'status':result['status'],'source_id':job.get('source_id'),'characters':job.get('characters_processed'),'result':str(OUT.relative_to(ROOT))},ensure_ascii=True))
finally:engine.close()
