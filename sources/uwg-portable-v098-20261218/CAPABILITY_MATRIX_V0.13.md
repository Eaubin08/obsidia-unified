# Capability matrix V0.13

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
