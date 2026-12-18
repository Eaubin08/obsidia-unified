from __future__ import annotations

import json
from pathlib import Path
from worldgraph.contracts import RevisionRecord
from worldgraph.runtime import RuntimeEngine


def correct(record, update, reason):
    previous = record
    revised = json.loads(json.dumps(record))
    update(revised)
    return previous, revised


def main():
    engine = RuntimeEngine("artifacts/v0.31/uwg_v031_candidate.sqlite3")
    changes = []
    source_id = "d5e87510-9089-5853-ac47-1d96a34a68bd"
    source = engine.store.get_node(source_id)
    if not source:
        raise RuntimeError("OpenStax source record is unavailable")
    def update_source(item):
        policy = {"license": "OpenStax Biology 2e CC BY-NC-SA 4.0",
                  "license_uri": "https://creativecommons.org/licenses/by-nc-sa/4.0/",
                  "noncommercial": True, "share_alike": True,
                  "terms_url": "https://help.openstax.org/s/article/Licensing-information-of-OpenStax-textbooks",
                  "attribution": "OpenStax, Biology 2e, Rice University; title, authors and source URL retained.",
                  "provider": "OpenStax", "independence_group": "OpenStax Biology 2e",
                  "source_role": "secondary", "parent_source_uris": []}
        item.setdefault("metadata", {})["source_policy"] = policy
        item.setdefault("access_conditions", {})["source_policy"] = policy
    previous, revised = correct(source, update_source, "Correct initial license classification to current OpenStax Biology 2e notice")
    engine.store.save_revision(RevisionRecord(record_id=source_id, previous=previous, revised=revised,
        reason="Corrected OpenStax Biology 2e license to CC BY-NC-SA 4.0; noncommercial, attribution and share-alike terms retained.",
        actor="worldgraph_source_rights_metadata_correction"))
    engine.store.put_node(revised, "source")
    changes.append({"record_id": source_id, "kind": "source", "corrected_fields": ["metadata.source_policy", "access_conditions.source_policy"]})

    job_id = "523b017a-5000-589e-b8cb-e326552e6269"
    job = engine.store.get_node(job_id)
    if job:
        def update_job(item):
            item["redistribution_status"] = "CC BY-NC-SA 4.0; noncommercial, attribution and share-alike"
            item["source_policy"] = {"license": "CC BY-NC-SA 4.0", "license_uri": "https://creativecommons.org/licenses/by-nc-sa/4.0/",
                                     "noncommercial": True, "share_alike": True,
                                     "terms_url": "https://help.openstax.org/s/article/Licensing-information-of-OpenStax-textbooks",
                                     "attribution_required": True, "raw_body_persisted": False}
        previous, revised = correct(job, update_job, "Correct campaign item license to the current OpenStax Biology 2e license")
        engine.store.save_revision(RevisionRecord(record_id=job_id, previous=previous, revised=revised,
            reason="Corrected OpenStax Biology 2e campaign license metadata to CC BY-NC-SA 4.0.",
            actor="worldgraph_source_rights_metadata_correction"))
        engine.store.put_node(revised, "scientific_acquisition_job")
        changes.append({"record_id": job_id, "kind": "scientific_acquisition_job", "corrected_fields": ["source_policy", "redistribution_status"]})

    artifact = Path("artifacts/v0.31/V0.31_OPENSTAX_EVOLUTION.json")
    if artifact.exists():
        report = json.loads(artifact.read_text(encoding="utf-8"))
        report["license"] = "CC BY-NC-SA 4.0"
        report["license_correction"] = {"previous_classification": "CC BY 4.0",
                                         "corrected_classification": "CC BY-NC-SA 4.0",
                                         "correction_basis": "current OpenStax Biology 2e licensing notice",
                                         "metadata_revised_with_history": True}
        artifact.write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
    Path("artifacts/v0.31/V0.31_OPENSTAX_LICENSE_CORRECTION.json").write_text(json.dumps({
        "status": "IMPLEMENTED", "source_id": source_id, "changes": changes,
        "license": "CC BY-NC-SA 4.0", "terms": ["noncommercial", "attribution", "share-alike"],
        "evidence_uri": "https://openstax.org/books/biology-2e/pages/preface",
        "history_preserved_as_revision": True, "raw_content_retained": False,
    }, ensure_ascii=False, indent=2), encoding="utf-8")
    engine.close()
    print(json.dumps({"status": "IMPLEMENTED", "changes": changes}))


if __name__ == "__main__":
    main()
