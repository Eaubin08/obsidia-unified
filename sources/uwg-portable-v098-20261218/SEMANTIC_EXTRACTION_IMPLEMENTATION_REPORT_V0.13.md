# Semantic extraction implementation V0.13

**Statut :** `IMPLEMENTED`; statut exact par sous-capacité dans les sections ci-dessous. Runtime, registre et graphe SQLite V0.12 conservés. La base V0.12 d'origine a été ouverte en lecture seule; un clone de travail et une base live séparée ont été utilisés. Aucun push ni accès à un autre dépôt.

Cette passe sépare désormais l'interprétation de schémas structurés, l'extraction candidate et la composition d'une réponse appuyée sur des assertions/evidence du graphe. Ce n'est pas une validation générale de la compréhension sémantique.

## Construit et raccordé

- `worldgraph/source_interpreters.py`: registre de schémas fournisseurs, champs techniques distincts, chemins JSON précis, assertions candidates et références d'origine.
- `worldgraph/epistemic.py`: provenance par source/origine, origine commune par DOI, analyse de dépendance prudente; répétition sémantique exacte seulement.
- `worldgraph/grounded_answer.py`: réponses extractives aux assertions persistées, lien aux sources/evidence et abstention quand rien de source-lié n'est récupéré.
- `worldgraph/legacy_graph_audit.py`: inventaire non destructif des flattenings hérités; ne reclassifie pas sans payload brut.
- Adaptation `acquisition.py` / `capabilities.py`: payload structuré transitoire, interprétation dans le pipeline central, sans persistance du corps brut.
- Contrats et accès runtime via `WorldGraphRequest(mode="grounded_answer")`, Python, CLI et HTTP.

## Résultats effectivement observés

- Tests finaux: 128 réussis, 0 échoué, 1 ignoré; compilation réussie.
- Consultation réelle: GBIF v2, OpenAlex Works et Crossref Works, une requête ciblée chacun; tous trois interprétés dans la base isolée `data\v0.13_semantic_validation2.sqlite3`.
- GBIF a produit 2 assertions taxonomiques attribuées et 2 preuves localisées; réponse grounded exécutée avec une source et deux preuves. L'état reste `asserted_in_source`.
- OpenAlex et Crossref ont produit métadonnées bibliographiques, identifiants DOI/origines et relations de références; aucune conclusion de physique/mathématiques n'en est tirée.
- Europe PMC: tentative réseau antérieure time-out; pas de succès live revendiqué. Tests de schéma synthétiques passés.
- Pas de service payant; aucune dépendance nouvelle. Les trois dépendances du projet sont épinglées.

## Limites

Extraction causale/linguistique générale, négation/modalité scientifiques, preuves indépendantes réelles, corpus multi-domaines et évaluations comparatives restent partiels ou non réalisés. Voir `V0.13_LIMITATIONS.md`.
