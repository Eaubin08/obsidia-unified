from pathlib import Path
from urllib.parse import urlencode
import json,sqlite3
from worldgraph.runtime import RuntimeEngine
ROOT=Path(__file__).resolve().parents[1]; BASE=ROOT/'artifacts/v0.30'; DB=BASE/'uwg_v030_candidate.sqlite3'
CAMPAIGN='v030-nist-reconciliation-and-civilization-claims-20261208'; OUT=BASE/'followup_campaign_v0.30.json'
terms=['Hittite Empire','Phoenicia','Carthage','Han dynasty','Maurya Empire','Gupta Empire','Aztec Empire','Mississippian culture','Aksumite Empire','Srivijaya','Songhai Empire','Ottoman Empire']
con=sqlite3.connect(DB); selected=[]
for raw, in con.execute("select payload from nodes where kind='entity' and json_extract(payload,'$.domain')='world_history'"):
 d=json.loads(raw); label=str(d.get('label','')).casefold(); term=next((x for x in terms if label==x.casefold()),None)
 qid=str(d.get('context',{}).get('external_id',''))
 if term and qid.startswith('Q') and qid[1:].isdigit() and term not in selected: selected.append((term,qid))
con.close(); ids=[q for _,q in selected[:30]]
if ids:
 wikidata_url='https://www.wikidata.org/w/api.php?'+urlencode({'action':'wbgetentities','ids':'|'.join(ids),'props':'labels|descriptions|aliases|claims','languages':'en','format':'json'},safe='|')
else: wikidata_url=''
policies={
 'www.wikidata.org':('Wikidata structured data CC0; community-edited source assertions remain attributed and unvalidated','https://www.wikidata.org/wiki/Wikidata:Licensing','Wikidata','Wikidata-CC0'),
 'www.nist.gov':('NIST informational page; preserve source attribution and version caveat','https://www.nist.gov/disclaimer','National Institute of Standards and Technology','NIST-SI'),
 'physics.nist.gov':('NIST CODATA reference data; preserve current table attribution and release metadata','https://physics.nist.gov/cuu/Constants/','NIST CODATA','NIST-CODATA')}
items=[
 {'domain':'physics_and_metrology','title':'NIST SI unit conversion guidance retry','url':'https://www.nist.gov/pml/owm/metric-si/unit-conversion','host':'www.nist.gov','provider':'National Institute of Standards and Technology','group':'NIST-SI','license':'NIST informational page; retain attribution and current-source caveats','terms':'https://www.nist.gov/disclaimer'},
 {'domain':'physics_and_metrology','title':'NIST Fundamental Physical Constants ASCII table retry','url':'https://physics.nist.gov/cuu/Constants/Table/allascii.txt','host':'physics.nist.gov','provider':'NIST CODATA','group':'NIST-CODATA','license':'NIST CODATA table; attribution and release metadata retained','terms':'https://physics.nist.gov/cuu/Constants/'},
]
if wikidata_url: items.append({'domain':'world_history','title':'Wikidata claims for selected V0.30 civilization entities','url':wikidata_url,'host':'www.wikidata.org','provider':'Wikidata','group':'Wikidata-CC0','license':'Wikidata structured data CC0; aggregator assertions','terms':'https://www.wikidata.org/wiki/Wikidata:Licensing'})
engine=RuntimeEngine(str(DB))
try:
 for host,(lic,terms_url,provider,group) in policies.items(): engine.source_registry.register(host,domains=['world_history','physics_and_metrology'],requests_per_minute=12,license=lic,terms_url=terms_url,attribution=provider,provider=provider,independence_group=group,source_role='secondary')
 engine.allowed_hosts=engine.source_registry.hosts(); prior=engine.public_api.scientific_campaign('status',campaign_id=CAMPAIGN); fresh=prior.get('status')=='NOT_FOUND'
 if fresh:
  engine.public_api.scientific_campaign('create',campaign_id=CAMPAIGN,items=[{'domain':x['domain'],'title':x['title'],'url':x['url'],'acquisition_compatible':True,'ai_ingestion_restriction':False,'license_status':'identified','redistribution_status':'selected_typed_fields_only','source_policy':{'provider':x['provider'],'independence_group':x['group'],'source_role':'secondary','license':x['license'],'terms_url':x['terms'],'attribution':x['provider'],'raw_source_persisted':False}} for x in items])
 acquisition=engine.public_api.scientific_campaign('run',campaign_id=CAMPAIGN,limit=10,max_characters=160000) if fresh else {'status':'EXISTING_CAMPAIGN_NOT_RERUN'}
 reconciliation=engine.public_api.scientific_campaign('reconcile',campaign_id=CAMPAIGN); status=engine.public_api.scientific_campaign('status',campaign_id=CAMPAIGN)
 jobs=[]
 for job in status.get('jobs',[]):
  sid=job.get('source_id') or ''; interp=engine.store.db.execute("select payload from nodes where kind='source_interpretation' and json_extract(payload,'$.source_id')=?",(sid,)).fetchone() if sid else None
  jobs.append({k:job.get(k) for k in ('id','title','domain','status','source_id','response_status','error','characters_processed','limitations')}|{'interpretation':json.loads(interp[0]).get('counts',{}) if interp else {}})
 out={'version':'V0.30','campaign_id':CAMPAIGN,'status':status.get('status'),'status_counts':status.get('status_counts',{}),'selected_civilizations':selected,'selected_qids':ids,'acquisition':acquisition,'reconciliation':reconciliation,'jobs':jobs,'raw_source_persisted':False,'truth_promoted':False,'FREEZE':'HOLD','RELEASE':'HOLD'}
 OUT.write_text(json.dumps(out,ensure_ascii=False,indent=2)+'\n',encoding='utf-8');print(json.dumps({'status':out['status'],'selected':len(ids),'jobs':len(jobs),'counts':out['status_counts'],'file':str(OUT.relative_to(ROOT))},ensure_ascii=True))
finally: engine.close()
