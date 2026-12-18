"""Acquire two documented PLOS food-web sources via UWG's canonical campaign runtime."""
from __future__ import annotations
import json
from pathlib import Path
from worldgraph.runtime import RuntimeEngine

ROOT=Path(__file__).resolve().parents[1]
DB=ROOT/"artifacts"/"v0.25"/"uwg_v025_candidate.sqlite3"
STAGING=ROOT/"artifacts"/"v0.25"/"acquisition_work"
CAMPAIGN="uwg-v025-foodweb-structures-20261203"
SOURCES=[
 {"url":"https://journals.plos.org/plosone/article?id=10.1371/journal.pone.0198217","domain":"biology","title":"Architecture of marine food webs: To be or not be a small-world","license_status":"open_license_identified","attribution":"Marina et al. (2018), PLOS ONE, DOI 10.1371/journal.pone.0198217, CC BY 4.0"},
 {"url":"https://journals.plos.org/plosbiology/article?id=10.1371/journal.pbio.3003988","domain":"biology","title":"Who Eats Whom? A global food web derived from citizen science","license_status":"open_license_identified","attribution":"Allf et al. (2026), PLOS Biology, DOI 10.1371/journal.pbio.3003988, CC BY 4.0"},
]

def main():
 if not DB.is_file(): raise SystemExit(f"V0.25 candidate database missing: {DB}")
 hosts={"journals.plos.org"}
 engine=RuntimeEngine(DB,allowed_hosts=hosts,allowed_file_roots={STAGING})
 try:
  engine.source_registry.register("journals.plos.org",domains=("biology","ecology","graph science"),license="CC BY 4.0; checked on article pages",terms_url="https://creativecommons.org/licenses/by/4.0/",attribution="Article-specific authors, title and DOI recorded per job",provider="PLOS",independence_group="plos-publisher",source_role="primary",requests_per_minute=8)
  engine.allowed_hosts=engine.source_registry.hosts(); engine.allowed_file_roots=engine.source_registry.file_roots()
  items=[]
  for item in SOURCES:
   items.append({**item,"acquisition_compatible":True,"ai_ingestion_restriction":False,"redistribution_status":"short attributed evidence and derived records only","source_policy":{"license":"CC BY 4.0","terms_url":"https://creativecommons.org/licenses/by/4.0/","attribution":item["attribution"],"provider":"PLOS","independence_group":"article:"+item["url"].split("10.1371/")[-1],"source_role":"primary"}})
  api=engine.public_api
  created=api.scientific_campaign("create",campaign_id=CAMPAIGN,items=items)
  staged=json.loads((STAGING/"STAGING_MANIFEST.json").read_text(encoding="utf-8-sig"))
  by_url={x["url"]:x for x in staged if x.get("status")=="STAGED"}
  state=api.scientific_campaign("status",campaign_id=CAMPAIGN)
  attached=[]
  for job in state.get("jobs",[]):
   item=by_url.get(job.get("url"))
   if item: attached.append(api.scientific_campaign("attach_local_file",job_id=job["id"],path=item["path"]))
  runs=[]
  for _ in range(len(SOURCES)):
   state=api.scientific_campaign("status",campaign_id=CAMPAIGN)
   if not any(k in state["status_counts"] for k in ("QUEUED","PARTIAL")): break
   runs.append(api.scientific_campaign("run",campaign_id=CAMPAIGN,limit=1,max_characters=120000))
  reconciliation=api.scientific_campaign("reconcile",campaign_id=CAMPAIGN)
  final=api.scientific_campaign("status",campaign_id=CAMPAIGN)
  output={"campaign_id":CAMPAIGN,"created":created,"staged_manifest":str(STAGING/"STAGING_MANIFEST.json"),"attachments":attached,"runs":runs,"reconciliation":reconciliation,"final":final,"source_policy_profiles":engine.source_registry.describe(),"claims":{"content_acquired_via":"canonical UWG world.query/comprehension pipeline","source_bodies_in_persisted_campaign":False,"independent_source_diversity":False,"scientific_validity_of_extracted_claims":"not independently established"}}
  path=ROOT/"artifacts"/"v0.25"/"SCIENTIFIC_ACQUISITION_EXECUTION.json"
  path.write_text(json.dumps(output,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
  print(json.dumps({"campaign":CAMPAIGN,"status":final.get("status"),"counts":final.get("status_counts"),"reconciled":len(reconciliation.get("reconciled",[])),"artifact":str(path)},ensure_ascii=False))
 finally: engine.close()

if __name__=="__main__": main()
