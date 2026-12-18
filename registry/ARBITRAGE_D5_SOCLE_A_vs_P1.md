# Arbitrage D5 : socle KX108, épine A contre runtime P1

Comparaison de deux instantanés gelés (dossier `sources/`). Aucune des deux copies n'est désignée canonique ici : ce document prépare la décision.

| | Épine A | Runtime P1 |
| --- | --- | --- |
| Source | `obsidia-x108-proofs`, branche `feat/gencoin-world-bus-dryrun-v1`, commit `494d8c1c7` | `assembly/g1_g2_runtime_v1` (dépôt produit, sans `apps/`) |
| Fichiers importés | 7073 | 205 |
| Empreinte d'instantané | `98f0fc9e7fa76096…` | `64b16c143160430f…` |

Sur les 205 fichiers de P1 : 44 sont identiques à A, 17 ont le même chemin mais un contenu différent (hors README), 1 a le même nom ailleurs, 142 n'existent que dans P1.

## Les 17 fichiers qui diffèrent

| # | Fichier | A → P1 (lignes) | + / − | Catégorie |
| --- | --- | --- | --- | --- |
| 1 | `scripts/obsidia_kx108_decision_store.py` | 934 → 1095 | +165 / −4 | **E** nouvelle fonction + **B** renommage |
| 2 | `periphery/agents/agent_obsidure.py` | 4282 → 4415 | +142 / −9 | **D** liaison constitutionnelle, backend partiel signalé |
| 3 | `scripts/obsidia_mission_authority_v0.py` | 690 → 732 | +46 / −4 | **C** lecture des révocations en échec fermé |
| 4 | `scripts/obsidure_bounded_apply.py` | 715 → 745 | +32 / −2 | **F** ancien chemin d'application désactivé |
| 5 | `sigma/guard.py` | 563 → 586 | +23 / −0 | **G** durcissement Sigma (à relire) |
| 6 | `scripts/obsidia_mission_authority_integration_v0.py` | 279 → 292 | +16 / −3 | **C** gestion de l'échec des révocations |
| 7 | `sigma/packets.py` | 222 → 229 | +7 / −0 | **G** validation de paquet (à relire) |
| 8 | `scripts/obsidia_mission_authority_pre_adapter_v0.py` | 556 → 560 | +5 / −1 | **C** gestion de l'échec des révocations |
| 9 | `scripts/obsidia_governed_apply_v0.py` | 839 → 839 | +2 / −2 | **B** renommage |
| 10 | `scripts/obsidia_governed_rollback_v0.py` | 777 → 777 | +2 / −2 | **B** renommage |
| 11 | `scripts/obsidia_mission_local_snapshot_v0.py` | 809 → 809 | +2 / −2 | **B** renommage |
| 12 | `sigma/protocols.py` | 72 → 72 | +2 / −2 | **G** imports modifiés |
| 13 | `tests/cli/test_k1_pre_action_binding_positive_v1.py` | 121 → 121 | +2 / −2 | **A** portabilité du test |
| 14 | `scripts/obsidia_family_wiring_apply_bridge_v0.py` | 219 → 219 | +1 / −1 | **F** import `obsidure_proposal_reader_v1` au lieu de `obsidure_bounded_apply` |
| 15 | `scripts/obsidia_post_execution_disposition_v0.py` | 150 → 150 | +1 / −1 | **B** renommage |
| 16 | `sigma/contracts.py` | 1163 → 1163 | +1 / −1 | **G** typage strict de `measure_valid` |
| 17 | `periphery/agents/obsidure_repair_contract.py` | 435 → 435 | 0 / 0 | fins de ligne ou espaces seulement |

## Les catégories

- **A. Portabilité.** Les tests de P1 retrouvent leurs fichiers depuis leur propre dossier (`Path(__file__).with_name`) et non depuis le dossier courant.
- **B. Renommage de la vérification.** P1 appelle `verify_kx108_decision_record_authenticity` là où A appelle `verify_kx108_decision_record` (10 appels, 6 fichiers). La fonction `…_authenticity` existe dans les deux copies : à vérifier que les deux noms n'ont pas la même portée.
- **C. Échec fermé sur les révocations.** A ignore silencieusement un fichier de révocation illisible (`continue`). P1 lève `HMA_REVOCATION_RECORD_UNREADABLE`, et ses appelants gèrent l'erreur. C'est plus sûr : le doute n'autorise plus rien.
- **D. Liaison constitutionnelle d'Obsidure.** P1 ajoute `constitutional_context` et `c655_authority_request`, rattache un `constitutional_binding` au résultat, et signale un backend incomplet (`PARTIAL_BACKEND`, contrainte `IR_CANDIDATE_ENDPOINT_UNAVAILABLE`) au lieu de laisser croire à un résultat réel.
- **E. WORLD_ACTION_PRE_EXECUTION.** Trois fonctions n'existent que dans P1 (`persist_kx108_world_action_pre_execution_decision` et ses deux aides) : c'est la capacité CAP-KX108-05 (PRE universel).
- **F. Ancien chemin d'application désactivé.** P1 ne lance plus l'application directe de l'ancien chemin : il répond `P1_P0_LEGACY_APPLY_DISABLED`, et lie l'application gouvernée à un `decision_record_id`. **C'est la seule différence qui retire une possibilité : décision de votre part.**
- **G. Sigma.** Garde (+23 lignes), validation de paquet (+7), typage strict de `AgentVote.measure_valid`, imports déplacés dans `protocols.py`. À relire ligne à ligne avant de conclure.

## Lecture d'ensemble
Dans ces 17 fichiers, P1 est surtout **additif** (+ 344 lignes, − 41) et durcit les points de décision. Un seul retrait de capacité (catégorie F).

## Ce qui n'a PAS été vérifié
- La comparaison est **structurelle** (arbre syntaxique et lignes), pas comportementale : aucun test n'a été exécuté sur l'épine A.
- Le nom `…_authenticity` (catégorie B) : portée à confirmer.
- Les imports de `sigma/protocols.py` (G) : la ligne de remplacement n'a pas été relue.
- Les 142 fichiers propres à P1 et les ~7 000 fichiers propres à A ne sont pas comparés ici.

## Décisions proposées pour D5 (à trancher par Étienne)
1. Les catégories A, B, C, D, E, G sont des évolutions de P1 sur le même code : **retenir la version P1** pour ces fichiers, sous réserve de relire G.
2. Catégorie F : confirmer que **l'ancien chemin d'application doit rester désactivé** (c'est le comportement actuel de P1).
3. Pour tout le reste de A (Obsidure, GenCoin, preuves…), l'épine A reste la source à importer par capacité.


## Vérification de récence (ajout)

Dates : épine A = commit du 21/11/2026. Évolutions P1 = 24/11 au 16/12. Historique P1 du Decision Store : « fix(p1): authenticate signed KX108 producer reloads » et « authenticate KX108 POST producer » (25/11) : les différences B sont des **réparations**.

Recherche dans les 709 branches de `obsidia-x108-proofs` (clone local) : pour les 8 fichiers les plus importants, la version P1 n'existe **dans aucune branche**.

| Fichier | Dernière version dans x108 | P1 | Conclusion |
| --- | --- | --- | --- |
| `obsidia_kx108_decision_store.py` | 18/11 | 25/11 | **P1 plus récent** |
| `sigma/guard.py` | 18/11 | 24/11 | **P1 plus récent** |
| `obsidia_mission_authority_v0.py` | 28/08 | 24/11 | **P1 plus récent** |
| `obsidia_mission_authority_integration_v0.py` | 28/08 | 24/11 | **P1 plus récent** |
| `sigma/packets.py` | 02/06 | 24/11 | **P1 plus récent** |
| `obsidia_governed_apply_v0.py` | 14/11 | 24/11 | **P1 plus récent** |
| `periphery/agents/agent_obsidure.py` | **02/12** (branches `f7-r10` et `f7-cli-handoff`) | 16/12 | **trois lignées parallèles** |
| `scripts/obsidure_bounded_apply.py` | **02/12** (branche `f7-r10`) | 24/11 | **trois lignées parallèles** |

### Les deux fichiers Obsidure : à fusionner, pas à choisir
- `agent_obsidure.py` du 02/12 fait 4 999 à 5 000 lignes : **+725 lignes par rapport à A** (presque tout est un ajout : cycle de réparation F7). Il ne contient **rien** de P1 (ni liaison constitutionnelle, ni `PARTIAL_BACKEND`). P1 a ajouté d'autres choses (+142 lignes). Chaque lignée contient du travail que l'autre n'a pas.
- `obsidure_bounded_apply.py` du 02/12 : une réécriture (+75 / −58 par rapport à A) qui ne contient ni `decision_record_id` ni la désactivation de l'ancien chemin.
- Ces deux fichiers relèvent de la mission « OBSIDURE · Fusion » (pas 2) : fusion à trois voies, A (21/11) en base, F7 (02/12) et P1 (16/12) en apports.

## Décisions (D5) proposées, mises à jour
1. **Noyau KX108 et Sigma** (Decision Store, guard, packets, mission authority, governed apply/rollback/snapshot, post-execution) : retenir **P1**, le plus récent et propre à P1. Relire `sigma/*` (G) avant gel.
2. **Fichiers Obsidure** (`agent_obsidure.py`, `obsidure_bounded_apply.py`) : ne pas trancher ici ; fusion à trois voies au pas 2.
3. **Catégorie F (ancien chemin d'application)** : rester **fermé**. Dans la fusion d'Obsidure, la version de F7 ne doit pas le rouvrir.
