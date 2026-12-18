# Instructions de travail — Universal World Graph

## Autorité

Ce dépôt est un moteur autonome. Ne pas modifier d'autres dépôts depuis ce chantier. Les éventuels dépôts Obsidia ne sont consultables qu'en lecture seule, selon l'accès autorisé.

## Architecture

- Une entrée canonique, un runtime, un orchestrateur, un registre.
- Contrats et statuts communs ; pas de moteur parallèle par domaine.
- Graphe multidimensionnel et mémoire native : responsabilités différentes, adaptateurs explicites.
- Aucune dépendance au démarrage complet d'Obsidia.
- KX108 garde son autorité dans son propre périmètre.

## Mémoire

Chercher, inspecter et tracer les vrais composants historiques. Ne jamais présenter une réimplémentation ou un stub comme une récupération native certifiée.

## Implémentation

Créer les fonctionnalités opérationnelles et les relier au runtime. Éviter les campagnes de tests globales répétées pendant chaque sous-étape ; maintenir les garde-fous indispensables. Exécuter les tests bout-en-bout en fin de passe. Ne jamais inventer un PASS.

## Confidentialité

Le dépôt est actuellement public : pas de secrets, clés, archives ou code privé. L'évolution future vers privé n'annule pas les copies publiques passées. Pas de push ou publication de composants sensibles sans autorisation explicite.

## Sortie de passe

Rapporter `IMPLEMENTED`, `TESTED_PASS`, `TESTED_FAIL`, `BLOCKED`, `MISSING_NATIVE_IMPLEMENTATION`, `NOT_IMPLEMENTED`. Conserver `RELEASE=HOLD` en attente de revue.

## Doctrine Permanente de Persistance (V0.57+)

- Chemin canonique permanent unique : `data/canonical/worldgraph.sqlite3` (manifeste dans `data/canonical/manifest.json`, révisions dans `data/canonical/revisions/`, sauvegardes indépendantes dans `data/canonical/backups/`).
- Enrichissement cumulatif obligatoire : toutes les versions (V0.57+) ouvrent et enrichissent transactionnellement `data/canonical/worldgraph.sqlite3` et reprennent les curseurs/résultats existants.
- Interdiction de créer des copies SQLite complètes par version dans `artifacts/v0.xx/` ou de reconstruire la mémoire à chaque passe (voir [docs/PERSISTENCE_DOCTRINE.md](docs/PERSISTENCE_DOCTRINE.md)).
- `artifacts/v0.xx/` ne contient que les rapports, métriques, reçus, registres, manifestes de révision, tests et files de reprise.
- Aucune suppression de fichier contenant des données uniques non intégrées ; aucun WAL/SHM actif supprimé manuellement.
- **Unification Runtime (V0.86+)** : `RuntimeEngine`, `CLI` et `HTTP` résolvent exclusivement `CANONICAL_DB_PATH` (`data/canonical/worldgraph.sqlite3`) en production ; l'ancien chemin `data/worldgraph.sqlite3` est interdit et `WORLDGRAPH_DB` ne peut pas détourner le patrimoine de production (réservé aux petites bases isolées de test).
