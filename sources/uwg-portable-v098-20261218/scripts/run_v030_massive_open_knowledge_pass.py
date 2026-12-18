from pathlib import Path
from urllib.parse import urlencode
import json
from worldgraph.runtime import RuntimeEngine

ROOT=Path(__file__).resolve().parents[1]
BASE=ROOT/'artifacts/v0.30'
DB=BASE/'uwg_v030_candidate.sqlite3'
CAMPAIGN='v030-massive-open-knowledge-pass-20261208'
OUT=BASE/'acquisition_campaign_v0.30.json'
SOURCES=[]
def add(domain,title,base,params,host,provider,group,terms,license):
    url=base+'?'+urlencode(params,safe='|,')
    SOURCES.append({'domain':domain,'title':title,'url':url,'host':host,'provider':provider,'group':group,'terms':terms,'license':license})

# Global-history acquisition: broad regional and period coverage, with entity search followed by claim retrieval.
for term in ['Hittite Empire','Phoenicia','Carthage','Han dynasty','Maurya Empire','Gupta Empire','Aztec Empire','Mississippian culture','Aksumite Empire','Srivijaya','Songhai Empire','Ottoman Empire']:
    add('world_history',f'Wikidata historical entity search: {term}','https://www.wikidata.org/w/api.php',
        {'action':'wbsearchentities','search':term,'language':'en','uselang':'en','type':'item','limit':'10','format':'json'},
        'www.wikidata.org','Wikidata','Wikidata-CC0','https://www.wikidata.org/wiki/Wikidata:Licensing','CC0 structured data; community-edited source assertions')

# Biodiversity and taxonomy, sampling plants, animals, fungi and marine groups.
for name in ['Gorilla gorilla','Pan paniscus','Felis catus','Balaenoptera musculus','Chelonia mydas','Gallus gallus','Arabidopsis thaliana','Zea mays','Triticum aestivum','Saccharomyces cerevisiae','Agaricus bisporus','Thunnus thynnus']:
    add('evolution_and_biodiversity',f'GBIF taxonomic match: {name}','https://api.gbif.org/v1/species/match',
        {'name':name,'verbose':'true'},'api.gbif.org','GBIF','GBIF-publisher-licenses','https://www.gbif.org/terms/data-user','Publisher-specific licences; preserve publisher identifiers and licence information')

# Fossil record ages, with provenance metadata and selected fields interpreted by UWG.
for name in ['Australopithecus','Equus','Mammalia']:
    add('paleontology_and_evolution',f'PBDB fossil occurrences: {name}','https://paleobiodb.org/data1.2/occs/list.json',
        {'base_name':name,'show':'taxon,loc,strat,ref','limit':'80','datainfo':'','vocab':'pbdb'},
        'paleobiodb.org','Paleobiology Database','PBDB-record-attribution','https://paleobiodb.org/data1.2/','Per-record attribution metadata; no blanket redistribution licence asserted')

# NIST SRD69 and SI sources; selected web pages only, raw bodies transient, contributors and conditions retained.
for label,cas,mask in [('water','C7732185','1'),('carbon dioxide','C124389','1'),('methane','C74828','1'),('ethanol','C64175','1')]:
    add('chemistry_and_thermochemistry',f'NIST Chemistry WebBook selected species page: {label}','https://webbook.nist.gov/cgi/cbook.cgi',
        {'ID':cas,'Mask':mask},'webbook.nist.gov','NIST Chemistry WebBook','NIST-SRD69-contributors','https://webbook.nist.gov/chemistry/guide/','NIST SRD data and contributor copyrights apply; attribution and source conditions retained; no bulk redistribution')
add('physics_and_metrology','NIST SI unit conversion guidance','https://www.nist.gov/pml/owm/metric-si/unit-conversion',{},
    'www.nist.gov','National Institute of Standards and Technology','NIST-SI','https://www.nist.gov/disclaimer','NIST informational page; retain attribution and current-source caveats')
add('physics_and_metrology','NIST Fundamental Physical Constants: ASCII table','https://physics.nist.gov/cuu/Constants/Table/allascii.txt',{},
    'physics.nist.gov','NIST CODATA','NIST-CODATA','https://physics.nist.gov/cuu/Constants/','Current NIST reference data; attribution and release/version retained')

POLICIES={
 'www.wikidata.org':('Wikidata structured data CC0; community-edited assertions remain attributed and unvalidated','https://www.wikidata.org/wiki/Wikidata:Licensing','Wikidata','Wikidata-CC0'),
 'api.gbif.org':('Publisher-specific dataset licenses apply; preserve publisher identifiers and cite data publishers','https://www.gbif.org/terms/data-user','GBIF','GBIF-publisher-licenses'),
 'paleobiodb.org':('PBDB returned records carry record-level attribution/license metadata; preserve datainfo and avoid blanket license claims','https://paleobiodb.org/data1.2/','Paleobiology Database','PBDB-record-attribution'),
 'webbook.nist.gov':('NIST Standard Reference Data with contributor-specific copyright; selected records only, preserve attribution and conditions; no bulk redistribution','https://webbook.nist.gov/chemistry/guide/','NIST Chemistry WebBook','NIST-SRD69-contributors'),
 'www.nist.gov':('U.S. government informational content; preserve NIST attribution and version caveat','https://www.nist.gov/disclaimer','National Institute of Standards and Technology','NIST-SI'),
 'physics.nist.gov':('NIST CODATA reference data; preserve current table attribution and release metadata','https://physics.nist.gov/cuu/Constants/','NIST CODATA','NIST-CODATA'),
}
engine=RuntimeEngine(str(DB))
try:
    for host,(license_text,terms,provider,group) in POLICIES.items():
        engine.source_registry.register(host,domains=['world_history','evolution_and_biodiversity','paleontology_and_evolution','chemistry_and_thermochemistry','physics_and_metrology'],requests_per_minute=12,license=license_text,terms_url=terms,attribution=provider,provider=provider,independence_group=group,source_role='secondary')
    engine.allowed_hosts=engine.source_registry.hosts()
    existing=engine.public_api.scientific_campaign('status',campaign_id=CAMPAIGN)
    is_new=existing.get('status')=='NOT_FOUND'
    if is_new:
        items=[{'domain':s['domain'],'title':s['title'],'url':s['url'],'acquisition_compatible':True,'ai_ingestion_restriction':False,
            'license_status':'identified','redistribution_status':'selected_typed_fields_only','source_policy':{
                'provider':s['provider'],'independence_group':s['group'],'source_role':'secondary','license':s['license'],
                'terms_url':s['terms'],'attribution':s['provider'],'raw_source_persisted':False,'structured_payload_consumed_by_runtime':True}}
            for s in SOURCES]
        engine.public_api.scientific_campaign('create',campaign_id=CAMPAIGN,items=items)
    acquisition=engine.public_api.scientific_campaign('run',campaign_id=CAMPAIGN,limit=50,max_characters=160000) if is_new else {'status':'EXISTING_CAMPAIGN_NOT_RERUN'}
    reconciliation=engine.public_api.scientific_campaign('reconcile',campaign_id=CAMPAIGN)
    status=engine.public_api.scientific_campaign('status',campaign_id=CAMPAIGN)
    jobs=[]; totals={}
    for job in status.get('jobs',[]):
        sid=job.get('source_id') or ''; interp=None
        if sid:
            row=engine.store.db.execute("SELECT payload FROM nodes WHERE kind='source_interpretation' AND json_extract(payload,'$.source_id')=?",(sid,)).fetchone()
            interp=json.loads(row[0]) if row else None
        item={'job_id':job.get('id'),'title':job.get('title'),'domain':job.get('domain'),'status':job.get('status'),
            'source_id':sid,'response_status':job.get('response_status'),'characters_processed':job.get('characters_processed',0),
            'error':job.get('error',''),'provider_interpretation':interp.get('counts',{}) if interp else {},
            'interpretation_status':interp.get('status') if interp else None,'raw_source_persisted':False}
        jobs.append(item)
        for k,v in item['provider_interpretation'].items(): totals[k]=totals.get(k,0)+int(v or 0)
    out={'version':'V0.30','mission':'ENRICHISSEMENT SCIENTIFIQUE ET HISTORIQUE MASSIF','campaign_id':CAMPAIGN,
        'status':status.get('status'),'status_counts':status.get('status_counts',{}),'job_count':len(jobs),
        'acquisition':acquisition,'reconciliation':reconciliation,'provider_interpretation_totals':totals,'jobs':jobs,
        'raw_source_persisted':False,'scientific_truth_promoted':False,'FREEZE':'HOLD','RELEASE':'HOLD'}
    OUT.write_text(json.dumps(out,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    print(json.dumps({'status':out['status'],'jobs':len(jobs),'status_counts':out['status_counts'],'interpretation_totals':totals,'result':str(OUT.relative_to(ROOT))},ensure_ascii=True))
finally: engine.close()
