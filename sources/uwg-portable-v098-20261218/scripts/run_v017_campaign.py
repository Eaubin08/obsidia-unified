"""Run the bounded, resumable V0.17 real-source construction campaign."""
from __future__ import annotations

import json
import sys
from pathlib import Path
from datetime import date

if sys.prefix == sys.base_prefix:
    raise SystemExit("Run with the UWG .venv interpreter")

ROOT=Path(__file__).resolve().parents[1]
DB=ROOT/"data"/"v0.17_build_final2.sqlite3"
OUT=ROOT/"artifacts"/"v0.17"
OUT.mkdir(parents=True,exist_ok=True)
sys.path.insert(0,str(ROOT))
from worldgraph.runtime import RuntimeEngine

sections=[
    "https://openstax.org/books/university-physics-volume-1/pages/14-1-fluids-density-and-pressure",
    "https://openstax.org/books/university-physics-volume-1/pages/14-5-fluid-dynamics",
    "https://openstax.org/books/university-physics-volume-1/pages/14-7-viscosity-and-turbulence",
]
results={"version":"0.17.0","database":"data/v0.17_build_final2.sqlite3","campaign_date":date.today().isoformat(),"acquisitions":[],"methods":[],"adaptive_acquisition":None}
engine=RuntimeEngine(DB)
try:
    for url in sections:
        value=engine.public_api.semantic_learning("openstax_section",url=url,domain="physics",allow_acquisition=True)
        semantic=value["semantic_result"]
        deep=semantic.get("analysis_detail",{}).get("linguistic_parse",{})
        results["acquisitions"].append({"provider":"OpenStax","source_id":value["source"]["id"],"url":value["source"]["uri"],"title":value["source"]["title"],"license":value["source"]["metadata"].get("license"),"accessible_characters":value["accessible_characters"],"finite_propositions":len(semantic.get("proposition_ids",[])),"dependency_frames":len(deep.get("clauses",[])),"unresolved_finite_sentences":len(semantic.get("analysis_detail",{}).get("unresolved_sentences",[])),"summary_id":semantic.get("summary_id"),"summary":semantic.get("summary_content",""),"raw_text_persisted":value["raw_text_persisted"],"parser_model":deep.get("model"),"parser_status":deep.get("status"),"limitations":semantic.get("limitations",[])})
    etym=engine.public_api.semantic_learning("etymology",term="viscosity")
    results["etymology"]={"status":etym["status"],"source":etym["source"],"record":etym["record"],"attribution":etym["attribution"]}
    weather=engine.public_api.semantic_learning("weather_pointcloud",latitude=48.8566,longitude=2.3522,start_date="2024-01-01",end_date="2024-01-02")
    results["pointcloud"]={"status":weather["status"],"source":weather["source"],"observation_count":len(weather["observation_ids"]),"observation_ids":weather["observation_ids"],"pointcloud":weather["pointcloud"],"space_id":weather["space_id"],"attribution":weather["attribution"],"reanalysis_not_direct_observation":weather["reanalysis_not_direct_observation"]}
    for operation,payload in [
        ("math.differentiate",{"expression":"x**3 + 2*x","variable":"x"}),
        ("units.convert",{"value":25,"from_unit":"degC","to_unit":"kelvin"}),
        ("statistics.describe",{"values":[1.2,2.4,2.8,4.0]}),
        ("geometry.distance",{"left":[0,0],"right":[3,4]}),
    ]:
        value=engine.public_api.semantic_learning("execute_v017",operation=operation,**payload)
        results["methods"].append({"operation":operation,"status":value["status"],"result":value["result"],"execution_id":value["execution"]["id"],"external_instructions_executed":value["execution"]["payload"]["instructions_from_source_executed"]})
    adaptive=engine.public_api.semantic_learning("acquire_for_gap",gap="Need source-supported viscosity definitions and conditions",objective="viscosity definitions conditions",domain="physics",allow_acquisition=False,source_limit=1,max_runtime_seconds=20)
    results["adaptive_acquisition"]={"status":adaptive["status"],"record":adaptive["record"],"planned_sources":[x.get("provider") for x in (adaptive["exploration"].get("plan",{}).get("source_candidates",[]))],"network_acquisition_performed":adaptive["exploration"].get("acquisition",{}).get("performed",False),"resumed_memory_candidates":adaptive["record"]["payload"].get("resumed_context",{}).get("candidate_count",0)}
    results["runtime_registry"]={"capability_count":len(engine.registry.descriptors()),"capabilities":[x["name"] for x in engine.registry.descriptors() if x["name"].startswith(("language.","semantics.","knowledge.","summary.","method.","acquisition.","etymology.","exploration.acquire"))]}
finally:
    engine.close()

# Restart in a new RuntimeEngine process context and recall stored native records.
engine=RuntimeEngine(DB)
try:
    results["restart_reuse"]={"summary_records":len(engine.store.list_nodes("knowledge_summary",1000)),"semantic_frames":len(engine.store.list_nodes("linguistic_frame",1000)),"point_records":len(engine.store.list_nodes("PointCloudRecord",1000)),"etymology_records":len(engine.store.list_nodes("etymological_knowledge",1000)),"method_execution_records":len(engine.store.list_nodes("method_execution",1000)),"summary_retrieval":engine.public_api.retrieve_summaries("viscosity",10)}
    results["graph_counts"]={}
    for kind in ("source","semantic_proposition","linguistic_frame","knowledge_summary","observation","PointCloudRecord","LearnedLinguisticStructure","method_execution","etymological_knowledge","SymbolRecord","adaptive_acquisition"):
        results["graph_counts"][kind]=int(engine.store.db.execute("SELECT COUNT(*) FROM nodes WHERE kind=?",(kind,)).fetchone()[0])
    results["edge_count"]=int(engine.store.db.execute("SELECT COUNT(*) FROM edges").fetchone()[0])
finally:
    engine.close()
results["sqlite_bytes"]=DB.stat().st_size
(OUT/"campaign_results.json").write_text(json.dumps(results,ensure_ascii=False,indent=2,default=str)+"\n",encoding="utf-8")
print(json.dumps({"db":str(DB),"sources":len(results["acquisitions"])+2,"summaries":results["restart_reuse"]["summary_records"],"observations":results["restart_reuse"]["point_records"],"sqlite_bytes":results["sqlite_bytes"],"artifacts":str(OUT/"campaign_results.json")},ensure_ascii=False))
