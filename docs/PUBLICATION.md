# Ce que contient cette version publique

Cette branche reprend l'historique des capacités, commit par commit, à partir de la branche `unified`. Les sources issues de dépôts privés en ont été retirées. Rien n'est perdu : le contenu complet est conservé dans des sauvegardes privées.

Les fichiers `STATUS.json` décrivent des essais faits le 18 au 22/12 sur la version **complète**. Ils n'ont pas été relancés sur cette version.

## Capacités complètes : 17
Tous leurs fichiers sont présents.

## Capacités partielles : 19
| Capacité | Fichiers non publiés |
|---|---:|
| `CAP-API-01_obsidia-api` | 1 |
| `CAP-BLD-02_capability-graph-lease` | 9 |
| `CAP-BRD-05_voice` | 1 |
| `CAP-BRD-06_orchestration-router` | 1 |
| `CAP-BRD-08_studio-e11-composition` | 1 |
| `CAP-CAPAUTH-01_mission-authority` | 3 |
| `CAP-DOM-01_domains-governed` | 7 |
| `CAP-EDU-01_education` | 2 |
| `CAP-GEN-01_gencoin` | 4 |
| `CAP-GPS-02_gps-fail-closed` | 1 |
| `CAP-JRV-02_jarjar-governed-pc` | 14 |
| `CAP-KX108-05_world-action-pre` | 3 |
| `CAP-MEM-02_advanced-memory` | 1 |
| `CAP-MEM-03_native-memory-candidates` | 2 |
| `CAP-MEM-04_native-memory-recovery` | 2 |
| `CAP-OBS-05_native-runtime` | 1 |
| `CAP-OBS-06_receipts-provenance` | 1 |
| `CAP-OBS-08_lean-agent-formalisation` | 1 |
| `CAP-SPT-02_temporal-context` | 1 |

Pour 10 d'entre elles, il ne manque que le module de grammaire française. `tools/add_french_grammar.py` a besoin de ce module.

## Capacités non publiées : 4
- `CAP-BW-01_brody-world-physique`
- `CAP-JRV-01_jarjar-engine`
- `CAP-MON-01_monde-obsidia`
- `CAP-STU-01_studio-editorial`

Elles viennent presque entièrement de dépôts privés. Leurs lignes restent dans `registry/CAPABILITIES.csv`.

## Sources
Seul `sources/x108-proofs-head-4f1a02be-fixe` a été ajouté, car des essais s'en servent comme base. Il ne contient que des fichiers déjà publics ; son manifeste a été réduit en conséquence.
