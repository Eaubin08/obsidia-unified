# CAP-LEAN-01 : preuves Lean du noyau (bibliothèque Obsidia)

**Statut : `MERGED_IN_LAB`.** 118 fichiers copiés tels quels depuis `proofs/lean` de l'épine A (instantané `kx108-x108proofs-epine-A-494d8c1c7`), sans modification. `wip/` (travaux en cours) et `.lake/` exclus.

## Ce qui est réellement vérifié (Lean 4.37.1 installé sur ce portable, aucune dépendance externe)
Les 3 tests **relancent le vérificateur** Lean dans une copie jetable :
1. **Aucun `sorry`, `admit` ni `axiom` dans le code** (commentaires ignorés, y compris imbriqués ; détecteur éprouvé sur des cas positifs et négatifs).
2. **La bibliothèque `Obsidia` compile** avec le `lakefile` d'origine (51 modules atteints par `Obsidia.lean`), sans avertissement `sorry`.
3. **Tous les modules compilent sauf 4** : 110 sur 114.

## Limite mesurée (à ne pas cacher)
Les 4 fichiers `Obsidia/Audit.lean`, `AuditRoots.lean`, `AuditSystemRoots.lean`, `AuditX108Roots.lean` **ne compilent pas** : ils demandent les axiomes de constantes qui n'existent plus sous ces noms (`Obsidia.X108_after_tau_equals_base`, `Obsidia.transition`…). Ce sont des fichiers d'audit périmés, pas des preuves, mais **leur rôle d'audit d'axiomes n'est donc pas rempli**. Le test l'enregistre et signalera tout changement. **Les 63 modules non atteints par `Obsidia.lean` ne sont pas vérifiés par la compilation standard** (ils le sont ici, via les globs).

## Ce que cela ne montre pas
Que la **spécification est la bonne** : Lean vérifie que les preuves sont correctes par rapport aux énoncés, pas que les énoncés disent ce qu'on veut. La conformité Lean ↔ Python est l'objet de CAP-LEAN-02, **non reprise**.

## Utilisation
`python tools/run_capability_tests.py CAP-LEAN-01` (≈ 2 minutes ; saute proprement si `lake` est absent). Aucun adaptateur P1.
