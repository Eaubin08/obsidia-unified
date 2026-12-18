from __future__ import annotations

import json
from pathlib import Path

from worldgraph.runtime import RuntimeContext, RuntimeEngine

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "artifacts/v0.33"
DB = OUT / "uwg_v033_candidate.sqlite3"


def main():
    engine = RuntimeEngine(DB)
    ctx = RuntimeContext(engine.store, "v033-existing-candidate-exercise")
    receipts = []
    def run(name, payload, data_origin="persisted_candidate"):
        result = engine.registry.invoke(name, ctx, payload)
        receipts.append({"capability": name, "status": result.get("status", "EXECUTED") if isinstance(result, dict) else "EXECUTED", "data_origin": data_origin,
                         "input_record_ids": [value for key, value in payload.items() if key.endswith("_id") and isinstance(value, str)],
                         "output_keys": sorted(result.keys()) if isinstance(result, dict) else [],
                         "result_summary": {k: result[k] for k in ("count", "matches", "candidate_count", "path_count", "interpretation_count", "statuses", "missing", "unresolved_paths", "paths_executed", "network_request_performed", "scientific_equivalence", "semantic_equivalence") if isinstance(result, dict) and k in result}})
        return result
    try:
        src_row = engine.store.db.execute("SELECT payload FROM nodes WHERE kind='source' ORDER BY updated_at DESC LIMIT 1").fetchone()
        source = json.loads(src_row[0]) if src_row else None
        concept_row = engine.store.db.execute("SELECT payload FROM nodes WHERE kind='concept' AND lower(payload) NOT LIKE '%fixture%' ORDER BY updated_at DESC LIMIT 1").fetchone()
        concept = json.loads(concept_row[0]) if concept_row else None
        edge_row = engine.store.db.execute("SELECT payload FROM edges WHERE source NOT LIKE 'fixture:%' AND target NOT LIKE 'fixture:%' ORDER BY rowid DESC LIMIT 1").fetchone()
        edge = json.loads(edge_row[0]) if edge_row else None
        schema_rows = engine.store.db.execute("SELECT id FROM nodes WHERE kind='domain_schema_v032' ORDER BY rowid DESC LIMIT 10").fetchall()
        schema_ids = [r[0] for r in schema_rows]
        path_row = engine.store.db.execute("SELECT id FROM nodes WHERE kind IN ('path','exploration_path','dynamic_path_candidate') AND lower(payload) NOT LIKE '%fixture%' ORDER BY updated_at DESC LIMIT 1").fetchone()
        if source:
            run("source.cache.search_v033", {"query": source.get("title") or source.get("uri") or "source", "limit": 10})
            run("source.interpretation.coverage_v033", {"source_id": source["id"]})
            run("source.versions.compare_v033", {"source_ids": [source["id"]]})
        if concept:
            run("document.concept.reverse_search_v033", {"query": concept.get("label") or concept.get("id"), "limit": 10})
            run("concept.characterize.persisted_v033", {"concept_id": concept["id"]})
            run("concept.dependencies.closure_v033", {"concept_id": concept["id"], "depth": 2})
        if edge:
            run("relation.path.search_v033", {"source_id": edge["subject_id"], "target_id": edge["object_id"], "depth": 3})
            run("relation.adjacency.build_v033", {"record_ids": [edge["subject_id"], edge["object_id"]]})
            run("relation.evidence.qualify_v033", {"relation": edge})
        if concept and schema_ids:
            run("domain.record.project_v033", {"record_id": concept["id"], "schema_ids": schema_ids[:3]})
        if path_row:
            run("paths.reuse.find_v033", {"query": "knowledge source exploration path", "target_id": path_row[0]})
            run("paths.coverage.assess_v033", {"path_id": path_row[0]})
        if source:
            run("world.object.describe_v033", {"record_id": source["id"]})
    finally:
        engine.close()
    result = {"version": "V0.33", "status": "EXECUTED", "candidate_data_used": True, "synthetic_data_used": False,
              "network_request_performed": False, "receipts": receipts, "capabilities_exercised": sorted({x["capability"] for x in receipts})}
    (OUT / "UWG_V0.33_CANDIDATE_EXECUTION_RECEIPTS.json").write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps({"status": result["status"], "count": len(receipts), "capabilities": result["capabilities_exercised"]}, ensure_ascii=True))


if __name__ == "__main__":
    main()
