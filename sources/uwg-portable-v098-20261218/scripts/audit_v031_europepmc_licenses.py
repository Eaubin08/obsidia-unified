from __future__ import annotations

import json
from pathlib import Path
from worldgraph.contracts import RevisionRecord
from worldgraph.runtime import RuntimeEngine


def main():
    engine = RuntimeEngine("artifacts/v0.31/uwg_v031_candidate.sqlite3")
    changed = []
    retained = []
    rows = engine.store.db.execute("SELECT payload FROM nodes WHERE kind='source_interpretation'").fetchall()
    for (payload,) in rows:
        interpretation = json.loads(payload)
        if interpretation.get("schema_id") != "europepmc.fulltext-jats.v1":
            continue
        source_id = interpretation.get("source_id", "")
        source = engine.store.get_node(source_id) or {}
        source_meta = source.get("metadata", {}) or {}
        policy = source_meta.get("source_policy", {}) if isinstance(source_meta, dict) else {}
        item_evidence = policy.get("article_license_verification", {}) if isinstance(policy, dict) else {}
        counts = interpretation.get("counts", {}) or {}
        embedded_license = int(counts.get("cc_license_link_count", 0) or counts.get("license_uris", 0)) > 0
        verified = isinstance(item_evidence, dict) and item_evidence.get("verification_status") == "verified"
        if interpretation.get("status") == "FACT_REFERENCE_ONLY":
            retained.append({"source_id": source_id, "status": "FACT_REFERENCE_ONLY",
                             "license_basis": "reference only; no semantic ingestion counted"})
            continue
        if embedded_license or verified:
            retained.append({"source_id": source_id, "status": interpretation.get("status"),
                             "license_basis": "embedded" if embedded_license else "article-specific evidence"})
            continue
        if interpretation.get("status") != "FACT_REFERENCE_ONLY":
            previous = interpretation
            revised = json.loads(json.dumps(previous))
            revised["status"] = "FACT_REFERENCE_ONLY"
            revised["warnings"] = list(dict.fromkeys([*(revised.get("warnings") or []),
                "Administrative license audit: individual article reuse evidence is not persisted; retained source-derived records are not counted as complete native understanding pending license verification."]))
            revised["license_review_status"] = "LICENSE_EVIDENCE_NOT_PERSISTED"
            engine.store.save_revision(RevisionRecord(record_id=interpretation["id"], previous=previous, revised=revised,
                reason="Fail-closed article-level rights audit; preserve all records while demoting unsupported interpretation status.",
                actor="worldgraph_europepmc_license_audit"))
            engine.store.put_node(revised, "source_interpretation")
            changed.append({"source_id": source_id, "interpretation_id": interpretation["id"],
                            "previous_status": previous.get("status"), "status": "FACT_REFERENCE_ONLY",
                            "retained_semantic_record_count": len(previous.get("semantic_record_ids", [])),
                            "source_uri": source.get("uri"), "source_body_persisted": False})
    report = {"status": "IMPLEMENTED", "audit_rule": "No native full-text interpretation without embedded CC BY URL or matching item-specific verification evidence.",
              "new_statuses": changed, "already_reference_only_or_verified": retained,
              "historical_reclassification_revisions": [
                  {"record_id": json.loads(payload).get("record_id"),
                   "previous_status": (json.loads(payload).get("previous") or {}).get("status"),
                   "revised_status": (json.loads(payload).get("revised") or {}).get("status")}
                  for (payload,) in engine.store.db.execute("SELECT payload FROM revisions")
                  if json.loads(payload).get("actor") == "worldgraph_europepmc_license_audit"],
              "deleted_records": 0, "raw_source_bodies_retained": 0,
              "notes": ["Historical semantic records remain in the graph for audit and provenance.",
                        "FACT_REFERENCE_ONLY is not counted as complete native understanding.",
                        "A future verified item-level rights source may revise this status."]}
    Path("artifacts/v0.31/V0.31_EUROPEPMC_LICENSE_AUDIT.json").write_text(
        json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
    engine.close()
    print(json.dumps({"status": report["status"], "new_fact_reference_only": len(changed),
                      "verified_or_already_reference_only": len(retained), "deleted": 0}))


if __name__ == "__main__":
    main()
