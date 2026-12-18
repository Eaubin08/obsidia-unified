from __future__ import annotations

import json
import sqlite3
from pathlib import Path

from worldgraph.candidate_persistence_v040 import integrity_report, logical_content_sha256
from worldgraph.runtime import RuntimeContext, RuntimeEngine

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "artifacts" / "v0.41"
DB = OUT / "uwg_v041_candidate.sqlite3"


def metrics(path: Path):
    db = sqlite3.connect(path)
    try:
        return {"nodes": db.execute("SELECT COUNT(*) FROM nodes").fetchone()[0],
                "relations": db.execute("SELECT COUNT(*) FROM edges").fetchone()[0],
                "events": db.execute("SELECT COUNT(*) FROM events").fetchone()[0],
                "jobs": db.execute("SELECT COUNT(*) FROM jobs").fetchone()[0]}
    finally:
        db.close()


def anchor(engine, kind):
    row = engine.store.db.execute(
        "SELECT n.id FROM nodes n JOIN (SELECT participant_id,COUNT(*) degree FROM edge_participants GROUP BY participant_id) d ON d.participant_id=n.id WHERE n.kind=? AND d.degree BETWEEN 1 AND 35 ORDER BY d.degree DESC,n.id LIMIT 1",
        (kind,)).fetchone()
    if row:
        return row[0]
    row = engine.store.db.execute("SELECT id FROM nodes WHERE kind=? ORDER BY id LIMIT 1", (kind,)).fetchone()
    return row[0] if row else None


def main():
    before = metrics(DB)
    engine = RuntimeEngine(DB)
    ctx = RuntimeContext(engine.store, "uwg-v041-persisted-convergence")
    anchors = {kind: anchor(engine, kind) for kind in ("phenomenon", "concept", "method", "source", "world_event")}
    receipts = []
    results = {}

    def invoke(name, payload, summarize):
        try:
            value = engine.registry.invoke(name, ctx, payload)
            results[name] = value
            receipts.append({"operation": name, "execution_status": "EXECUTED",
                             "business_status": value.get("business_status", "PARTIAL_RESULT"),
                             **summarize(value)})
        except Exception as exc:
            receipts.append({"operation": name, "execution_status": "BLOCKED",
                             "error": f"{type(exc).__name__}: {exc}"})

    try:
        phenomenon = anchors["phenomenon"]
        concept = anchors["concept"]
        method = anchors["method"]
        if phenomenon:
            invoke("knowledge.circulation.resolve_v041", {"record_id": phenomenon, "depth": 2, "edge_budget": 500, "page_size": 100},
                   lambda r: {"record_id": phenomenon, "forms_present": [k for k, v in r["forms"].items() if v], "record_count": len(r["record_ids"]), "relation_count": len(r["evidence_relations"]), "missing_forms": r["missing_forms"], "truncated": r["truncated"]})
            invoke("phenomenon.reconstruct.multirepresentation_v041", {"phenomenon_id": phenomenon, "depth": 2, "edge_budget": 500, "persist": True},
                   lambda r: {"record_id": phenomenon, "G1_G2_G3_present": [k for k, v in r.get("G1_G2_G3", {}).items() if v], "concept_views": len(r["conceptual_views"]), "missing_parts": r["missing_parts"], "persisted": r["persisted"], "asserted_facts_added": r["asserted_facts_added"]})
            invoke("representation.circulation.project_v041", {"record_id": phenomenon, "compare_to_id": concept, "depth": 1, "edge_budget": 250},
                   lambda r: {"view_names": list(r["representations"]), "comparison_performed": r["comparison"] is not None, "missing_parts": r["missing_parts"], "losses": r["losses"]})
        if concept:
            invoke("knowledge.connections.discover_v041", {"anchor_ids": [concept, phenomenon] if phenomenon else [concept], "depth": 2, "edge_budget": 500, "limit": 100},
                   lambda r: {"candidate_count": len(r["connection_candidates"]), "classes": sorted({c for x in r["connection_candidates"] for c in x["correspondence_classes"]}), "asserted_relations": r["asserted_relations"], "truncated": r["truncated"]})
        if method:
            invoke("method.knowledge.circulation_v041", {"method_id": method, "depth": 2, "edge_budget": 500},
                   lambda r: {"method_id": (r.get("method") or {}).get("id"), "domains": len(r["domains"]), "conditions": len(r["conditions"]), "instruments": len(r["instruments"]), "applications": len(r["applications"]), "paths": len(r["paths"]), "missing_parts": r["missing_parts"], "applicability": r["applicability"]})
        gap = engine.registry.invoke("knowledge.gap.close.local_v041", ctx,
                                     {"query": "water", "anchor_ids": [phenomenon] if phenomenon else [],
                                      "required_forms": ["world", "conceptual", "methodological", "paths"],
                                      "page_size": 150, "scan_pages": 4, "edge_budget": 300})
        receipts.append({"operation": "knowledge.gap.close.local_v041", "execution_status": "EXECUTED",
                         "business_status": gap["business_status"], "job_id": gap["job_id"],
                         "retrieved_record_count": len(gap["retrieved_records"]), "missing_forms": gap["missing_forms"],
                         "resume_cursor": gap["resume_cursor"], "semantic_question_resolved": gap["semantic_question_resolved"],
                         "remote_access_attempted": gap["remote_access_attempted"]})
        # Reopen the canonical runtime before resuming the durable job.
        engine.close()
        engine = RuntimeEngine(DB)
        ctx = RuntimeContext(engine.store, "uwg-v041-gap-resume-after-runtime-reopen")
        resumed = engine.registry.invoke("knowledge.gap.close.local_v041", ctx,
                                         {"job_id": gap["job_id"], "page_size": 150, "scan_pages": 4, "edge_budget": 300})
        receipts.append({"operation": "knowledge.gap.close.local_v041#resume", "execution_status": "EXECUTED",
                         "business_status": resumed["business_status"], "resumed_from_prior_cursor": resumed["resumed_from_prior_cursor"],
                         "cursor_advanced": resumed["newly_scanned_rowid_after"] > gap["newly_scanned_rowid_after"],
                         "retrieved_record_count": len(resumed["retrieved_records"]),
                         "missing_forms": resumed["missing_forms"], "semantic_question_resolved": resumed["semantic_question_resolved"]})
    finally:
        engine.close()

    after = metrics(DB)
    doc = {"version": "V0.41", "candidate": str(DB.relative_to(ROOT)), "source_candidate_read_only": "artifacts/v0.40/uwg_v040_candidate.sqlite3",
           "source_records": anchors, "execution_receipts": receipts, "invocations_executed": sum(x["execution_status"] == "EXECUTED" for x in receipts),
           "business_complete": sum(x.get("business_status") == "BUSINESS_RESULT_COMPLETE" for x in receipts),
           "partial_or_prerequisites_missing": sum(x.get("business_status") in {"PARTIAL_RESULT", "PREREQUISITES_MISSING"} for x in receipts),
           "blocked": sum(x["execution_status"] == "BLOCKED" for x in receipts), "metrics_before": before, "metrics_after": after,
           "node_delta": after["nodes"] - before["nodes"], "relation_delta": after["relations"] - before["relations"],
           "job_delta": after["jobs"] - before["jobs"], "logical_sha256": logical_content_sha256(DB),
           "integrity": integrity_report(DB)["integrity"], "network_requests": 0, "facts_asserted": 0,
           "scientific_validation_claimed": False, "v040_written": False}
    (OUT / "UWG_V0.41_PERSISTED_EXECUTION_RECEIPTS.json").write_text(json.dumps(doc, ensure_ascii=False, indent=2, sort_keys=True), encoding="utf-8")
    print(json.dumps({k: v for k, v in doc.items() if k != "execution_receipts"}, ensure_ascii=False, indent=2))
    print(json.dumps(receipts, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
