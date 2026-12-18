from __future__ import annotations

import json
import sqlite3
import time
import xml.etree.ElementTree as ET
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile

from worldgraph.patrimony import category_for_kind

ROOT = Path(__file__).resolve().parents[1]
BASE = ROOT / "artifacts" / "v0.30"
DB = BASE / "uwg_v030_candidate.sqlite3"
ZIP_PATH = ROOT / "UWG_V0.30_REPORTS_METRICS.zip"
METRICS_PATH = BASE / "V0.30_FINAL_METRICS.json"
REPORT_PATH = BASE / "V0.30_BUILD_REPORT.md"

INHERITED = {
    "nodes": 137781,
    "relations": 93459,
    "concepts": 7287,
    "entities": 11062,
    "knowledge": 1061,
    "assertions": 5048,
    "semantic_propositions": 3798,
    "methods": 478,
    "summaries": 135,
    "world_events": 58,
    "world_periods": 255,
    "trees": 34,
    "tests_reported_passed": 233,
}


def read_json(name: str) -> dict:
    return json.loads((BASE / name).read_text(encoding="utf-8"))


def test_counts(path: Path) -> dict:
    root = ET.parse(path).getroot()
    suite = root if root.tag == "testsuite" else root.find("testsuite")
    if suite is None:
        raise ValueError("JUnit report contains no testsuite")
    return {
        "tests": int(suite.attrib.get("tests", 0)),
        "failures": int(suite.attrib.get("failures", 0)),
        "errors": int(suite.attrib.get("errors", 0)),
        "skipped": int(suite.attrib.get("skipped", 0)),
        "passed": int(suite.attrib.get("tests", 0))
        - int(suite.attrib.get("failures", 0))
        - int(suite.attrib.get("errors", 0))
        - int(suite.attrib.get("skipped", 0)),
        "report": str(path.relative_to(ROOT)),
    }


def main() -> None:
    uri = DB.resolve().as_uri() + "?mode=ro"
    connection = sqlite3.connect(uri, uri=True, timeout=120)
    connection.execute("PRAGMA query_only=ON")
    started = time.monotonic()
    integrity = connection.execute("PRAGMA integrity_check").fetchone()[0]
    if integrity != "ok":
        raise RuntimeError(f"Candidate integrity check failed: {integrity}")
    integrity_seconds = round(time.monotonic() - started, 3)
    started = time.monotonic()
    node_rows = connection.execute(
        "SELECT kind, COUNT(*), SUM(LENGTH(payload)) FROM nodes GROUP BY kind ORDER BY kind"
    ).fetchall()
    edge_count = int(connection.execute("SELECT COUNT(*) FROM edges").fetchone()[0])
    node_count = sum(int(row[1]) for row in node_rows)
    kinds = {str(kind): int(count) for kind, count, _ in node_rows}
    category_counts: Counter[str] = Counter()
    category_payload_bytes: Counter[str] = Counter()
    for kind, count, size in node_rows:
        category = category_for_kind(str(kind))
        category_counts[category] += int(count)
        category_payload_bytes[category] += int(size or 0)
    kind_counts_seconds = round(time.monotonic() - started, 3)
    db_bytes = DB.stat().st_size
    connection.close()

    acquisition = read_json("acquisition_campaign_v0.30.json")
    followup = read_json("followup_campaign_v0.30.json")
    retry = read_json("wikidata_claim_retry_v0.30.json")
    thermo = read_json("nist_thermochemistry_campaign_v0.30.json")
    guide = read_json("nist_guide_campaign_v0.30.json")
    native = read_json("native_consolidation_v0.30.json")
    equations = read_json("nist_shomate_equations_units_g3_v0.30.json")
    tests = test_counts(BASE / "pytest-final.xml")

    metrics = {
        "record_type": "v030_final_candidate_metrics",
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "version": "V0.30",
        "status": "IMPLEMENTED_PARTIAL",
        "freeze": "HOLD",
        "release": "HOLD",
        "v029": {
            "status": "CLOSED_AS_PARTIAL_CONSTRUCTION_CHECKPOINT",
            "completion_claim": False,
            "inherited_baseline": INHERITED,
            "integrity_at_last_consolidation": "ok",
        },
        "candidate": {
            "path": str(DB.relative_to(ROOT)),
            "integrity_check": integrity,
            "integrity_check_seconds": integrity_seconds,
            "nodes": node_count,
            "relations": edge_count,
            "node_kind_counts": kinds,
            "logical_patrimony_category_counts": dict(category_counts),
            "logical_patrimony_payload_bytes_by_category": dict(category_payload_bytes),
            "database_file_bytes": db_bytes,
            "kind_count_scan_seconds": kind_counts_seconds,
            "counts_are_storage_metrics_not_scientific_quality": True,
        },
        "regression": tests,
        "campaigns": {
            "massive_open_knowledge": {
                "status": acquisition.get("status"),
                "jobs": acquisition.get("job_count"),
                "status_counts": acquisition.get("status_counts"),
                "provider_interpretation_totals": acquisition.get("provider_interpretation_totals"),
            },
            "civilization_followup": {
                "status": followup.get("status"),
                "jobs": len(followup.get("jobs", [])),
                "status_counts": followup.get("status_counts"),
            },
            "wikidata_claim_retry": {
                "status": (retry.get("job") or {}).get("status"),
                "source_interpretation": retry.get("source_interpretation"),
                "typed_records_by_kind": retry.get("typed_records_by_kind"),
                "raw_source_persisted": retry.get("raw_source_persisted"),
            },
            "nist_thermochemistry": {
                "status": thermo.get("status"),
                "jobs": len(thermo.get("jobs", [])),
                "status_counts": thermo.get("status_counts"),
            },
            "nist_guide": {
                "status": (guide.get("job") or {}).get("status"),
                "source_id": (guide.get("job") or {}).get("source_id"),
            },
            "native_consolidation": {
                "status": native.get("status"),
                "campaign_source_jobs": native.get("campaign_source_jobs"),
                "semantic_vertical_builds": len(native.get("semantic_vertical_builds", [])),
                "G1_propositions_total": native.get("G1_propositions_total"),
                "G2_candidates_total": native.get("G2_candidates_total"),
                "G3_builds": len(native.get("G3_builds", [])),
                "PBDB_chronology": native.get("pbdb_chronology"),
                "wikidata_gregorian_events_created": native.get("wikidata_gregorian_events_created"),
                "tree34_candidate_memberships_created": native.get("tree34_candidate_memberships_created"),
                "wikidata_source_description_concepts_created": native.get("wikidata_source_description_concepts_created"),
                "interdisciplinary_candidate_relations_created": native.get("interdisciplinary_candidate_relations_created"),
                "cross_source_exact_taxon_name_candidates": native.get("cross_source_exact_taxon_name_candidates"),
            },
            "shomate_equations_units_g3": {
                "status": equations.get("status"),
                "equations": len(equations.get("equations", [])),
                "equation_parse_statuses": [x.get("parse_status") for x in equations.get("equations", [])],
                "unit_conversion_candidates": len(equations.get("unit_conversion_candidates", [])),
                "Pint_unit_checks_passed": equations.get("Pint_unit_checks_passed"),
                "G3_status": equations.get("G3_status"),
                "G3_state_count": equations.get("G3_state_count"),
                "G3_transformation_count": equations.get("G3_transformation_count"),
                "NIST_coefficients_ingested": equations.get("NIST_coefficients_ingested"),
                "empirical_validation": equations.get("empirical_validation"),
                "simulation_executed": equations.get("simulation_executed"),
            },
        },
        "coverage_and_remaining_work": {
            "mission": "Massive scientific and historical enrichment continuing the unfinished LOT A-R responsibilities.",
            "domains_touched": [
                "world civilizations and history",
                "biodiversity and paleontology",
                "chemistry and thermochemistry",
                "scientific units and equations",
                "Tree34 multidimensional memberships",
                "interdisciplinary candidate relations",
                "chronology frames and events",
            ],
            "uncompleted": [
                "LOT A-R responsibilities remain open; this pass is partial.",
                "Historical civilization descriptions and aggregator claims are source-attributed candidates, not independently validated narratives.",
                "No independent biological validation or PBDB/GBIF exact-name cross-link was established in this pass.",
                "Shomate equations were normalized and parsed, but NIST coefficients were not ingested and no numerical validation or simulation was run.",
                "Tree34 memberships and interdisciplinary links remain candidate mappings; no epistemic truth promotion occurred.",
                "The 233 passing tests are the actual V0.30 final regression result, not a claim that the broader scientific mission is complete.",
            ],
        },
        "provenance_and_restrictions": {
            "raw_source_bodies_persisted": False,
            "truth_promoted": False,
            "facts_reference_only_remains_distinct": True,
            "license_scope": "Each source's terms and publisher-level conditions remain attached to its campaign records; no provider restriction was bypassed.",
            "preserved_historical_archives": True,
        },
    }
    METRICS_PATH.write_text(json.dumps(metrics, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    delta_nodes = node_count - INHERITED["nodes"]
    delta_edges = edge_count - INHERITED["relations"]
    md = f"""# UWG V0.30 — rapport de passe de construction

Statut de passe : **IMPLEMENTED_PARTIAL**. V0.29 est clôturée comme checkpoint de construction partielle; les objectifs V0.29 ne sont pas déclarés achevés. V0.30 continue sur sa candidate sans reset ni reconstruction d'Obsidia.

## Candidate et contrôle

- Candidate V0.30 : `{DB.relative_to(ROOT)}`; intégrité SQLite : **{integrity}**.
- {node_count:,} nœuds et {edge_count:,} relations stockés (delta depuis la référence V0.29 : {delta_nodes:+,} nœuds, {delta_edges:+,} relations).
- La candidate héritait de {INHERITED['nodes']:,} nœuds, {INHERITED['relations']:,} relations, {INHERITED['concepts']:,} concepts, {INHERITED['entities']:,} entités, {INHERITED['knowledge']:,} connaissances, {INHERITED['assertions']:,} assertions, {INHERITED['semantic_propositions']:,} propositions sémantiques, {INHERITED['methods']:,} méthodes, {INHERITED['summaries']:,} synthèses, {INHERITED['world_events']:,} événements, {INHERITED['world_periods']:,} périodes, {INHERITED['trees']:,} arbres.
- Régression finale V0.30 : **{tests['passed']} passed, {tests['skipped']} skipped, {tests['failures'] + tests['errors']} failed**.

## Construction effectuée

- Acquisition et interprétation structurée sur histoire mondiale, biodiversité/paléontologie et chimie/thermochimie, avec réponses source-attribuées.
- Verticales natives consolidées : {len(native.get('semantic_vertical_builds', []))} ; propositions G1 : {native.get('G1_propositions_total')} ; candidats G2 : {native.get('G2_candidates_total')} ; structures G3 : {len(native.get('G3_builds', []))}.
- Chronologie paléontologique : {native.get('pbdb_chronology', {}).get('period_candidates_created', 0)} plages candidates en Ma avant le présent; calendrier historique : {native.get('wikidata_gregorian_events_created', 0)} événements datés.
- Tree34 : {native.get('tree34_candidate_memberships_created', 0)} appartenances candidates; relations interdisciplinaires candidates : {native.get('interdisciplinary_candidate_relations_created', 0)}.
- Thermochimie : {len(equations.get('equations', []))} équations Shomate normalisées, {equations.get('Pint_unit_checks_passed', 0)} conversions d'unités vérifiées, G3 explicite avec {equations.get('G3_state_count', 0)} états et {equations.get('G3_transformation_count', 0)} transformations candidates.

## Limites de preuve

Ces compteurs mesurent le stockage et la construction, pas la qualité scientifique. Les affirmations Wikidata, correspondances taxonomiques, appartenances, liens interdisciplinaires, plages fossiles et structures G3 conservent leur statut de candidats attribués. Aucune vérité scientifique n'a été promue automatiquement. Les coefficients NIST n'ont pas été ingérés; les équations n'ont pas été validées numériquement et aucune simulation n'a été exécutée. Les 233 tests réussis ne clôturent pas la mission A-R.

**LOT A-R : reste ouvert. FREEZE=HOLD. RELEASE=HOLD. VERSION=V0.30.**

Les mesures et provenances complètes sont dans `V0.30_FINAL_METRICS.json`; les détails des acquisitions et consolidations figurent dans les rapports de campagne inclus dans l'archive.
"""
    REPORT_PATH.write_text(md, encoding="utf-8")

    excluded_suffixes = {".sqlite", ".sqlite3", ".db", ".wal", ".shm"}
    with ZipFile(ZIP_PATH, "w", compression=ZIP_DEFLATED, compresslevel=6) as archive:
        for path in sorted(BASE.rglob("*")):
            if not path.is_file() or path.suffix.casefold() in excluded_suffixes:
                continue
            if path.resolve() == ZIP_PATH.resolve():
                continue
            archive.write(path, path.relative_to(ROOT).as_posix())
        script_names = [
            "run_v030_massive_open_knowledge_pass.py",
            "run_v030_followup_acquisitions.py",
            "retry_v030_wikidata_claim_batch.py",
            "run_v030_nist_shomate_acquisition.py",
            "run_v030_nist_thermochemistry_guide.py",
            "run_v030_native_consolidation.py",
            "build_v030_nist_shomate_equations_units_g3.py",
            "finalize_v030_reports.py",
        ]
        for name in script_names:
            path = ROOT / "scripts" / name
            if path.exists():
                archive.write(path, path.relative_to(ROOT).as_posix())

    with ZipFile(ZIP_PATH, "r") as archive:
        bad_member = archive.testzip()
        if bad_member:
            raise RuntimeError(f"ZIP integrity failure in {bad_member}")
        zip_members = len(archive.namelist())
    metrics["archive"] = {
        "path": str(ZIP_PATH.relative_to(ROOT)),
        "integrity": "ok",
        "members": zip_members,
        "contains_candidate_database": False,
        "contains_raw_source_bodies": False,
    }
    METRICS_PATH.write_text(json.dumps(metrics, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    # Rebuild once after the metrics gain archive metadata so the ZIP contains
    # the final report version rather than the pre-archive metrics snapshot.
    with ZipFile(ZIP_PATH, "w", compression=ZIP_DEFLATED, compresslevel=6) as archive:
        for path in sorted(BASE.rglob("*")):
            if not path.is_file() or path.suffix.casefold() in excluded_suffixes:
                continue
            archive.write(path, path.relative_to(ROOT).as_posix())
        for name in script_names:
            path = ROOT / "scripts" / name
            if path.exists():
                archive.write(path, path.relative_to(ROOT).as_posix())
    with ZipFile(ZIP_PATH, "r") as archive:
        bad_member = archive.testzip()
        if bad_member:
            raise RuntimeError(f"Final ZIP integrity failure in {bad_member}")
        zip_members = len(archive.namelist())
    print(json.dumps({
        "status": metrics["status"],
        "integrity": integrity,
        "nodes": node_count,
        "relations": edge_count,
        "tests": tests,
        "archive": str(ZIP_PATH.relative_to(ROOT)),
        "archive_members": zip_members,
        "archive_bytes": ZIP_PATH.stat().st_size,
    }, ensure_ascii=False))


if __name__ == "__main__":
    main()
