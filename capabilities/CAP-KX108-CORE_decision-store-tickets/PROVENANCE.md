# CAP-KX108-CORE : cœur du socle KX108 (Decision Store, tickets souverains, clés K1)

**Statut : `MERGED_IN_LAB`.** Ajoutée par OBSIDIA_UNIFIED : une seule capacité regroupe CAP-KX108-01 (Decision Store authentifié), CAP-KX108-02 (tickets souverains, anti-rejeu) et CAP-KX108-03 (gestion des clés K1), car leur code est imbriqué ; elle couvre aussi les tests de CAP-SIG-02 (votes sans règle → HOLD).

## Provenance
Instantané `kx108-x108proofs-epine-A-494d8c1c7` (épine A, 21/11). **172 fichiers copiés tels quels**, avec empreinte d'origine dans `_copies.json`. Le périmètre vient d'une analyse statique des imports (`tools/closure.py`) à partir de 4 modules et de 9 fichiers de tests d'origine, complétée à la main pour deux fichiers lus par les tests. **Aucune modification de code.**

## Tests
`python tools/run_capability_tests.py CAP-KX108-CORE` : **109 réussis, 0 échec, 4 mis à part** (`STATUS.json`). Ce sont les tests d'**origine** du dépôt x108-proofs (aucun test écrit ici).

## Sécurité des clés : isolement des tests
Sans clé en variable d'environnement, le noyau charge la clé K1 **réelle** de la machine (DPAPI, dossier `LOCALAPPDATA`). Les tests tournent donc avec `LOCALAPPDATA`/`APPDATA` pointant vers un dossier vide et les variables `OBSIDIA_KX108*`, `OBSIDIA_KEY*`, `OBSIDIA_ENV*` retirées : **la vraie clé n'est ni lue ni exposée**. Constaté : sans cet isolement, le scénario 20 (« clé absente en production → refus ») échoue car la vraie clé est trouvée ; avec, il passe.

## Mis à part (4), avec la cause
| Test | Cause |
| --- | --- |
| scénario 1 (la passerelle monde ne peut pas injecter ALLOW) | **Établie** : importe `periphery.blockchain.token_policy`, absent de toutes les sources rapatriées. Trou de l'original. |
| scénarios 14 et 18 (rollback / récupération du journal authentifié) | **Non établie.** Hypothèses : version de Python, fichier manquant, test périmé face à P1. |
| `test_defect_a_decision_path_parity` | **Non établie** (« immutable metadata attribute `_explicit_fields` on sealed state »). |
À rejouer sur le fixe.

## Limites
- Version de l'**épine A** (21/11). La règle D5 retient P1 pour le noyau et Sigma : la comparaison A/P1 reste à faire sur ces 172 fichiers.
- **Aucun adaptateur P1, volontairement** : c'est le noyau, et le frontend n'a aucune autorité (`FRONTEND_AUTHORITY=NONE`). Rien de cette capacité n'est exposé dans l'interface.
- Python 3.13 ici ; la version d'origine n'est pas connue.

## Ajout du 21/12/2026 — deux modules venus de l'export du fixe
Les scénarios 1 (passerelle monde) manquaient de `periphery/blockchain/token_policy.py` et `periphery/world_calls/secret_boundary.py`.
Absents des sources A/P1, ils ont été retrouvés dans l'archive `x138-ucr25-integration-canonique` de l'export du fixe
(importée en lecture seule : `sources/x138-ucr25-integration-canonique-20261130`). L'import automatique les avait écartés
à cause des mots « token » et « secret » dans leur nom : ce sont des faux positifs (l'un bloque toute création de jeton,
l'autre masque les secrets ; aucun ne contient de secret). Copiés tels quels, empreintes dans `_copies.json` (`extra_copies`).
Résultat : scénario 1 réussi ; 110 réussis, 0 échec, 3 mis à part (scénarios 14, 18 et parité du chemin de décision : cause toujours non établie).
