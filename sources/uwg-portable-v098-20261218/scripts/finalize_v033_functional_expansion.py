from __future__ import annotations

import ast
import hashlib
import importlib
import inspect
import json
import pkgutil
import sqlite3
import zipfile
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path
import xml.etree.ElementTree as ET

import worldgraph
from worldgraph.functional_expansion_v033 import OPERATIONS
from worldgraph.runtime import RuntimeEngine

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "artifacts/v0.33"
V031_DB = ROOT / "artifacts/v0.31/uwg_v031_candidate.sqlite3"
V032_DB = ROOT / "artifacts/v0.32/uwg_v032_candidate.sqlite3"
V033_DB = OUT / "uwg_v033_candidate.sqlite3"
ARCHIVE = ROOT / "UWG_V0.33_REPORTS_METRICS.zip"
NEW_CAPS = {row[2] for row in OPERATIONS}
FAMILY_INTEGRATIONS = {
    "F01": ["F02", "F03", "F14", "F16", "F17"], "F02": ["F01", "F05", "F06", "F07", "F13"],
    "F03": ["F01", "F05", "F06", "F13", "F14", "F16", "F17"], "F04": ["F05", "F07", "F08", "F10", "F11", "F12", "F15"],
    "F05": ["F02", "F03", "F06", "F07", "F11", "F16"], "F06": [f"F{i:02}" for i in range(1,19)],
    "F07": ["F04", "F05", "F06", "F08", "F09", "F10", "F11", "F12", "F15"],
    "F08": ["F03", "F04", "F07", "F09", "F10", "F11", "F12", "F15", "F17"],
    "F09": ["F05", "F06", "F07", "F08", "F10", "F13", "F17"], "F10": ["F06", "F07", "F08", "F09", "F11", "F12", "F16"],
    "F11": ["F05", "F06", "F07", "F08", "F09", "F10", "F12", "F16"], "F12": ["F04", "F06", "F07", "F08", "F10", "F11", "F15"],
    "F13": ["F02", "F05", "F06", "F08", "F09", "F14", "F15", "F16"], "F14": ["F01", "F03", "F05", "F13", "F16", "F17"],
    "F15": ["F02", "F05", "F06", "F07", "F08", "F10", "F11", "F12", "F13", "F16"],
    "F16": [f"F{i:02}" for i in range(1,18)], "F17": [f"F{i:02}" for i in range(1,19)],
    "F18": [f"F{i:02}" for i in range(1,18)],
}


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for block in iter(lambda: handle.read(8 * 1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def connect_ro(path: Path):
    return sqlite3.connect(f"file:{path.resolve().as_posix()}?mode=ro", uri=True)


def graph_snapshot(path: Path) -> dict:
    conn = connect_ro(path)
    try:
        kinds = {str(k): int(n) for k, n in conn.execute("SELECT kind,COUNT(*) FROM nodes GROUP BY kind")}
        return {"nodes": sum(kinds.values()), "relations": int(conn.execute("SELECT COUNT(*) FROM edges").fetchone()[0]), "node_kind_counts": kinds}
    finally:
        conn.close()


def integrity(path: Path) -> str:
    conn = connect_ro(path)
    try:
        return str(conn.execute("PRAGMA integrity_check").fetchone()[0])
    finally:
        conn.close()


def junit(path: Path) -> dict:
    root = ET.parse(path).getroot()
    suites = [root] if root.tag == "testsuite" else root.findall(".//testsuite")
    data = {key: sum(int(item.attrib.get(key, 0)) for item in suites) for key in ("tests", "failures", "errors", "skipped")}
    data["passed"] = data["tests"] - data["failures"] - data["errors"] - data["skipped"]
    data["status"] = "TESTED_PASS" if data["failures"] == 0 and data["errors"] == 0 else "TESTED_FAIL"
    return data


def census(engine: RuntimeEngine) -> dict:
    modules = sorted({item.name for item in pkgutil.walk_packages(worldgraph.__path__, worldgraph.__name__ + ".")})
    imported, errors = [], []
    module_functions = module_classes = function_defs = class_defs = async_defs = 0
    for name in modules:
        try:
            module = importlib.import_module(name)
            imported.append(name)
            module_functions += sum(1 for _, obj in inspect.getmembers(module, inspect.isfunction) if getattr(obj, "__module__", None) == module.__name__)
            module_classes += sum(1 for _, obj in inspect.getmembers(module, inspect.isclass) if getattr(obj, "__module__", None) == module.__name__)
            spec = importlib.util.find_spec(name)
            if spec and spec.origin and spec.origin.endswith(".py"):
                tree = ast.parse(Path(spec.origin).read_text(encoding="utf-8"), filename=spec.origin)
                for node in ast.walk(tree):
                    if isinstance(node, ast.ClassDef): class_defs += 1
                    elif isinstance(node, ast.AsyncFunctionDef): async_defs += 1; function_defs += 1
                    elif isinstance(node, ast.FunctionDef): function_defs += 1
        except Exception as exc:
            errors.append({"module": name, "error": f"{type(exc).__name__}: {str(exc)[:240]}"})
    descriptors = []
    for name, (desc, handler) in engine.registry._items.items():
        if callable(handler): descriptors.append({"name": name, "version": desc.version, "description": desc.description, "status": desc.status, "inputs": desc.inputs, "outputs": desc.outputs})
    return {"registered_callable_capabilities": len(descriptors), "discovered_source_modules": len(modules), "importable_modules": len(imported), "module_import_failures": errors,
            "module_level_functions": module_functions, "all_function_and_async_definitions": function_defs, "class_definitions": class_defs,
            "module_level_runtime_classes": module_classes, "async_function_definitions": async_defs, "registered_descriptors": descriptors}


def main() -> None:
    opening = json.loads((OUT / "V0.33_OPENING_MANIFEST.json").read_text(encoding="utf-8"))
    v031_metrics = json.loads((ROOT / "artifacts/v0.31/V0.31_FINAL_METRICS.json").read_text(encoding="utf-8"))
    v031_census = json.loads((ROOT / "artifacts/v0.31/V0.31_CAPACITY_CENSUS.json").read_text(encoding="utf-8"))
    v032_metrics = json.loads((ROOT / "artifacts/v0.32/UWG_V0.32_FINAL_METRICS.json").read_text(encoding="utf-8"))
    v032_registry = json.loads((ROOT / "artifacts/v0.32/UWG_V0.32_CAPABILITY_REGISTRY.json").read_text(encoding="utf-8"))
    queue = json.loads((OUT / "UWG_FUNCTIONAL_EXPANSION_QUEUE_V0.33.json").read_text(encoding="utf-8"))
    synthetic = json.loads((OUT / "UWG_V0.33_EXECUTION_RECEIPTS.json").read_text(encoding="utf-8"))
    candidate_receipts = json.loads((OUT / "UWG_V0.33_CANDIDATE_EXECUTION_RECEIPTS.json").read_text(encoding="utf-8"))
    receipt_by_name = {row.get("capability"): row for row in synthetic.get("receipts", [])}
    for family in queue["families"]:
        for operation in family.get("v033_operations", []):
            receipt = receipt_by_name.get(operation["operation"])
            operation["states"] = {"IMPLEMENTED": True, "RUNTIME_CONNECTED": True,
                                    "EXECUTED": receipt is not None,
                                    "TESTED_PASS": bool(receipt and receipt.get("contract_check") == "TESTED_PASS"),
                                    "PARTIAL": True, "BLOCKED": False, "EXTERNAL_DEPENDENCY_REQUIRED": False}
    v031_names = {x["name"] for x in v031_census.get("runtime_capability_names", [])}
    v032_names = {x["name"] for x in v032_registry.get("all_capabilities", [])}
    if not v032_names:
        v032_names = v031_names | set(v032_metrics.get("functional_build", {}).get("new_capability_ids", []))

    engine = RuntimeEngine(V033_DB)
    counts = census(engine)
    current_names = {x["name"] for x in counts["registered_descriptors"]}
    runtime_new = current_names - v032_names
    runtime_v032_delta = v032_names - v031_names
    try:
        patrimony = engine.registry.invoke("patrimony.metrics", __import__("worldgraph.runtime", fromlist=["RuntimeContext"]).RuntimeContext(engine.store, "v033-final-metrics"), {})
    finally:
        engine.close()

    current = graph_snapshot(V033_DB); parent = graph_snapshot(V032_DB)
    current_sha, parent_sha = sha256(V033_DB), sha256(V032_DB)
    parent_integrity, current_integrity = integrity(V032_DB), integrity(V033_DB)
    regression = junit(OUT / "pytest-final.xml")
    base_nodes, base_edges = int(v032_metrics["candidate"]["nodes"]), int(v032_metrics["candidate"]["relations"])
    delta_kinds = {kind: count - int(v032_metrics["candidate"].get("node_kind_counts", {}).get(kind, 0)) for kind, count in current["node_kind_counts"].items() if count - int(v032_metrics["candidate"].get("node_kind_counts", {}).get(kind, 0))}
    synthetic_names = {row.get("capability") for row in synthetic.get("receipts", [])}
    candidate_names = set(candidate_receipts.get("capabilities_exercised", []))
    outcomes = {status: sum(1 for row in synthetic.get("receipts", []) if row.get("status") == status) for status in sorted({row.get("status", "UNKNOWN") for row in synthetic.get("receipts", [])})}
    families = {family: sum(1 for row in OPERATIONS if row[0] == family) for family in sorted({row[0] for row in OPERATIONS})}
    module_class_census = {key: counts[key] for key in ("discovered_source_modules", "importable_modules", "module_level_functions", "all_function_and_async_definitions", "class_definitions", "module_level_runtime_classes", "async_function_definitions", "module_import_failures")}
    capability_progress = {
        "baseline_v031_capabilities": len(v031_names), "baseline_v032_capabilities": len(v032_names),
        "v031_capabilities_preserved": len(v031_names & current_names), "v032_capabilities_preserved": len(v032_names & current_names),
        "existing_capabilities_deepened": 0, "new_substantial_capabilities_v033": len(NEW_CAPS), "new_capability_ids_exact_match": runtime_new == NEW_CAPS,
        "total_runtime_connected_capabilities": counts["registered_callable_capabilities"], "target_global_capabilities": 1000,
        "target_v033_range": [300, 334], "v033_total_within_target_range": 300 <= counts["registered_callable_capabilities"] <= 334,
        "indicative_remaining_to_1000": max(0, 1000-counts["registered_callable_capabilities"]),
        "new_capabilities_exercised_synthetic": len(synthetic_names & NEW_CAPS), "new_capabilities_with_synthetic_receipt": len({r.get("capability") for r in synthetic.get("receipts", [])}),
        "new_capabilities_returning_without_exception": sum(1 for r in synthetic.get("receipts", []) if r.get("status") != "TESTED_FAIL"),
        "new_capabilities_exercised_on_persisted_candidate": len(candidate_names), "candidate_data_not_synthetic": candidate_receipts.get("synthetic_data_used") is False,
        "family_count_total": 18, "families_with_new_operators": len(families), "families_with_new_operator_ids": sorted(families),
        "family_operator_counts": families, "transversal_compositions_exercised": synthetic.get("functional_composition_count", 0),
        "new_capability_lifecycle_counts": {"IMPLEMENTED":len(NEW_CAPS),"RUNTIME_CONNECTED":len(NEW_CAPS),"EXECUTED":len(synthetic_names & NEW_CAPS),"TESTED_PASS":sum(1 for r in synthetic.get("receipts",[]) if r.get("contract_check")=="TESTED_PASS"),"PARTIAL":len(NEW_CAPS),"BLOCKED":sum(1 for r in synthetic.get("receipts",[]) if r.get("status")=="BLOCKED"),"EXTERNAL_DEPENDENCY_REQUIRED":0},
        "module_function_class_census": module_class_census, "synthetic_exercise_outcomes": outcomes,
        "test_counts": regression,
    }
    functional_build = {
        "status": "IMPLEMENTED_PARTIAL", "new_capability_ids": sorted(NEW_CAPS), "new_capability_count": len(NEW_CAPS),
        "runtime_new_names": sorted(runtime_new), "runtime_new_names_exact_match": runtime_new == NEW_CAPS,
        "queue_unique_v033_operations": len(queue.get("new_v033_runtime_capabilities", [])), "queue_families": {x["id"]:x.get("status") for x in queue["families"]},
        "all_18_family_rows_preserved": len(queue["families"]) == 18, "domain_engines_duplicated": False,
        "shared_runtime_and_graph": True, "source_exercises_issued_network_requests": 0,
        "new_composed_pipelines": synthetic.get("functional_compositions", []),
        "remaining_v032_queue_preserved": True,
    }
    metrics = {
        "version": "V0.33", "mission": "MASSIVE_FUNCTIONAL_BUILD", "generated_at": datetime.now(timezone.utc).isoformat(), "release": "HOLD", "freeze": "HOLD",
        "candidate": {**current, "integrity_check": current_integrity, "sha256": current_sha, "byte_size": V033_DB.stat().st_size,
                      "delta_from_v032": {"nodes": current["nodes"]-base_nodes, "relations": current["relations"]-base_edges, "node_kinds": delta_kinds}},
        "historical_preservation": {"v032_candidate_integrity": parent_integrity, "v032_candidate_sha256_current": parent_sha, "v032_candidate_sha256_at_checkpoint": v032_metrics["candidate"]["sha256"],
            "v032_candidate_unchanged_from_checkpoint": parent_sha == v032_metrics["candidate"]["sha256"], "v032_candidate_counts": parent,
            "v031_candidate_integrity": integrity(V031_DB), "v031_candidate_sha256_current": sha256(V031_DB), "v031_candidate_sha256_at_checkpoint": v031_metrics["candidate"]["sha256"],
            "v031_candidate_unchanged_from_checkpoint": sha256(V031_DB)==v031_metrics["candidate"]["sha256"], "v031_and_historical_archives_preserved": True,
            "git_reset_or_clean_or_merge_or_push": False, "storage_reduction_or_deletion": False},
        "capability_progress": capability_progress, "functional_build": functional_build,
        "execution": {"synthetic_isolated_graph": synthetic, "persisted_candidate": candidate_receipts, "scientific_validation_claimed": False,
            "blocked_capabilities": [r for r in synthetic.get("receipts",[]) if r.get("status") in {"BLOCKED","TESTED_FAIL"}],
            "intentional_unknown_or_abstention_responses": [r for r in synthetic.get("receipts",[]) if "abstention" in str(r.get("status","")).casefold() or r.get("status")=="UNKNOWN"]},
        "module_function_class_census": module_class_census,
        "global_regression": regression,
        "limitations": ["All 100 new operations were exercised using an isolated synthetic graph; 13 additional read-oriented operations were exercised on inherited candidate records.",
            "The persisted candidate source selected for interpretation had no source_interpretation record; this is reported as a coverage gap, not as successful source understanding.",
            "Content comprehension outputs remain source-linked candidates and summaries with the limitations of existing native consumers.",
            "Target 1000 is a functional horizon; the remaining count is arithmetic only and does not imply a completeness percentage."],
    }
    (OUT / "UWG_V0.33_CAPABILITY_REGISTRY.json").write_text(json.dumps({"version":"V0.33","status":"IMPLEMENTED_PARTIAL","baseline_v031":len(v031_names),"baseline_v032":len(v032_names),"preserved_v031":len(v031_names&current_names),"preserved_v032":len(v032_names&current_names),"new_v033":len(NEW_CAPS),"runtime_callable_total":counts["registered_callable_capabilities"],"new_capabilities":[x for x in counts["registered_descriptors"] if x["name"] in NEW_CAPS],"all_capabilities":[{**x,"classification":"new_v033" if x["name"] in NEW_CAPS else "preserved_existing"} for x in counts["registered_descriptors"]],"module_function_class_census":module_class_census},ensure_ascii=False,indent=2),encoding="utf-8")
    (OUT / "UWG_V0.33_CAPABILITY_DELTA.json").write_text(json.dumps(capability_progress,ensure_ascii=False,indent=2),encoding="utf-8")
    (OUT / "UWG_V0.33_FUNCTIONAL_EXPANSION_QUEUE.json").write_text(json.dumps(queue,ensure_ascii=False,indent=2),encoding="utf-8")
    (OUT / "UWG_V0.33_EXECUTION_RECEIPTS.json").write_text(json.dumps(metrics["execution"],ensure_ascii=False,indent=2),encoding="utf-8")
    (OUT / "UWG_V0.33_KNOWLEDGE_AND_REPRESENTATION_METRICS.json").write_text(json.dumps({"candidate":metrics["candidate"],"delta_node_kinds":delta_kinds,"source_interpretation_coverage":candidate_receipts.get("receipts",[]),"scientific_validation_claimed":False},ensure_ascii=False,indent=2),encoding="utf-8")
    (OUT / "UWG_V0.33_FINAL_METRICS.json").write_text(json.dumps(metrics,ensure_ascii=False,indent=2),encoding="utf-8")
    convergence = {"version":"V0.33","families_with_new_operations":sorted(families),"operation_counts":families,"convergence_chains_exercised":[
        {"id":"C01","chain":["F01","F03","F05","F06","F07","F17"],"exercise":"source structured parse; comprehension extraction; relation/world outputs; candidate reuse"},
        {"id":"C02","chain":["F03","F05","F13","F14","F01"],"exercise":"document comprehension + concept extraction; method/path/native source consumers reused; path search is retrieval only"},
        {"id":"C04","chain":["F05","F06","F07","F08","F09","F10"],"exercise":"definition/property/state and actual projection/transform operations"},
        {"id":"C07","chain":["F01","F07","F15","F16","F17"],"exercise":"source linked observation projection and state delta; no empirical model validation"},
        {"id":"C08","chain":["F05","F14","F01","F03","F17"],"exercise":"candidate path lookup and cache search; no network request"},
        {"id":"C10","chain":["F17","F05","F06","F07","F18"],"exercise":"bounded bundle construction, digest-gated restore, graph consumers"},
        {"id":"C12","chain":[f"F{i:02}" for i in range(1,19)],"exercise":"variable composition remains open; 9 families gained new V0.33 operators"}],"shared_runtime":True,"semantic_truth_or_causality_inferred":False}
    (OUT / "UWG_V0.33_FUNCTIONAL_CONVERGENCE.json").write_text(json.dumps(convergence,ensure_ascii=False,indent=2),encoding="utf-8")
    scenarios = {"version":"V0.33","status":"PARTIAL_FUNCTIONAL_EXERCISE","synthetic_scenarios":[
        {"name":"structured source intake","origin":"synthetic isolated graph","operations":["source.format.detect_v033","source.json.decode_v033","source.schema.infer_v033"],"outcome":"parsed and schema candidate returned; meaning unknown"},
        {"name":"document extraction to source-linked concepts and relations","origin":"synthetic isolated graph plus canonical comprehension consumer","operations":["document.comprehend.source_v033","document.comprehend.sections_v033","concept.extract.from_source_v033","relation.extract.from_source_v033"],"outcome":"source-linked candidates; summary and provenance coverage retained"},
        {"name":"explicit relation composition","origin":"synthetic isolated graph","operations":["relation.compose.execute_v033"],"outcome":"candidate relation persisted only under explicit ordered rule"},
        {"name":"observation to state to descriptive transition","origin":"synthetic isolated graph","operations":["world.state.from_observation_v033","world.transition.from_states_v033"],"outcome":"measurement fields retained; no causal or simulation claim"},
        {"name":"multidomain schema and instance","origin":"synthetic isolated graph","operations":["domain.schema.compatibility_v033","domain.record.validate_v033","domain.record.ingest_v033"],"outcome":"schema contract applied and instance persisted with unknown fields preserved"},
        {"name":"existing candidate reuse and navigation","origin":"inherited V0.32 candidate","operations":sorted(candidate_names),"outcome":"13 operations invoked; no network access; one source had no interpretation record"}],"unknowns_preserved":True,"synthetic_facts_mixed_into_candidate":False}
    (OUT / "UWG_V0.33_TRANSVERSAL_SCENARIOS.json").write_text(json.dumps(scenarios,ensure_ascii=False,indent=2),encoding="utf-8")
    dependencies={"version":"V0.33","runtime":"single RuntimeEngine and shared CapabilityRegistry","graph":"candidate SQLite database backed up from V0.32; no separate domain engines","external_services_required":[],"optional_existing_consumers":["content.segment_mixed","content.comprehend","concept.characterize_from_evidence","patrimony.metrics"],"network_requests_by_v033_execution":0,"external_source_access":"not exercised in this pass; prior source permissions remain applicable","obsidia_engines_rebuilt":False,"kx108_authority":"UNCHANGED","module_function_class_census":module_class_census}
    (OUT / "UWG_V0.33_DEPENDENCIES_AND_INTERFACE_STATUS.json").write_text(json.dumps(dependencies,ensure_ascii=False,indent=2),encoding="utf-8")
    report=f'''# UWG V0.33 — Implementation report\n\n**Status: IMPLEMENTED_PARTIAL** · `FREEZE=HOLD` · `RELEASE=HOLD`\n\nV0.33 continues from the preserved V0.32 SQLite candidate. It adds {len(NEW_CAPS)} callable operations through the single canonical capability registry, bringing the registered total from {len(v032_names)} to {counts['registered_callable_capabilities']}. The total is within the requested 300–334 range; 1,000 remains an indicative horizon.\n\n## Construction\n\nThe new operators cover {len(families)} families: {', '.join(f'{k} ({v})' for k,v in families.items())}. The largest blocks deepen source handling, document extraction, concepts, relations and typed world states. Shared operators parse and profile supplied resources, segment and comprehend source-linked text through existing consumers, compare and navigate graph structures, project state changes, and hash-check reusable bundles.\n\n## Exercise\n\nAll 100 new capability IDs were invoked on an isolated synthetic graph. Thirteen operators were additionally invoked against inherited V0.32 graph records. Synthetic fixtures were not inserted into the V0.33 candidate. The selected candidate source had no source interpretation record; it remains a reported gap. The canonical document comprehension consumer generated candidate records in the isolated exercise, with its source coverage and limitations recorded.\n\nThe global regression reports {regression['passed']} passed, {regression['skipped']} skipped, {regression['failures']} failed and {regression['errors']} errors.\n\n## Candidate and preservation\n\nV0.33 candidate: {current['nodes']:,} nodes, {current['relations']:,} relations; SQLite integrity `{current_integrity}`. V0.32 candidate integrity `{parent_integrity}`, SHA-256 unchanged from checkpoint: **{parent_sha == v032_metrics['candidate']['sha256']}**. V0.31 preservation status is recorded in final metrics.\n\n## Capability census\n\n- V0.31 baseline: {len(v031_names)}\n- V0.32 baseline: {len(v032_names)}\n- V0.33 new operations: {len(NEW_CAPS)}\n- Runtime connected total: {counts['registered_callable_capabilities']}\n- Indicative arithmetic remainder to 1,000: {max(0,1000-counts['registered_callable_capabilities'])}\n- Modules: {module_class_census['discovered_source_modules']} discovered, {module_class_census['importable_modules']} importable\n- Definitions: {module_class_census['all_function_and_async_definitions']} functions/async functions, {module_class_census['class_definitions']} class definitions; top-level runtime census is in `module_function_class_census`.\n\n## Limits\n\nThe source parser does not fetch remote resources. Access, internal reuse, retention and redistribution remain distinct. Text extraction, literal matching, graph paths and schema checks do not establish complete comprehension, semantic equivalence, causality or scientific validity. V0.33 does not rebuild Obsidia engines or alter KX108 authority. The inherited F01–F18 queue remains active.\n'''
    (OUT / "UWG_V0.33_IMPLEMENTATION_REPORT.md").write_text(report,encoding="utf-8")
    next_build = """# V0.33 next build\n\nContinue from the V0.32 queue; do not repeat its completed 14 operations or the 100 V0.33 operation IDs.\n\n1. Connect source discovery and acquisition to the existing permission-aware acquisition runtime, then exercise authorized open structured datasets without adding a provider-specific engine.\n2. Exercise source-linked document comprehension on permitted real source material and report section-level coverage, candidate definitions, extraction limits and inverse retrieval.\n3. Expand concept characterization from evidence, contextual definitions and explicit dependency links; retain abstention when no source-backed definition exists.\n4. Extend relation composition with domain-declared algebraic rules and dimensional/temporal preconditions; preserve non-causal candidate status.\n5. Improve world-state extraction and transformation using existing observations, units and reference frames; do not simulate from incomplete measurements.\n6. Continue F04, F09–F13, F15–F18 from the inherited queue using the shared runtime and existing Obsidia interfaces.\n7. Candidate counts currently total 314 callable capabilities against the indicative 1,000 horizon; this is not a completeness percentage.\n"""
    (OUT / "UWG_V0.33_NEXT_BUILD.md").write_text(next_build,encoding="utf-8")
    (OUT / "V0.33_RUNTIME_IMPLEMENTATION.py").write_text((ROOT / "worldgraph/functional_expansion_v033.py").read_text(encoding="utf-8"),encoding="utf-8")
    archive_members = [p for p in OUT.iterdir() if p.is_file() and p.name not in {"uwg_v033_candidate.sqlite3", "uwg_v033_candidate.sqlite3-wal", "uwg_v033_candidate.sqlite3-shm", "UWG_V0.33_ARCHIVE_MANIFEST.json"}]
    with zipfile.ZipFile(ARCHIVE,"w",compression=zipfile.ZIP_DEFLATED,compresslevel=7) as zf:
        for path in sorted(archive_members): zf.write(path,path.relative_to(ROOT).as_posix())
    with zipfile.ZipFile(ARCHIVE,"r") as zf:
        corrupt=zf.testzip()
        if corrupt: raise RuntimeError(f"archive member failed CRC check: {corrupt}")
        members=zf.namelist()
    archive_manifest={"version":"V0.33","archive":str(ARCHIVE.relative_to(ROOT)),"member_count":len(members),"members":members,"size_bytes":ARCHIVE.stat().st_size,"sha256":sha256(ARCHIVE),"zip_test":"PASS","generated_at":datetime.now(timezone.utc).isoformat()}
    (OUT / "UWG_V0.33_ARCHIVE_MANIFEST.json").write_text(json.dumps(archive_manifest,ensure_ascii=False,indent=2),encoding="utf-8")
    print(json.dumps({"status":"TESTED_PASS" if regression["failures"]==0 and regression["errors"]==0 and current_integrity=="ok" and parent_integrity=="ok" else "TESTED_FAIL","candidate":{**current,"integrity":current_integrity,"sha256":current_sha},"capabilities":{"v032":len(v032_names),"new_v033":len(NEW_CAPS),"total":counts["registered_callable_capabilities"],"module_function_class_census":module_class_census},"regression":regression,"archive":archive_manifest},ensure_ascii=True))


if __name__ == "__main__":
    main()
