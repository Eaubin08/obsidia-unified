# Brody — raccord d’une observation interne vérifiée

Mode APPLY, hors réseau. HEAD observé : `72809eb3528e74f6a027cda50aebdb2c4b83974e`, WIP préservé. Aucun service ni déploiement modifié.

## Verdicts

| Champ | Résultat |
|---|---|
| INTERNAL_OBSERVATION_VERIFIED | YES — artefacts épinglés + rejeu de la source vérifiée |
| OBSERVED_DEPENDENCY_ADMITTED | YES — port interne explicite, cas Oracle borné |
| VALIDATED_CAUSAL_PROOF | NO |
| BRODY_NATIVE_EXPLANATION | YES — V1 et V2, même observation |
| PROVENANCE_PRESERVED | YES — propositions, clauses et phrases liées aux artefacts |
| NEGATIVE_GATES_PASS | YES — dans les 43 tests contractuels |
| REGRESSION_RESULTS | 460 PASS / 10 FAIL préexistants |
| STUDIO_BASELINE_UNCHANGED | YES |

## Contrat et qualification

`InternalObservationReference` est une référence interne immuable, jamais un paramètre HTTP ou un dictionnaire de payload. Elle épingle le reçu d’observation, la trace, le fichier du test d’acquisition et son rapport JUnit, ainsi que le digest du brief. Elle n’est pas une approbation humaine ni une attestation B8.

Le test d’acquisition séparé `test_capture_oracle_two_thresholds()` a effectivement exécuté la fonction réelle à horloge fixe, puis conservé les entrées/sorties. Son rapport achevé `capture.xml` contient un testcase PASS. Le vérificateur exige son identité exacte, unique, et refuse failure/error/skipped. Les pins du test viennent du harnais local, pas de l’observation candidate.

La source exécutable autorisée est uniquement `periphery/blockchain/oracle_freshness_gate.py`, SHA-256 `8dc5b03555898103ccbab07266fc4386ff81567a6f1a7dbdaaee0dd158a43049`. Une modification de cette source impose un réexamen explicite du pin ; aucun remplacement silencieux.

Après contrôle SHA via le vérificateur documentaire existant, le code sélectionné est compilé depuis les octets vérifiés dans un namespace privé, avec datetime fixe. La fonction et la classe de résultat viennent de cette source ; une fonction remplacée dans un module vivant n’est jamais utilisée. Aucun module producteur n’est monkeypatché par le vérificateur. Ce rejeu se limite aux deux appels de la fonction pure inspectée.

L’adaptateur vérifie : schéma fermé, identité du mécanisme/test, horloge UTC fixe, âge 301 s, mêmes oracle_id/last_update_iso, seule variation threshold_seconds 302 → 300, identité trace/reçu, puis égalité complète des sorties réexécutées (âge, gate, motif, is_fresh, stale_risk_flag et oracle_id). Même un reçu falsifié puis réempreinté ne peut substituer un résultat différent au résultat du code.

La provenance distingue `referenced_test`, `test_execution_result=PINNED_JUNIT_PASS` et `source_function_replayed=true`. Elle n’affirme pas une certification indépendante du runner, une signature cryptographique de l’exécution, ni une attestation B8. La confiance du pin reste celle du point d’injection interne local.

## Raccord au compositeur

`compose_native_editorial()` accepte deux arguments optionnels internes : `internal_observation` et `internal_observation_reference`. Sans ces arguments, V1 et V2 suivent leurs chemins antérieurs. Aucune route API ou configuration Studio n’a été ajoutée.

L’admission requiert le brief épinglé et une projection IR comprise : sujet seuil, prédicat modifier, objet résultat. Le cas testé est : « Rédige une publication LinkedIn expliquant comment le seuil peut modifier le résultat. » Le lien au mécanisme Oracle et à sa portée provient de la référence interne. Un autre sujet, une extension du brief ou une généralisation est refusé. Il ne s’agit pas d’une compréhension causale multisujet générale.

Les données vérifiées donnent quatre propositions natives : conditions de l’essai, sortie initiale, sortie modifiée, limite de portée. Le plan contient conditions / comparaison / portée ; il ne remplit pas artificiellement un plan LinkedIn. `OrderedMeaningFlow` porte OBSERVED_DEPENDENCY et validated_proof=false. Aucun dictionnaire de preuve B8 n’est produit.

True Voice conjugue les relations structurées avec le realizer et le corpus existants. Les nombres et résultats sont issus de l’observation, pas d’un texte préécrit. Les seules liaisons rédactionnelles sont les opérations bornées de contexte, contraste et limitation. Chaque phrase conserve observation_ref, propositions, identifiants de réalisation, provenance et empreinte.

Le brouillon porte kind=INTERNAL_OBSERVATION_EXPLANATION, auteur BRODY, human_review_required=true et publication_permitted=false. Les résultats logiciels ALLOW/HOLD restent imbriqués dans software_results, distincts du Router/KX108. Les gardes existants C273/C274, les contradictions et inconnues indispensables restent appliqués. Aucun HOLD de gouvernance n’est effacé.

La validation de l’artefact recompute le parcours avec la référence interne ; sans référence, l’artefact interne est refusé. Le responder public et Studio n’ont pas reçu ce pin et ne sont pas déclarés compatibles ou activés pour cette nouvelle branche.

## Explication réellement générée

V1 et V2 produisent exactement le texte suivant, sans réécriture manuelle :

```text
Dans cet essai à horloge fixe, les données ont un âge de 301 secondes.

Le composant avec un seuil de 302 secondes retourne ALLOW, tandis que le composant avec un seuil de 300 secondes retourne HOLD.

Cette observation porte uniquement sur ces deux exécutions de la version vérifiée.
```

Les artefacts complets sont `OBSERVATION_V1.json` et `OBSERVATION_V2.json`. Les reçus et traces utilisés ont été copiés octet pour octet sous `preserved_evidence/`, avec correspondance originale et SHA dans `PRESERVED_EVIDENCE_MANIFEST.json`, sans modification des reçus.

## Fichiers modifiés ou ajoutés

| Fichier | Changement |
|---|---|
| apps/obsidia_api/brody_internal_observation_adapter.py | Nouveau vérificateur/rejeu consultatif strictement borné au cas Oracle |
| apps/obsidia_api/brody_editorial_composition.py | Sélection explicite des relations observées, plan et validation de provenance |
| apps/obsidia_api/brody_true_voice_adapter.py | Réalisation native avec contexte fixe, contraste et limite |
| tests/integration_cognition/test_brody_internal_observation_capture.py | Acquisition réelle séparée |
| tests/integration_cognition/test_brody_internal_observation.py | Tests contractuels, mutants et refus |
| docs/BRODY_INTERNAL_OBSERVATION_OFFLINE.md | Rapport de cette passe |

## Tests

- RED avant raccord : 1 FAIL et 25 ERROR dus à l’absence du module attendu ; preuve dans red.log.
- Acquisition réelle séparée : **1 PASS**, capture.log / capture.xml.
- Tests contractuels ciblés : **43 PASS**, targeted.log / internal.xml.
- Régression complète : **460 PASS / 10 FAIL**, 470 tests, regression.log / all_final.xml. Les 43 tests nouveaux sont inclus ; l’acquisition séparée est comptée à part.
- Référence précédente : 417 PASS / 10 FAIL. Nouveaux échecs : 0. Les ensembles d’échecs sont identiques=True. Aucun GREEN global.
- Baselines REF V1/V2 exactes, cinq briefs, port lexical/documentaire et refus historiques inclus dans la suite.

Mutants couverts : sorties falsifiées ou contradictoires, mauvais hash, artefacts altérés, reçu/trace réempreintés, variation d’une autre entrée, horloge non fixe, portée élargie, sujet différent, faux test PASS/erreur/skip/identité, attestation B8 ajoutée, memory_write ajouté, substitution Qwen, promotion VALIDATED_CAUSAL_PROOF, provenance/texte modifiés, inconnue indispensable, contradiction et HOLD/BLOCK de gouvernance.

Échecs préexistants conservés :

- `tests.test_language_flow_projection::test_same_object_can_participate_in_temporal_epistemic_and_governance_flows`
- `tests.integration_cognition.test_brody_public_editorial_v2_opt_in::test_current_studio_still_accepts_its_pinned_v1_and_rejects_new_producer_identity`
- `tests.test_semantic_grammar_regressions::test_passive_under_modal`
- `tests.test_semantic_grammar_regressions::test_infinitive_under_unrecognized_governor_is_embedded`
- `tests.test_semantic_grammar_regressions::test_substring_is_not_a_verb`
- `tests.test_semantic_grammar_regressions::test_negated_belief_keeps_embedded_event_positive`
- `tests.test_semantic_grammar_regressions::test_requests_in_disguise_hold[essaie de lancer le script]`
- `tests.test_semantic_lattice_primitives::test_connection_kinds_from_language`
- `tests.integration_cognition.test_brody_native_linguistic_ownership_red::test_r8_b6_and_b7_advisory_context_retains_priority`
- `tests.integration_cognition.test_native_editorial_capacity_required::test_level_c_original_brody_draft_and_studio_artifact`

## Préservation et limites

- Empreintes productrices modifiées uniquement parmi les sources sauvegardées : apps/obsidia_api/brody_editorial_composition.py, apps/obsidia_api/brody_true_voice_adapter.py. Écarts inattendus : [].
- B8, port documentaire lexical, source Oracle, grammaire/native realizer, C273/C274 et préraisonnement : empreintes sauvegardées inchangées.
- 33 empreintes Studio/manifest inchangées ; 1535 fichiers du déploiement contrôlés, écarts=0.
- MEMORY_WRITE_HOLD conservé ; aucun writer mémoire, B10, KX108 ou évaluateur B11 modifié.
- Aucun POST, appel modèle, service redémarré, publication Internet, commit ou push.
- Limite : observation de deux exécutions locales d’une source épinglée, pas loi causale générale, pas justification du seuil, pas preuve de fiabilité des données réelles, pas preuve formelle de tous les cas. Pas de validation indépendante B8 ou du runner.
- Les paramètres internes et les pins ne sont pas transportables depuis un payload utilisateur non fiable. Aucun raccord HTTP/Studio n’est livré.

## FAIT / PROUVÉ / INCERTAIN / RESTANT

| État | Constat |
|---|---|
| FAIT | Adaptateur étroit, sélection et réalisation natives raccordés hors réseau. |
| PROUVÉ | Acquisition puis rejeu du code épinglé, outputs exacts, observation admise et explication native avec traçabilité ; négatifs ciblés PASS. |
| INCERTAIN | Généralisation à d’autres mécanismes, provenance indépendante du runner, comportement runtime des services non exercé. |
| RESTANT | Dix échecs antérieurs ; intégration publique éventuelle de ce port interne après définition de sa frontière de confiance. |

Prochaine action unique proposée : tester le transport de cette seule observation vérifiée dans le responder public, hors réseau, avec refus de toute référence fournie par un client non fiable. Aucune exécution automatique de cette étape.

STOP — KX108_ONLY / OBSERVED_DEPENDENCY / BRODY_NATIVE_AUTHOR / MEMORY_WRITE_HOLD.
