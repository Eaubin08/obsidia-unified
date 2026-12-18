from pathlib import Path
import json,sqlite3
from worldgraph.runtime import RuntimeEngine,RuntimeContext
ROOT=Path(__file__).resolve().parents[1]; DB=ROOT/'artifacts/v0.29/uwg_v029_candidate.sqlite3'; OUT=ROOT/'artifacts/v0.29/pbdb_geological_periods_2026-12-08.json'
engine=RuntimeEngine(str(DB)); ctx=RuntimeContext(engine.store,'v029-pbdb-periods-20261208')
try:
 rows=engine.store.db.execute("select n.payload from nodes n where n.kind='observation' and json_extract(n.payload,'$.observation_type')='paleontological_occurrence_or_taxon_range_candidate' order by n.id").fetchall()
 observations=[json.loads(r[0]) for r in rows]
 sources=sorted({o.get('source_id') for o in observations if o.get('source_id') and engine.store.node_kind(o.get('source_id'))=='source'})
 frame=engine.registry.invoke('timeline.frame.create',ctx,{'name':'PBDB geologic age in millions of years before present','kind':'geological_age_before_present','direction':'descending','unit':'Ma','origin':'PBDB record-specific max_ma/min_ma fields','reference_epoch':'BP coordinate as supplied by PBDB; no conversion to calendar dates','precision':'variable/source-reported','source_ids':sources,'epistemic_status':'candidate'})
 created=[]; skipped=0
 for o in observations:
  a=o.get('attributes',{}); hi=a.get('max_ma'); lo=a.get('min_ma')
  try:
   hi=float(hi); lo=float(lo)
   if hi<lo or lo<0: skipped+=1; continue
  except (TypeError,ValueError): skipped+=1; continue
  taxon=a.get('taxon_name') or a.get('accepted_name') or a.get('accepted_no') or a.get('taxon_no') or 'Unspecified PBDB taxon'
  interval=' – '.join(str(x) for x in (a.get('early_interval'),a.get('late_interval')) if x)
  title=f"PBDB source-reported fossil age range: {taxon}"+(f" ({interval})" if interval else '')
  result=engine.registry.invoke('timeline.event.record',ctx,{'record_type':'world_period','title':title,'description':'Source-reported fossil occurrence/taxon age bounds. This record is a geological-age candidate, not an independently validated lifespan or species range.','domain':'paleontology_and_evolution','frame_id':frame['id'],'start':hi,'end':lo,'precision':'PBDB record range bounds','uncertainty_model':'unquantified','source_ids':[o['source_id']],'related_record_ids':[o['id']],'assertion_kind':'observation'})
  created.append(result.get('id'))
 out={'frame_id':frame['id'],'source_ids':sources,'candidate_periods_created':len(created),'skipped_records_without_valid_bounds':skipped,'period_ids':created,'geological_age_frame':'descending Ma before present','calendar_conversion_performed':False,'scientific_truth_promoted':False,'raw_source_persisted':False}
 OUT.write_text(json.dumps(out,ensure_ascii=False,indent=2)+'\n',encoding='utf-8'); print(json.dumps({k:v for k,v in out.items() if k!='period_ids'},ensure_ascii=True))
finally: engine.close()
