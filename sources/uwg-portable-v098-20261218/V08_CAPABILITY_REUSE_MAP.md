# Capacités V0.8 réutilisées — V0.9

| Capacité existante | Réemploi V0.9 |
|---|---|
| RuntimeEngine / Orchestrator / CapabilityRegistry | Bootstrap idempotent du catalogue doctrinal; nouvelles opérations enregistrées dans le même registre. |
| `GraphStore` SQLite | Notices MethodRecord, dimensions et relations entre méthodes sur les mêmes tables `nodes`/`edges`. |
| ExplorationRecord/Path/Step et OuroborosTrace | Les branches produites par `exploration.open_paths` sont des `ExplorationPath` et `ExplorationStep` V0.8 rattachés au même ExplorationRecord. |
| Réciprocité/fractal/Anti-Ouroboros V0.8 | Conservés sans remplacement; les nouvelles branches utilisent une traversée relationnelle bornée, pas de prétention à l’inférence fractale générale. |
| Provenance / assertions | Les méthodes pointent aux empreintes des six sources; aucune affirmation d’indépendance supplémentaire n’est créée. |
| API Python / HTTP / CLI | Facade V1 conservée et étendue avec dimension, méthodes, materialisation et ouverture de branches. |
| Contrats | `MethodRecord`, `ExplorationPath`, `ExplorationStep`, `RelationRecord` existants; dimensions sous forme de record versionné local, sans migration SQLite. |

Référence de baseline : version du paquet V0.8.0, rapport de validation historique. La passe n’a pas modifié le graphe existant ni créé de magasin secondaire.
