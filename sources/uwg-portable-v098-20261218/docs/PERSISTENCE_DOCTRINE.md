# Doctrine Permanente de Persistance — Universal World Graph

À partir de la version **V0.57**, Universal World Graph applique une doctrine stricte de mémoire cumulative et de chemin de stockage canonique unique.

## 1. Chemin canonique permanent

- Base de connaissances permanente : `data/canonical/worldgraph.sqlite3`
- Manifeste canonique : `data/canonical/manifest.json`
- Journal des révisions et conflits : `data/canonical/revisions/`
- Sauvegardes indépendantes restaurables : `data/canonical/backups/`

## 2. Règles obligatoires

1. **Un seul patrimoine cumulatif** : toutes les versions (V0.57 et suivantes) ouvrent, lisent, enrichissent transactionnellement et révisent `data/canonical/worldgraph.sqlite3`.
2. **Interdiction des copies complètes par version** : ne plus créer de copies complètes `artifacts/v0.xx/uwg_v0xx_candidate.sqlite3` ou `uwg_v0xx_final_checkpoint.sqlite3`.
3. **Interdiction de reconstruire la mémoire à chaque passe** : reprendre les curseurs, connaissances, relations, méthodes, chemins et représentations déjà persistés.
4. **Séparation des artefacts** : `artifacts/v0.xx/` contient exclusivement les rapports, métriques, reçus, registres, manifestes de révision, tests et files de reprise.
5. **Tests isolés** : les tests unitaires peuvent utiliser de petites bases temporaires (`tmp_path` ou `:memory:`), nettoyées automatiquement après exécution.
6. **Suppression sécurisée** : aucune suppression de fichier contenant des données uniques non intégrées, aucun WAL/SHM actif supprimé manuellement.
7. **Autorité KX108 inchangée** : `KX108` conserve son autorité dans son périmètre ; ne pas reconstruire les moteurs Obsidia.
8. **Unification des points d'entrée (V0.86+)** : `RuntimeEngine`, `CLI` et `HTTP` résolvent exclusivement `CANONICAL_DB_PATH` (`data/canonical/worldgraph.sqlite3`) en production ; `data/worldgraph.sqlite3` est interdit et `WORLDGRAPH_DB` est limité aux bases de tests isolées.
