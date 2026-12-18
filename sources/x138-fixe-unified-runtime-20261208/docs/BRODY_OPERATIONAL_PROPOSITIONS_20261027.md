# Brody — Propositions opérationnelles bornées — 2026-10-27

Mode: APPLY  
Layer: CONNECTORS  
Scope: contrat et raccord opérationnel interne, tests hors réseau  
Risk: MEDIUM  
Files touched: trois sources (dont un nouvel adaptateur), un nouveau fichier de tests et ce rapport.

## Verdict : HOLD — aucune nouvelle composition opérationnelle admise

Un raccord expérimental interne a été construit et testé. Il préserve les refus ; il n'a pas démontré le parcours positif demandé. **Aucun nouveau brouillon V1 ou V2 ne doit être présenté comme produit opérationnel. Aucun transfert Studio.**

| Résultat demandé | État réel |
|---|---|
| OPERATIONAL_PROPOSITIONS_AVAILABLE | PARTIAL : opérateurs hypothétiques déjà existants ; aucun décomposeur métier autonome trouvé |
| OPERATIONAL_PROPOSITIONS_ADMITTED | NO pour la chaîne complète testée |
| NATIVE_HOW_TO_COMPOSITION | HOLD, pas de texte nouveau |
| V1_V2_TEXTS | Aucun nouveau brouillon admis ; les textes génériques historiques restent distincts et inchangés |
| EPISTEMIC_STATUS_PRESERVED | Refus des promotions factuelles, observations prétendument réalisées et causalités non justifiées testé |
| PROVENANCE_PRESERVED | Entrées et diagnostics conservés ; provenance d'une composition positive NON DÉMONTRÉE |
| NEGATIVE_GATES_PASS | 43 tests PASS ; couverture positive et mutations dépendant de la fixture non exécutables |
| REGRESSION_RESULTS | Régression préexistante 543 PASS / 10 FAIL avant et après ; nouveau lot 43 PASS / 1 FAIL / 8 ERROR |
| STUDIO_UNCHANGED | YES : 3 803 fichiers surveillés identiques, 1 537 empreintes déployées vérifiées |
| EDITORIAL_QUALITY_VERDICT | HOLD_EDITORIAL_QUALITY ; aucune amélioration de substance démontrée |

## Matière existante et réutilisation

- `app/semantic/lattice/primitives.py::PredicateUnit`, `Argument`, `LatticeRelation`, `RelationKind.PRECEDES` : actions, objets et ordre explicite. Une relation de plan n'est ni une exécution ni une preuve causale.
- `french_grammar.py::parse_utterance`, `project_editorial_brief` : projection du brief et contrôle de couverture des propositions. Aucun parser parallèle ajouté.
- `brody_editorial_composition.py::_operations` : choix limité, brouillon de réponse à demande récurrente, relecture, vérification, comparaison déjà représentés comme opérateurs hypothétiques. Leur présence dans le parcours IA/gain de temps ne prouve pas leur sélection pour tout sujet.
- `_select_and_plan`, `_v2_operations`, `_v2_select_and_plan` : sélection et discours natifs existants réutilisés. Pas de second planificateur.
- `native_realization.realize_semantic_relation` et True Voice : réalisation native, pas de source de conseils/faits supplémentaires.
- `lexical_calibrator.calibrate_lexical_knownness` + `unknown_qualifier.qualify_unknowns` : qualification supplémentaire des mots et inconnues du plan. Reconnaissance lexicale distincte de résolution conceptuelle/factuelle.
- Les planners `brody_semantic_plan` et `brody_desired_state_planner` concernent les structures d'ingénierie Python ; ils ne décomposent pas une demande libre de service client.
- Les corpus morphologiques/WordNet n'attestent pas l'efficacité d'un protocole métier. Le vérificateur documentaire lexical B8 ne fournit pas une preuve générale de ce protocole. Le cas Oracle reste une observation logicielle particulière, non une justification métier.

## Contrat interne expérimental

`compose_native_editorial(..., operational_brief=None, require_operational=False)` garde le comportement antérieur par défaut. Les nouveaux paramètres ne sont pas transmis par la route HTTP publique.

`require_operational=True` exige une chaîne admissible ; une absence de matière produit `OPERATIONAL_CONTENT_UNAVAILABLE`. Un ancien brouillon générique ne satisfait pas ce contrat. Le validateur reçoit également `require_operational=True` comme attente indépendante : retirer les champs opérationnels ne permet pas de transformer une ancienne sortie ordinaire en réponse opérationnelle.

Le paquet `BRODY_OPERATIONAL_BRIEF_V1` est un **brief hypothétique fourni explicitement**, pas une attestation découverte dans les corpus. Il comporte :

- empreintes du brief initial et du sujet projeté ;
- origine `EXPLICIT_OPERATIONAL_BRIEF`, statut `HYPOTHETICAL_NOT_VERIFIED`, `verified_fact=false`, `validated_causal_proof=false` ;
- contraintes fermées : revue humaine avant utilisation et absence de données privées ;
- critère `PROPOSED_OBSERVATION`, `observed_value=null`, valeur attendue bornée `CONFORME` ;
- étapes avec acteur issu du sujet, action, objet, dépendances, observation à vérifier et provenance ;
- chaîne explicite unique, contrôlée avant sélection ; revue → observation → décision, même critère partagé ;
- règle proposée de poursuite en cas de conformité, sinon révision de l'essai ; aucune décision réelle exécutée.

Le SHA lie l'entrée et son rejeu ; il n'authentifie pas un auteur et n'est pas une preuve indépendante B8. La cohérence par ancrage lexical reste `STRUCTURAL_ANCHOR_NOT_FACTUAL_VALIDATION`, sans garantie de pertinence sémantique générale ou d'efficacité métier.

Les fonctions de raccord sont `brody_operational_proposition_adapter.qualify_operational_brief` et `brody_editorial_composition._operational_operations`. Les contraintes et la règle de décision sont référencées comme champs de politique de réalisation ; elles ne sont pas attribuées au seul hash de l'action source.

V2 possède une organisation prévue distincte : le but reste dans la question et la première action concrète occupe main_idea, avec conservation de son identifiant source. **Cette branche positive reste non validée**, puisque le paquet n'atteint pas l'admission. Aucune affirmation de meilleure qualité V2 n'en découle.

## Première frontière bloquante réelle

Brief initial : « Rédige une publication LinkedIn expliquant Comment une petite entreprise peut utiliser l'IA pour améliorer son service client sans perdre le contact humain ? »

Le plan de test fournit explicitement les actions choisir une demande client répétitive, préparer un brouillon, relire, vérifier un critère puis comparer pour décider. C'est une fixture contractuelle issue de la consigne, **pas une chaîne retrouvée spontanément ni un protocole métier corroboré**.

| Élément testé | Observation réelle | Conséquence |
|---|---|---|
| Brief seul, opérationnel obligatoire | Aucun plan opérationnel explicite ou qualifié | HOLD `OPERATIONAL_CONTENT_UNAVAILABLE`, V1/V2 |
| Choisir une demande client répétitive | Une unité CHOISIR, pas de segment manquant | Contrôle atomique possible ; ne prouve pas l'admission de toute la chaîne |
| Préparer un brouillon de réponse avec l'IA | Une unité PRÉPARER, complément « de réponse avec l'IA » non analysé | Première frontière : `OPERATIONAL_RELATION_UNRESOLVED`, step_id=prepare |
| Vérifier/comparer la conformité de la réponse à la demande | Complément nominal non analysé ; DEMANDER identifié à tort comme prédicat supplémentaire | Limite supplémentaire observée par sonde isolée, non atteinte après le premier HOLD |
| Contre-exemple autre sujet : texte court | COURIR interprété comme prédicat en plus de CHOISIR | Refus grammatical ; généralisation positive non démontrée |

Les markers exacts et les unités sont dans `ir_coverage.json`, `composition_results.json` et les journaux. La grammaire existante n'a pas été corrigée, conformément à la demande de ne pas rouvrir les corrections linguistiques validées. Aucun marqueur `missing`, prédicat supplémentaire ou contradiction n'a été retiré. Aucun fallback par une entrée « IR structuré » n'a été créé pour éviter l'échec.

Une sonde initiale avait appliqué le préraisonnement de requête complète à des fragments conditionnels. Cela produisait `REQUEST_REQUIRES_ACTION_OR_WRITE_BUT_ROUTE_IS_READONLY` : mauvais niveau de qualification pour un fragment de contenu. Le raccord final conserve intact le préraisonnement de la demande réelle et utilise, séparément, le calibrateur lexical et le qualificateur canoniques pour le contenu. Le test `test_main_request_snapshot_not_overwritten_by_fragment_qualification` vérifie cette conservation. Aucun changement de C273/C274 ni autorité forcée.

## Résultats exacts des tests

1. RED d'interface : **21 FAIL / 8 ERROR** avant implémentation (paramètres absents ; pas une mesure de qualité du texte).
2. Première implémentation : **25 PASS / 4 FAIL** ; les tests de mutation pouvaient réussir sur une fixture déjà en HOLD. Ce chiffre n'est pas utilisé comme preuve positive.
3. Fixture rendue non vacuement positive : elle exige `DRAFT_AVAILABLE` avant de servir aux tests de provenance. Les tests dépendants restent donc en erreur de préparation, au lieu de prétendre vérifier une composition inexistante.
4. Validation finale du nouveau fichier : **43 PASS / 1 FAIL / 8 ERROR**, 52 cas. Le FAIL concerne l'autre sujet ; les huit ERROR sont des assertions de préparation de la fixture positive, causées par le HOLD. Ce ne sont pas huit crashes du service. Les tests positifs V1/V2, l'invariance de permutation et les mutations de provenance ne sont PAS validés.
5. Régression préexistante, incluant les 29 tests linguistiques précédents : **543 PASS / 10 FAIL** avant (113,47 s) et après le dernier changement (98,67 s). Identifiants des dix échecs inchangés. Aucun test existant ni assertion historique modifié.

Les PASS nouveaux couvrent notamment absence de matière, faux statut factuel/causal, fausse attestation B8, Qwen comme origine, observation prétendument réalisée, changement de portée, cycles/dépendances absentes, entrées malformées, chiffre incorporé, inconnue réellement traitée par le qualificateur, corpus/canon indisponible, schéma/autorité/readonly/droits d'écriture contradictoires, HOLD/BLOCK, conservation du snapshot principal et refus d'un brouillon ordinaire lorsque le mode opérationnel est exigé.

La régression existante exerce les brouillons historiques IA/gain de temps et service client, V1/V2 normal/compact, Oracle et ses preuves altérées, contradictions et refus. Cela ne valide pas le nouveau chemin positif bloqué. Aucun GREEN global.

### Dix échecs historiques toujours ouverts
- `tests/integration_cognition/test_brody_native_linguistic_ownership_red.py::test_r8_b6_and_b7_advisory_context_retains_priority`
- `tests/integration_cognition/test_brody_public_editorial_v2_opt_in.py::test_current_studio_still_accepts_its_pinned_v1_and_rejects_new_producer_identity`
- `tests/integration_cognition/test_native_editorial_capacity_required.py::test_level_c_original_brody_draft_and_studio_artifact`
- `tests/test_language_flow_projection.py::test_same_object_can_participate_in_temporal_epistemic_and_governance_flows`
- `tests/test_semantic_grammar_regressions.py::test_infinitive_under_unrecognized_governor_is_embedded`
- `tests/test_semantic_grammar_regressions.py::test_negated_belief_keeps_embedded_event_positive`
- `tests/test_semantic_grammar_regressions.py::test_passive_under_modal`
- `tests/test_semantic_grammar_regressions.py::test_requests_in_disguise_hold[essaie de lancer le script]`
- `tests/test_semantic_grammar_regressions.py::test_substring_is_not_a_verb`
- `tests/test_semantic_lattice_primitives.py::test_connection_kinds_from_language`

## Textes V1/V2 et comparaison de substance

**Nouveaux textes opérationnels V1/V2 : aucun.** Dans les deux variantes, `status=HOLD` et `draft=null`. Afficher un ancien texte générique comme résultat nouveau serait trompeur.

Les compositions antérieures sans option opérationnelle restent disponibles et leurs textes sont identiques aux sorties de la passe de qualité linguistique. Ils sont conservés dans les captures à titre de contrôle seulement. Aucun gain de densité informative, de précision pratique ou de qualité linguistique n'est démontré par le nouveau raccord tant que l'admission positive reste bloquée. Les propositions hypothétiques du contrat ne sont pas des résultats observés, ni des connaissances ou causalités établies.

## Modifications exactes et préservation

1. Nouveau `apps/obsidia_api/brody_operational_proposition_adapter.py` : qualification fermée d'un plan hypothétique explicite, contrôle des dépendances, portée, inconnues, observations et provenance ; HOLD sur les limites IR.
2. `apps/obsidia_api/brody_editorial_composition.py` : paramètres internes opt-in, raccord au sélecteur existant, rejeu et liaison au mode attendu, organisation V2 prévue avec mapping d'origine.
3. `apps/obsidia_api/brody_true_voice_adapter.py` : reconnaissance explicite de la nouvelle fonction source opérationnelle dans le port existant. Aucun changement des règles linguistiques validées.
4. Nouveau `tests/integration_cognition/test_brody_operational_composition.py` : 52 tests, y compris tests positifs encore RED.
5. Nouveau présent rapport `docs/BRODY_OPERATIONAL_PROPOSITIONS_20261027.md`.

HEAD/branche inchangés : `86640b83f6c81f3d4064af4a3fdac89adbc2cfca` / `feat/jarvis-advanced-obsidia-integration-v0`. Les WIP antérieurs sont préservés. Empreintes de grammaire, B8 et periphery/language identiques à la sauvegarde. Studio : 3 803 fichiers surveillés identiques et 1 537 empreintes du déploiement vérifiées. Aucun fichier de preuve historique ni manifeste Studio modifié.

Les scripts bloquent réseau/subprocess, utilisent SQLite source en lecture seule et empêchent les ouvertures en écriture hors des artefacts. Des sondes Graphiti et tentatives de ledger de l'ancien responder peuvent être bloquées lors des tests publics Python ; elles ne sont pas des appels HTTP ou écritures mémoire réussies. Ce garde Python n'est pas une isolation système complète.

KX108_ONLY et MEMORY_WRITE_HOLD conservés. Aucun Qwen réel, aucun POST, redémarrage, commit/push/merge/reset, writer mémoire ou publication. Aucun transfert vers Studio et aucune activation de ce chemin dans le runtime.

## Prochaine action unique

Traiter séparément, dans le mécanisme grammatical existant, la couverture des compléments nominaux et la désambiguïsation nominale observées (`brouillon de réponse`, `conformité … à la demande`, `texte court`), avec les tests RED actuels comme critère. Ne pas diminuer les exigences du connecteur pour produire un succès apparent. Aucune correction grammaticale lancée dans cette passe.

| FAIT | PROUVÉ | INCERTAIN | RESTANT |
|---|---|---|---|
| Raccord interne expérimental et tests ajoutés | Refus ciblés, snapshot initial et baselines préservés | Admission/composition/provenance positives et généralisation opérationnelle | Couverture IR, reprise des tests positifs puis évaluation de substance ; lot non prêt au transfert |

STOP — KX108_ONLY / BRODY_NATIVE_AUTHOR / MEMORY_WRITE_HOLD / NON_FREEZE.

Artefacts : [operational_propositions_20261027](C:/Users/User/.codex/visualizations/2026/10/16/01a14555-4da0-79f3-a5bc-76c3d8477dc6/operational_propositions_20261027).
