# CAP-MEM-01 : mémoire native, lecture seule (pilote)

**Statut : EN COURS. Pas encore « fonctionnelle pour P1 ».** Aucun code n'a encore été copié ici : cette fiche consigne ce qui est établi.

## Sources
| Quoi | Instantané (dans `sources/`) |
| --- | --- |
| Code du lecteur : `brody/memory/native_reader.py` (882 lignes), `apps/obsidia_api/brody_obsidia_native_memory.py` | `x138-fixe-unified-runtime-20261208` |
| Données : index de mémoire native (`obsidia_native_memory_records_v1.jsonl`, 11 Mo) | `x138-fixe-native-memory-index-data-20261208` |

Le lecteur cherche l'index dans `_obsidia_native_memory/OBSIDIA_NATIVE_MEMORY_INDEX_V1/` (relatif à la racine du runtime).

## Ce qui a été exécuté (laboratoire isolé, hors des dépôts)
Fichier de test : `tests/test_obsidia_native_memory_reader_c2b_m4a2.py` (8 tests).

| Situation | Résultat |
| --- | --- |
| Sans le fichier de données | 4 réussis, 4 échecs (`NATIVE_MEMORY_INDEX_NOT_FOUND`) |
| Avec l'index de données | **5 réussis, 3 échecs** |

Le test de non-souveraineté (`test_native_reader_is_readonly_non_sovereign`) passe : le lecteur ne peut ni agir ni décider.

## Les 3 échecs restants : à trancher
- `test_native_reader_loads_complete_index` et `test_required_known_query_returns_native_material` attendent **3 267 fiches** ; le lecteur en charge **3 404**. Les données ont grandi depuis l'écriture du test : mettre à jour l'attente, ou retrouver la version des données attendue.
- `test_native_ranking_matches_proven_legacy_semantics` compare le classement natif à un ancien classement et trouve 8 éléments de plus pour la requête `x108`. Même cause probable (données plus récentes).

## Nature des données
3 267 lignes lues dans une copie de l'index, chacune portant des drapeaux explicites (`allowed_to_act`, `allowed_to_decide`, `emits_verdict`, `kernel_mutation`, `memory_authority`…). Ce sont des fiches de connaissance sans pouvoir de décision. Aucun secret détecté (les deux faux positifs étaient une liste de motifs de détection).

## Reste à faire pour passer à `FUNCTIONAL_FOR_P1`
1. Décider pour les 3 tests (données ou attente à mettre à jour).
2. Copier ici le code retenu (lecture seule), sans dépendance au reste de Brody non listée.
3. Écrire `adapter_p1.py` (lecture seule, aucune écriture mémoire).
4. Afficher l'état dans la page « État des fonctions » du produit.
