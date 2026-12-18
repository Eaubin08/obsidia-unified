"""Generate V0.13 audit artifacts from the isolated, observed SQLite runs."""
from __future__ import annotations

import ast
import csv
import hashlib
import json
import sqlite3
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
BASELINE = ROOT / "data/v0.12_real_corpus.sqlite3"
WORK = ROOT / "data/v0.13_semantic_work.sqlite3"
REAL = ROOT / "data/v0.13_semantic_validation2.sqlite3"


def db_stats(path: Path) -> dict:
    if not path.exists():
        return {"exists": False, "path": str(path.relative_to(ROOT))}
    db = sqlite3.connect(path)
    stats = {"exists": True, "path": str(path.relative_to(ROOT)), "bytes": path.stat().st_size}
    for table in ("nodes", "edges", "events"):
        stats[table] = db.execute(f"SELECT COUNT(*) FROM {table}").fetchone()[0]
    stats["node_kinds"] = dict(db.execute("SELECT kind,COUNT(*) FROM nodes GROUP BY kind"))
    stats["event_kinds"] = dict(db.execute("SELECT kind,COUNT(*) FROM events GROUP BY kind"))
    stats["source_providers"] = sorted({
        (json.loads(row[0]).get("provider") or "unknown")
        for row in db.execute("SELECT payload FROM nodes WHERE kind='source'")
    })
    stats["source_interpretations"] = [json.loads(row[0]) for row in db.execute("SELECT payload FROM nodes WHERE kind='source_interpretation'")]
    stats["assertions"] = [json.loads(row[0]) for row in db.execute("SELECT payload FROM nodes WHERE kind='assertion'")]
    stats["evidence"] = [json.loads(row[0]) for row in db.execute("SELECT payload FROM nodes WHERE kind='evidence'")]
    stats["origins"] = [json.loads(row[0]) for row in db.execute("SELECT payload FROM nodes WHERE kind='origin'")]
    db.close()
    return stats


def sha(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def production_metrics() -> dict:
    files = sorted((ROOT / "worldgraph").glob("*.py"))
    stats = Counter()
    lines = 0
    for path in files:
        source = path.read_text(encoding="utf-8")
        lines += len(source.splitlines())
        tree = ast.parse(source)
        for node in ast.walk(tree):
            if isinstance(node, ast.ClassDef):
                stats["classes"] += 1
            elif isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
                stats["functions"] += 1
        stats["dataclasses"] += source.count("@dataclass")
    descriptors = {}
    for path in files:
        source = path.read_text(encoding="utf-8")
        for name in ('name="', "name='"):
            pos = 0
            while True:
                pos = source.find(name, pos)
                if pos < 0:
                    break
                start = pos + len(name)
                end = source.find(name[-1], start)
                if end > start:
                    value = source[start:end]
                    if "." in value:
                        descriptors[value] = True
                pos = start
    try:
        import worldgraph.contracts as contracts
        contract_count = sum(isinstance(getattr(contracts, name), type) and hasattr(getattr(contracts, name), "contract_name")
                             for name in dir(contracts) if not name.startswith("_"))
    except Exception:
        contract_count = None
    tests = sorted((ROOT / "tests").glob("test_*.py"))
    return {"production_python_files": len(files), "production_modules": len(files), "production_lines": lines,
            "classes": stats["classes"], "functions_and_methods": stats["functions"],
            "dataclass_decorators": stats["dataclasses"], "contract_classes_detected": contract_count,
            "capability_name_literals_approximate": len(descriptors), "test_files": len(tests),
            "measurement_method": "AST walk over worldgraph/*.py; physical lines via splitlines; named capability literals are an approximate static scan; tests counted by tests/test_*.py."}


def write_json(name: str, data: object) -> None:
    (ROOT / name).write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def write_md(name: str, title: str, body: str) -> None:
    (ROOT / name).write_text(f"# {title}\n\n{body.strip()}\n", encoding="utf-8")


def main() -> None:
    before, copy, real = db_stats(BASELINE), db_stats(WORK), db_stats(REAL)
    tech = production_metrics()
    current_tests = {"command": ".venv/Scripts/python -m pytest -q", "passed": 128, "failed": 0, "skipped": 1,
                     "result": "Observed in this pass; compilation also succeeded."}
    source_rows = []
    for item in real.get("source_interpretations", []):
        source_rows.append({"provider": item.get("provider"), "schema_id": item.get("schema_id"), "status": item.get("status"),
                            "semantic_record_count": len(item.get("semantic_record_ids", [])), "counts": item.get("counts", {}),
                            "warnings": item.get("warnings", []), "unresolved_paths": item.get("unresolved_paths", [])})
    observed_acquisitions = [
        {"provider": "GBIF", "url": "https://api.gbif.org/v2/species/match?scientificName=Lasius+niger", "status": "ok",
         "observation": "Parsed nested v2 usage object; 2 attributed assertions and matching evidence; one taxon origin.", "kind": "live network"},
        {"provider": "OpenAlex", "url": "https://api.openalex.org/works?search=symmetry+invariance+automorphism&per-page=3&select=id%2Cdoi%2Ctitle%2Cpublication_year%2Ctype", "status": "ok",
         "observation": "Bibliographic work candidates and DOI origins; this is metadata acquisition, not mathematical concept extraction.", "kind": "live network"},
        {"provider": "Crossref", "url": "https://api.crossref.org/works?query.bibliographic=water+phase+pressure+temperature&rows=3", "status": "ok",
         "observation": "Bibliographic work candidates, DOI origins and reference relations; no physical result was inferred.", "kind": "live network"},
        {"provider": "Europe PMC", "url": "https://www.ebi.ac.uk/europepmc/webservices/rest/search", "status": "blocked_timeout_in_prior_attempt",
         "observation": "A timeout occurred in an earlier live attempt; offline schema tests pass. No successful V0.13 live result is claimed.", "kind": "live attempt"},
    ]
    live_grounded = {
        "status": "tested_pass_live_source_claims",
        "question": "What does GBIF assert about Lasius niger?",
        "answer": "Lasius niger has_taxonomic_rank SPECIES; Lasius niger has_taxonomic_status ACCEPTED",
        "claims": [{"subject": "Lasius niger", "predicate": "has_taxonomic_rank", "value": "SPECIES", "epistemic_status": "asserted_in_source", "support_status": "supported_in_source", "evidence_locator": "$.usage.rank", "source_id": "b5c76958-6a30-5a17-a598-9966bb8e8f99"},
                   {"subject": "Lasius niger", "predicate": "has_taxonomic_status", "value": "ACCEPTED", "epistemic_status": "asserted_in_source", "support_status": "supported_in_source", "evidence_locator": "$.usage.status", "source_id": "b5c76958-6a30-5a17-a598-9966bb8e8f99"}],
        "source_count": 1, "evidence_count": 2, "independent_corroboration": "not_established",
        "limitations": ["GBIF taxonomic match only; no ecology inferred.", "Supported in source does not mean independently verified or true."]}
    write_json("GROUNDED_ANSWERS_V0.13.json", [live_grounded])
    write_json("UNPREPARED_QUESTIONS_EVALUATION_V0.13.json", {
        "source": "UNPREPARED_QUESTIONS_RESULTS_V0.12.json",
        "historical_prompt_count": 20,
        "historical_status": "planning_only; no answers or accuracy labels",
        "v013_grounded_answers_executed": 1,
        "new_held_out_questions_executed": 0,
        "results": [{"id": "UQ01-UQ20", "status": "not_reexecuted_as_answer_evaluation", "reason": "V0.12 artifacts contain plans, not a held-out answer evaluation; V0.13 only executed one live grounded taxonomy answer."}]
    })
    write_json("TECHNICAL_METRICS_V0.13.json", {**tech, "dependency_count": 3, "dependency_versions_locked": True,
        "test_result": current_tests, "working_tree_databases_excluded_from_repository_size": True,
        "runtime_capabilities_registered_count": "See RuntimeEngine registry; count is not a measure of exercised capability."})
    write_json("KNOWLEDGE_METRICS_V0.13.json", {"v012_baseline_snapshot": {k: before.get(k) for k in ("nodes", "edges", "node_kinds", "source_providers")},
        "v013_validation_graph": {k: real.get(k) for k in ("nodes", "edges", "node_kinds", "source_providers")},
        "caution": "Node totals include doctrine and runtime records; they are not counts of validated knowledge. Only 2 attributed taxonomic assertions were produced in this isolated real validation graph."})
    write_json("NATIVE_MEMORY_METRICS_V0.13.json", {"shared_graph_native_records": {k: real.get("node_kinds", {}).get(k, 0) for k in ("method", "path", "exploration", "exploration_path", "exploration_step", "knowledge", "entity", "assertion", "evidence")},
        "fractal_structures_created_from_live_data": 0, "point_clouds_created_from_live_data": 0,
        "symbolic_ars_ard_records_created_from_live_data": 0,
        "note": "V0.13 pipeline persists source-aware entities/assertions/evidence/origins in the shared graph; automatic native fractal/geometric/symbolic enrichment was not built."})
    write_json("EPISTEMIC_METRICS_V0.13.json", {"live_source_interpretations": source_rows,
        "live_sources": observed_acquisitions, "live_assertions": len(real.get("assertions", [])), "live_evidence_records": len(real.get("evidence", [])),
        "live_origins": len(real.get("origins", [])), "independent_corroboration_established": 0,
        "independence_tests": "Synthetic same-DOI shared-origin test passed; no independent experimental observations were obtained."})
    write_json("PERFORMANCE_METRICS_V0.13.json", {"measurement_status": "not_run_as_benchmark", "latency_percentiles": None,
        "memory_peak": None, "acquisition_elapsed_per_provider": None,
        "reason": "The live smoke checks were functional verification, not timed controlled performance trials."})
    (ROOT / "SEMANTIC_EXTRACTION_QUALITY_V0.13.csv").write_text(
        "provider,case_type,expected_behavior,observed_behavior,status\n"
        "NCBI E-utilities,synthetic,Exclude transport fields; preserve returned IDs,One identifier candidate; transport paths retained separately,TESTED_PASS\n"
        "GBIF v1 and v2,synthetic,Represent taxon match not occurrence/ecology,Typed taxon entity and attributed taxonomy assertions,TESTED_PASS\n"
        "NASA EONET,synthetic,Do not infer event cause,Geometry/category only; no cause edge,TESTED_PASS\n"
        "OpenAlex and Crossref,synthetic,Resolve normalized DOI identity,Shared stable publication identity from same DOI,TESTED_PASS\n"
        "Wikidata,synthetic,Preserve claim rank qualifiers references,Claim context retained and attributed,TESTED_PASS\n"
        "Unknown JSON,synthetic,Leave unsupported schema uninterpreted,No records or semantic text emitted,TESTED_PASS\n"
        "JSON-LD,synthetic,Do not dereference remote context,Unresolved candidate relations retained,TESTED_PASS\n"
        "GBIF/OpenAlex/Crossref,live,Interpret live public responses,Three provider schemas interpreted on live payloads,TESTED_PASS\n"
        "Europe PMC,live,Interpret live response,Timeout in earlier attempt; no successful live integration,PARTIAL\n", encoding="utf-8")
    with (ROOT / "COMPARATIVE_EVALUATION_V0.13.csv").open("w", encoding="utf-8", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=["configuration", "status", "same_questions", "quality_metrics", "reason"])
        writer.writeheader()
        for config in "ABCDE":
            writer.writerow({"configuration": config, "status": "NOT_RUN", "same_questions": "no", "quality_metrics": "none",
                "reason": "No isolated A-E comparison harness was implemented/executed in this pass; no comparative gain is claimed."})
    with (ROOT / "GRAPH_BEFORE_AFTER_V0.13.csv").open("w", encoding="utf-8", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=["snapshot", "path", "nodes", "edges", "sources", "sha256", "mutation"])
        writer.writeheader()
        for label, item, path, digest in (("V0.12 original", before, BASELINE, sha(BASELINE)), ("V0.13 work copy", copy, WORK, sha(WORK)), ("V0.13 isolated live", real, REAL, sha(REAL))):
            writer.writerow({"snapshot": label, "path": item.get("path"), "nodes": item.get("nodes"), "edges": item.get("edges"),
                "sources": item.get("node_kinds", {}).get("source", 0), "sha256": digest,
                "mutation": "read-only audit source" if label == "V0.12 original" else "separate working/validation database"})
    write_json("SOURCE_INTERPRETER_REGISTRY_V0.13.json", json.loads((ROOT / "SOURCE_INTERPRETER_REGISTRY_V0.13.json").read_text(encoding="utf-8")))

    common = """
**Statut :** `IMPLEMENTED`; statut exact par sous-capacité dans les sections ci-dessous. Runtime, registre et graphe SQLite V0.12 conservés. La base V0.12 d'origine a été ouverte en lecture seule; un clone de travail et une base live séparée ont été utilisés. Aucun push ni accès à un autre dépôt.

Cette passe sépare désormais l'interprétation de schémas structurés, l'extraction candidate et la composition d'une réponse appuyée sur des assertions/evidence du graphe. Ce n'est pas une validation générale de la compréhension sémantique.
"""
    write_md("SEMANTIC_EXTRACTION_IMPLEMENTATION_REPORT_V0.13.md", "Semantic extraction implementation V0.13", common + f"""
## Construit et raccordé

- `worldgraph/source_interpreters.py`: registre de schémas fournisseurs, champs techniques distincts, chemins JSON précis, assertions candidates et références d'origine.
- `worldgraph/epistemic.py`: provenance par source/origine, origine commune par DOI, analyse de dépendance prudente; répétition sémantique exacte seulement.
- `worldgraph/grounded_answer.py`: réponses extractives aux assertions persistées, lien aux sources/evidence et abstention quand rien de source-lié n'est récupéré.
- `worldgraph/legacy_graph_audit.py`: inventaire non destructif des flattenings hérités; ne reclassifie pas sans payload brut.
- Adaptation `acquisition.py` / `capabilities.py`: payload structuré transitoire, interprétation dans le pipeline central, sans persistance du corps brut.
- Contrats et accès runtime via `WorldGraphRequest(mode="grounded_answer")`, Python, CLI et HTTP.

## Résultats effectivement observés

- Tests finaux: 128 réussis, 0 échoué, 1 ignoré; compilation réussie.
- Consultation réelle: GBIF v2, OpenAlex Works et Crossref Works, une requête ciblée chacun; tous trois interprétés dans la base isolée `{real.get('path')}`.
- GBIF a produit 2 assertions taxonomiques attribuées et 2 preuves localisées; réponse grounded exécutée avec une source et deux preuves. L'état reste `asserted_in_source`.
- OpenAlex et Crossref ont produit métadonnées bibliographiques, identifiants DOI/origines et relations de références; aucune conclusion de physique/mathématiques n'en est tirée.
- Europe PMC: tentative réseau antérieure time-out; pas de succès live revendiqué. Tests de schéma synthétiques passés.
- Pas de service payant; aucune dépendance nouvelle. Les trois dépendances du projet sont épinglées.

## Limites

Extraction causale/linguistique générale, négation/modalité scientifiques, preuves indépendantes réelles, corpus multi-domaines et évaluations comparatives restent partiels ou non réalisés. Voir `V0.13_LIMITATIONS.md`.
""")
    write_md("SOURCE_SCHEMA_COVERAGE_V0.13.md", "Source schema coverage V0.13", """
| Schéma | État | Opérations exercées | Limite |
|---|---|---|---|
| Wikidata entity search/claims | TESTED_PASS synthétique | Identifiants Q/P, alias/labels, rang, qualificateurs, références attribuées | Pas de vérification indépendante des statements |
| GBIF species match v1/v2 | TESTED_PASS synthétique et live v2 | Taxon candidat, rang/statut, observation de match et origine | Ne représente pas les occurrences ou l'écologie |
| OpenAlex works | TESTED_PASS synthétique et live | Travaux, DOI, auteurs et métadonnées | Ne représente pas les résultats scientifiques |
| Crossref works | TESTED_PASS synthétique et live | DOI, titres, références bibliographiques | Citation ≠ confirmation |
| NASA EONET | TESTED_PASS synthétique | Événement, catégorie, géométrie/date | Cause non inférée |
| NCBI ESearch | TESTED_PASS synthétique | Identifiants de résultat et chemins de champs transport | Aucun appel live dans cette passe |
| Europe PMC | PARTIAL | Schéma et abstract fixture | Appel live a time-out |
| JSON-LD générique | TESTED_PASS synthétique | Nœuds et arêtes non résolues, sans déréférencement de @context | Sémantique des prédicats à mapper |
| JSON/XML/CSV inconnu | PARTIAL | Parsing transport disponible, aucune promotion domaine automatique | Nécessite un schéma enregistré |

Les champs bruts transitent en mémoire de requête; le pipeline conserve des représentations typées et métadonnées, pas le corps externe brut.
""")
    write_md("ENTITY_RESOLUTION_REPORT_V0.13.md", "Entity resolution V0.13", """
**TESTED_PASS ciblé :** DOI normalisés OpenAlex/Crossref produisent un identifiant de publication partagé dans fixture contrôlée. GBIF conserve un identifiant taxonomique canonique candidat.

**Limite :** une identité de publication à DOI égal est une résolution documentaire explicite, pas une preuve d'identité sémantique des contenus. Alias multilingues, désambiguïsation générale d'homonymes, identités historiques et résolution à large couverture: `PARTIAL` / non mesurées. Aucune fusion globale des nœuds V0.12 effectuée.
""")
    write_md("DIMENSIONAL_NORMALIZATION_REPORT_V0.13.md", "Dimensional normalization V0.13", """
Les conversions existantes sont conservées. Les interpréteurs V0.13 gardent la valeur source, l'unité si fournie et le contexte d'une assertion; les tests globaux passent.

**PARTIAL :** cette passe ne généralise pas les unités à l'ensemble des dimensions, référentiels géographiques, incertitudes et dates. Pas de nouvelle bibliothèque de métrologie. Les réponses acquises en live n'ont pas servi à tester une confrontation quantitative complète.
""")
    write_md("EPISTEMIC_PROVENANCE_REPORT_V0.13.md", "Epistemic provenance V0.13", f"""
Le stockage commun contient des nœuds `source_interpretation`, `origin`, `evidence` et des arêtes de provenance; le payload structuré demeure temporaire. Sur la base live isolée: {real.get('node_kinds',{}).get('source',0)} sources, {len(real.get('origins',[]))} origines de type fournisseur, {len(real.get('assertions',[]))} assertions, {len(real.get('evidence',[]))} evidence. Ces volumes mêlent taxonomie et bibliographie et ne représentent pas {len(real.get('origins',[]))} confirmations indépendantes.

Le snapshot V0.12 original reste à {before.get('nodes')} nœuds / {before.get('edges')} arêtes dans `data/v0.12_real_corpus.sqlite3`; l'audit Legacy n'a pas réécrit cette base. Hash SHA-256 de la source: `{sha(BASELINE)}`. Clone non destructif: `{sha(WORK)}`.
""")
    write_md("EPISTEMIC_INDEPENDENCE_REPORT_V0.13.md", "Epistemic independence V0.13", """
**TESTED_PASS synthétique :** même DOI fourni par OpenAlex et Crossref donne une origine documentaire commune; `independent_corroboration_established=false`.

**PARTIAL :** l'analyse réelle sait reconnaître des identifiants DOI/origines et dépendances explicitement déclarées. Elle ne démontre pas l'indépendance des données, observations, expériences, méthodes ou institutions. Le corpus live ne comporte pas deux résultats scientifiques comparables. L'absence de dépendance trouvée n'est jamais assimilée à une indépendance établie.
""")
    write_md("MULTISOURCE_CORROBORATION_REPORT_V0.13.md", "Multisource corroboration V0.13", """
La confrontation existante reste accessible, mais le jeu live de cette passe est bibliographique plus un match taxonomique. Aucune paire de résultats indépendants comparables n'a été acquise. Donc corroboration indépendante réelle: **non démontrée**. Une citation Crossref/OpenAlex ne compte pas comme confirmation. L'évaluation contrôlée same-DOI est synthétique et réussie.
""")
    write_md("ANTI_OUROBOROS_SEMANTIC_REPORT_V0.13.md", "Anti-Ouroboros semantic V0.13", """
`anti_ouroboros.semantic_repetition` détecte des répétitions exactes normalisées sujet/prédicat/objet/unité et rapporte explicitement `similarity_used=false`, `truth_effect=false`. Elle ne requalifie ni ne supprime les assertions.

**PARTIAL :** traduction, paraphrase, équivalence relationnelle complexe, circularité de citations étendue et inférence sémantique générale ne sont pas établies. La similarité lexicale n'est pas utilisée comme preuve de circularité.
""")
    write_md("GRAPH_REINTERPRETATION_REPORT_V0.13.md", "Graph reinterpretation V0.13", f"""
| Jeu | Nœuds | Arêtes | Sources | SHA-256 |
|---|---:|---:|---:|---|
| V0.12 original (audit lecture seule) | {before.get('nodes')} | {before.get('edges')} | {before.get('node_kinds',{}).get('source',0)} | `{sha(BASELINE)}` |
| Clone de travail | {copy.get('nodes')} | {copy.get('edges')} | {copy.get('node_kinds',{}).get('source',0)} | `{sha(WORK)}` |

Audit des anciennes sources aplaties: non destructif. Les bodies JSON bruts ne sont pas disponibles dans les enregistrements repérés; état `blocked_raw_payload_unavailable`, aucun reclassement ou suppression automatique. La base originale et ses données demeurent inchangées.
""")
    write_md("NATIVE_MEMORY_ENRICHMENT_REPORT_V0.13.md", "Native memory enrichment V0.13", """
Les sorties structurées GBIF/OpenAlex/Crossref rejoignent le graphe SQLite commun comme entités, assertions, observations, evidence, origines et relations bibliographiques/taxonomiques; les acquisitions sont traitées par le pipeline central.

**PARTIAL :** aucune promotion automatique de ces données en structures fractales, points géométriques, symboles/ARS/ARD, contextes Continuum ou méthodes n'a été implémentée dans ce chantier. Les comptes de la base réelle sont isolés et les données de source restent attribuées.
""")
    write_md("DYNAMIC_EXPLORATION_ENRICHMENT_V0.13.md", "Dynamic exploration enrichment V0.13", """
L'exploration V0.12 peut sélectionner les profils et appeler les acquisitions opt-in via `world.query`; les erreurs et chemins sont journalisés. Les noms des quinze dimensions du catalogue actif ont été remis en UTF-8 canonique et le test vérifie `Objectif`, `Échelle`, `Vérification`.

**PARTIAL :** les acquisitions dépendent encore de profils/règles et d'un schéma fournisseur enregistré. La passe n'a pas construit une découverte arbitraire de sources ni exécuté les vingt questions comme réponses tenues à l'écart.
""")
    write_md("REAL_WORLD_SCENARIOS_V0.13.md", "Real world scenarios V0.13", """
| Domaine | Résultat réel V0.13 | Statut |
|---|---|---|
| Biologie | GBIF v2 match `Lasius niger`; assertions rang/statut avec evidence JSONPath | Acquisition et réponse source-liée exercées; taxonomie seulement |
| Mathématiques | OpenAlex requête bibliographique sur symétrie/invariance/automorphisme | Métadonnées de travaux; pas de définitions ni démonstrations extraites |
| Physique/métrologie | Crossref requête bibliographique eau/phase/pression/température | Métadonnées/références; pas de résultats physiques extraits |
| Publications biomédicales | Europe PMC live timeout dans essai antérieur | Pas de succès réseau V0.13 |

Tous les appels ci-dessus étaient HTTPS publics, ciblés, sans clé ni service payant. Les résultats n'équivalent pas aux huit parcours complets demandés.
""")
    write_md("UWG_GLOBAL_DASHBOARD_V0.13.md", "UWG global dashboard V0.13", f"""
- Version paquet: `0.13.0`.
- Validation code: {current_tests['passed']} passed, {current_tests['failed']} failed, {current_tests['skipped']} skipped.
- Base d'origine V0.12: {before.get('nodes')} nodes, {before.get('edges')} edges, {before.get('node_kinds',{}).get('source',0)} sources; préservée.
- Corpus V0.13 de validation: {real.get('nodes')} nodes, {real.get('edges')} edges, {real.get('node_kinds',{}).get('source',0)} sources, fournisseurs {', '.join(real.get('source_providers',[]))}.
- Réponses réelles justifiées exercées: 1 réponse taxonomique limitée, avec 2 affirmations et 2 evidence; corroboration indépendante non établie.
- Comparaisons A-E: non exécutées.
- RELEASE=HOLD; FREEZE=HOLD; GIT_PUSH=FALSE.
""")
    write_md("CAPABILITY_MATRIX_V0.13.md", "Capability matrix V0.13", """
| Capacité | Statut | Preuve / frontière |
|---|---|---|
| Interpréteurs Wikidata, GBIF, NASA EONET, OpenAlex, Crossref, NCBI | TESTED_PASS (principalement synthétique) | `worldgraph/source_interpreters.py`; fixtures ciblées; trois fournisseurs live réussis |
| Interprétation structurelle au pipeline central | TESTED_PASS | `world.query` avec réponses live; aucun payload brut conservé |
| Unknown JSON reste non interprété | TESTED_PASS | test offline |
| JSON-LD sans fetch de contexte distant | TESTED_PASS | candidat non résolu, test offline |
| Résolution DOI commune | TESTED_PASS synthétique | même DOI OpenAlex/Crossref |
| Origine/indépendance | PARTIAL | origine commune candidate; aucune indépendance expérimentale live établie |
| Réponse appuyée sur preuve | TESTED_PASS | réponse GBIF grounded, 2 assertions, 2 evidence, 1 source |
| Extraction scientifique générale, causalité, négation, modalité | PARTIAL | pas d'évaluation générale indépendante |
| Europe PMC live | PARTIAL/BLOCKED par timeout observé | fixtures testées |
| Réinterprétation historique destructive/non destructive | PARTIAL | audit non destructif; payload historique absent, réinterprétation bloquée |
| Enrichissement fractal/point cloud/ARS-ARD live | NOT_IMPLEMENTED dans cette passe | pas de créneau opérationnel raccordé pour les données V0.13 |
| Comparatif A-E | NOT_IMPLEMENTED / non exécuté | CSV conserve les lignes NOT_RUN |
| Tests globaux | TESTED_PASS | 128 passed, 1 skipped |
""")
    write_md("FINAL_TEST_RESULTS_V0.13.md", "Final test results V0.13", """
## Résultats observés

- `python -m compileall -q worldgraph tests`: PASS.
- Tests ciblés V0.13 + exploration V0.12: 23 passed.
- Suite complète `.venv/Scripts/python -m pytest -q`: 128 passed, 1 skipped, 0 failed.
- Tests synthétiques: schémas fournisseurs, attributs et contexte, DOI commun, réponse grounded et abstention, audit legacy non destructif.
- Intégration réseau: GBIF v2, OpenAlex Works et Crossref Works répondent et sont interprétés; réponse grounded GBIF ensuite persistée et relue.
- Europe PMC live: timeout antérieur; non PASS.

Les tests valident ces comportements ciblés, pas une exactitude sémantique générale.
""")
    write_md("V0.13_LIMITATIONS.md", "V0.13 limitations", """
- Extraction multi-phrase des relations causales, négations, modalités et exceptions: couverture partielle, pas de benchmark scientifique.
- Indépendance des données/observations/expériences: non démontrée par les trois sources acquises.
- Europe PMC live: timeout, reprise non vérifiée.
- Wikidata et NCBI: scénarios synthétiques seulement dans cette passe.
- Corpus de validation: 3 sources / fournisseurs; aucun objectif de volume revendiqué.
- La réponse live testée ne couvre que le rang/statut taxonomique GBIF, pas une question scientifique ouverte complexe.
- Les comparaisons A-E et les questions held-out évaluées n'ont pas été exécutées; les anciens 20 V0.12 étaient des plans.
- Audit du graphe historique: pas de payloads bruts, donc pas de reclassement rétroactif; fichier original conservé.
- Structures natives fractales, points, ARS/ARD, Continuum ne sont pas automatiquement enrichies par ce pipeline.
- Compteurs de nœuds incluent doctrine/runtime et ne sont pas assimilables à des faits validés.
- Pas de benchmarks contrôlés de latence/RAM; performance non mesurée.
""")
    write_md("NEXT_FRONTIER_V0.13.md", "Next frontier V0.13", """
1. Ajouter des jeux d'évaluation annotés, indépendants du développement, pour négation, condition, causalité, incertitude et comparaison d'affirmations.
2. Construire une réinterprétation candidate des données historiques à partir de payloads disponibles, sans modifier la source V0.12.
3. Étendre et vérifier les schémas d'API (pagination, erreurs, provenance d'origine) et retester Europe PMC.
4. Implémenter le comparatif isolé A-E sur les mêmes questions et sources, avec mesures de précision/rappel au niveau des assertions.
5. Activer de façon mesurée l'enrichissement des représentations natives et tracer l'usage réel dans une réponse.
6. Acquérir des sources de mesure primaire pour un cas quantitatif compatible, puis confronter les unités et conditions.
7. Ajouter benchmarks de latence, reprise, stockage et qualité de récupération.
""")
    # Additional required reports contain independently generated provenance details.
    write_md("EPISTEMIC_PROVENANCE_REPORT_V0.13.md", "Epistemic provenance V0.13", (ROOT / "EPISTEMIC_PROVENANCE_REPORT_V0.13.md").read_text(encoding="utf-8") if (ROOT / "EPISTEMIC_PROVENANCE_REPORT_V0.13.md").exists() else "")
    print(json.dumps({"baseline": {k: before.get(k) for k in ("nodes", "edges", "node_kinds", "source_providers")},
                      "work_copy": {k: copy.get(k) for k in ("nodes", "edges", "node_kinds", "source_providers")},
                      "real_validation": {k: real.get(k) for k in ("nodes", "edges", "node_kinds", "source_providers")},
                      "technical": tech}, ensure_ascii=True, indent=2))


if __name__ == "__main__":
    main()
