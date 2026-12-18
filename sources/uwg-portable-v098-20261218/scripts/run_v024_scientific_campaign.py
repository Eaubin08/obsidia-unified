"""Seed and run an authorized V0.24 campaign through UWG's canonical runtime."""
from __future__ import annotations

import json
from pathlib import Path
from worldgraph.runtime import RuntimeEngine, RuntimeContext

ROOT = Path(__file__).resolve().parents[1]
DB = ROOT / "artifacts" / "v0.24" / "uwg_v024_candidate.sqlite3"
CAMPAIGN = "uwg-v024-science-initial-20261203b"
STAGING = ROOT / "artifacts" / "v0.24" / "acquisition_work"

# Rights are recorded at the resource level. Pages with AI-ingestion restrictions
# (including the relevant OpenStax notices) are deliberately absent.
SOURCES = [
    {"url":"https://www.usgs.gov/special-topics/water-science-school/science/water-cycle","domain":"earth_science","title":"The Water Cycle","license_status":"public_domain_claimed","license":"USGS public domain text; third-party media excluded","terms_url":"https://www.usgs.gov/information-policies-and-instructions/copyrights-and-credits","attribution":"U.S. Geological Survey"},
    {"url":"https://science.nasa.gov/earth/earth-observatory/the-water-cycle/","domain":"earth_science","title":"The Water Cycle","license_status":"public_domain_claimed","license":"NASA public information; third-party material excluded","terms_url":"https://www.nasa.gov/nasa-brand-center/images-and-media/","attribution":"NASA Earth Observatory"},
    {"url":"https://www.nist.gov/pml/owm/metric-si/si-units","domain":"physics","title":"SI Units","license_status":"public_domain_claimed","license":"U.S. government work; attribution retained","terms_url":"https://www.nist.gov/copyrights-disclaimers","attribution":"National Institute of Standards and Technology"},
    {"url":"https://www.nist.gov/pml/special-publication-330","domain":"physics","title":"The International System of Units (SI), NIST SP 330","license_status":"public_domain_claimed","license":"U.S. government work; attribution retained","terms_url":"https://www.nist.gov/copyrights-disclaimers","attribution":"National Institute of Standards and Technology"},
    {"url":"https://docs.sympy.org/latest/tutorials/intro-tutorial/calculus.html","domain":"mathematics","title":"SymPy calculus tutorial","license_status":"open_license_identified","license":"BSD-3-Clause documentation project","terms_url":"https://github.com/sympy/sympy/blob/master/LICENSE","attribution":"SymPy Development Team"},
    {"url":"https://numpy.org/doc/stable/user/absolute_beginners.html","domain":"mathematics_computing","title":"NumPy absolute beginners guide","license_status":"open_license_identified","license":"BSD-3-Clause documentation project","terms_url":"https://numpy.org/doc/stable/license.html","attribution":"NumPy Developers"},
    {"url":"https://docs.python.org/3/tutorial/datastructures.html","domain":"computer_science","title":"Python data structures","license_status":"open_license_identified","license":"Python documentation license; attribution retained","terms_url":"https://docs.python.org/3/license.html","attribution":"Python Software Foundation"},
    {"url":"https://docs.python.org/3/library/graphlib.html","domain":"computer_science","title":"graphlib — Functionality to operate with graph-like structures","license_status":"open_license_identified","license":"Python documentation license; attribution retained","terms_url":"https://docs.python.org/3/license.html","attribution":"Python Software Foundation"},
    {"url":"https://journals.plos.org/ecosystems/article?id=10.1371/journal.pesy.0000017","domain":"biology","title":"Ambiguous data licences undermine global ecosystem mapping efforts","license_status":"open_license_identified","license":"CC BY 4.0","terms_url":"https://creativecommons.org/licenses/by/4.0/","attribution":"Article authors; CC BY 4.0"},
]

def main():
    if not DB.exists():
        raise SystemExit(f"Candidate database missing: {DB}")
    hosts = {item["url"].split("/")[2] for item in SOURCES}
    engine = RuntimeEngine(DB, allowed_hosts=hosts)
    try:
        profiles = {
            "www.usgs.gov":("USGS public domain text; item/page-level third-party media excluded","https://www.usgs.gov/information-policies-and-instructions/copyrights-and-credits","U.S. Geological Survey"),
            "science.nasa.gov":("NASA public information; third-party content excluded","https://www.nasa.gov/nasa-brand-center/images-and-media/","NASA Earth Observatory"),
            "www.nist.gov":("U.S. government work; attribution retained","https://www.nist.gov/copyrights-disclaimers","National Institute of Standards and Technology"),
            "docs.sympy.org":("BSD-3-Clause","https://github.com/sympy/sympy/blob/master/LICENSE","SymPy Development Team"),
            "numpy.org":("BSD-3-Clause","https://numpy.org/doc/stable/license.html","NumPy Developers"),
            "docs.python.org":("Python documentation license","https://docs.python.org/3/license.html","Python Software Foundation"),
            "journals.plos.org":("CC BY 4.0","https://creativecommons.org/licenses/by/4.0/","Article authors; CC BY 4.0"),
        }
        for host, (license_name, terms, attribution) in profiles.items():
            engine.source_registry.register(host, domains=("science",), license=license_name,
                terms_url=terms, attribution=attribution, provider=host,
                source_role="primary", requests_per_minute=8)
        engine.allowed_hosts = engine.source_registry.hosts()
        engine.source_registry.register_file_root(STAGING)
        engine.allowed_file_roots = engine.source_registry.file_roots()
        items=[]
        for source in SOURCES:
            item=dict(source)
            item["acquisition_compatible"] = True
            item["ai_ingestion_restriction"] = False
            item["redistribution_status"] = "metadata_and_short_attributed_facts_only"
            item["source_policy"] = {"license":item["license"],"terms_url":item["terms_url"],"attribution":item["attribution"],"provider":item["attribution"],"independence_group":item["url"].split("/")[2],"source_role":"primary"}
            items.append(item)
        api=engine.public_api
        try:
            created=api.scientific_campaign("create",campaign_id=CAMPAIGN,items=items)
        except ValueError as exc:
            if "already exists" not in str(exc): raise
            created={"status":"EXISTS","campaign_id":CAMPAIGN}
        stage_manifest=json.loads((STAGING/"STAGING_MANIFEST.json").read_text(encoding="utf-8-sig"))
        stage_by_url={item["url"]:item for item in stage_manifest if item.get("status")=="STAGED"}
        state=api.scientific_campaign("status",campaign_id=CAMPAIGN)
        attachments=[]
        for job in state.get("jobs",[]):
            staged=stage_by_url.get(job.get("url"))
            if staged and job.get("status") in {"QUEUED","ACQUIRING","PARTIAL","BLOCKED"}:
                attachments.append(api.scientific_campaign("attach_local_file",job_id=job["id"],path=staged["path"]))
        results=[]
        # Small batches allow persistent checkpoints and a resumable campaign.
        for _ in range(9):
            state=api.scientific_campaign("status",campaign_id=CAMPAIGN)
            if not any(k in state["status_counts"] for k in ("QUEUED","PARTIAL")):
                break
            results.append(api.scientific_campaign("run",campaign_id=CAMPAIGN,limit=1,max_characters=120000))
        final=api.scientific_campaign("status",campaign_id=CAMPAIGN)
        out=ROOT/"artifacts"/"v0.24"/"ACQUISITION_CAMPAIGN_EXECUTION.json"
        out.write_text(json.dumps({"created":created,"local_file_attachments":attachments,"batches":results,"final":final,"source_policy_profiles":engine.source_registry.describe()},ensure_ascii=False,indent=2),encoding="utf-8")
        print(json.dumps({"campaign":CAMPAIGN,"final_status":final["status"],"status_counts":final["status_counts"],"artifact":str(out)},ensure_ascii=False))
    finally:
        engine.close()

if __name__=="__main__": main()
