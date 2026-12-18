from pathlib import Path
from datetime import datetime,timezone
import json,re,sqlite3
from worldgraph.runtime import RuntimeEngine,RuntimeContext
from worldgraph.contracts import RelationRecord,ConceptRecord,stable_identifier

ROOT=Path(__file__).resolve().parents[1]; BASE=ROOT/'artifacts/v0.30'; DB=BASE/'uwg_v030_candidate.sqlite3'
OUT=BASE/'native_consolidation_v0.30.json'
ACQ=json.loads((BASE/'acquisition_campaign_v0.30.json').read_text(encoding='utf-8'))
FOLLOW=json.loads((BASE/'followup_campaign_v0.30.json').read_text(encoding='utf-8'))
THERMO=json.loads((BASE/'nist_thermochemistry_campaign_v0.30.json').read_text(encoding='utf-8'))
GUIDE=json.loads((BASE/'nist_guide_campaign_v0.30.json').read_text(encoding='utf-8'))

def source_prop_ids(engine,sid):
 return [json.loads(r[0])['id'] for r in engine.store.db.execute("select payload from nodes where kind='semantic_proposition' and json_extract(payload,'$.source_id')=?",(sid,))]

def source_interpreted(engine,sid,kind=None):
 q="select n.kind,n.payload from edges e join nodes n on n.id=e.target where e.source=? and e.predicate='SOURCE_INTERPRETS_AS'"
 rows=engine.store.db.execute(q,(sid,)).fetchall()
 return [(r[0],json.loads(r[1])) for r in rows if kind is None or r[0]==kind]

engine=RuntimeEngine(str(DB)); ctx=RuntimeContext(engine.store,'v030-native-consolidation-20261208')
try:
 guide_job=GUIDE.get('job') or {}
 jobs=[*ACQ.get('jobs',[]),*FOLLOW.get('jobs',[]),*THERMO.get('jobs',[]),guide_job]
 jobs=[x for x in jobs if x]
 source_jobs=[x for x in jobs if x.get('source_id')]
 source_ids=list(dict.fromkeys(x['source_id'] for x in source_jobs))
 # G1 -> G2 -> G3 and source-level composition on NIST and other text-bearing jobs.
 vertical=[]; all_g2=[]; all_g3=[]; concepts=[]
 for job in source_jobs:
  sid=job['source_id']; pids=source_prop_ids(engine,sid)
  if not pids: continue
  g1=engine.registry.invoke('semantic.g1_to_g2',ctx,{'source_id':sid,'limit':1200})
  g2ids=[x.get('id') for x in g1.get('items',[]) if x.get('id')]
  all_g2.extend(g2ids)
  g3=engine.registry.invoke('semantic.g2_to_g3',ctx,{'knowledge_ids':g2ids,'label':f"V0.30 G3 candidate: {job.get('title','')}",'objective':job.get('title',''),'max_relations':180}) if g2ids else {}
  struct=g3.get('structure') or {}; all_g3.append({'source_id':sid,'title':job.get('title'),'source_propositions':len(pids),'g2_candidates':len(g2ids),'g3_status':g3.get('status'),'g3_id':struct.get('id'),'g3_states':len(struct.get('states',[])),'g3_transformations':len(struct.get('state_transformations',[])),'omitted':len(g3.get('omitted',[]))})
  world=engine.registry.invoke('knowledge.world_representation_build',ctx,{'proposition_ids':pids,'source_id':sid,'domain':job.get('domain','unknown'),'label':f"V0.30 typed representation: {job.get('title','')}"})
  comp=engine.registry.invoke('knowledge.compose',ctx,{'proposition_ids':pids,'label':f"V0.30 source knowledge: {job.get('title','')}",'domain':job.get('domain','unknown')}) if len(pids)>1 else {}
  summary=engine.registry.invoke('summary.compose',ctx,{'proposition_ids':pids,'source_id':sid,'title':job.get('title',''),'domain':job.get('domain','unknown')})
  citems=[]
  for cid in world.get('concept_ids',[])[:20] if isinstance(world.get('concept_ids'),list) else []:
   if engine.store.node_kind(cid)=='concept':
    try: citems.append(engine.registry.invoke('concept.characterize_from_evidence',ctx,{'concept_id':cid}))
    except (ValueError,KeyError): pass
  rep=(world.get('representation') or {})
  components=rep.get('payload',{}).get('components',{}) if isinstance(rep.get('payload'),dict) else {}
  vertical.append({'source_id':sid,'title':job.get('title'),'domain':job.get('domain'),'G1_propositions':len(pids),'G2_candidates':len(g2ids),'G3_id':struct.get('id'),'G3_state_candidates':len(struct.get('states',[])),'G3_transformations':len(struct.get('state_transformations',[])),'typed_representation_id':rep.get('id'),'typed_component_counts':{k:len(v) for k,v in components.items()},'composition_id':comp.get('composition_id'),'summary_id':(summary.get('summary') or {}).get('id'),'definition_characterizations':len(citems)})

 # PBDB range observations become periods in their own descending Ma/BP frame; no calendar conversion.
 pbdb=[]
 for job in source_jobs:
  if not job.get('title','').startswith('PBDB fossil occurrences:'): continue
  pbdb.append(job['source_id'])
 observations=[]
 for row in engine.store.db.execute("select payload from nodes where kind='observation' and json_extract(payload,'$.observation_type')='paleontological_occurrence_or_taxon_range_candidate'"):
  observations.append(json.loads(row[0]))
 if pbdb:
  frame=engine.registry.invoke('timeline.frame.create',ctx,{'name':'PBDB geologic age range in Ma before present V0.30','kind':'geological_age_before_present','direction':'descending','unit':'Ma','origin':'PBDB max_ma/min_ma fields','reference_epoch':'PBDB before-present coordinates retained as reported','precision':'source-reported range; record-specific','source_ids':pbdb,'epistemic_status':'candidate'})
  period_ids=[]; skipped=0
  for obs in observations:
   if obs.get('source_id') not in pbdb: continue
   a=obs.get('attributes',{})
   try: older=float(a.get('max_ma')); younger=float(a.get('min_ma'))
   except (TypeError,ValueError): skipped+=1; continue
   if older<younger or younger<0: skipped+=1; continue
   name=a.get('taxon_name') or a.get('accepted_name') or a.get('accepted_no') or a.get('taxon_no') or 'Unspecified PBDB taxon'
   age_label=' / '.join(str(x) for x in (a.get('early_interval'),a.get('late_interval')) if x)
   res=engine.registry.invoke('timeline.event.record',ctx,{'record_type':'world_period','title':f"PBDB reported fossil age range: {name}"+(f" ({age_label})" if age_label else ''),'description':'Candidate temporal range constructed from source-reported PBDB max_ma/min_ma fields; not an independently validated lifespan or species range.','domain':'paleontology_and_evolution','frame_id':frame['id'],'start':older,'end':younger,'precision':'PBDB record range bounds','uncertainty_model':'unquantified','source_ids':[obs['source_id']],'related_record_ids':[obs['id']],'assertion_kind':'observation'})
   period_ids.append(res.get('id'))
  pbdb_summary={'frame_id':frame['id'],'source_count':len(pbdb),'observation_candidates':sum(o.get('source_id') in pbdb for o in observations),'period_candidates_created':len(period_ids),'records_skipped':skipped,'calendar_conversion_performed':False,'truth_promoted':False}
 else: pbdb_summary={'period_candidates_created':0}

 # Source-backed Gregorian CE inception/dissolution events only when Wikidata marks Gregorian calendar and year precision.
 claim_jobs=[x for x in FOLLOW.get('jobs',[]) if 'Wikidata claims' in str(x.get('title','')) and x.get('source_id')]
 claim_sid=claim_jobs[0]['source_id'] if claim_jobs else ''
 history_sources=[x['source_id'] for x in ACQ.get('jobs',[]) if x.get('source_id') and x.get('domain')=='world_history']
 chrono=[]
 if claim_sid:
  assertions=[]
  for kind,payload in source_interpreted(engine,claim_sid,'assertion'): assertions.append(payload)
  dates=[]
  for a in assertions:
   if a.get('predicate') not in {'P571','P576','P580','P582'}: continue
   val=a.get('object_value'); val=val if isinstance(val,dict) else {}
   raw=str(val.get('time','')); cal=str(val.get('calendarmodel',''))
   if cal.rsplit('/',1)[-1] != 'Q1985727' or not re.match(r'^\+[0-9]{4,}-',raw): continue
   try: year=int(raw[1:raw.index('-',1)])
   except (ValueError,IndexError): continue
   if not (1<=year<=3000) or int(val.get('precision') or 0)<9: continue
   dates.append((year,a))
  if dates:
   frame_sources=list(dict.fromkeys([claim_sid,*history_sources]))
   frame=engine.registry.invoke('timeline.frame.create',ctx,{'name':'Gregorian year CE historical chronology V0.30','kind':'calendar','direction':'ascending','calendar':'proleptic_gregorian','unit':'year CE','origin':'Common Era year numbers as reported by Wikidata Gregorian-calendar statements','precision':'year','source_ids':frame_sources,'epistemic_status':'candidate'})
   for year,a in dates:
    ent=a.get('canonical_subject_candidate') or ''
    title=str(a.get('subject') or 'Historical entity')+(' inception' if a.get('predicate') in {'P571','P580'} else ' dissolution/end')
    result=engine.registry.invoke('timeline.event.record',ctx,{'title':title,'description':'Calendar-year candidate derived from a Wikidata Gregorian-calendar statement; aggregator assertion, not independent historical validation.','domain':'world_history','frame_id':frame['id'],'start':year,'end':year,'precision':'Wikidata precision: year or finer','uncertainty_model':'unquantified','source_ids':[claim_sid],'related_record_ids':[x for x in [ent,a.get('id')] if x and engine.store.get_node(x)],'assertion_kind':'historical_description'})
    chrono.append(result.get('id'))

 # Wikidata descriptions become source-scoped definition candidates, never canonical definitions.
 description_concepts=[]
 for job in ACQ.get('jobs',[]):
  if job.get('domain')!='world_history' or not job.get('source_id'): continue
  for _,entity in source_interpreted(engine,job['source_id'],'entity'):
   description=str(entity.get('context',{}).get('description','')).strip()
   if not description or entity.get('entity_type')!='wikidata_entity_candidate': continue
   cid=stable_identifier('uwg.v030.wikidata.description-concept',entity.get('id'),job['source_id'],description)
   concept=ConceptRecord(id=cid,label=str(entity.get('label',''))[:160],definition=description[:700],domain='world_history',uncertainty=0.55,epistemic_status='asserted_in_source',meaning_scope=f"Wikidata source context {job['source_id']}",conditions=['Aggregator description; candidate definition only.'],context={'definition_is_deeply_validated':False,'external_entity_id':entity.get('context',{}).get('external_id'),'source_search_title':job.get('title')},provenance_ids=[job['source_id']])
   engine.store.put_node(concept,'concept'); description_concepts.append(cid)

 # Tree34 descriptive memberships: history and culture for selected historical candidates; science for GBIF taxon matches.
 tree_memberships=[]; seen=set()
 for job in ACQ.get('jobs',[]):
  sid=job.get('source_id') or ''; title=str(job.get('title',''))
  if job.get('domain')=='world_history':
   for kind,entity in source_interpreted(engine,sid,'entity'):
    if entity.get('entity_type')!='wikidata_entity_candidate': continue
    if entity.get('label','').casefold() not in title.casefold().replace('wikidata historical entity search: ',''): # exact query labels are filtered below
     query=title.split(':',1)[-1].strip().casefold()
     if entity.get('label','').casefold()!=query: continue
    key=entity.get('id')
    if not key: continue
    for tid,tname in [('25','history'),('19','culture')]:
     if (key,tid) in seen: continue
     try:
      res=engine.registry.invoke('taxonomy.tree_membership.record',ctx,{'object_id':key,'tree_id':tid,'justification':'Wikidata historical entity search candidate; descriptive candidate mapping to the documentary Tree34 axis, not independent cultural or historical validation.','source_ids':[sid],'membership_context':{'search_title':title,'external_id':entity.get('context',{}).get('external_id'),'axis':tname,'candidate_only':True,'intensity':None},'membership_status':'candidate'})
      seen.add((key,tid)); tree_memberships.append(res.get('relation_id'))
     except ValueError: pass
  elif job.get('domain')=='evolution_and_biodiversity':
   for kind,entity in source_interpreted(engine,sid,'entity'):
    if entity.get('entity_type')!='taxon_candidate' or not entity.get('id'): continue
    key=(entity['id'],'11')
    if key in seen: continue
    try:
     res=engine.registry.invoke('taxonomy.tree_membership.record',ctx,{'object_id':entity['id'],'tree_id':'11','justification':'GBIF taxonomic match candidate grouped under the documentary Science tree for retrieval context only.','source_ids':[sid],'membership_context':{'external_id':entity.get('context',{}).get('external_id'),'match_confidence_is_not_ecological_validation':True,'candidate_only':True,'intensity':None},'membership_status':'candidate'})
     seen.add(key); tree_memberships.append(res.get('relation_id'))
    except ValueError: pass

 # Existing Wikidata property links are made explicit as interdisciplinary candidate relations.
 relation_labels={'P17':'country association','P30':'continent association','P37':'official language association','P2936':'associated language','P361':'part-of relation','P276':'location relation','P706':'physical-location relation','P607':'conflict relation','P106':'occupation relation','P101':'field-of-work relation','P1344':'participation relation','P1542':'effect relation','P2579':'studied-by relation'}
 interdisciplinary=[]
 if claim_sid:
  for raw, in engine.store.db.execute("select payload from edges where predicate like 'P%'"):
   edge=json.loads(raw); prop=str(edge.get('predicate',''))
   if prop not in relation_labels or claim_sid not in edge.get('provenance_ids',[]): continue
   subject=edge.get('subject_id',''); obj=edge.get('object_id','')
   if not subject or not obj or subject==obj: continue
   candidate=RelationRecord(id=stable_identifier('uwg.v030.interdisciplinary.candidate',edge.get('id'),claim_sid),subject_id=subject,object_id=obj,participants=[subject,obj],predicate='INTERDISCIPLINARY_LINK_CANDIDATE',semantic={'source_property_id':prop,'candidate_interpretation':relation_labels[prop]},epistemic_status='candidate',uncertainty=0.5,provenance_ids=[claim_sid],evidence_ids=edge.get('evidence_ids',[]),compatibility_conditions=['Meaning follows the source property id; aggregator assertion and endpoints remain unvalidated.'],context={'underlying_source_relation_id':edge.get('id'),'source_property_id':prop,'cross_domain_validation':False})
   engine.store.put_edge(candidate); interdisciplinary.append(candidate.id)

 # Exact taxon-name overlap is linked as a cross-source candidate only; it does not assert taxonomic identity.
 cross_edges=[]; gbif_taxa=[]
 for job in ACQ.get('jobs',[]):
  if job.get('domain')=='evolution_and_biodiversity':
   for _,e in source_interpreted(engine,job.get('source_id',''),'entity'):
    if e.get('entity_type')=='taxon_candidate': gbif_taxa.append((job.get('source_id'),e))
 by_name={}
 for sid,e in gbif_taxa:
  by_name.setdefault(e.get('label','').casefold(),[]).append((sid,e))
 for obs in observations:
  if obs.get('source_id') not in pbdb: continue
  name=str(obs.get('attributes',{}).get('taxon_name') or obs.get('attributes',{}).get('accepted_name') or '').casefold()
  for gbif_sid,e in by_name.get(name,[]):
   if not name: continue
   edge=RelationRecord(id=stable_identifier('uwg.v030.cross-source-taxon-name-candidate',obs['id'],e['id']),subject_id=obs['id'],object_id=e['id'],participants=[obs['id'],e['id']],predicate='SAME_SCIENTIFIC_NAME_CANDIDATE_ACROSS_PBDB_AND_GBIF',epistemic_status='candidate',uncertainty=0.55,provenance_ids=[obs['source_id'],gbif_sid],compatibility_conditions=['Exact string overlap is a retrieval cue only; taxonomy, synonymy, chronology and fossil status remain unresolved.'],context={'cross_domain_interdisciplinary_link':True,'identity_claimed':False,'source_records':[obs['id'],e['id']]})
   engine.store.put_edge(edge); cross_edges.append(edge.id)

 out={'version':'V0.30','generated_at':datetime.now(timezone.utc).isoformat(),'status':'IMPLEMENTED_PARTIAL',
  'campaign_source_jobs':len(source_jobs),'semantic_vertical_builds':vertical,'G1_propositions_total':sum(x['G1_propositions'] for x in vertical),'G2_candidates_total':len(set(all_g2)),'G3_builds':all_g3,
  'pbdb_chronology':pbdb_summary,'wikidata_gregorian_events_created':len(chrono),'tree34_candidate_memberships_created':len(tree_memberships),'tree34_membership_ids':tree_memberships,
  'wikidata_source_description_concepts_created':len(description_concepts),'wikidata_claim_assertions':len(source_interpreted(engine,claim_sid,'assertion')) if claim_sid else 0,'interdisciplinary_candidate_relations_created':len(interdisciplinary),
  'cross_source_exact_taxon_name_candidates':len(cross_edges),'cross_source_relation_ids':cross_edges,
  'epistemic_limits':['Wikidata is a community-edited aggregator and assertions are not independent validation.','GBIF records are taxonomic match candidates; quality/completeness and publisher licence remain publisher-specific.','PBDB max_ma/min_ma ranges are source-reported and stored in their own descending Ma frame; no calendar conversion.','NIST SRD/WebBook fields remain attributed to NIST contributors and source conditions; no raw source bodies retained or bulk redistribution.','G2/G3 structures are candidate representations, not scientific laws proven or simulations.'],
  'raw_source_persisted':False,'truth_promoted':False,'FREEZE':'HOLD','RELEASE':'HOLD'}
 OUT.write_text(json.dumps(out,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
 print(json.dumps({'status':out['status'],'vertical_builds':len(vertical),'G1':out['G1_propositions_total'],'G2':out['G2_candidates_total'],'G3':len(all_g3),'PBDB_periods':pbdb_summary.get('period_candidates_created',0),'calendar_events':len(chrono),'tree_links':len(tree_memberships),'crosslinks':len(cross_edges)},ensure_ascii=True))
finally: engine.close()
