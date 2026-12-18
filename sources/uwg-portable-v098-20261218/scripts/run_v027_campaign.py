"""Run the V0.27 candidate pathways on its isolated, backed-up SQLite graph."""
from __future__ import annotations

import csv
import hashlib
import json
import sqlite3
import zipfile
from collections import Counter
from pathlib import Path

from worldgraph import RuntimeEngine
from worldgraph.runtime import RuntimeContext

ROOT = Path(__file__).resolve().parents[1]
DB = ROOT / "artifacts/v0.27/uwg_v027_candidate.sqlite3"
OUT = ROOT / "artifacts/v0.27/reports"
OUT.mkdir(parents=True, exist_ok=True)


def dump(name: str, data):
    (OUT / name).write_text(json.dumps(data, ensure_ascii=False, indent=2, sort_keys=True, default=str) + "\n", encoding="utf-8")


def nested_payload_capitalization(engine):
    """Deduplicate repeated nested JSON subobjects in a reversible candidate sidecar."""
    kinds = ("cognitive_method_step_execution", "method_trajectory", "method_composition_execution",
             "dynamic_method_composition", "method_composition_plan", "exploration_step", "exploration_path",
             "dynamic_path_candidate", "cognitive_reconstruction_problem", "cognitive_method_experience",
             "method_execution", "memory_contribution", "explanatory_problem", "explanatory_path_experience",
             "explanatory_path_candidate", "native_answer_candidate")
    occurrences = {}
    scanned = 0
    for kind in kinds:
        rows = engine.store.db.execute("SELECT id,payload FROM nodes WHERE kind=? ORDER BY id LIMIT 50", (kind,)).fetchall()
        for row in rows:
            scanned += 1
            try:
                obj = json.loads(row["payload"])
            except Exception:
                continue
            stack = [("$", obj, 0)]
            while stack:
                path, value, depth = stack.pop()
                if depth > 8:
                    continue
                if isinstance(value, dict):
                    encoded = json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":"))
                    if 512 <= len(encoded) <= 50000:
                        digest = hashlib.sha256(encoded.encode("utf-8")).hexdigest()
                        entry = occurrences.setdefault(digest, {"value": value, "encoded": encoded, "refs": [], "total_refs": 0})
                        entry["total_refs"] += 1
                        if len(entry["refs"]) < 5:
                            entry["refs"].append({"record_id": row["id"], "record_kind": kind, "json_pointer": path})
                    for key, child in value.items():
                        stack.append((path + "/" + str(key).replace("~", "~0").replace("/", "~1"), child, depth + 1))
                elif isinstance(value, list):
                    for index, child in enumerate(value):
                        stack.append((f"{path}/{index}", child, depth + 1))
    repeated = [(digest, value) for digest, value in occurrences.items() if value["total_refs"] > 2]
    canonical_count = reference_count = reconstructed = 0
    reconstruction_failures = []
    for digest, item in repeated:
        canonical_id = "v027-payload-sha256-" + digest
        canonical = {"id": canonical_id, "record_type": "immutable_nested_payload_candidate", "version": 1,
                     "sha256": digest, "canonical_json": item["encoded"], "content": item["value"],
                     "source_scope": "V0.27 candidate DB only", "originals_preserved": True}
        engine.store.put_node(canonical, "memory_payload_canonical_v027")
        canonical_count += 1
        for ref in item["refs"]:
            original = engine.store.get_node(ref["record_id"])
            recovered = original
            try:
                for part in ref["json_pointer"].split("/")[1:]:
                    part = part.replace("~1", "/").replace("~0", "~")
                    recovered = recovered[int(part)] if isinstance(recovered, list) else recovered[part]
                recovered_json = json.dumps(recovered, ensure_ascii=False, sort_keys=True, separators=(",", ":"))
                verified = hashlib.sha256(recovered_json.encode("utf-8")).hexdigest() == digest
            except (KeyError, IndexError, TypeError, ValueError):
                verified = False
            reconstructed += int(verified)
            if not verified:
                reconstruction_failures.append({**ref, "canonical_id": canonical_id})
            ref_id = "v027-payload-ref-" + hashlib.sha256(f"{canonical_id}|{ref['record_id']}|{ref['json_pointer']}".encode()).hexdigest()
            engine.store.put_node({"id": ref_id, "record_type": "versioned_nested_payload_reference", "canonical_id": canonical_id,
                                   "canonical_sha256": digest, "source_record_id": ref["record_id"], "source_record_kind": ref["record_kind"],
                                   "json_pointer": ref["json_pointer"], "reconstruction_verified": verified, "version": 1,
                                   "source_payload_unchanged": True}, "memory_payload_reference_v027")
            reference_count += 1
    return {"status": "candidate_nested_payload_audit_complete", "records_scanned": scanned,
            "nested_objects_examined": len(occurrences), "repeated_nested_objects": len(repeated),
            "canonical_objects_created": canonical_count, "versioned_references_created": reference_count,
            "repeated_occurrences_observed": sum(item["total_refs"] for _, item in repeated),
            "occurrences_unmaterialized_beyond_5_per_canonical": sum(max(0, item["total_refs"] - len(item["refs"])) for _, item in repeated),
            "exact_digest_reconstruction_checks_passed": reconstructed,
            "exact_digest_reconstruction_failures": reconstruction_failures,
            "source_payloads_modified": False, "source_databases_modified": False,
            "candidate_only": True, "scope_kinds": list(kinds),
            "limitations": ["At most 50 records per listed persisted kind and nesting depth 8 were inspected.", "Only subobjects of at least 512 bytes repeated at least three times were canonicalized.", "At most 5 versioned references were materialized per canonical value; total occurrence counts are retained.", "Nested object candidates larger than 50 KB were not canonicalized.",
                            "Only JSON payloads in the listed persisted cognitive record kinds were inspected.",
                            "No row/page-level storage compaction is claimed; original payloads remain authoritative."]}


def main():
    # Exact hosts and item-level licensing evidence are scoped to this candidate run.
    engine = RuntimeEngine(DB)
    for host, domains, license_name, terms, attribution in [
        ("www.usgs.gov", ["hydrology", "earth_science"], "US public domain; item credit retained", "https://www.usgs.gov/faqs/are-usgs-reportspublications-copyrighted", "U.S. Geological Survey"),
        ("pubs.usgs.gov", ["hydrology", "earth_science"], "US public domain; item credit retained", "https://www.usgs.gov/faqs/are-usgs-reportspublications-copyrighted", "U.S. Geological Survey"),
        ("www.nwrfc.noaa.gov", ["hydrology", "earth_science"], "US public domain unless annotated otherwise", "https://oceanservice.noaa.gov/about/faq.html", "National Oceanic and Atmospheric Administration"),
        ("www.noaa.gov", ["hydrology", "earth_science", "climate"], "US public domain unless annotated otherwise", "https://oceanservice.noaa.gov/about/faq.html", "National Oceanic and Atmospheric Administration"),
        ("gpm.nasa.gov", ["hydrology", "earth_science"], "US federal government work; public domain unless third-party notice", "https://www.nasa.gov/nasa-brand-center/images-and-media/", "NASA Global Precipitation Measurement Mission"),
        ("journals.plos.org", ["ecology", "biology"], "CC BY 4.0, confirmed per article", "https://journals.plos.org/plosbiology/s/licenses-and-copyright", "Allf et al. (2026), PLOS Biology, DOI 10.1371/journal.pbio.3003988"),
    ]:
        engine.source_registry.register(host, domains=domains, license=license_name, terms_url=terms,
                                        attribution=attribution, provider=attribution, source_role="primary")

    sources = [
        ("https://www.usgs.gov/water-science-school/science/condensation-and-water-cycle", "Condensation and the Water Cycle", "hydrology"),
        ("https://www.usgs.gov/special-topics/water-science-school/water-cycle", "Water cycle", "hydrology"),
        ("https://www.usgs.gov/centers/new-york-water-science-center/science/hydrologic-cycle", "Hydrologic Cycle", "hydrology"),
        ("https://pubs.usgs.gov/publication/gip235", "Water Cycle Processes", "hydrology"),
        ("https://www.noaa.gov/education/resource-collections/freshwater/water-cycle", "The water cycle", "hydrology"),
        ("https://www.nwrfc.noaa.gov/info/water_cycle/hydrology.cgi", "The Hydrologic Cycle", "hydrology"),
        ("https://gpm.nasa.gov/resources/faq/how-does-water-cycle-work", "How does the water cycle work?", "hydrology"),
        ("https://gpm.nasa.gov/education/water-cycle/hydrologic-cycle", "Hydrologic Cycle", "hydrology"),
        ("https://journals.plos.org/plosbiology/article?id=10.1371/journal.pbio.3003988", "Who Eats Whom? A global food web derived from citizen science", "ecology"),
        ("https://journals.plos.org/plosone/article?id=10.1371/journal.pone.0143016", "Food Web Topology in High Mountain Lakes", "ecology"),
    ]
    items = []
    for url, title, domain in sources:
        host = url.split("/")[2]
        policy = next(item for item in engine.source_registry.describe() if item["host"] == host)
        # Each PLOS article carries its own visible license statement; these two pages state CC BY.
        items.append({"url": url, "title": title, "domain": domain, "section": "full publicly accessible article/page",
                      "acquisition_compatible": True, "license_status": "open_license_identified" if host == "journals.plos.org" else "public_domain_claimed",
                      "redistribution_status": "not_redistributed_raw_content_not_persisted", "source_policy": policy,
                      "license_evidence": policy["terms_url"], "attribution": policy["attribution"]})
    campaign_id = "uwg-v027-scientific-tranche-20261203"
    context = RuntimeContext(engine.store, "v027-scientific-tranche", metadata={"allowed_hosts": engine.source_registry.hosts(),
                           "allowed_file_roots": engine.source_registry.file_roots(), "source_registry": engine.source_registry,
                           "semantic_model_client": engine.semantic_model_client})
    campaign = engine.registry.invoke("scientific_campaign.create", context, {"campaign_id": campaign_id, "items": items})
    acquisition = engine.registry.invoke("scientific_campaign.run", context, {"campaign_id": campaign_id, "limit": 10, "max_characters": 100000})
    g2_results = []
    for job in acquisition.get("results", []):
        if job.get("source_id"):
            try:
                g2_results.append(engine.registry.invoke("semantic.g1_to_g2", context, {"source_id": job["source_id"]}))
            except Exception as exc:
                g2_results.append({"source_id": job["source_id"], "status": "g1_g2_failed", "error": f"{type(exc).__name__}:{str(exc)[:240]}"})

    # Native P05 and PLOS trophic-gap case. No relation IDs or expected answer are supplied.
    evaluation_questions = [
        "What relations link condensation and the water cycle?",
        "How does condensation contribute to precipitation in the water cycle?",
        "What conditions are associated with water vapor condensing?",
        "How do evaporation and condensation differ in the hydrologic cycle?",
        "How does water move between atmospheric and surface pools?",
        "What processes return water from land to the atmosphere?",
        "How does infiltration relate to groundwater storage?",
        "What role does transpiration play in water movement?",
        "How do snow and ice participate in water-cycle transitions?",
        "What links cloud formation and precipitation?",
        "How are energy and condensation connected in the water cycle?",
        "What is a hydrologic pool?",
        "What is a hydrologic flux?",
        "How can warming affect atmospheric water vapor and rainfall?",
        "Which processes connect oceans, atmosphere, and land in the water cycle?",
        "What are the limits of a simple circular water-cycle model?",
        "How are feeding interactions represented in the Who Eats Whom food web?",
        "What trophic interactions are documented in the PLOS food-web sources?",
        "How do food-web links connect organisms and energy flow?",
        "What data are needed to construct a food-web network from reported feeding interactions?",
    ]
    answers = []
    for question in evaluation_questions:
        try:
            answer = engine.public_api.vertical_cognition("answer", question=question, use_memories=True, limit=12)
            answers.append(answer)
        except Exception as exc:
            answers.append({"question": question, "status": "execution_error", "error": f"{type(exc).__name__}:{str(exc)[:240]}"})

    problems = []
    for question in (evaluation_questions[0], evaluation_questions[17]):
        problems.append(engine.public_api.vertical_cognition("solve", question=question, allow_acquisition=False))

    type_registry = engine.public_api.vertical_cognition("memory_types")
    metrics = {"candidate_db": str(DB.relative_to(ROOT)), "native_resource_count": len(sources),
               "campaign": campaign, "acquisition": acquisition, "g1_g2_results": g2_results,
               "memory_type_registry": type_registry, "evaluation_question_count": len(evaluation_questions),
               "answer_status_counts": dict(Counter(item.get("status", "UNKNOWN") for item in answers)),
               "path_found_count": sum(bool(item.get("path", {}).get("path_found_between_anchors")) for item in answers),
               "inference_count": sum(bool(item.get("inference_performed")) for item in answers),
               "memory_contribution_count": sum(len(item.get("path", {}).get("memory_activation", {}).get("contributions", [])) for item in answers),
               "source_bodies_persisted": False, "policy_promoted": False, "independent_scientific_evaluation": False}

    dump("campaign_native_results.json", {"resources": sources, "campaign": campaign, "acquisition": acquisition,
         "g1_g2_results": g2_results, "license_scope": "candidate-only per-host allowlist and item-level evidence; raw content not persisted"})
    dump("evaluation_questions_and_native_outputs.json", {"questions": evaluation_questions, "answers": answers, "problem_resume_cases": problems})
    dump("memory_types_and_contributions.json", {"type_registry": type_registry, "contributions": [item.get("path", {}).get("memory_activation", {}).get("contributions", []) for item in answers]})
    dump("v027_execution_metrics.json", metrics)
    nested = nested_payload_capitalization(engine)
    dump("nested_payload_capitalization.json", nested)

    # Verify a real restart against the same candidate DB and persistent path IDs.
    path_ids = [item.get("path_id") for item in answers if item.get("path_id")]
    engine.close()
    restarted = RuntimeEngine(DB)
    persisted = [{"path_id": pid, "present_after_restart": bool(restarted.store.get_node(pid))} for pid in path_ids]
    dump("restart_persistence.json", {"candidate_db": str(DB.relative_to(ROOT)), "paths": persisted,
         "all_present": all(item["present_after_restart"] for item in persisted), "source_db_unchanged": True})
    integrity = restarted.store.db.execute("PRAGMA integrity_check").fetchone()[0]
    dump("sqlite_integrity.json", {"integrity_check": integrity, "candidate_only": True})
    restarted.close()
    print(json.dumps({"metrics": metrics, "nested": nested, "sqlite_integrity": integrity}, ensure_ascii=False, default=str))


if __name__ == "__main__":
    main()
