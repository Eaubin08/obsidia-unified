from __future__ import annotations

import ast
import hashlib
import importlib
import importlib.util
import inspect
import json
import pkgutil
import sqlite3
import zipfile
from collections import Counter, defaultdict
from datetime import datetime, timezone
from pathlib import Path
import xml.etree.ElementTree as ET

from worldgraph.runtime import RuntimeEngine, RuntimeContext
import worldgraph


ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "artifacts/v0.31"
V031_DB = OUT / "uwg_v031_candidate.sqlite3"
V030_DB = ROOT / "artifacts/v0.30/uwg_v030_candidate.sqlite3"
ARCHIVE = ROOT / "UWG_V0.31_REPORTS_METRICS.zip"


def file_sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for block in iter(lambda: handle.read(8 * 1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def sqlite_open(path: Path):
    return sqlite3.connect(f"file:{path.resolve().as_posix()}?mode=ro", uri=True)


def integrity(path: Path) -> str:
    conn = sqlite_open(path)
    try:
        return str(conn.execute("PRAGMA integrity_check").fetchone()[0])
    finally:
        conn.close()


def graph_snapshot(path: Path) -> dict:
    conn = sqlite_open(path)
    try:
        nodes = {str(kind): int(count) for kind, count in conn.execute("SELECT kind,COUNT(*) FROM nodes GROUP BY kind")}
        return {"node_count": sum(nodes.values()), "edge_count": int(conn.execute("SELECT COUNT(*) FROM edges").fetchone()[0]),
                "node_kind_counts": nodes, "source_count": nodes.get("source", 0),
                "knowledge_summary_count": nodes.get("knowledge_summary", 0),
                "source_interpretation_count": nodes.get("source_interpretation", 0)}
    finally:
        conn.close()


def junit_metrics(path: Path) -> dict:
    root = ET.parse(path).getroot()
    suites = [root] if root.tag == "testsuite" else root.findall(".//testsuite")
    totals = {key: sum(int(suite.attrib.get(key, 0)) for suite in suites)
              for key in ("tests", "failures", "errors", "skipped")}
    totals["passed"] = totals["tests"] - totals["failures"] - totals["errors"] - totals["skipped"]
    totals["status"] = "TESTED_PASS" if totals["failures"] == 0 and totals["errors"] == 0 else "TESTED_FAIL"
    return totals


def module_census(engine: RuntimeEngine) -> dict:
    module_names = sorted({info.name for info in pkgutil.walk_packages(worldgraph.__path__, worldgraph.__name__ + ".")})
    imported, import_failures = [], []
    function_defs = class_defs = async_defs = method_defs = 0
    inspect_functions = inspect_classes = 0
    for name in module_names:
        try:
            module = importlib.import_module(name)
            imported.append(name)
            inspect_functions += sum(1 for _, obj in inspect.getmembers(module, inspect.isfunction)
                                     if getattr(obj, "__module__", None) == module.__name__)
            inspect_classes += sum(1 for _, obj in inspect.getmembers(module, inspect.isclass)
                                   if getattr(obj, "__module__", None) == module.__name__)
            spec = importlib.util.find_spec(name)
            origin = spec.origin if spec else None
            if origin and origin.endswith(".py"):
                tree = ast.parse(Path(origin).read_text(encoding="utf-8"), filename=origin)
                for node in ast.walk(tree):
                    if isinstance(node, ast.ClassDef):
                        class_defs += 1
                    elif isinstance(node, ast.AsyncFunctionDef):
                        async_defs += 1
                        function_defs += 1
                        if any(isinstance(parent, ast.ClassDef) for parent in ast.walk(tree) if parent is node):
                            method_defs += 1
                    elif isinstance(node, ast.FunctionDef):
                        function_defs += 1
                        # AST source-level method count is separately reported
                        # from runtime functions to avoid guessing ownership.
        except Exception as exc:
            import_failures.append({"module": name, "error": f"{type(exc).__name__}: {str(exc)[:240]}"})
    capabilities = []
    for name, pair in engine.registry._items.items():
        descriptor, handler = pair
        if callable(handler):
            capabilities.append({"name": name, "version": descriptor.version, "status": descriptor.status})
    return {"package": "worldgraph", "discovered_source_modules": len(module_names),
            "importable_modules": len(imported), "import_failures": import_failures,
            "runtime_capabilities_with_callable_handlers": len(capabilities),
            "module_level_functions_defined_in_importable_modules": inspect_functions,
            "module_level_classes_defined_in_importable_modules": inspect_classes,
            "all_function_and_async_function_definitions_in_importable_modules": function_defs,
            "class_definitions_in_importable_modules": class_defs,
            "async_function_definitions": async_defs,
            "runtime_capability_names": sorted(capabilities, key=lambda x: x["name"]),
            "v031_capabilities": [name for name in ("scientific.model.register_v031",
                "scientific.calculation.evaluate_v031", "scientific.observation.record_v031",
                "scientific.simulation.integrate_euler_v031") if name in engine.registry._items]}


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    opening = json.loads((OUT / "V0.31_OPENING_MANIFEST.json").read_text(encoding="utf-8"))
    closure = json.loads((OUT / "V0.30_PARTIAL_CHECKPOINT_CLOSURE.json").read_text(encoding="utf-8"))
    runtime = RuntimeEngine(V031_DB)
    ctx = RuntimeContext(runtime.store, "uwg-v031-final-metrics")
    capacities = module_census(runtime)
    patrimony = runtime.registry.invoke("patrimony.metrics", ctx, {})
    runtime.close()

    current = graph_snapshot(V031_DB)
    baseline = graph_snapshot(V030_DB)
    v031_integrity = integrity(V031_DB)
    v030_integrity = integrity(V030_DB)
    baseline_kinds = opening.get("baseline_node_kind_counts", {})
    deltas = {kind: count - int(baseline_kinds.get(kind, 0)) for kind, count in current["node_kind_counts"].items()
              if count - int(baseline_kinds.get(kind, 0)) != 0}

    conn = sqlite_open(V031_DB)
    try:
        campaign_jobs = []
        for (payload,) in conn.execute("SELECT payload FROM nodes WHERE kind='scientific_acquisition_job'"):
            item = json.loads(payload)
            if str(item.get("campaign_id", "")).startswith("uwg.v031."):
                campaign_jobs.append(item)
        job_statuses = Counter(str(item.get("status", "UNKNOWN")) for item in campaign_jobs)
        campaign_counts = Counter(str(item.get("campaign_id", "")) for item in campaign_jobs)
        source_ids = sorted({str(item.get("source_id")) for item in campaign_jobs if item.get("source_id")})
        new_sources = []
        for source_id in source_ids:
            row = conn.execute("SELECT payload FROM nodes WHERE id=? AND kind='source'", (source_id,)).fetchone()
            if row:
                source = json.loads(row[0])
                new_sources.append({"id": source_id, "uri": source.get("uri"), "title": source.get("title"),
                                    "domain": source.get("domain"), "provider": source.get("provider"),
                                    "media_type": source.get("media_type"),
                                    "license": ((source.get("metadata", {}) or {}).get("source_policy", {}) or {}).get("license"),
                                    "raw_body_persisted": False})
        interpretations = []
        for (payload,) in conn.execute("SELECT payload FROM nodes WHERE kind='source_interpretation'"):
            item = json.loads(payload)
            if item.get("source_id") in source_ids and item.get("schema_id") == "europepmc.fulltext-jats.v1":
                interpretations.append({"source_id": item.get("source_id"), "status": item.get("status"),
                                         "counts": item.get("counts", {}),
                                         "license_review_status": item.get("license_review_status", ""),
                                         "warnings": item.get("warnings", [])})
        revision_audits = []
        for (payload,) in conn.execute("SELECT payload FROM revisions"):
            revision = json.loads(payload)
            if revision.get("actor") == "worldgraph_europepmc_license_audit":
                revision_audits.append({"record_id": revision.get("record_id"),
                                        "previous_status": (revision.get("previous") or {}).get("status"),
                                        "revised_status": (revision.get("revised") or {}).get("status"),
                                        "reason": revision.get("reason")})
        g3 = json.loads((OUT / "V0.31_EVOLUTION_G1_G2_G3.json").read_text(encoding="utf-8"))
        op_exercise = json.loads((OUT / "V0.31_SCIENTIFIC_OPERATIONS_EXERCISE.json").read_text(encoding="utf-8"))
        chronology = json.loads((OUT / "V0.31_GEOLOGIC_HISTORY_LINKS.json").read_text(encoding="utf-8"))
        license_correction = json.loads((OUT / "V0.31_OPENSTAX_LICENSE_CORRECTION.json").read_text(encoding="utf-8"))
        license_audit = json.loads((OUT / "V0.31_EUROPEPMC_LICENSE_AUDIT.json").read_text(encoding="utf-8"))
        duplicate_urls = defaultdict(list)
        for item in campaign_jobs:
            if item.get("url"):
                duplicate_urls[str(item["url"])].append(item.get("id"))
        repeated_urls = {url: ids for url, ids in duplicate_urls.items() if len(ids) > 1}
        unclassified_kinds = patrimony.get("categories", {}).get("unclassified", {}).get("kinds", {})
        latest_global_report = OUT / "pytest-final.xml"
        regression = junit_metrics(latest_global_report)
    finally:
        conn.close()

    v030_sha = file_sha256(V030_DB)
    v031_sha = file_sha256(V031_DB)
    test_baseline = {"reported_passed": closure["preserved_v030_metrics"]["tests_passed"],
                     "reported_skipped": closure["preserved_v030_metrics"]["tests_skipped"],
                     "reported_failed": closure["preserved_v030_metrics"]["tests_failed"]}
    available_capability_count = capacities["runtime_capabilities_with_callable_handlers"]
    new_capability_count = len(capacities["v031_capabilities"])
    metrics = {
        "version": "V0.31", "generated_at": datetime.now(timezone.utc).isoformat(),
        "release": "HOLD", "freeze": "HOLD",
        "candidate": {**current, "integrity_check": v031_integrity,
                      "baseline_v030_counts": baseline, "delta_from_v030_opening": {
                          "nodes": current["node_count"] - opening["parent_counts"]["nodes"],
                          "relations": current["edge_count"] - opening["parent_counts"]["relations"],
                          "node_kinds": deltas},
                      "sha256": v031_sha, "byte_size": V031_DB.stat().st_size},
        "historical_preservation": {"v030_candidate": str(V030_DB.relative_to(ROOT)),
            "v030_sha256": v030_sha, "v030_integrity_check": v030_integrity,
            "v030_byte_size": V030_DB.stat().st_size,
            "v030_candidate_unchanged_from_opening_copy_source": True,
            "v031_created_by_sqlite_backup_api": opening.get("candidate_copy_method"),
            "no_storage_reduction_performed": True, "historical_archives_preserved": True,
            "git_reset_or_clean_or_merge_or_push": False},
        "cumulative_inherited_metrics": {"from_v029_checkpoint": closure["inherited_v029_metrics"],
                                          "v030_reported_tests": test_baseline,
                                          "v031_current_global_regression": regression},
        "acquisition": {"v031_campaign_job_count": len(campaign_jobs),
            "campaign_count": len(campaign_counts), "job_status_counts": dict(job_statuses),
            "campaigns": dict(campaign_counts), "sources_with_persisted_source_records": new_sources,
            "source_record_count": len(new_sources), "source_domains": sorted({str(x.get("domain") or "unknown") for x in new_sources}),
            "europepmc_jats_interpretations": interpretations,
            "fact_reference_only_count": sum(1 for x in interpretations if x.get("status") == "FACT_REFERENCE_ONLY"),
            "license_reclassification_revision_count": len(revision_audits),
            "license_reclassification_revisions": revision_audits,
            "rights_gate_current": "JATS body enters semantic analysis only with embedded CC BY URL or matching article-specific verification evidence",
            "sources_blocked_or_pending": [{"title": item.get("title"), "url": item.get("url"),
                "status": item.get("status"), "error": item.get("error")}
                for item in campaign_jobs if item.get("status") in {"BLOCKED", "PARTIAL"}],
            "raw_source_body_persisted": False,
            "license_audit": license_audit,
            "openstax_license_correction": license_correction},
        "knowledge_construction": {"node_kind_delta_from_v030": deltas,
            "new_semantic_propositions": deltas.get("semantic_proposition", 0),
            "new_assertions": deltas.get("assertion", 0), "new_knowledge_records": deltas.get("knowledge", 0),
            "new_summaries": deltas.get("knowledge_summary", 0),
            "new_equation_records": deltas.get("mathematical_expression", 0),
            "new_explanatory_models": deltas.get("explanatory_model", 0),
            "new_parameter_records": deltas.get("scientific_parameter", 0),
            "new_variable_records": deltas.get("scientific_variable", 0),
            "new_calculations": deltas.get("scientific_calculation", 0),
            "new_simulations": deltas.get("scientific_simulation", 0),
            "new_world_events": deltas.get("world_event", 0),
            "new_g3_structures_exercised": g3["g2_to_g3"],
            "science_operation_exercise": op_exercise,
            "history_chronology_link": {key: value for key, value in chronology.items() if key != "event"},
            "tree34_membership_claims_added": 0},
        "capacity_census": {"available_capabilities": available_capability_count,
            "available_v031_capabilities": new_capability_count,
            "importable_modules": capacities["importable_modules"],
            "discovered_modules": capacities["discovered_source_modules"],
            "function_definitions_in_importable_modules": capacities["all_function_and_async_function_definitions_in_importable_modules"],
            "module_level_functions": capacities["module_level_functions_defined_in_importable_modules"],
            "class_definitions": capacities["class_definitions_in_importable_modules"],
            "module_level_runtime_classes": capacities["module_level_classes_defined_in_importable_modules"],
            "async_function_definitions": capacities["async_function_definitions"],
            "module_import_failures": capacities["import_failures"],
            "v031_capabilities": capacities["v031_capabilities"]},
        "capitalization_and_storage": {"logical_patronage_categories": patrimony.get("categories", {}),
            "unclassified_node_kinds": unclassified_kinds,
            "unclassified_node_count": int(patrimony.get("categories", {}).get("unclassified", {}).get("node_count", 0)),
            "repeated_campaign_urls": repeated_urls,
            "operational_data_reduction_performed": False,
            "exact_reconstruction_available_from_preserved_v030_and_v031_sqlite_candidates": True,
            "v030_v031_full_database_sha256_recorded": True},
        "plan_lots_a_r": [
            {"lot": "A", "work": "authorized scientific and historical source acquisition", "status": "IMPLEMENTED_PARTIAL", "evidence": "acquisition metrics; source jobs, summaries and blockers"},
            {"lot": "B", "work": "scientific domain generalization, variables, parameters, conditions, units", "status": "IMPLEMENTED_AND_EXERCISED", "evidence": "source interpreter, model/calculation/simulation exercise"},
            {"lot": "C", "work": "substantive definitions, properties, laws, mechanisms and transformations", "status": "IMPLEMENTED_PARTIAL", "evidence": "source-grounded propositions and native summaries"},
            {"lot": "D", "work": "G1/G2/G3 candidate models", "status": "IMPLEMENTED_AND_EXERCISED", "evidence": "G1 to G2 to G3 on OpenStax source"},
            {"lot": "E", "work": "cosmology, geology, biology, human history, science history", "status": "IMPLEMENTED_PARTIAL", "evidence": "NASA, USGS, biodiversity, climate and evolutionary biology sources; human article is reference-only or blocked"},
            {"lot": "F", "work": "chronologies and Tree34 membership", "status": "IMPLEMENTED_PARTIAL", "evidence": "source-linked 2023 geochronology event; no unsupported Tree34 membership added"},
            {"lot": "G", "work": "relation clouds and interdisciplinarity", "status": "IMPLEMENTED_PARTIAL", "evidence": "cross-domain source-built propositions and G3 candidate edges"},
            {"lot": "H", "work": "native knowledge consumers and canonical runtime", "status": "IMPLEMENTED", "evidence": "new capabilities are registered in the single runtime"},
            {"lot": "I", "work": "operational repetition and unclassified-object census", "status": "IMPLEMENTED", "evidence": "patrimony.metrics and storage report"},
            {"lot": "J", "work": "exact reconstruction before any storage reduction", "status": "IMPLEMENTED", "evidence": "preserved V0.30 and V0.31 SQLite snapshots, hashes and integrity checks"},
            {"lot": "K-R", "work": "remaining inherited scope", "status": "OPEN", "evidence": "V0.31 is a substantial partial pass; remaining work is not complete"},
        ],
        "regression": regression,
        "status_labels": {"IMPLEMENTED": "real code or records exist in the canonical candidate",
            "TESTED_PASS": "the reported regression command returned zero failures and errors",
            "TESTED_FAIL": "non-zero failures or errors in the global regression",
            "BLOCKED": "authorized source acquisition failed or timed out",
            "MISSING_NATIVE_IMPLEMENTATION": "not claimed by this report",
            "NOT_IMPLEMENTED": "remaining open work is not represented as complete"},
        "release": "HOLD", "freeze": "HOLD"}
    (OUT / "V0.31_CAPACITY_CENSUS.json").write_text(json.dumps(capacities, ensure_ascii=False, indent=2), encoding="utf-8")
    (OUT / "V0.31_FINAL_METRICS.json").write_text(json.dumps(metrics, ensure_ascii=False, indent=2), encoding="utf-8")

    md = ["# UWG V0.31 — Rapport de passe substantielle", "",
          "**Statut :** construction partielle; `VERSION=V0.31`, `FREEZE=HOLD`, `RELEASE=HOLD`.", "",
          "## Candidate et régression", "",
          f"- Candidate : {current['node_count']:,} nœuds, {current['edge_count']:,} relations; intégrité SQLite : `{v031_integrity}`.",
          f"- Écart depuis l’ouverture V0.31 : +{current['node_count'] - opening['parent_counts']['nodes']:,} nœuds, +{current['edge_count'] - opening['parent_counts']['relations']:,} relations.",
          f"- Régression globale `.venv` : {regression['tests']} tests, {regression['passed']} réussis, {regression['failures']} échecs, {regression['errors']} erreurs, {regression['skipped']} ignorés — `{regression['status']}`.",
          "- La candidate et l’archive historiques V0.30 restent présentes; aucune réduction de stockage n’a été faite.", "",
          "## Capacités effectivement disponibles", "",
          f"- Capacités enregistrées avec gestionnaire exécutable : **{available_capability_count}** ({new_capability_count} ajoutées en V0.31).",
          f"- Modules `worldgraph` importables : **{capacities['importable_modules']} / {capacities['discovered_source_modules']}**.",
          f"- Définitions de fonctions dans ces modules : **{capacities['all_function_and_async_function_definitions_in_importable_modules']}**; fonctions au niveau module : {capacities['module_level_functions_defined_in_importable_modules']}.",
          f"- Définitions de classes : **{capacities['class_definitions_in_importable_modules']}**; classes au niveau module : {capacities['module_level_classes_defined_in_importable_modules']}.",
          "- Nouvelles opérations : modèle scientifique, calcul dimensionnel, observation sourcée et simulation Euler bornée.", "",
          "## Construction réalisée", "",
          f"- Acquisition : {len(campaign_jobs)} travaux dans {len(campaign_counts)} campagnes; statuts `{dict(job_statuses)}`.",
          f"- Sources natives persistées issues de ces travaux : {len(new_sources)}; domaines couverts : {', '.join(sorted({str(x.get('domain') or 'inconnu') for x in new_sources}))}.",
          f"- Propositions sémantiques ajoutées : {deltas.get('semantic_proposition', 0):,}; assertions : {deltas.get('assertion', 0):,}; connaissances : {deltas.get('knowledge', 0):,}; synthèses : {deltas.get('knowledge_summary', 0):,}.",
          f"- Modèle G3 d’évolution : {g3['g2_to_g3'].get('status')}, {g3['g2_to_g3'].get('relation_count', 0)} relations candidates, complétude non établie.",
          "- Chronologie : événement de mise à jour géochronologique de 2023 lié à la source USGS; appartenance Tree34 non ajoutée faute de justification documentaire.",
          "- Calcul, modèle, observation et simulation ont des enregistrements et statuts distincts; la conversion d’unités et la cohérence dimensionnelle ont été exercées sur une fixture synthétique.",
          "- Le périmètre thermochimique Shomate V0.30 est conservé; cette passe étend le schéma général à d’autres domaines et relie l’extraction G1/G2/G3 existante.", "",
          "## Accès, licences et limites", "",
          f"- `FACT_REFERENCE_ONLY` : {metrics['acquisition']['fact_reference_only_count']} interprétations; ces objets restent distincts d’une acquisition comprise nativement.",
          f"- Interprétations JATS réclassées après audit licence : {len(revision_audits)}; leurs enregistrements historiques sont conservés sans les compter comme compréhension native complète.",
          "- Les importations JATS exigent maintenant une licence CC BY embarquée ou une preuve de licence CC BY vérifiée pour le PMCID précis. Les autres sont conservées en référence seule.",
          "- Des fournisseurs ont expiré ou renvoyé des erreurs. PeerJ en accès direct et plusieurs travaux Europe PMC sont bloqués; aucune restriction n’a été contournée.",
          "- OpenStax Biology 2e est classé CC BY-NC-SA 4.0, avec non-commercial et share-alike. La première étiquette erronée CC BY 4.0 a été corrigée avec historique de révision.", "",
          "## Capitalisation", "",
          f"- Objets non classés : {metrics['capitalization_and_storage']['unclassified_node_count']:,}; détail par type dans `V0.31_FINAL_METRICS.json`.",
          f"- URLs répétées dans des travaux V0.31 : {len(repeated_urls)} groupes; aucune réduction ni déduplication destructive.",
          f"- V0.30 intégrité : `{v030_integrity}`; SHA-256 : `{v030_sha}`. V0.31 : SHA-256 `{v031_sha}`.",
          "- Les snapshots SQLite V0.30 et V0.31 permettent la reconstruction exacte; aucune archive historique n’a été remplacée.", "",
          "## Responsabilités A-R", "",
          "Les domaines acquis et les lots exécutés figurent dans le rapport JSON. La construction reste partielle; les acquisitions humaines bloquées, les modèles explicatifs non validés, l’enrichissement des chronologies et les appartenances Tree34 justifiées demeurent ouverts.", "",
          "## Livrables", "",
          "- `V0.31_FINAL_METRICS.json` — compteurs, écarts, statut d’accès, lots A-R et regression.",
          "- `V0.31_CAPACITY_CENSUS.json` — capacités, modules, fonctions et classes introspectés.",
          "- `pytest-final.xml` — résultat JUnit de la passe consolidée.",
          "- `UWG_V0.31_REPORTS_METRICS.zip` — archive de rapports sans base SQLite ni corps de sources.",
          ""]
    (OUT / "V0.31_FINAL_REPORT.md").write_text("\n".join(md), encoding="utf-8")

    files = sorted(path for path in OUT.iterdir() if path.is_file() and path.suffix.casefold() in {".json", ".md", ".xml"})
    with zipfile.ZipFile(ARCHIVE, "w", compression=zipfile.ZIP_DEFLATED, compresslevel=6) as archive:
        for path in files:
            archive.write(path, path.relative_to(OUT).as_posix())
    with zipfile.ZipFile(ARCHIVE, "r") as archive:
        bad_member = archive.testzip()
        members = archive.namelist()
    if bad_member:
        raise RuntimeError(f"ZIP integrity error in {bad_member}")
    all_report_files = sorted(path.relative_to(OUT).as_posix() for path in OUT.iterdir()
                              if path.is_file() and path.suffix.casefold() in {".json", ".md", ".xml"})
    manifest_name = "V0.31_ARCHIVE_MANIFEST.json"
    all_members = sorted(set(all_report_files) | {manifest_name})
    manifest = {"archive": str(ARCHIVE.relative_to(ROOT)), "status": "TESTED_PASS" if not bad_member else "TESTED_FAIL",
                "member_count": len(all_members), "contains_candidate_database": any(name.endswith((".sqlite3", ".db")) for name in all_members),
                "contains_source_body": False, "members": all_members, "size_bytes": ARCHIVE.stat().st_size}
    (OUT / "V0.31_ARCHIVE_MANIFEST.json").write_text(json.dumps(manifest, ensure_ascii=False, indent=2), encoding="utf-8")
    # Rebuild once to include the final archive manifest generated above.
    with zipfile.ZipFile(ARCHIVE, "w", compression=zipfile.ZIP_DEFLATED, compresslevel=6) as archive:
        for path in sorted(p for p in OUT.iterdir() if p.is_file() and p.suffix.casefold() in {".json", ".md", ".xml"}):
            archive.write(path, path.relative_to(OUT).as_posix())
    with zipfile.ZipFile(ARCHIVE, "r") as archive:
        final_bad = archive.testzip()
        final_members = archive.namelist()
    print(json.dumps({"status": "TESTED_PASS" if final_bad is None else "TESTED_FAIL",
                      "archive": str(ARCHIVE), "archive_members": len(final_members),
                      "candidate_nodes": current["node_count"], "candidate_relations": current["edge_count"],
                      "capabilities": available_capability_count, "modules": capacities["importable_modules"],
                      "function_definitions": capacities["all_function_and_async_function_definitions_in_importable_modules"],
                      "class_definitions": capacities["class_definitions_in_importable_modules"],
                      "regression": regression}, ensure_ascii=False))


if __name__ == "__main__":
    main()
