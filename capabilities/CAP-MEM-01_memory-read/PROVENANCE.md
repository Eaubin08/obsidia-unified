# CAP-MEM-01 : mémoire native, lecture seule

**Statut : `MERGED_IN_LAB`.** Le code est repris, testé dans un laboratoire fabriqué uniquement à partir de ce dossier, et dispose d'un adaptateur P1 en lecture seule. **Pas encore `FUNCTIONAL_FOR_P1`** : l'affichage dans le produit reste à brancher et valider.

## Provenance (copies fidèles, sauf une modification signalée)
Source : instantané `x138-fixe-unified-runtime-20261208` (paquet X138 du fixe, 08/12/2026).

| Fichier | Empreinte d'origine (SHA-256) | Octets |
| --- | --- | --- |
| `apps/obsidia_api/__init__.py` | `f62b29841ec69f34…` | 82 |
| `apps/obsidia_api/brody_obsidia_native_memory.py` | `56d63675fbdc6271…` | 32438 |
| `apps/obsidia_api/brody_memory_response_chain_adapter.py` | `00cc3efa3783f913…` | 45056 |

Test d'origine : `tests/test_obsidia_native_memory_reader_c2b_m4a2.py` (empreinte `146e2b94ceea0b9d…`), repris à l'identique (attente de 3 267 fiches conservée) dans `tests/test_native_memory_reader.py`.

Données (dans `sources/`, jamais copiées ici) :
- index natif : `x138-fixe-native-memory-index-data-20261208` (3 267 fiches) ;
- ancien index archivé : `x138-fixe-native-memory-legacy-graphiti-20261208`.

## Modification apportée (une seule)
Dans `apps/obsidia_api/brody_obsidia_native_memory.py`, fonction `load_native_memory_index` : l'ajout des « corpus distribués » est **désactivé par défaut**. Ce code lisait le Bureau de l'ordinateur (`_DESKTOP_ROOT`) et ajoutait des fiches selon la machine (3 267 sur une machine propre, 3 404 sur ce portable). Réactivable avec `OBSIDIA_NATIVE_MEMORY_DISTRIBUTED=1`.

## Tests (laboratoire isolé : `python tools/run_capability_tests.py CAP-MEM-01`)
Résultat courant dans `STATUS.json` : **11 réussis, 0 échec, 1 mis à part.**
- 7 tests du lecteur d'origine, dont la preuve que le lecteur est en lecture seule et sans souveraineté, et qu'il n'a aucune surface réseau.
- 4 tests de l'adaptateur P1 (ajoutés ici) : résumé de l'index, échec propre si l'index manque, recherche bornée et tronquée, aucun accès en écriture, réseau ou processus.

**Mis à part, avec sa raison** (`lab.json`) : `test_native_ranking_matches_proven_legacy_semantics`. **Cause non établie.** Fichier de référence présent et identique ; mêmes 3 267 fiches dans les deux copies de l'index. Sur 22 requêtes, 18 ont le même classement hors extrait ; 4 diffèrent (3 par l'ordre d'ex æquo, `ltcuplus` par les scores eux-mêmes). Le lecteur natif retire l'en-tête d'ingestion avant l'extrait. Hypothèses : test périmé, ou notation modifiée. À confirmer sur le fixe. *(Deux versions précédentes de cette fiche étaient inexactes : « fichier absent », puis « simple départage des ex æquo ».)*

## Nature des données
Fiches de connaissance dont chacune porte des drapeaux explicites (`allowed_to_act`, `allowed_to_decide`, `emits_verdict`, `kernel_mutation`, `memory_authority`…). L'adaptateur vérifie qu'aucune fiche n'a de pouvoir. Aucun secret détecté.

## Reste à faire pour `FUNCTIONAL_FOR_P1`
1. Afficher l'état dans la page « État des fonctions » du produit (lecture seule).
2. Rejouer le test mis à part sur le fixe et trancher : test périmé ou régression de l'index.
