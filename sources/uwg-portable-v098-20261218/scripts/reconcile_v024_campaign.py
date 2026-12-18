"""Reconcile campaign counters from source-to-record links in the shared graph."""
from __future__ import annotations
import json
from pathlib import Path
from worldgraph.runtime import RuntimeEngine

ROOT=Path(__file__).resolve().parents[1]
DB=ROOT/"artifacts"/"v0.24"/"uwg_v024_candidate.sqlite3"
STAGING=ROOT/"artifacts"/"v0.24"/"acquisition_work"
CAMPAIGN="uwg-v024-science-initial-20261203b"

def main():
    hosts={"www.usgs.gov","science.nasa.gov","www.nist.gov","docs.sympy.org","numpy.org","docs.python.org","journals.plos.org"}
    engine=RuntimeEngine(DB,allowed_hosts=hosts,allowed_file_roots={STAGING})
    try:
        profiles={
          "www.usgs.gov":("USGS public domain text; third-party media excluded","https://www.usgs.gov/information-policies-and-instructions/copyrights-and-credits","U.S. Geological Survey"),
          "science.nasa.gov":("NASA public information; third-party media excluded","https://www.nasa.gov/nasa-brand-center/images-and-media/","NASA Earth Observatory"),
          "www.nist.gov":("U.S. government work","https://www.nist.gov/copyrights-disclaimers","National Institute of Standards and Technology"),
          "docs.sympy.org":("BSD-3-Clause","https://github.com/sympy/sympy/blob/master/LICENSE","SymPy Development Team"),
          "numpy.org":("BSD-3-Clause","https://numpy.org/doc/stable/license.html","NumPy Developers"),
          "docs.python.org":("Python documentation license","https://docs.python.org/3/license.html","Python Software Foundation"),
          "journals.plos.org":("CC BY 4.0","https://creativecommons.org/licenses/by/4.0/","Article authors; CC BY 4.0"),
        }
        for host,(license_name,terms,attribution) in profiles.items():
            engine.source_registry.register(host,license=license_name,terms_url=terms,attribution=attribution,provider=attribution,source_role="primary",requests_per_minute=8)
        engine.allowed_hosts=engine.source_registry.hosts(); engine.allowed_file_roots=engine.source_registry.file_roots()
        reconciled=engine.public_api.scientific_campaign("reconcile",campaign_id=CAMPAIGN)
        metrics=engine.public_api.patrimony("metrics")
        target=ROOT/"artifacts"/"v0.24"/"ACQUISITION_CAMPAIGN_EXECUTION.json"
        prior=json.loads(target.read_text(encoding="utf-8")) if target.exists() else {}
        prior["reconciliation"]=reconciled; prior["patrimony_metrics"]=metrics; prior["final"]=engine.public_api.scientific_campaign("status",campaign_id=CAMPAIGN)
        target.write_text(json.dumps(prior,ensure_ascii=False,indent=2),encoding="utf-8")
        print(json.dumps({"status":reconciled["status"],"counts":reconciled["status_counts"],"reconciled_jobs":len(reconciled["reconciled"]),"patrimony_categories":{k:v["node_count"] for k,v in metrics["categories"].items()}},ensure_ascii=False))
    finally: engine.close()

if __name__=="__main__": main()
