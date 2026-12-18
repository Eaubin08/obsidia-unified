# Brody — Compléments nominaux et faux prédicats — 2026-10-27

Mode: APPLY  
Layer: CONNECTORS — interface LANGUAGE / SEMANTIC  
Risk: MEDIUM  
Scope: grammaire existante et garde de fermeture opérationnelle, hors réseau.

## Résultat

Les deux défauts demandés sont corrigés dans leur mécanisme grammatical existant. La chaîne opérationnelle n'est cependant pas admise : le rôle de « avec l'IA » reste réellement ouvert. Aucun nouveau texte opérationnel V1/V2 n'est livré. Aucun contournement ni modification de brief.

| Champ demandé | Verdict |
|---|---|
| GRAMMAR_ROOT_CAUSE | Deux premières frontières : désambiguïsation nominale au niveau tokens ; arrêt prématuré de la construction NP |
| NOMINAL_COMPLEMENTS_RESOLVED | YES, syntaxe bornée, tête externe et span complet conservés ; aucune propriété factuelle/source/possession déduite |
| FALSE_PREDICATE_REJECTED | YES pour DEMANDER dans le complément nominal ; vrais DEMANDER/clitiques conservés ; faux PRIVER postnominal rejeté sous preuve d'accord |
| OPERATIONAL_POSITIVE_TESTS | HOLD : 43 PASS / 1 FAIL / 8 erreurs de préparation de fixture positive |
| NATIVE_V1_V2_OUTPUT | Aucun nouveau brouillon opérationnel, draft=null pour les deux variantes |
| PROVENANCE_PRESERVED | Snapshots, spans, preuves lexicales et refus conservés ; succès de provenance opérationnelle NON DÉMONTRÉ |
| REGRESSION_RESULTS | Détails séparés ci-dessous ; aucun GREEN global |
| STUDIO_UNCHANGED | YES : 3 803 fichiers surveillés identiques ; 1 537 empreintes déployées vérifiées |
| REMAINING_BLOCKERS | Rôle/attachement des obliques, lien instrumental du gérondif, échecs historiques et état applicatif concurrent |

## Diagnostic causal : TEXTE → TOKENS → GROUPES → RÔLES → PRÉDICATS → interface SENS

1. `_disambiguate_nominal_context` excluait immédiatement `le/la/les/l'`, pour protéger les clitiques. Dans « à la demande », cette précaution laissait pourtant DEMANDER disponible avant la formation des prédicats. La lecture nominale est désormais licenciée par une préposition + déterminant défini + nom attesté. Les infinitifs restent explicitement exclus : « à le lancer » / « pour le lancer » ne deviennent pas des noms.
2. `_np_from` arrêtait le groupe sur le déterminant/préposition `de`. Il rendait « un brouillon », puis le contrôle de couverture signalait correctement « de réponse… » comme contenu non analysé. Ce contrôle n'était pas le défaut : le groupe NP était incomplet. Le même mécanisme NP consomme maintenant les compléments nominaux `de/d'/du/des` licenciés par le corpus, avec récursion bornée. La tête externe reste `brouillon`, le texte et le span incluent le complément.
3. La matrice contrastive a révélé que l'ancien parcours rétrograde traversait parfois une tête nominale aussi attestée comme adjectif (`client`) et effaçait le vrai verbe `demande`. Le parcours s'arrête avant de supprimer un verbe fini de troisième personne après une telle tête.
4. Dans « sans transmettre de données privées », les analyses PP de `données` et `privées` pouvaient créer un faux PRIVER. Le nom partitif est attesté ; un adjectif postnominal PP n'est retenu comme tel qu'avec preuve corpus ADJ, tête nominale positivement licenciée et accord explicite de genre/nombre. Pas de suppression à travers un auxiliaire ; vrais participes/infinitifs conservés. Corpus ou accord absent → analyses originales conservées.
5. Une régression transitoire sur « le test de Marie » a été détectée et fermée avant livraison : la casse du texte brut est désormais conservée dans `_Tok.raw_form`, y compris fusion/apostrophe. Une tête nue capitalisée peut être un nom propre : elle reste ouverte sans déterminant explicite. Cette garde n'est pas une résolution de nom propre. Les acronymes/formes entièrement capitales peuvent donc rester ouverts conservativement, sans exception de mot.

Le changement est antérieur à SENS. Il corrige les structures transmises, pas la vérité des propositions ni l'autorité du raisonnement. Aucune nouvelle représentation ou moteur de preuve n'a été créé. Les alternatives de rôle de `avec`/`à` restent UNRESOLVED ; le conteneur ObliqueArgumentRef.unit n'est pas présenté comme une preuve d'attachement sémantique résolu.

## Représentations avant/après

Les JSON `before_stages.json` / `after_stages.json` contiennent les tokens avec spans/analyses verbales, preuves corpus, clauses/drafts, rôles, PredicateUnit/Argument, polarité, épistémique et bloqueurs canoniques. Aucun marqueur de contenu inconnu n'est retiré sans consommation structurée correspondante.

| Texte | Avant | Après |
|---|---|---|
| Préparer une réponse avec l'IA. | préparer; objets=['une réponse']; missing=[]; obliques=[('avec', 'UNRESOLVED')] | préparer; objets=['une réponse']; missing=[]; obliques=[('avec', 'UNRESOLVED')] |
| Préparer un brouillon de réponse avec l'IA. | préparer; objets=['un brouillon']; missing=['unanalyzed_predicative_content:22-42:unattached_nominal_of=u1']; obliques=[] | préparer; objets=['un brouillon de réponse']; missing=[]; obliques=[('avec', 'UNRESOLVED')] |
| Rédiger une réponse à une demande client. | rédiger; objets=['une réponse']; missing=[]; obliques=[('à', 'UNRESOLVED')] | rédiger; objets=['une réponse']; missing=[]; obliques=[('à', 'UNRESOLVED')] |
| Répondre à la demande du client. | répondre,demander; objets=['la', 'du client']; missing=[]; obliques=[('à', 'UNRESOLVED')] | répondre; objets=[]; missing=[]; obliques=[('à', 'UNRESOLVED')] |
| Le client demande une réponse. | aucun prédicat; objets=[]; missing=['unanalyzed_predicative_content:0-29:root']; obliques=[] | demander; objets=['une réponse']; missing=[]; obliques=[] |
| Préparer une réponse sans transmettre de données privées. | préparer,transmettre,priver; objets=['une réponse', 'de données']; missing=[]; obliques=[] | préparer,transmettre; objets=['une réponse', 'de données privées']; missing=[]; obliques=[] |
| Vérifier la conformité de la réponse à la demande. | vérifier,demander; objets=['la conformité', 'la']; missing=['unanalyzed_predicative_content:23-41:unattached_nominal_of=u1']; obliques=[] | vérifier; objets=['la conformité de la réponse']; missing=[]; obliques=[('à', 'UNRESOLVED')] |
| Préparer une fiche de contrôle. | préparer; objets=['une fiche']; missing=['unanalyzed_predicative_content:19-30:unattached_nominal_of=u1']; obliques=[] | préparer; objets=['une fiche de contrôle']; missing=[]; obliques=[] |
| Paul la demande. | demander; objets=['la']; missing=[]; obliques=[] | demander; objets=['la']; missing=[]; obliques=[] |
| Préparer un brouillon de réponse en utilisant l'IA. | préparer,utiliser; objets=['un brouillon', "l' ia"]; missing=['unanalyzed_predicative_content:22-35:unattached_nominal_of=u1']; obliques=[] | préparer,utiliser; objets=['un brouillon de réponse', "l' ia"]; missing=[]; obliques=[] |

Le complément nominal est inclus dans Argument.text/span et garde la tête externe ; cela ne décide pas une relation sémantique générale de possession/source/finalité. « avec l'IA » est séparé du NP et reste UNRESOLVED. La négation de TRANSMETTRE est conservée et le groupe « de données privées » n'est pas transformé en événement PRIVER.

## Rejeu opérationnel et première frontière restante

Les briefs et les critères du lot précédent sont inchangés. Pour V1 et V2 avec `require_operational=True` :

```json
{"status":"HOLD","draft":null,"reason":"OPERATIONAL_MEANING_UNRESOLVED",
 "step_id":"prepare","missing":[],"closure_blockers":["oblique_role_unresolved:b1"]}
```

Le premier ancien défaut `unattached_nominal` a disparu parce que le contenu est représenté, mais le sens instrumental n'est pas automatiquement établi. La nouvelle garde d'interface consulte `frame.closure_blockers`, en plus des contrôles existants. Elle évite de confondre disparition d'un `missing` et résolution. Avant cette garde, le test de contrôle rencontrait ici un refus incident `OPERATIONAL_OBJECT_OUT_OF_SCOPE`, pas un succès observé ; aucune fausse admission runtime n'est revendiquée.

Le critère contenant « conformité de la réponse à la demande » est lui aussi nominalement représenté sans faux DEMANDER, mais le rôle de `à` reste ouvert. Le contraste `en utilisant l'IA` est encore représenté par deux prédicats PRÉPARER/UTILISER sans le lien instrumental attendu par le test : son assertion demeure RED. Les constructions existantes « à l'aide de » et « au moyen de » sont conservées, sans substitution dans le brief demandé.

L'assertion diagnostique ancienne, qui exigeait le marker désormais corrigé, a été adaptée pour comparer exactement les `missing` ou les `closure_blockers` réellement fournis par le parseur. Les attentes DRAFT_AVAILABLE, critères, provenance positive et tests de permutation n'ont pas été assouplis.

## Tests réellement exécutés

| Suite | Avant | Livraison | Lecture correcte |
|---|---|---|---|
| Matrice RED initiale | 10 PASS / 19 FAIL, 29 cas | Matrice étendue : 43 PASS / 1 FAIL, 44 cas | Le FAIL restant concerne `en utilisant`, pas les deux défauts nominaux demandés |
| Grammaire FR/EN et conservation, 270 cas | 222 PASS / 48 FAIL | 225 PASS / 45 FAIL | Aucun nouvel identifiant en échec ; 3 anciens cas passent |
| Contrats opérationnels, 52 cas | 43 PASS / 1 FAIL / 8 ERROR au lot précédent | 43 PASS / 1 FAIL / 8 ERROR | Les ERROR sont les assertions de préparation d'une fixture positive en HOLD ; sa provenance positive n'est pas testée avec succès |
| Régression productrice initiale, 553 cas | 543 PASS / 10 FAIL | Rejeu intermédiaire : 544 PASS / 9 FAIL | Conserver cette observation séparée de l'évolution concurrente décrite ci-dessous |
| Régression stable sur applications courantes, 553 cas | État applicatif différent | 529 PASS / 24 FAIL | Empreintes de code stables pendant ce dernier run ; pas de GREEN global |

Les tests sont hors réseau : réseau et subprocess bloqués, corpus SQLite en lecture seule, ouvertures en écriture limitées aux artefacts. Les fonctions publiques Python V1/V2 normal/compact et Oracle font partie de la régression ; ce ne sont pas des POST HTTP. Les essais positifs opérationnels restent RED ; aucun texte refusé n'est présenté comme réussite.

### Échecs de la suite grammaticale résolus
- `tests/test_oblique_argument_v0.py::test_oblique_ref_role_licensed_by_construction[Explique Obsidia \xe0 l'aide du document X.-Explique Obsidia.-INSTRUMENT-\xe0 l'aide de-du document x-True]`
- `tests/test_semantic_grammar_regressions.py::test_passive_under_modal`
- `tests/test_subject_boundary.py::test_other_subjects_unchanged[Le script lance P.-script]`

## Évolution concurrente du producteur — attribution contrôlée

Pendant la dernière régression, le HEAD est passé de `86640b83f6c81f3d4064af4a3fdac89adbc2cfca` à `220613b9280b10e6207583aaffde78a8f79f3a2a`. Le commit observé `220613b9` concerne l'intégration B11 P1-DATA. Les fichiers suivants ont changé hors de ce lot : `brody_pre_reasoning_adapter.py`, `brody_real_cognitive_join.py`, `brody_real_response_pipeline.py`. Ils n'ont été ni corrigés ni restaurés ici. HEAD seul ne décrit pas tout le WIP exécuté.

Quinze nouveaux échecs de compatibilité publique sont apparus dans ce contexte (notamment EDITORIAL_V2_OPT_IN_NOT_BOUND et PRE_REASONING_UNRESOLVED_SYMBOL). Pour distinguer ces effets de la grammaire :

- mêmes 16 tests, modules applicatifs courants surveillés par empreintes ;
- grammaire sauvegardée exécutée uniquement en mémoire : **16 FAIL** (les 15 nouveaux + ancien `passive_under_modal`) ;
- grammaire corrigée : **1 PASS / 15 FAIL** ;
- empreintes applicatives identiques entre ces contrôles et stables avant/après ;
- aucun fichier producteur restauré, aucun checkout, aucune nouvelle copie servie.

Ce contrôle reproduit les quinze échecs avec la grammaire antérieure. Il ne certifie pas le chantier B11, son runtime ou ses dépendances. Les 24 FAIL courants ne doivent pas être confondus avec les dix FAIL historiques, ni attribués indistinctement au correctif nominal.

### Les dix échecs historiques, conservés séparément

| Test historique | État courant |
|---|---|
| `tests/integration_cognition/test_brody_native_linguistic_ownership_red.py::test_r8_b6_and_b7_advisory_context_retains_priority` | FAIL |
| `tests/integration_cognition/test_brody_public_editorial_v2_opt_in.py::test_current_studio_still_accepts_its_pinned_v1_and_rejects_new_producer_identity` | FAIL |
| `tests/integration_cognition/test_native_editorial_capacity_required.py::test_level_c_original_brody_draft_and_studio_artifact` | FAIL |
| `tests/test_language_flow_projection.py::test_same_object_can_participate_in_temporal_epistemic_and_governance_flows` | FAIL |
| `tests/test_semantic_grammar_regressions.py::test_infinitive_under_unrecognized_governor_is_embedded` | FAIL |
| `tests/test_semantic_grammar_regressions.py::test_negated_belief_keeps_embedded_event_positive` | FAIL |
| `tests/test_semantic_grammar_regressions.py::test_passive_under_modal` | PASS |
| `tests/test_semantic_grammar_regressions.py::test_requests_in_disguise_hold[essaie de lancer le script]` | FAIL |
| `tests/test_semantic_grammar_regressions.py::test_substring_is_not_a_verb` | FAIL |
| `tests/test_semantic_lattice_primitives.py::test_connection_kinds_from_language` | FAIL |

### Quinze échecs apparus sous les applications concurrentes

- `tests/integration_cognition/test_brody_editorial_language_quality.py::test_updated_service_client_reaches_true_public_contract[False-V2]`
- `tests/integration_cognition/test_brody_editorial_language_quality.py::test_updated_service_client_reaches_true_public_contract[True-V2]`
- `tests/integration_cognition/test_brody_public_editorial_responder.py::test_final_exposure_replaces_neither_c1_status_nor_unknowns`
- `tests/integration_cognition/test_brody_public_editorial_responder.py::test_real_pipeline_composes_without_erasing_pre_reasoning`
- `tests/integration_cognition/test_brody_public_editorial_v2_opt_in.py::test_normal_compact_parity`
- `tests/integration_cognition/test_brody_public_editorial_v2_opt_in.py::test_scrub_transformation_cannot_change_v2_lineage[cognitive_runtime_receipt]`
- `tests/integration_cognition/test_brody_public_editorial_v2_opt_in.py::test_scrub_transformation_cannot_change_v2_lineage[pipeline_pre_reasoning_snapshot]`
- `tests/integration_cognition/test_brody_public_editorial_v2_opt_in.py::test_scrub_transformation_cannot_change_v2_lineage[pre_response_calibration]`
- `tests/integration_cognition/test_brody_public_editorial_v2_opt_in.py::test_v2_explicit_public_contract_and_provenance[False]`
- `tests/integration_cognition/test_brody_public_editorial_v2_opt_in.py::test_v2_explicit_public_contract_and_provenance[True]`
- `tests/integration_cognition/test_brody_public_internal_observation.py::test_actual_public_observation_artifact[False-V2]`
- `tests/integration_cognition/test_brody_public_internal_observation.py::test_actual_public_observation_artifact[True-V2]`
- `tests/integration_cognition/test_brody_public_internal_observation.py::test_public_normal_compact_parity`
- `tests/integration_cognition/test_brody_public_internal_observation.py::test_public_view_never_contains_private_storage_paths[False-V2]`
- `tests/integration_cognition/test_brody_public_internal_observation.py::test_public_view_never_contains_private_storage_paths[True-V2]`

## Textes réellement produits

**Nouveaux brouillons opérationnels V1/V2 : aucun.** Les deux réponses exigées en mode opérationnel sont HOLD/draft=null. Les sorties ci-dessous sont uniquement les contrôles du parcours générique antérieur, restés identiques ; elles ne démontrent aucune amélioration de substance et ne remplacent pas la réponse opérationnelle demandée.

### V1 — contrôle générique, pas un nouveau how-to

Une petite entreprise utiliserait l'IA pour améliorer son service client.

Elle viserait à ne pas perdre le contact humain, examinerait son service client et vérifierait les limites de cet essai.

Elle comparerait les résultats de cet essai avec l’objectif retenu.

### V2 — contrôle générique, pas un nouveau how-to

Est-ce qu'une petite entreprise peut utiliser l'IA pour améliorer son service client ?

Une petite entreprise utiliserait l'IA pour améliorer son service client, viserait à ne pas perdre le contact humain, examinerait son service client et vérifierait les limites de cet essai.

Avant de poursuivre, une petite entreprise comparerait les résultats de cet essai avec l’objectif retenu.

## Modifications et préservation

Modifications réalisées par ce lot :

- [app/semantic/lattice/french_grammar.py](C:/Users/User/Desktop/obsidia-jarvis-advanced-integration-v0/app/semantic/lattice/french_grammar.py).
- [apps/obsidia_api/brody_operational_proposition_adapter.py](C:/Users/User/Desktop/obsidia-jarvis-advanced-integration-v0/apps/obsidia_api/brody_operational_proposition_adapter.py).
- [tests/integration_cognition/test_brody_operational_composition.py](C:/Users/User/Desktop/obsidia-jarvis-advanced-integration-v0/tests/integration_cognition/test_brody_operational_composition.py).
- [tests/test_nominal_complements_operational.py](C:/Users/User/Desktop/obsidia-jarvis-advanced-integration-v0/tests/test_nominal_complements_operational.py).
- [docs/BRODY_NOMINAL_COMPLEMENTS_20261027.md](C:/Users/User/Desktop/obsidia-jarvis-advanced-integration-v0/docs/BRODY_NOMINAL_COMPLEMENTS_20261027.md).

Les fonctions grammaticales modifiées sont exactement `_Tok`, `_tokenize`, `_disambiguate_nominal_context`, `_np_from`. L'adaptateur ne reçoit qu'une garde de fermeture canonique. Le seul test préexistant modifié est l'assertion diagnostique `test_actual_ir_gap_is_retained_not_relabelled_as_supported` ; toutes les attentes positives restent intactes. Diffs contre le WIP sauvegardé et empreintes sont conservés dans les artefacts.

Studio : 3 803 fichiers surveillés identiques et 1 537 empreintes déployées conformes, manifeste inchangé. B8 et les 13 fichiers surveillés de periphery/language (dont C273/C274) sont inchangés. Aucune modification du kernel par cette passe, aucun Qwen, writer mémoire, POST, redémarrage, publication, commit, push, merge ou reset. Les changements Git concurrents sont consignés, pas annulés. MEMORY_WRITE_HOLD et KX108_ONLY conservés.

## Prochain blocage exact — STOP

Le prochain blocage opérationnel est la résolution justifiée du rôle/attachement des compléments `avec` et `à`, et le raccord du gérondif instrumental au contrat existant. Aucun nouveau mécanisme n'a été ajouté pour le contourner. Le lot corrige la syntaxe nominale ; il n'autorise ni nouvelle composition opérationnelle ni transfert Studio. Les incompatibilités applicatives concurrentes restent un état séparé à réconcilier.

| FAIT | PROUVÉ | INCERTAIN | RESTANT |
|---|---|---|---|
| Correction nominale, contrastes et garde d'interface | Spans/texte préservés, faux prédicats rejetés, vrais verbes et négation conservés ; Studio inchangé | Admission/provenance positives du how-to et compatibilité globale actuelle | Rôles obliques, positif opérationnel, échecs historiques et réconciliation du chantier concurrent |

STOP — KX108_ONLY / MEMORY_WRITE_HOLD / NON_FREEZE.

Artefacts : [nominal_complements_20261027](C:/Users/User/.codex/visualizations/2026/10/16/01a14555-4da0-79f3-a5bc-76c3d8477dc6/nominal_complements_20261027).
