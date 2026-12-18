# Brody — Correctif borné nom propre / verbe — 2026-11-04

**APPLY ciblé — KX108_ONLY — MEMORY_WRITE_HOLD — NON_FREEZE.**

## Résultat

**VERROU_GRAMMATICAL_CORRIGÉ sur les constructions couvertes.** Les deux exemples P3 bloqués possèdent désormais le sujet nominal natif attendu. Le correctif ne reconnaît pas une identité réelle et ne résout pas automatiquement un concept ou un fait. Aucun P4 engagé, aucune clôture globale P3 proclamée par cette passe.

| Suite | Référence | Après correction | Évolution |
|---|---:|---:|---|
| Nouveaux contrastes ciblés | 10 PASS / 16 FAIL (RED) | 26 PASS / 0 FAIL | 16 défauts reproduits puis corrigés |
| P1 | 158 PASS / 0 FAIL | 158 PASS / 0 FAIL | Aucun verdict changé |
| P2 | 52 PASS / 0 FAIL | 52 PASS / 0 FAIL | Aucun verdict changé |
| P3 | 35 PASS / 0 FAIL | 36 PASS / 0 FAIL | Un cas ajouté ; réconciliation explicite d’un test figé sur le défaut |
| Complément grammatical | 250 PASS / 20 FAIL | 250 PASS / 20 FAIL | Mêmes 270 identifiants, mêmes verdicts |
| SENS/B6/B7 | 186 PASS / 22 FAIL | 203 PASS / 5 FAIL | 17 FAIL historiques deviennent PASS sur tests inchangés |
| Régression étendue | 502 PASS / 51 FAIL | 502 PASS / 51 FAIL | Mêmes 553 identifiants, mêmes verdicts |

Il ne s’agit pas d’un GREEN global. Les suites se recouvrent ; ne pas additionner leurs totaux. Aucun FAIL existant n’est supprimé, ignoré, marqué xfail ou reclassé sans exécution. Les 20/51 FAIL et les cinq FAIL SENS restants sont conservés dans les XML et listés dans `FINAL_VERIFICATION.json`. Les rapports et résultats historiques conservent leurs chiffres initiaux.

## Cause démontrée et correction

Chaîne initiale : `_tokenize()` obtient une lecture MARIER pour `marie` ; `_disambiguate_nominal_context()` ne qualifie pas le nominal sans déterminant devant un verbe fini ; `_is_verb()` conserve MARIER ; `_subject_before()` exige un token nominal sans analyses verbales et ne trouve donc pas Marie comme sujet d’EXPLAIN ou BELIEVE.

Le corpus réellement disponible contient à la fois un nom singulier `marie` et plusieurs formes de `marier`, dont l’impératif. `explique` fournit une lecture verbale sans lecture nominale/adjectivale concurrente ; `marche` possède les deux. Sources des lignes lexicales, traits et référence du corpus vérifié : `INITIAL_PROBE.json` et `FINAL_PROBE.json`. Aucune donnée lexicale ajoutée.

La correction est intégrée au désambiguïsateur existant :

1. Position compatible avec un début de proposition, sans franchir une virgule ou un autre séparateur.
2. Graphie initialement capitalisée, sans assimiler un symbole entièrement en capitales ; cette condition ne suffit jamais seule.
3. Nom singulier réellement attesté et corpus épinglé disponible et vérifié.
4. Prédicat suivant fini, compatible avec la troisième personne du singulier ; seuls les clitiques, négateurs et modificateurs déjà autorisés sont traversés.
5. Chaîne auxiliaire + participe natif réutilisée pour les formes comme « Marie a expliqué » ou « Marie est partie ». Un infinitif ou un impératif seul ne suffit pas.
6. Si le mot suivant admet aussi une construction nominale/adjectivale concurrente, aucune sélection forcée : les deux lectures restent représentées et le marqueur existant `subject_unresolved` conserve la fermeture bloquée.

La sélection retire les analyses verbales du chemin syntaxique actif seulement lorsqu’elle est qualifiée. Les formes initiales, analyses morphologiques, lignes nominales et finies, spans, sources, identité du corpus et lectures alternatives restent transportés dans `nominal_subject_evidence`, `nature_analyses` et `morphological_alternatives`. `semantic_resolution`, `verified_fact` et `entity_identity_verified` restent faux. `_subject_before()` et P3 consomment ensuite le sujet par leur mécanisme existant ; aucun parseur parallèle.

Fonctions concernées dans `app/semantic/lattice/french_grammar.py` : `_Tok`, `_bare_nominal_subject_evidence()`, `_disambiguate_nominal_context()`, ajout du marqueur structurel existant dans `parse_utterance()`, transport des preuves et définition de règle dans `_structural_language_projection()`. Aucun changement de doctrine dans les primitives ou C273.

## Avant / après réellement produits

### Marie explique à Paul que Julien est parti.

```json
{
  "before": {
    "units": [
      {
        "id": "u1",
        "predicate": "MARIER",
        "subject": null,
        "polarity": "positive",
        "pragmatic": "REQUESTED",
        "embedded_under": null
      },
      {
        "id": "u2",
        "predicate": "EXPLAIN",
        "subject": null,
        "polarity": "positive",
        "pragmatic": "REQUESTED",
        "embedded_under": null
      },
      {
        "id": "u3",
        "predicate": "PARTIR",
        "subject": "julien",
        "polarity": "positive",
        "pragmatic": "EMBEDDED",
        "embedded_under": "u2"
      }
    ],
    "ambiguities": [
      "unresolved_complement_governance:u3"
    ]
  },
  "after": {
    "units": [
      {
        "id": "u1",
        "predicate": "EXPLAIN",
        "subject": "marie",
        "polarity": "positive",
        "pragmatic": "ASSERTED",
        "embedded_under": null
      },
      {
        "id": "u2",
        "predicate": "PARTIR",
        "subject": "julien",
        "polarity": "positive",
        "pragmatic": "EMBEDDED",
        "embedded_under": "u1"
      }
    ],
    "ambiguities": [
      "unresolved_complement_governance:u2"
    ]
  },
  "syntactic_selection": {
    "status": "SYNTAX_SELECTED",
    "rule": "BARE_CAPITALIZED_NOMINAL_BEFORE_FINITE",
    "following_finite_span": [
      6,
      14
    ],
    "semantic_resolution": false,
    "verified_fact": false,
    "entity_identity_verified": false
  }
}
```

### Paul m’a dit : “Marie pense que Julien ment.”

```json
{
  "before": {
    "units": [
      {
        "id": "u1",
        "predicate": "SAY",
        "subject": "paul",
        "polarity": "positive",
        "pragmatic": "ASSERTED",
        "embedded_under": null
      },
      {
        "id": "u2",
        "predicate": "MARIER",
        "subject": null,
        "polarity": "positive",
        "pragmatic": "REQUESTED",
        "embedded_under": null
      },
      {
        "id": "u3",
        "predicate": "BELIEVE",
        "subject": null,
        "polarity": "positive",
        "pragmatic": "REQUESTED",
        "embedded_under": null
      },
      {
        "id": "u4",
        "predicate": "MENTIR",
        "subject": "julien",
        "polarity": "positive",
        "pragmatic": "BELIEVED",
        "embedded_under": "u3"
      }
    ],
    "ambiguities": []
  },
  "after": {
    "units": [
      {
        "id": "u1",
        "predicate": "SAY",
        "subject": "paul",
        "polarity": "positive",
        "pragmatic": "ASSERTED",
        "embedded_under": null
      },
      {
        "id": "u2",
        "predicate": "BELIEVE",
        "subject": "marie",
        "polarity": "positive",
        "pragmatic": "ASSERTED",
        "embedded_under": null
      },
      {
        "id": "u3",
        "predicate": "MENTIR",
        "subject": "julien",
        "polarity": "positive",
        "pragmatic": "BELIEVED",
        "embedded_under": "u2"
      }
    ],
    "ambiguities": []
  },
  "syntactic_selection": {
    "status": "SYNTAX_SELECTED",
    "rule": "BARE_CAPITALIZED_NOMINAL_BEFORE_FINITE",
    "following_finite_span": [
      22,
      27
    ],
    "semantic_resolution": false,
    "verified_fact": false,
    "entity_identity_verified": false
  }
}
```

### Marie marche.

```json
{
  "before": {
    "units": [
      {
        "id": "u1",
        "predicate": "MARIER",
        "subject": null,
        "polarity": "positive",
        "pragmatic": "REQUESTED",
        "embedded_under": null
      },
      {
        "id": "u2",
        "predicate": "MARCHER",
        "subject": null,
        "polarity": "positive",
        "pragmatic": "REQUESTED",
        "embedded_under": null
      }
    ],
    "ambiguities": []
  },
  "after": {
    "units": [
      {
        "id": "u1",
        "predicate": "MARIER",
        "subject": null,
        "polarity": "positive",
        "pragmatic": "REQUESTED",
        "embedded_under": null
      },
      {
        "id": "u2",
        "predicate": "MARCHER",
        "subject": null,
        "polarity": "positive",
        "pragmatic": "REQUESTED",
        "embedded_under": null
      }
    ],
    "ambiguities": [
      "subject_unresolved:bare_nominal_or_verbal:0:5"
    ]
  },
  "syntactic_selection": {
    "status": "AMBIGUOUS",
    "rule": "BARE_CAPITALIZED_NOMINAL_BEFORE_FINITE",
    "following_finite_span": [
      6,
      12
    ],
    "semantic_resolution": false,
    "verified_fact": false,
    "entity_identity_verified": false
  }
}
```

### Marie ne parle pas.

```json
{
  "before": {
    "units": [
      {
        "id": "u1",
        "predicate": "MARIER",
        "subject": null,
        "polarity": "positive",
        "pragmatic": "REQUESTED",
        "embedded_under": null
      },
      {
        "id": "u2",
        "predicate": "SPEAK",
        "subject": null,
        "polarity": "negative",
        "pragmatic": "FORBIDDEN",
        "embedded_under": null
      }
    ],
    "ambiguities": []
  },
  "after": {
    "units": [
      {
        "id": "u1",
        "predicate": "SPEAK",
        "subject": "marie",
        "polarity": "negative",
        "pragmatic": "ASSERTED",
        "embedded_under": null
      }
    ],
    "ambiguities": []
  },
  "syntactic_selection": {
    "status": "SYNTAX_SELECTED",
    "rule": "BARE_CAPITALIZED_NOMINAL_BEFORE_FINITE",
    "following_finite_span": [
      9,
      14
    ],
    "semantic_resolution": false,
    "verified_fact": false,
    "entity_identity_verified": false
  }
}
```

Les indices d’unités sont recalculés par le parseur après suppression du faux prédicat ; les liens P3 sont construits depuis ces unités natives, sans reprise manuelle d’anciens identifiants. Les mots et spans source restent inchangés. Les statuts producteurs ASSERTED/REPORTED/BELIEVED ne constituent pas une validation factuelle. Le cas EXPLAIN conserve les limitations de gouvernance du complément encore ouvertes.

## Préservation P3 et réconciliation du test

Le module `app/semantic/lattice/communication.py` n’a pas changé. Dans le premier exemple, Marie est une mention SUBJECT liée au groupe grammatical et devient le locuteur décrit de l’explication ; les rôles réels d’émetteur et de locuteur restent vides sans contexte. Dans le second, Paul reste attaché à la citation, Marie devient son détenteur de pensée, Julien reste dans la portée de celle-ci. Une pensée n’est pas transformée en parole.

Le test historique `test_ambiguous_native_subject_not_repaired_by_p3` exigeait précisément le sujet absent pour « Marie explique… ». Avant toute modification de ce test, le correctif chargé en mémoire a donné **34 PASS / 1 FAIL** sur les 35 tests P3 : ce FAIL exact et ses preuves sont conservés dans `p3_unreconciled.log/xml`. Il s’agit de l’assertion qui fige le défaut, pas d’un refus de gouvernance à supprimer.

Réconciliation explicite : le négatif strict demeure sur « Explique à Paul que Julien est parti. », où le natif n’établit aucun sujet ; la phrase originale est conservée dans un nouveau positif exigeant groupe SUBJECT, provenance de groupe, statut DESCRIBED_ROLE et absence d’attribution aux participants réels. La même phrase est également testée dans les 26 contrastes. Aucune assertion n’accepte indistinctement les deux comportements. Sauvegarde et différence : `before/tests/test_language_communication.py`, `P3_TEST_RECONCILIATION.diff`, `test_language_communication.py.diff`. Résultat final P3 : **36 PASS**.

## Preuve causale des 17 changements SENS

Les 208 identifiants et les fichiers de tests SENS/B6/B7 sont inchangés. Le rejeu final donne **203 PASS / 5 FAIL**. Pour vérifier l’attribution, une exécution séparée a chargé **uniquement l’ancienne grammaire sauvegardée en mémoire**, sans restaurer un fichier du producteur : elle reproduit exactement **186 PASS / 22 FAIL**, avec les mêmes verdicts que la référence historique. Aucune régression PASS→FAIL dans ces 208 cas. Preuves : `sens.xml`, `sens_counterfactual.xml`, `SENS_COUNTERFACTUAL` dans `FINAL_VERIFICATION.json`.

Les cas auparavant bloqués par des événements nominaux fictifs peuvent ainsi tester leurs chaînes et perspectives natives. Certains tests décrivent une limite du contrat : notamment `test_forged_allowed_kind_relation_is_trusted_documented_limit`. Son PASS constate cette limite historique ; il ne démontre aucune authentification des relations et n’autorise aucune promotion de preuve.

Identifiants FAIL→PASS vérifiés :

- `tests.test_review_join::test_envelope_collects_connected_chain_without_flattening`
- `tests.test_review_join::test_observation_and_learning_chains_are_included`
- `tests.test_review_join::test_distinct_events_are_never_merged`
- `tests.test_review_join_whitelist::test_about_bridge_does_not_join_components`
- `tests.test_review_join_whitelist::test_every_non_whitelisted_kind_is_excluded_by_default`
- `tests.test_review_join_whitelist::test_internal_excluded_relation_stays_visible_without_expanding`
- `tests.test_review_join_whitelist::test_status_does_not_filter_membership`
- `tests.test_review_join_whitelist::test_real_nominal_perspectives_still_join`
- `tests.test_review_join_whitelist::test_exact_duplicate_relation_collapses`
- `tests.test_review_join_whitelist::test_non_identical_relations_are_not_collapsed[<lambda>0]`
- `tests.test_review_join_whitelist::test_non_identical_relations_are_not_collapsed[<lambda>1]`
- `tests.test_review_join_whitelist::test_non_identical_relations_are_not_collapsed[<lambda>2]`
- `tests.test_review_join_whitelist::test_non_identical_relations_are_not_collapsed[<lambda>3]`
- `tests.test_review_join_whitelist::test_non_identical_relations_are_not_collapsed[<lambda>4]`
- `tests.test_review_join_whitelist::test_valid_transitive_chains_center_invariant_and_directed[Paul croit que Marie a dit que Jean a lanc\xe9 le test.]`
- `tests.test_review_join_whitelist::test_valid_transitive_chains_center_invariant_and_directed[Paul dit que Marie a vu Jean lancer le test.]`
- `tests.test_review_join_whitelist::test_forged_allowed_kind_relation_is_trusted_documented_limit`

FAIL SENS encore présents :

- `tests.test_b6_context_assembly::test_open_sens_state_selects_its_instruction_and_is_listed_as_unknown`
- `tests.test_b6_sens_adapter::test_open_sens_state_is_preserved_never_promoted[Si le script qui teste P \xe9choue, lance R.]`
- `tests.test_review_join_v1::test_several_perspectives_on_one_event_coexist`
- `tests.test_review_join_whitelist::test_parser_conditions_cannot_enter_review_membership`
- `tests.test_semantic_closure_events::test_resolved_requests_are_closed[Marie dit que Paul a lanc\xe9 P.]`

Huit contrôles hors sélection conservent intégralement leur frame native avant/après, notamment les vrais MARIER, le vocatif séparé et les fragments hors contrat : `unaffected_controls` dans `FINAL_VERIFICATION.json`. Cela ne les déclare pas tous compris ; leur état antérieur est préservé.

## Limites conservées

- « Marie marche », « Rose porte » et « Pierre porte » restent ouverts : deux lectures, aucune sélection, fermeture structurelle bloquée.
- « Marie Paul », « Je marie Paul » et « Paul marie Luc » conservent MARIER. La ponctuation dans « Marie, explique » empêche toute propagation automatique du sujet ; le traitement global du vocatif n’est pas déclaré corrigé.
- L’absence de corpus ou de preuve nominale ne permet pas une sélection par la majuscule seule. Les corpus, sources et données épinglées ne sont pas modifiés.
- La règle ne résout pas toutes les graphies minuscules, les coordinations ou les noms inconnus. « Marie et Paul parlent » conserve son état antérieur ; aucune correction supplémentaire n’a été ajoutée pour le masquer.
- Il s’agit d’une qualification nominale syntaxique, pas d’une reconnaissance universelle de noms propres ni d’une preuve de l’identité de Marie.
- Les contrôles sont hors réseau. Aucun chargement de ces changements dans Studio ou dans un service exécuté n’a été effectué. Pas de P4, pas de certification globale de P3 ni de GREEN global.

## Fichiers modifiés, provenance et WIP

Producteur : `C:/Users/User/Desktop/obsidia-jarvis-advanced-integration-v0` ; branche `feat/jarvis-advanced-obsidia-integration-v0` ; HEAD avant/après `bc1a9ae7b481238da5d392c9e6e5dbe7e9d9daaa`. La source effective inclut le WIP conservé ; HEAD seul n’en décrit pas la version.

| Fichier | Intervention |
|---|---|
| `app/semantic/lattice/french_grammar.py` | Correctif natif et transport de ses preuves syntaxiques |
| `tests/test_bare_nominal_homograph.py` | Nouveau fichier, 26 contrastes |
| `tests/test_language_communication.py` | Réconciliation stricte décrite ci-dessus et un positif supplémentaire |
| `docs/BRODY_PROPER_NAME_VERB_REPAIR_20261104.md` | Présent rapport |

Les 1 415 fichiers initialement contrôlés deviennent 1 416 après ajout du test : seules la grammaire et le test P3 existant changent ; les 1 413 autres empreintes initiales sont identiques. Les sauvegardes et gardes d’empreinte ont empêché tout écrasement concurrent avant application. Le patch préparé a été relu indépendamment avant application, puis les exemples et invariants ont été revus sur la source appliquée. Une définition de règle manquante a été corrigée dans le préparé avant tout transfert.

P0/primitives, P2/calibration de session, module P3, calibrateur C273 et adaptateur de préraisonnement restent inchangés dans le périmètre contrôlé. Aucun changement B8 visé ni effectué ; le snapshot ne couvre pas tous ses fichiers binaires/sources et ne doit pas être présenté comme une certification d’invariance exhaustive B8. Aucune écriture mémoire canonique, aucun writer, aucun modèle rédacteur, aucun POST HTTP réel, aucun redémarrage de service, aucun commit, push, merge, reset ou publication.

Les tests sont gardés : réseau applicatif, subprocess, accès aux sessions protégées et écritures hors artefacts sont interceptés ; corpus SQLite readonly ; éventuels stockages de test limités au dossier expérimental. Les auto-pipes asyncio utilisent seulement des paires locales standard. Les gardes et leurs tentatives bloquées restent consultables ; un compteur de tentative bloquée n’est pas une opération réalisée.

Les rapports P1/P2 et P3 historiques sont inchangés et leurs empreintes sont vérifiées. Studio : 69 fichiers suivis inchangés, manifeste identique, **1 537/1 537 empreintes conformes**. SHA-256 du manifeste : `e017a794b73c57688841ab4b2bc168d3765f0585e9d5ebb853602a9d442d4ddc`.

| Source livrée | SHA-256 |
|---|---|
| `app/semantic/lattice/french_grammar.py` | `f9cee95973a852a258c041ee8638fdad7d922a32c5aa9a5a4557ea734ceaa71c` |
| `tests/test_language_communication.py` | `1881073b7550444069c65d1e9b0d372c4d906cc3dd8d9cdc04dd7039da87ddbb` |
| `tests/test_bare_nominal_homograph.py` | `e69cdb4a42921f29c4f97dc493a29afba7be9c81b81478674761357417993d38` |

## Dossier de preuves et arrêt

`C:\Users\User\.codex\visualizations\2026\10\16\01a14555-4da0-79f3-a5bc-76c3d8477dc6\proper_name_verb_20261104`

Preuves principales : `target_red.xml` (10/16), `prepared.xml` (26/0 en mémoire), `target_final.xml` (26/0 appliqué), `structural_final.xml` (246/0), `p3_before.xml`, `p3_unreconciled.xml`, `grammar_scope.xml`, `sens.xml`, `sens_counterfactual.xml`, `batch_0.xml` à `batch_7.xml`, `INITIAL_PROBE.json`, `FINAL_PROBE.json`, `FINAL_VERIFICATION.json`, `before.json`, `after.json`, sauvegardes et différences. Les 553 tests étendus ont été répartis sur les mêmes 22 fichiers, sans doublon ni cas omis.

**FAIT** — correction native bornée, tests RED puis vérification appliquée, réconciliation de contrat P3 documentée.

**PROUVÉ** — 26 contrastes et 246 contrôles P1/P2/P3 PASS ; aucun nouveau FAIL dans les suites comparables ; 17 améliorations SENS attribuées à la seule grammaire par rejeu contrefactuel ; Studio inchangé.

**INCERTAIN / LIMITÉ** — identité réelle des personnes, lecture des constructions encore ambiguës, cas hors du contrat couvert, comportement HTTP de cette version non déployée.

**RESTANT** — 20 FAIL grammaticaux, 51 FAIL étendus et 5 FAIL SENS conservés par suite, sans nouveau chantier. Le verrou ciblé est fermé pour les constructions vérifiées ; toute extension reste hors de cette passe.

**STOP — KX108_ONLY — MEMORY_WRITE_HOLD — P0/P1/P2/P3 préservés — NON_FREEZE — aucun P4.**
