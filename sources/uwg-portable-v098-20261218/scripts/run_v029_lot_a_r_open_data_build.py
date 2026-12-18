from pathlib import Path
from urllib.parse import urlencode
import json
from worldgraph.runtime import RuntimeEngine

ROOT=Path(__file__).resolve().parents[1]
DB=ROOT/'artifacts/v0.29/uwg_v029_candidate.sqlite3'
OUT=ROOT/'artifacts/v0.29/lot_a_r_open_data_build_2026-12-08.json'
CAMPAIGN='v029-lot-a-r-open-data-20261208'

sources=[]
def add(domain,title,base,params,host,provider,group,terms,license):
    url=base+'?'+urlencode(params,safe='|,')
    sources.append({'domain':domain,'title':title,'url':url,'host':host,'provider':provider,'group':group,'terms':terms,'license':license})

# Global human history: cross-regional search candidates are explicitly kept as aggregator candidates.
for term in ['Sumerian civilization','ancient Egypt','Indus Valley Civilisation','Maya civilization','Inca Empire','Olmec','Shang dynasty','Achaemenid Empire','Mali Empire','Khmer Empire','Great Zimbabwe','Majapahit','Mughal Empire','Polynesian expansion']:
    add('world_history',f'Wikidata civilization search: {term}','https://www.wikidata.org/w/api.php',
        {'action':'wbsearchentities','search':term,'language':'en','uselang':'en','type':'item','limit':'10','format':'json'},
        'www.wikidata.org','Wikidata','Wikidata-CC0','https://www.wikidata.org/wiki/Wikidata:Licensing','CC0 structured data; community-edited aggregator assertions')
# Evolutionary taxonomy across major life groups; GBIF match is taxonomy, not occurrence evidence.
for name in ['Homo sapiens','Pan troglodytes','Canis lupus','Equus ferus','Oryza sativa','Quercus robur','Drosophila melanogaster','Escherichia coli']:
    add('evolution_and_biodiversity',f'GBIF taxonomic match: {name}','https://api.gbif.org/v1/species/match',
        {'name':name,'verbose':'true'},'api.gbif.org','GBIF','GBIF-publisher-licenses','https://www.gbif.org/terms','Publisher-specific licenses apply; preserve dataset identifiers and treat as match candidates')
# Paleobiology Database JSON API; keep returned datainfo and selected fields only.
for name in ['Homo','Canis','Quercus']:
    add('paleontology_and_evolution',f'PBDB fossil occurrences: {name}','https://paleobiodb.org/data1.2/occs/list.json',
        {'base_name':name,'show':'taxon,loc,strat,ref','limit':'80','datainfo':'','vocab':'pbdb'},
        'paleobiodb.org','Paleobiology Database','PBDB-record-attribution','https://paleobiodb.org/data1.2/','Per-response record attribution/license metadata retained; no blanket license asserted')

policies={
 'www.wikidata.org':('Wikidata structured data CC0; community-edited assertions must remain attributed as aggregator content','https://www.wikidata.org/wiki/Wikidata:Licensing'),
 'api.gbif.org':('Publisher-specific dataset licenses; retain dataset identifiers and respect publisher terms','https://www.gbif.org/terms'),
 'paleobiodb.org':('PBDB API records carry per-response attribution/license metadata; preserve datainfo and do not infer a blanket redistribution license','https://paleobiodb.org/data1.2/'),
}
engine=RuntimeEngine(str(DB))
try:
    for host in policies:
        license_text,terms=policies[host]
        engine.source_registry.register(host,domains=['world_history','evolution_and_biodiversity','paleontology_and_evolution'],requests_per_minute=12,license=license_text,terms_url=terms,attribution=host,provider=next(x['provider'] for x in sources if x['host']==host),independence_group=next(x['group'] for x in sources if x['host']==host),source_role='secondary')
    engine.allowed_hosts=engine.source_registry.hosts()
    status=engine.public_api.scientific_campaign('status',campaign_id=CAMPAIGN)
    is_new=status.get('status')=='NOT_FOUND'
    if is_new:
        items=[]
        for s in sources:
            items.append({'domain':s['domain'],'title':s['title'],'url':s['url'],'acquisition_compatible':True,'ai_ingestion_restriction':False,'license_status':'identified','redistribution_status':'selected_typed_fields_only','source_policy':{'provider':s['provider'],'independence_group':s['group'],'source_role':'secondary','license':s['license'],'terms_url':s['terms'],'attribution':s['provider'],'raw_source_persisted':False,'structured_payload_consumed_by_runtime':True}})
        created=engine.public_api.scientific_campaign('create',campaign_id=CAMPAIGN,items=items)
        if created.get('status')!='QUEUED': raise RuntimeError(f'campaign enqueue failed: {created}')
    acquired=engine.public_api.scientific_campaign('run',campaign_id=CAMPAIGN,limit=50,max_characters=120000,retry_blocked=False) if is_new else {'status':'NOT_RERUN_EXISTING_CAMPAIGN','reason':'Existing partial jobs are left untouched.'}
    reconciled=engine.public_api.scientific_campaign('reconcile',campaign_id=CAMPAIGN)
    final=engine.public_api.scientific_campaign('status',campaign_id=CAMPAIGN)
    records=[]
    for job in final.get('jobs',[]):
        source_id=job.get('source_id') or ''
        counts={}
        if source_id:
            interp=engine.store.db.execute("SELECT payload FROM nodes WHERE kind='source_interpretation' AND json_extract(payload,'$.source_id')=?",(source_id,)).fetchone()
            counts=json.loads(interp[0]).get('counts',{}) if interp else {}
            counts['typed_records_by_kind']={}
            for kind in ('entity','assertion','observation','knowledge','evidence','origin'):
                counts['typed_records_by_kind'][kind]=engine.store.db.execute("SELECT count(*) FROM edges e JOIN nodes n ON n.id=e.target WHERE e.source=? AND e.predicate='SOURCE_INTERPRETS_AS' AND n.kind=?",(source_id,kind)).fetchone()[0]
        records.append({'title':job.get('title'),'domain':job.get('domain'),'status':job.get('status'),'source_id':source_id,'response_status':job.get('response_status'),'characters_processed':job.get('characters_processed',0),'interpretation_counts':counts,'error':job.get('error',''),'epistemic_status':'FACT_REFERENCE_ONLY' if job.get('provider')=='Smithsonian Open Access' else 'source_attributed_candidate'})
    out={'campaign_id':CAMPAIGN,'status':final.get('status'),'status_counts':final.get('status_counts',{}),'source_count':len(final.get('jobs',[])),'acquisition':acquired,'reconciliation':reconciled,'sources':records,'claims':{'Wikidata':'aggregator search results/assertions; not independent verification','GBIF':'taxonomic match only; no occurrence/ecological inference','PBDB':'selected taxon/occurrence/range fields with source datainfo; source-reported ages only'},'raw_source_persisted':False,'scientific_truth_promoted':False,'FREEZE':'HOLD','RELEASE':'HOLD'}
    OUT.write_text(json.dumps(out,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    print(json.dumps({'status':out['status'],'counts':out['status_counts'],'source_count':out['source_count'],'result':str(OUT.relative_to(ROOT))},ensure_ascii=True))
finally: engine.close()

