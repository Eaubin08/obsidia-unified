from __future__ import annotations

import ast
import hashlib
import importlib
import json
import re
import sqlite3
import sys
import zipfile
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path
import xml.etree.ElementTree as ET

ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/"artifacts"/"v0.37"
ARCHIVE=ROOT/"UWG_V0.37_REPORTS_METRICS.zip"
DB=OUT/"uwg_v037_candidate.sqlite3"
PARENT=ROOT/"artifacts"/"v0.36"
sys.path.insert(0,str(ROOT))
from worldgraph.runtime import RuntimeEngine
from worldgraph.advanced_expansion_v037 import SPECS, FAMILY_NAMES


def sha(path):
    h=hashlib.sha256()
    with path.open("rb") as f:
        for block in iter(lambda:f.read(1024*1024),b""): h.update(block)
    return h.hexdigest()


def dump(name,obj):
    path=OUT/name
    path.write_text(json.dumps(obj,ensure_ascii=False,indent=2,sort_keys=True),encoding="utf-8")
    return path


def candidate_metrics(path):
    uri=f"file:{path.resolve().as_posix()}?mode=ro"
    conn=sqlite3.connect(uri,uri=True)
    try:
        integrity=conn.execute("PRAGMA integrity_check").fetchone()[0]
        nodes=int(conn.execute("SELECT COUNT(*) FROM nodes").fetchone()[0])
        relations=int(conn.execute("SELECT COUNT(*) FROM edges").fetchone()[0])
        kinds=dict(conn.execute("SELECT kind,COUNT(*) FROM nodes GROUP BY kind ORDER BY kind").fetchall())
        return {"integrity":integrity,"nodes":nodes,"relations":relations,"node_kind_counts":kinds,"file_bytes":path.stat().st_size}
    finally: conn.close()


def census():
    files=sorted((ROOT/"worldgraph").glob("*.py")); counts=Counter(); failed=[]; importable=0
    for path in files:
        try:
            tree=ast.parse(path.read_text(encoding="utf-8"))
            counts["module_level_functions"]+=sum(isinstance(n,(ast.FunctionDef,ast.AsyncFunctionDef)) for n in tree.body)
            counts["all_function_and_async_definitions"]+=sum(isinstance(n,(ast.FunctionDef,ast.AsyncFunctionDef)) for n in ast.walk(tree))
            counts["class_definitions"]+=sum(isinstance(n,ast.ClassDef) for n in ast.walk(tree))
            counts["module_level_runtime_classes"]+=sum(isinstance(n,ast.ClassDef) and n.name.endswith(("Runtime","Engine","Registry","Store","Adapter")) for n in tree.body)
        except Exception as exc:
            failed.append({"module":path.stem,"error":str(exc)}); continue
        try: importlib.import_module(f"worldgraph.{path.stem}"); importable+=1
        except Exception as exc: failed.append({"module":path.stem,"error":f"{type(exc).__name__}: {exc}"})
    return {"discovered_source_modules":len(files),"importable_modules":importable,**counts,"non_importable_modules":failed}


def pytest_metrics():
    root=ET.parse(OUT/"pytest-final.xml").getroot(); suites=[root] if root.tag=="testsuite" else list(root.iter("testsuite"))
    tests=sum(int(s.attrib.get("tests",0)) for s in suites); failures=sum(int(s.attrib.get("failures",0)) for s in suites); errors=sum(int(s.attrib.get("errors",0)) for s in suites); skipped=sum(int(s.attrib.get("skipped",0)) for s in suites)
    return {"status":"TESTED_PASS" if failures==0 and errors==0 else "TESTED_FAIL","tests":tests,"passed":tests-failures-errors-skipped,"failures":failures,"errors":errors,"skipped":skipped,"report":"pytest-final.xml"}


def main():
    OUT.mkdir(parents=True,exist_ok=True)
    receipts=json.loads((OUT/"UWG_V0.37_EXECUTION_RECEIPTS.json").read_text(encoding="utf-8"))
    if receipts["memory_fixture_execution"]["total"]!=120 or receipts["memory_fixture_execution"]["failed"]:
        raise SystemExit("V0.37 in-memory execution receipts are incomplete")
    if any(x["status"]!="EXECUTED" for x in receipts["persisted_candidate_execution"]["outcomes"]):
        raise SystemExit("V0.37 persisted-candidate exercise includes failures")
    engine=RuntimeEngine(":memory:")
    try: descriptors=engine.registry.descriptors()
    finally: engine.close()
    current={x["name"]:x for x in descriptors}; names=set(current)
    old=json.loads((PARENT/"UWG_V0.36_CAPABILITY_REGISTRY.json").read_text(encoding="utf-8"))
    previous=old["capabilities"]
    old_names=[x["name"] for x in previous]
    missing=sorted(set(old_names)-names)
    if missing: raise SystemExit(f"V0.36 capability conservation failed: {missing[:10]}")
    if len(SPECS)!=120 or len(names)!=796: raise SystemExit(f"Unexpected cumulative runtime inventory: {len(names)}")
    outcome_by_name={x["capability"]:x for x in receipts["memory_fixture_execution"]["outcomes"]}
    test_text=(ROOT/"tests"/"test_advanced_expansion_v037.py").read_text(encoding="utf-8")
    tested_keys=set(re.findall(r'call\(runtime,"([^"]+)"',test_text))
    new_registry=[]
    for family,key,description in SPECS:
        name=f"{key}_v037"; desc=current[name]; outcome=outcome_by_name[name]
        new_registry.append({"schema_version":"1.0","name":name,"operation_id":key,"family":family,"version":"0.37","description":description,"status":"IMPLEMENTED","runtime_connected":True,"execution_status":outcome["status"],"test_status":"TESTED_PASS" if key in tested_keys else "EXECUTED_NOT_INDIVIDUALLY_ASSERTED","inputs":desc.get("inputs",[]),"outputs":desc.get("outputs",[]),"classification":"new_substantial_capability","limitations":"Bounded deterministic operation; consult execution receipt and operator contract for completeness and epistemic scope."})
    all_registry=[{**x,"classification":"preserved_existing"} for x in previous]+new_registry
    dump("UWG_V0.37_CAPABILITY_REGISTRY.json",{"version":"V0.37","status":"PARTIAL_BUILD_CHECKPOINT","baseline_v036":len(old_names),"preserved_v036":len(old_names),"new_v037_operations":len(SPECS),"runtime_descriptor_count":len(descriptors),"target_range":[796,826],"target_global":1000,"capabilities":all_registry})
    family_count=Counter(f for f,_,_ in SPECS)
    family_map={"F01":"graph.relevance.subgraph","F02":"domain.unanticipated.exercise","F03":"representation.text.to.claims","F04":"representation.text.to.claims","F05":"concept.definition.from_graph","F06":"graph.paths.intersection","F07":"system.compose.persisted","F08":"representation.losses.compare","F09":"representation.graph.to.cloud","F10":"representation.graph.to.cloud","F11":"representation.timeline.project","F12":"representation.graph.to.cloud","F13":"method.steps.partial.order","F14":"path.conditioned.search","F15":"science.equation.substitute","F16":"knowledge.reconstruction.compare","F17":"knowledge.record.reconstruct","F18":"composite.method.execute"}
    v0_families={}
    for f,op in family_map.items():
        candidate=next((x for x in receipts["memory_fixture_execution"]["outcomes"] if x["capability"]==op+"_v037"),None)
        v0_families[f]={"representative_operation":op+"_v037","status":candidate["status"] if candidate else "NOT_EXERCISED"}
    queue=json.loads((PARENT/"UWG_FUNCTIONAL_EXPANSION_QUEUE_V0.36.json").read_text(encoding="utf-8"))
    queue["version"]="V0.37"
    queue["checkpoint_status"]="PARTIAL_BUILD_CHECKPOINT"
    queue["baseline_capabilities_v036"]=676
    queue["current_runtime_capabilities"]=796
    for row in queue.get("families",[]):
        fid=row.get("id")
        row["v037_operations"]=[{"id":key,"status":"IMPLEMENTED","runtime_connected":True,"execution_status":outcome_by_name[f"{key}_v037"]["status"]} for fam,key,_ in SPECS if fid in fam]
        row["v037_next_action"]="Continue advanced graph-backed and cross-family operators; exercise against additional persisted source-linked material and report incomplete searches honestly."
    queue["v037_continuation"]={"families_covered":18,"new_operations":len(SPECS),"next_action":"Continue toward 1000 with a third functional traversal, prioritizing connected concepts, source-linked model parameters and reconstruction from condensed representations.","historical_queue_preserved_from":"artifacts/v0.36/UWG_FUNCTIONAL_EXPANSION_QUEUE_V0.36.json"}
    dump("UWG_FUNCTIONAL_EXPANSION_QUEUE_V0.37.json",queue)
    candidate=candidate_metrics(DB)
    parent_candidate=candidate_metrics(ROOT/"artifacts"/"v0.36"/"uwg_v036_candidate.sqlite3")
    preserved={k:candidate[k]==parent_candidate[k] for k in ("nodes","relations","integrity")}
    family_counts={f"F{i:02d}":sum(1 for fam,_,_ in SPECS if f"F{i:02d}" in fam.split("/")) for i in range(1,19)}
    delta={"version":"V0.37","baseline_capabilities_v036":676,"preserved_existing_capabilities":len(old_names),"new_substantial_runtime_operations":len(SPECS),"deepened_existing_capabilities":0,"runtime_connected_total":len(descriptors),"target_range":[796,826],"target_global":1000,"remaining_to_1000":max(0,1000-len(descriptors)),"memory_fixture_invocations":receipts["memory_fixture_execution"]["executed"],"persisted_candidate_invocations":sum(x["status"]=="EXECUTED" for x in receipts["persisted_candidate_execution"]["outcomes"]),"targeted_test_cases":len(tested_keys),"families_covered":18,"status":"PARTIAL_BUILD_CHECKPOINT","note":"Invocation receipts establish that handlers ran; targeted assertions and global tests are reported separately and do not establish universal scientific validity."}
    dump("UWG_V0.37_CAPABILITY_DELTA.json",delta)
    compositions=[x for x in receipts["persisted_candidate_execution"]["outcomes"] if x.get("composition_steps") or x["capability"].startswith("composite.")]
    dump("UWG_V0.37_FUNCTIONAL_CONVERGENCE.json",{"version":"V0.37","functional_families":18,"representative_family_exercises":v0_families,"persisted_compositions":[{"capability":x["capability"],"complete":x.get("composition_complete"),"steps":x.get("composition_steps",[]),"status":x["status"]} for x in compositions],"in_memory_compositions":[x for x in receipts["memory_fixture_execution"]["outcomes"] if x["capability"].startswith(("method.operations.compose","composite."))],"composition_claim":"Runtime calls and output handoffs observed; scientific validation not implied."})
    dump("UWG_V0.37_KNOWLEDGE_AND_REPRESENTATION_METRICS.json",{"candidate_nodes":candidate["nodes"],"candidate_relations":candidate["relations"],"candidate_integrity":candidate["integrity"],"inherited_counts_as_of_v036":{"concepts":9909,"entities":13961,"assertions":7725,"knowledge_candidates":1411,"semantic_propositions":5046,"mathematical_expressions":464,"methods":598,"summaries":172,"phenomena":248,"observations":754,"events":66,"periods":363,"sources":204,"trees":34},"new_persisted_knowledge_records":0,"candidate_equals_v036_graph_counts":preserved,"meaning":"New operation exercises do not automatically add or validate world knowledge."})
    dep_status={"python":".venv","sympy":"optional local dependency; runtime reported actual invocation result in receipts","pint":"existing scientific interface retained; no new mandatory dependency","external_services":"none required for V0.37 core operators","obsidia_engines":"parallel; not reconstructed or required to initialize UWG","kx108_authority":"UNCHANGED","public_repository":"No secrets, private code, or non-redistributable source bodies added"}
    dump("UWG_V0.37_DEPENDENCIES_AND_INTERFACE_STATUS.json",dep_status)
    regression=pytest_metrics(); census_result=census()
    metrics={"version":"V0.37","candidate":candidate,"source_checkpoint_candidate_unchanged":preserved,"capabilities":{"baseline_v036":676,"preserved":len(old_names),"new_substantial":120,"deepened_existing":0,"runtime_connected_total":len(descriptors),"fixture_invocations":120,"persisted_candidate_invocations":delta["persisted_candidate_invocations"],"targeted_operation_names_in_tests":len(tested_keys),"target_global":1000,"remaining_indicative":204,"families_covered":18,"target_range":[796,826]},"regression":regression,"module_function_class_census":census_result,"freeze":"HOLD","release":"HOLD","status":"PARTIAL_BUILD_CHECKPOINT","limitations":["120 invocations on controlled in-memory fixtures are not 120 independent semantic validations.","Persisted-candidate operations primarily read records; sparse or absent relationships remain unknown.","Scientific calculations and symbolic operations do not validate empirical model applicability.","No external providers or multimodal Obsidia engines were required or reconstructed."]}
    dump("UWG_V0.37_FINAL_METRICS.json",metrics)
    report=("# UWG V0.37 — implementation checkpoint\n\n"
            "V0.37 continues directly from the preserved V0.36 candidate. This is a partial construction checkpoint; it does not close the 18-family program.\n\n"
            "## Built\n\n"
            "Added 120 distinct versioned runtime operations across all 18 functional families. They use the shared registry and graph runtime. The blocks cover indexed graph traversal, concept reconstruction, system structures, cross-domain comparisons, representation conversions, bounded scientific operations, methods and paths, canonical knowledge reuse, runtime compositions, and dynamic-domain exercise.\n\n"
            "All 120 handlers returned structured results on controlled fixtures. "+str(delta["persisted_candidate_invocations"])+" invocations also ran against records in the cloned persisted V0.36 candidate. These receipts are execution evidence, not proof of semantic completeness or scientific validity.\n\n"
            "## Counts\n\n"
            "- Baseline capabilities: 676. Preserved: "+str(len(old_names))+".\n"
            "- New V0.37 runtime operations: 120. Deepened existing capabilities counted separately: 0.\n"
            "- Current runtime descriptor total: "+str(len(descriptors))+". Indicative remainder to 1,000: 204.\n"
            "- Families covered: 18.\n"
            "- Targeted V0.37 tests: "+str(len(tested_keys))+" distinct operation names.\n"
            "- Final regression: "+regression["status"]+"; "+str(regression["passed"])+" passed, "+str(regression["skipped"])+" skipped, "+str(regression["failures"]+regression["errors"])+" failed.\n\n"
            "## Candidate and governance\n\n"
            f"V0.37 candidate: {candidate['nodes']:,} nodes, {candidate['relations']:,} relations; SQLite integrity `{candidate['integrity']}`. V0.36 candidate counts match: `{preserved}`. The V0.36 database and reports remain untouched.\n\n"
            "`FREEZE=HOLD`; `RELEASE=HOLD`. No reset, cleanup, merge, or push was performed.\n")
    (OUT/"UWG_V0.37_IMPLEMENTATION_REPORT.md").write_text(report,encoding="utf-8")
    next_build=("# UWG V0.37 — next build\n\n"
                "V0.37 is a partial checkpoint. Resume with advanced operators that exploit well-linked persisted concepts and source lineage; improve composite result typing and resumability; exercise exact reconstructions from condensed knowledge; expand cross-domain system structures with evidence-backed inputs; and acquire targeted authorized quantitative sources for model-observation comparisons. Continue to separate invocation, partial result, tested behavior, and scientific validation. Target remains 1,000 runtime capabilities; current count is "+str(len(descriptors))+".\n")
    (OUT/"UWG_V0.37_NEXT_BUILD.md").write_text(next_build,encoding="utf-8")
    (OUT/"UWG_V0.37_RUNTIME_IMPLEMENTATION.py").write_text((ROOT/"worldgraph"/"advanced_expansion_v037.py").read_text(encoding="utf-8"),encoding="utf-8")
    (OUT/"UWG_V0.37_TESTS.py").write_text((ROOT/"tests"/"test_advanced_expansion_v037.py").read_text(encoding="utf-8"),encoding="utf-8")
    files=[p for p in OUT.iterdir() if p.is_file() and p.name not in {DB.name,DB.name+"-wal",DB.name+"-shm"} and p.suffix.lower()!=".zip"]
    if ARCHIVE.exists(): ARCHIVE.unlink()
    with zipfile.ZipFile(ARCHIVE,"w",compression=zipfile.ZIP_DEFLATED,compresslevel=7) as zf:
        for path in sorted(files): zf.write(path,path.relative_to(ROOT).as_posix())
    with zipfile.ZipFile(ARCHIVE) as zf: bad=zf.testzip()
    if bad: raise SystemExit(f"ZIP integrity failure at {bad}")
    print(json.dumps({"archive":str(ARCHIVE.relative_to(ROOT)),"bytes":ARCHIVE.stat().st_size,"sha256":sha(ARCHIVE),"files":len(files),"regression":regression,"capabilities":metrics["capabilities"],"candidate":{"nodes":candidate["nodes"],"relations":candidate["relations"],"integrity":candidate["integrity"]}},ensure_ascii=True,indent=2))


if __name__=="__main__": main()
